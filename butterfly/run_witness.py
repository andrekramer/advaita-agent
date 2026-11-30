"""Bounded witness pilot. Standard library only; see witness_protocol.md."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean

HERE = Path(__file__).resolve().parent
POLICIES = ('two_only', 'disagreement', 'fixed_eight', 'random_eight', 'adaptive', 'one_only')
SOURCES = ('witness_protocol.md', 'run_witness.py', 'audit_witness.py', 'test_witness.py')


def loss(p, y):
    return -math.log2(p if y else 1-p)


def entropy(p):
    return -sum(x*math.log2(x) for x in (p, 1-p) if x > 0)


def likelihood(p, gap):
    return (1+(2*p-1)**gap)/2


def information(q):
    return max(0., entropy(.1+.8*q)-entropy(.1))


class Evidence:
    """Independent forecast bank: counts exclude the fixed unit priors."""
    def __init__(self, half_life=None, cells=1):
        self.decay = 1. if half_life is None else 2**(-1/half_life)
        self.counts = [[0., 0.] for _ in range(cells)]

    def advance(self):
        for pair in self.counts:
            pair[0] *= self.decay
            pair[1] *= self.decay

    def predict(self, cell=0):
        no, yes = self.counts[cell]
        return (1+yes)/(2+no+yes)

    def update(self, y, cell=0):
        self.counts[cell][y] += 1


def absence():
    banks = {'A': Evidence(64, 7), 'N': Evidence(1024, 7), 'frequency': Evidence()}
    for t in range(896):
        phase, y = t % 7, int(t % 7 != 6)
        for name, bank in banks.items():
            bank.advance()
            bank.update(y, phase if name != 'frequency' else 0)
    result = {}
    for name, bank in banks.items():
        ps = [bank.predict(i if name != 'frequency' else 0) for i in range(7)]
        result[name] = dict(probabilities=ps,
                            normal_logloss=mean(loss(p, int(i != 6)) for i, p in enumerate(ps)),
                            normal_brier=mean((p-int(i != 6))**2 for i, p in enumerate(ps)),
                            intervention_logloss=loss(ps[6], 1),
                            intervention_brier=(ps[6]-1)**2)
    return result


def persistence(seed, world):
    rng = random.Random(seed)
    initial_state = rng.randrange(2)
    fixed = rng.random()
    ys = []
    for _ in range(1280):
        probability = fixed if world == 'fixed' else rng.random()
        ys.append(int(rng.random() < probability))
    banks = {'A': Evidence(64), 'N': Evidence(1024), 'cumulative': Evidence()}
    totals = {name: [0., 0.] for name in (*banks, 'fair')}
    abs_r, gain, identity_error = 0., 0., 0.
    for t, y in enumerate(ys):
        for bank in banks.values():
            bank.advance()
        ps = {name: bank.predict() for name, bank in banks.items()}
        ps['fair'] = .5
        if t >= 256:
            for name, p in ps.items():
                totals[name][0] += loss(p, y)
                totals[name][1] += (p-y)**2
            a, n = [ps[name] if y else 1-ps[name] for name in ('A', 'N')]
            r, g = (a-n)/(a+n), math.log2(a/n)
            abs_r += abs(r)
            gain += g
            identity_error = max(identity_error, abs(g-math.log2((1+r)/(1-r))))
        for bank in banks.values():
            bank.update(y)
    return dict(seed=seed, world=world, initial_state=initial_state,
                p=fixed if world == 'fixed' else None, outcomes=''.join(map(str, ys)),
                scores={name: dict(logloss=v[0]/1024, brier=v[1]/1024)
                        for name, v in totals.items()},
                mean_abs_r=abs_r/1024, mean_gain=gain/1024,
                identity_max_error=identity_error)


def choose_gap(policy, index, q, used, positions):
    if policy == 'one_only':
        return 1
    if used >= 8:
        return 2
    if policy == 'adaptive':
        return 1 if information(q) > .01 else 2
    if policy == 'fixed_eight':
        return 1 if index < 8 else 2
    if policy == 'random_eight':
        return 1 if index in positions else 2
    if policy == 'disagreement':
        return 1 if abs(likelihood(.9, 2)-likelihood(.1, 2)) > .05 else 2
    if policy == 'two_only':
        return 2
    raise ValueError(policy)


def observe_gap(q, gap, y):
    low, high = likelihood(.1, gap), likelihood(.9, gap)
    prediction = (1-q)*low+q*high
    a, b = (high, low) if y else (1-high, 1-low)
    # Preserve exact non-identifiability, including under floating-point rounding.
    posterior = q if a == b else q*a/(q*a+(1-q)*b)
    return prediction, posterior


def observer_arm(policy, states, heldout, positions):
    """No seed, true parameter or held-out label is read by the policy selector."""
    q, tick, probes = .5, 0, 0
    records = []
    for index in range(64):
        gap = 2 if index < 32 else choose_gap(policy, index-32, q, probes, positions)
        y = int(states[tick+gap] == states[tick])
        predicted, updated = observe_gap(q, gap, y)
        records.append(dict(time=tick+gap, gap=gap, state=states[tick+gap],
                            q_before=q, repeat_probability=predicted, repeat=y,
                            q_after=updated, information=information(q)))
        probes += int(gap == 1)
        tick += gap
        q = updated
    p = .1+.8*q
    # Held-out observations first enter here, after acquisition has finished.
    return dict(records=records, q=q, prediction=p, probes=probes, elapsed=tick,
                logloss=mean(loss(p, y) for y in heldout),
                brier=mean((p-y)**2 for y in heldout))


def observer(seed):
    true_p = .1 if seed % 2 == 0 else .9
    rng = random.Random(seed)
    states = [rng.randrange(2)]
    for _ in range(128):
        states.append(states[-1] if rng.random() < true_p else 1-states[-1])
    test_rng = random.Random(seed+1000000)
    heldout = [int(test_rng.random() < true_p) for _ in range(256)]
    positions = sorted(random.Random(seed+2000000).sample(range(32), 8))
    arms = {}
    for policy in POLICIES:
        arm = observer_arm(policy, states, heldout, positions)
        p = arm['prediction']
        arm['expected_logloss'] = true_p*loss(p, 1)+(1-true_p)*loss(p, 0)
        arm['true_weight'] = arm['q'] if true_p == .9 else 1-arm['q']
        arm['correct'] = int(arm['true_weight'] > .5)
        arms[policy] = arm
    return dict(seed=seed, p=true_p, states=''.join(map(str, states)),
                heldout=''.join(map(str, heldout)), random_positions=positions, arms=arms)


def interval(values):
    rng = random.Random(97001)
    samples = sorted(mean(rng.choices(values, k=len(values))) for _ in range(2000))
    return dict(mean=mean(values), lower=samples[49], upper=samples[1949])


def summarize(absent, persistent, observers):
    pers = {}
    for world in ('fixed', 'redrawn'):
        cases = [c for c in persistent if c['world'] == world]
        pers[world] = {name: dict(
            logloss=mean(c['scores'][name]['logloss'] for c in cases),
            brier=mean(c['scores'][name]['brier'] for c in cases),
            gain_over_fair=interval([1-c['scores'][name]['logloss'] for c in cases]))
            for name in ('A', 'N', 'cumulative', 'fair')}
        pers[world]['mean_abs_r'] = mean(c['mean_abs_r'] for c in cases)
    obs = {policy: {key: mean(c['arms'][policy][key] for c in observers)
                    for key in ('logloss', 'brier', 'expected_logloss', 'true_weight',
                                'correct', 'probes', 'elapsed')}
           for policy in POLICIES}
    contrasts = {policy: interval([c['arms'][policy]['logloss']-
                                  c['arms']['adaptive']['logloss'] for c in observers])
                 for policy in POLICIES if policy != 'adaptive'}
    frequency = absent['frequency']
    gates = {
        'absence': all(frequency['normal_logloss']-absent[n]['normal_logloss'] >= .1
                       and absent[n]['intervention_logloss']-frequency['intervention_logloss'] >= 1
                       for n in ('A', 'N')),
        'persistence_fixed': pers['fixed']['N']['gain_over_fair']['mean'] >= .1
                             and pers['fixed']['N']['gain_over_fair']['lower'] > 0,
        'persistence_redrawn': pers['redrawn']['N']['gain_over_fair']['upper'] < .01,
        'observer_gain': contrasts['two_only']['mean'] >= .25 and contrasts['two_only']['lower'] > 0,
        'observer_identification': obs['adaptive']['true_weight'] >= .9,
        'observer_economy': contrasts['fixed_eight']['mean'] >= -.05 and obs['adaptive']['probes'] < 8,
    }
    return dict(absence=absent, persistence=pers, observer=obs,
                observer_gain_of_adaptive_over=contrasts, gates=gates, all_gates=all(gates.values()))


def hashes():
    return {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in SOURCES}


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE/'results'/'witness-v1')
    parser.add_argument('--freeze', action='store_true', help='Freeze sources without running worlds')
    args = parser.parse_args()
    out = args.out
    if args.freeze:
        out.mkdir(parents=True, exist_ok=True)
        if any(out.iterdir()):
            raise SystemExit('Refusing to freeze over existing artifacts; use a fresh output directory.')
        dump(out/'manifest.json', dict(date='2026-11-30', protocol='witness-pilot-1',
                                      sources=hashes(), persistence_seeds=[51000, 51127],
                                      observer_seeds=[52000, 52127]))
        print(f'Frozen sources in {out / "manifest.json"}; no worlds run.')
        return
    manifest = json.loads((out/'manifest.json').read_text())
    if manifest['sources'] != hashes():
        raise SystemExit('Frozen sources changed; disclose correction and freeze a new directory.')
    if (out/'cases.jsonl').exists():
        raise SystemExit('Refusing to overwrite outcomes; use a fresh frozen output directory.')
    a = absence()
    p = [persistence(seed, world) for seed in range(51000, 51128) for world in ('fixed', 'redrawn')]
    o = [observer(seed) for seed in range(52000, 52128)]
    with (out/'cases.jsonl').open('x') as stream:
        for kind, cases in (('absence', [a]), ('persistence', p), ('observer', o)):
            for case in cases:
                stream.write(json.dumps(dict(kind=kind, data=case), sort_keys=True, allow_nan=False)+'\n')
    summary = summarize(a, p, o)
    dump(out/'summary.json', summary)
    dump(out/'artifact_hashes.json', {f: hashlib.sha256((out/f).read_bytes()).hexdigest()
                                    for f in ('manifest.json', 'cases.jsonl', 'summary.json')})
    print(json.dumps(summary['gates'], indent=2))
    print(f'Wrote {1+len(p)+len(o)} cases to {out}. Independent audit is still required.')


if __name__ == '__main__':
    main()
