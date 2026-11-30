"""Lighthouse pilot: single-edit temporal models, prospective fresh validation."""
import argparse
from functools import lru_cache
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean

HERE = Path(__file__).resolve().parent
ATOMS = tuple((p, phase) for p in range(2, 12) for phase in range(p))
ARMS = ('signed', 'ordinary', 'unsigned', 'shuffled', 'amount', 'fixed_one', 'fixed_four')
HISTORIES = ('growth_retire', 'retime', 'occlusion', 'stable')
WINDOWS = {'online': (129, 2048), 'growth': (1025, 1536),
           'dark': (1537, 1664), 'return': (1665, 2048)}
SIGMA = .2
FACTOR = 2*SIGMA**2*math.log(2)
NORMALIZER = math.log2(math.sqrt(2*math.pi)*SIGMA)
SOURCES = ('lighthouse_protocol.md', 'run_lighthouse.py', 'audit_lighthouse.py', 'test_lighthouse.py')


def predict(model, tick):
    return sum(tick % ATOMS[i][0] == ATOMS[i][1] for i in model)


def code(model, arm):
    return 10 if arm == 'fixed_one' else 31 if arm == 'fixed_four' else 3+7*len(model)


def menu(model, cap=4):
    choices = {model}
    unused = set(range(65))-set(model)
    if len(model) < cap:
        choices.update(tuple(sorted((*model, new))) for new in unused)
    for old in model:
        rest = tuple(i for i in model if i != old)
        choices.add(rest)
        choices.update(tuple(sorted((*rest, new))) for new in unused)
    return sorted(choices)


@lru_cache(maxsize=40)
def features(end):
    times = range(end-127, end+1)
    masks = [sum(1 << j for j, t in enumerate(times) if t % p == phase) for p, phase in ATOMS]
    gram = [[(a & b).bit_count() for b in masks] for a in masks]
    return masks, gram


def project(values, masks):
    result = []
    for original in masks:
        mask, total = original, 0.
        while mask:
            bit = mask & -mask
            total += values[bit.bit_length()-1]
            mask -= bit
        result.append(total)
    return result


def propose(arm, model, past, end, proposal_seed):
    """Only past observations and an independent proposal RNG key enter here."""
    assert len(past) == 128
    choices = menu(model, 1 if arm == 'fixed_one' else 4)
    rng = random.Random(proposal_seed+end)
    residual = [y-predict(model, t) for t, y in zip(range(end-127, end+1), past)]
    work = dict(menu_models=len(choices), ranked_models=0, projection_terms=0, quadratic_terms=0)
    if arm == 'amount':
        if mean(e*e for e in residual) > 1.25*SIGMA**2:
            candidate = rng.choice([c for c in choices if c != model])
        elif ((end-128)//64+1) % 4 == 0 and model:
            candidate = rng.choice([c for c in choices if len(c) == len(model)-1])
        else:
            candidate = model
        return candidate, None, work
    masks, gram = features(end)
    work['projection_terms'] = sum(mask.bit_count() for mask in masks)
    work['ranked_models'] = len(choices)
    scores = {}
    if arm in ('ordinary', 'fixed_one', 'fixed_four'):
        dots = project(past, masks)
        yy = sum(y*y for y in past)
        def sse(candidate):
            return yy-2*sum(dots[i] for i in candidate)+sum(gram[i][j] for i in candidate for j in candidate)
        base = sse(model)
        for candidate in choices:
            scores[candidate] = (base-sse(candidate))/FACTOR-(code(candidate, arm)-code(model, arm))
            work['quadratic_terms'] += len(candidate)**2
    else:
        if arm == 'unsigned':
            residual = list(map(abs, residual))
        elif arm == 'shuffled':
            rng.shuffle(residual)
        elif arm != 'signed':
            raise ValueError(arm)
        dots = project(residual, masks)
        for candidate in choices:
            changes = [(i, 1) for i in candidate if i not in model]
            changes += [(i, -1) for i in model if i not in candidate]
            delta = sum(a*b*gram[i][j] for i, a in changes for j, b in changes)
            delta -= 2*sum(a*dots[i] for i, a in changes)
            scores[candidate] = -delta/FACTOR-(code(candidate, arm)-code(model, arm))
            work['quadratic_terms'] += len(changes)**2
    winner = min(choices, key=lambda c: (-round(scores[c], 8), c))
    return winner, round(scores[winner], 8), work


def admit(reference_sse, candidate_sse, delta_code):
    gain = (reference_sse-candidate_sse)/FACTOR
    net = gain-delta_code
    return gain, net, net > 12


def latent_atoms(seed):
    rng = random.Random(seed)
    periods = [3, 5, 7] if seed == 61000 else rng.sample(range(3, 12), 3)
    rng.shuffle(periods)
    return [(p, rng.randrange(p)) for p in periods]


def true_model(atoms, history, tick):
    result = [atoms[0]]
    if history != 'stable':
        if tick >= 513 and not (history == 'growth_retire' and tick >= 1537
                                or history == 'occlusion' and 1537 <= tick <= 1664):
            result.append(atoms[1])
        if tick >= 1025:
            result.append(atoms[2])
        if history == 'retime' and tick >= 1537:
            p, phase = atoms[0]
            result[0] = (p, (phase+1) % p)
    return tuple(sorted(ATOMS.index(a) for a in result))


def make_world(seed, history):
    atoms = latent_atoms(seed)
    rng = random.Random(seed+1000000)
    means = [predict(true_model(atoms, history, t), t) for t in range(1, 2049)]
    observed = [m+rng.gauss(0, SIGMA) for m in means]
    test_rng = random.Random(seed+2000000)
    test_means = [predict(true_model(atoms, history, t), t) for t in range(2049, 2305)]
    heldout = [m+test_rng.gauss(0, SIGMA) for m in test_means]
    return dict(atoms=atoms, observations=observed, heldout=heldout, test_means=test_means,
                terminal_truth=list(true_model(atoms, history, 2048)))


def trajectory(arm, observations, proposal_seed):
    model, pending = (), None
    events, predictions, sizes, errors = [], [], [], []
    work = dict(menu_models=0, ranked_models=0, projection_terms=0, quadratic_terms=0)
    for tick, y in enumerate(observations, 1):
        p = predict(model, tick)
        predictions.append(p)
        sizes.append(len(model))
        errors.append((y-p)**2)
        if pending is not None:
            pending['reference_sse'] += (y-p)**2
            pending['candidate_sse'] += (y-predict(pending['candidate'], tick))**2
            if tick == pending['proposed_at']+64:
                delta_code = code(pending['candidate'], arm)-code(model, arm)
                gain, net, accepted = admit(pending['reference_sse'], pending['candidate_sse'], delta_code)
                pending.update(decided_at=tick, delta_code=delta_code, fresh_gain=gain,
                               net_gain=net, accepted=accepted)
                if accepted:
                    model = pending['candidate']
                pending['retained'] = model
                events.append(pending)
                pending = None
        if tick >= 128 and tick <= 1984 and tick % 64 == 0:
            candidate, rank, cost = propose(arm, model, observations[tick-128:tick], tick, proposal_seed)
            for key, value in cost.items():
                work[key] += value
            pending = dict(proposed_at=tick, reference=model, candidate=candidate,
                           training_rank=rank, reference_sse=0., candidate_sse=0., work=cost)
    windows = {}
    for name, (first, last) in WINDOWS.items():
        mse = mean(errors[first-1:last])
        bits = 10 if arm == 'fixed_one' else 31 if arm == 'fixed_four' else mean(3+7*k for k in sizes[first-1:last])
        windows[name] = dict(mse=mse, logloss=NORMALIZER+mse/FACTOR, model_bits=bits,
                             mean_k=mean(sizes[first-1:last]))
    return dict(events=events, predictions=''.join(map(str, predictions)),
                active_k=''.join(map(str, sizes)), terminal=model, windows=windows, work=work)


def structural_metrics(arm, world, history):
    events = arm['events']
    atoms = [ATOMS.index(tuple(a)) for a in world['atoms']]
    def model_at(tick):
        return next((e['retained'] for e in reversed(events) if e['decided_at'] <= tick), ())
    def first_after(tick, predicate):
        if predicate(model_at(tick-1)):
            return 0
        found = next((e['decided_at'] for e in events if e['decided_at'] >= tick and predicate(e['retained'])), None)
        return None if found is None else found-tick
    introductions = (1, 513, 1025) if history != 'stable' else (1,)
    acquisition = [first_after(t, lambda m, a=a: a in m) for t, a in zip(introductions, atoms)]
    eligible = atoms[1] in model_at(1536)
    retirement = first_after(1537, lambda m: atoms[1] not in m) if eligible and history in ('growth_retire', 'occlusion') else None
    p, phase = world['atoms'][0]
    new_atom = ATOMS.index((p, (phase+1) % p))
    retiming = first_after(1537, lambda m: new_atom in m and atoms[0] not in m) if history == 'retime' else None
    reacquisition = first_after(1665, lambda m: atoms[1] in m) if history == 'occlusion' else None
    accepted = [e for e in events if e['accepted']]
    return dict(acquisition_delays=acquisition, retirement_eligible=eligible,
                retirement_delay=retirement, retiming_delay=retiming, reacquisition_delay=reacquisition,
                retained_at_return=atoms[1] in model_at(1664) if history == 'occlusion' else None,
                additions=sum(len(e['retained']) > len(e['reference']) for e in accepted),
                deletions=sum(len(e['retained']) < len(e['reference']) for e in accepted),
                replacements=sum(len(e['retained']) == len(e['reference']) for e in accepted),
                terminal_match=list(arm['terminal']) == world['terminal_truth'],
                terminal_retimed=new_atom in arm['terminal'] and atoms[0] not in arm['terminal'],
                excess_capacity=any(int(k) > 1 for k in arm['active_k'][512:]) or len(arm['terminal']) > 1)


def run_case(seed, history):
    world = make_world(seed, history)
    arms = {}
    for name in ARMS:
        result = trajectory(name, world['observations'], seed+3000000)
        preds = [predict(result['terminal'], t) for t in range(2049, 2305)]
        mse = mean((p-y)**2 for p, y in zip(preds, world['heldout']))
        result['test'] = dict(mse=mse, logloss=NORMALIZER+mse/FACTOR,
                              excess_bits=mean((p-y)**2 for p, y in zip(preds, world['test_means']))/FACTOR)
        result['structure'] = structural_metrics(result, world, history)
        arms[name] = result
    return dict(seed=seed, history=history, world=world, arms=arms)


def interval(xs):
    rng = random.Random(97002)
    draws = sorted(mean(rng.choices(xs, k=len(xs))) for _ in range(2000))
    return dict(mean=mean(xs), lower=draws[49], upper=draws[1949])


def equivalence(cases):
    for case in cases:
        a, b = [case['arms'][name] for name in ('signed', 'ordinary')]
        if any(a[k] != b[k] for k in ('predictions', 'active_k', 'terminal')):
            return False
        for x, y in zip(a['events'], b['events']):
            if any(x[k] != y[k] for k in ('reference', 'candidate', 'accepted', 'retained')):
                return False
        if any(abs(a['windows'][w]['logloss']-b['windows'][w]['logloss']) > 1e-9 for w in WINDOWS):
            return False
    return True


def summarize(cases):
    result, contrasts = {}, {}
    for history in HISTORIES:
        subset = [c for c in cases if c['history'] == history]
        result[history] = {}
        contrasts[history] = {}
        for name in ARMS:
            arms = [c['arms'][name] for c in subset]
            result[history][name] = dict(
                windows={w: {key: mean(a['windows'][w][key] for a in arms)
                             for key in ('mse', 'logloss', 'model_bits', 'mean_k')} for w in WINDOWS},
                test={key: mean(a['test'][key] for a in arms) for key in ('mse', 'logloss', 'excess_bits')},
                terminal_k=mean(len(a['terminal']) for a in arms),
                final_two=sum(len(a['terminal']) == 2 for a in arms),
                terminal_matches=sum(a['structure']['terminal_match'] for a in arms),
                retimed=sum(a['structure']['terminal_retimed'] for a in arms),
                excess_cases=sum(a['structure']['excess_capacity'] for a in arms),
                work={k: mean(a['work'][k] for a in arms) for k in arms[0]['work']})
            if name != 'signed':
                contrasts[history][name] = {w: interval([c['arms'][name]['windows'][w]['logloss']-
                                                        c['arms']['signed']['windows'][w]['logloss'] for c in subset])
                                            for w in WINDOWS}
    growth = contrasts['growth_retire']
    retirement = result['growth_retire']['signed']
    retiming = result['retime']['signed']
    gates = dict(growth=all(growth[a]['growth']['mean'] >= .05 and growth[a]['growth']['lower'] > 0
                            for a in ('amount', 'shuffled')),
                 retirement=retirement['final_two'] >= 18 and retirement['test']['mse'] <= .06,
                 retiming=retiming['retimed'] >= 18 and retiming['test']['mse'] <= .06,
                 noise_guard=result['stable']['signed']['excess_cases'] <= 2,
                 ordinary_equivalence=equivalence(cases))
    return dict(histories=result, gain_of_signed_over=contrasts, gates=gates, all_gates=all(gates.values()))


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+'\n')


def hashes():
    return {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in SOURCES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE/'results'/'lighthouse-v1')
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    out = args.out
    if args.freeze:
        out.mkdir(parents=True, exist_ok=True)
        if any(out.iterdir()):
            raise SystemExit('Use a fresh output directory for a new source freeze.')
        dump(out/'manifest.json', dict(date='2026-11-30', protocol='lighthouse-pilot-1',
                                      sources=hashes(), seeds=[61000,61023], histories=HISTORIES, arms=ARMS))
        print('Sources frozen; no pilot worlds run.')
        return
    if json.loads((out/'manifest.json').read_text())['sources'] != hashes():
        raise SystemExit('Frozen sources changed; preserve this attempt and disclose any correction.')
    if (out/'cases.jsonl.gz').exists():
        raise SystemExit('Refusing to overwrite pilot outcomes.')
    cases = []
    with (out/'cases.jsonl.gz').open('xb') as raw:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as stream:
            for seed in range(61000, 61024):
                for history in HISTORIES:
                    case = run_case(seed, history)
                    cases.append(case)
                    stream.write((json.dumps(case, sort_keys=True, allow_nan=False)+'\n').encode())
                if (seed-60999) % 6 == 0:
                    print(f'Completed {seed-60999}/24 seeds across four histories and seven arms.', flush=True)
    summary = summarize(cases)
    dump(out/'summary.json', summary)
    dump(out/'artifact_hashes.json', {name: hashlib.sha256((out/name).read_bytes()).hexdigest()
                                    for name in ('manifest.json', 'cases.jsonl.gz', 'summary.json')})
    print(json.dumps(summary['gates'], indent=2))
    print('96 world cases / 672 trajectories written. Independent replay required.')


if __name__ == '__main__':
    main()
