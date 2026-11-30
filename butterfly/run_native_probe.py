"""Frozen native probe-policy pilot; hypotheses never replace native predictions."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import time
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from advaita.direction_strength import DirectionStrengthLearner
from advaita.proposals import ProposalInspector
from advaita.structural import StructuralLearner

OUT = ROOT/'butterfly/results/native-probe-v1'
ARMS = ('passive', 'fixed', 'random', 'native_uncertainty', 'inspector', 'inspector_spend')
KINDS = ('single', 'double', 'null')
SEEDS = range(74000, 74032)
TIMES = (0, 8, 16, 32, 64)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def probability(h, cell):
    return .9 if h == cell+1 else .1


def row(cell, local, y):
    return dict(x=[cell//2, 0], a=cell % 2, local=local, y=y)


def world(seed, kind):
    assert kind in KINDS
    rng = random.Random(seed*100+1)
    acquired = [row(c, [int(rng.random()<.5), int(rng.random()<.5)], int(rng.random()<.1))
                for _ in range(16) for c in range(8)]
    faults = random.Random(seed*100+2).sample(range(8), 2)
    faults = faults[:1] if kind == 'single' else faults if kind == 'double' else []
    truth = [.9 if c in faults else .1 for c in range(8)]
    rng = random.Random(seed*100+3)
    fixed = list(range(8))
    rng.shuffle(fixed)
    schedules = dict(fixed=fixed*8, random=[rng.randrange(8) for _ in range(64)])
    rng = random.Random(seed*100+4)
    potential = [[row(c, [int(rng.random()<.5), int(rng.random()<.5)],
                          int(rng.random()<truth[c])) for c in range(8)] for _ in range(64)]
    rng = random.Random(seed*100+5)
    heldout = [[int(rng.random()<p) for _ in range(256)] for p in truth]
    return dict(seed=seed, kind=kind, acquisition=acquired, faults=faults, truth=truth,
                schedules=schedules, potential=potential, heldout=heldout)


def acquire(rows):
    core = StructuralLearner([3, 5], 7, variant='raw')
    core.train_upper([f'acquisition/{i}' for i in range(len(rows))], rows)
    return DirectionStrengthLearner(core).checkpoint()


def companion(native, arm):
    probes = [dict(id=f'c{c}', question=f'Observe composite cell {c}', channel=2,
                   x=[c//2, 0], action=c % 2, cost=1) for c in range(8)]
    hypotheses = [dict(id=f'h{h}', explanation='No fault' if h == 0 else f'Fault at cell {h-1}',
                      prior=1., probabilities={f'c{c}':probability(h,c) for c in range(8)})
                  for h in range(9)]
    return ProposalInspector(native, probes=probes, hypotheses=hypotheses,
        history_ids=[f'acquisition/{i}' for i in range(128)],
        assumptions=['Supplied no-fault or one-fault language, with known .1/.9 noise.',
                     'The candidate family may be wrong; native forecasts stay separate.'],
        budget=64, through_tick=64, minimum_gain_bits=0 if arm == 'inspector_spend' else .01)


def entropy(p):
    return -p*math.log2(p)-(1-p)*math.log2(1-p)


def run_policy(arm, initial, reveal, schedules):
    """Only a selected-outcome callback is available; no truth or held-out input."""
    assert arm in ARMS
    started = time.perf_counter()
    native = DirectionStrengthLearner.restore(initial)
    side = companion(native, arm)
    weights = [1/9]*9
    spent, context_scores, choice_seconds = 0, 0, 0.
    events = []
    snapshots = {'0':dict(native=initial, weights=weights.copy(), spent=0)}
    for tick in range(1, 65):
        clock = time.perf_counter()
        choice = None
        if arm in ('fixed', 'random'):
            choice = schedules[arm][tick-1]
        elif arm == 'native_uncertainty':
            ps = [native.predict([c//2,0], c % 2)['active'][2] for c in range(8)]
            choice = min(range(8), key=lambda c:(-entropy(ps[c]), c))
            context_scores += 8
        elif arm.startswith('inspector'):
            view = side.inspect()
            assert view['status'] == 'ready'
            if view['proposal'] is not None:
                choice = int(view['proposal']['probe_id'][1:])
            elif arm == 'inspector_spend':
                choice = schedules['fixed'][tick-1]
            context_scores += 8
        choice_seconds += time.perf_counter()-clock
        observed, information = None, None
        if choice is not None:
            request = side.select(f'query/{tick}', reason=f'Predeclared {arm} policy', probe_id=f'c{choice}')
            information = request['expected_information_bits']
            observed = reveal(tick, choice)
            assert observed['x'] == [choice//2,0] and observed['a'] == choice % 2
            result = side.record(f'query/{tick}', outcome_id=f'query/{tick}/label', outcome=observed['y'])
            assert result['used_for_update']
            weights = [math.exp(w) for w in result['after_log_weights']]
            spent += 1
        before = native.observe(tick, observed)
        checkpoint = native.checkpoint()
        events.append(dict(tick=tick, cell=choice, row=observed, native_pre=before,
                           expected_information=information, weights=weights.copy(), spent=spent,
                           native_sha256=digest(checkpoint)))
        if tick in TIMES:
            snapshots[str(tick)] = dict(native=checkpoint, weights=weights.copy(), spent=spent)
    assert side.inspect()['budget']['spent'] == spent <= 64
    return dict(arm=arm, events=events, snapshots=snapshots, spent=spent,
                context_scores=context_scores, choice_seconds=choice_seconds,
                execution_seconds=time.perf_counter()-started)


def loss(p, rate):
    return -rate*math.log2(p)-(1-rate)*math.log2(1-p)


def evaluate(trajectory, heldout, truth):
    values = {}
    for tick, snap in trajectory['snapshots'].items():
        native = DirectionStrengthLearner.restore(snap['native'])
        frozen = native.checkpoint()
        ps = [native.predict([c//2,0], c % 2)['active'][2] for c in range(8)]
        mixtures = [sum(w*probability(h,c) for h,w in enumerate(snap['weights'])) for c in range(8)]
        rates = [mean(labels) for labels in heldout]
        per_cell = [loss(p,r) for p,r in zip(ps,rates)]
        values[tick] = dict(native_probabilities=ps, mixture_probabilities=mixtures,
            native_loss=mean(per_cell), native_per_cell_loss=per_cell,
            native_expected_loss=mean(loss(p,q) for p,q in zip(ps,truth)),
            native_brier=mean(r*(1-p)**2+(1-r)*p*p for p,r in zip(ps,rates)),
            mixture_loss=mean(loss(p,r) for p,r in zip(mixtures,rates)),
            max_posterior=max(snap['weights']), spent=snap['spent'])
        assert native.checkpoint() == frozen
    return values


def run_case(w):
    initial = acquire(w['acquisition'])
    arms = {}
    for arm in ARMS:
        result = run_policy(arm, initial, lambda t,c:w['potential'][t-1][c], w['schedules'])
        result['metrics'] = evaluate(result, w['heldout'], w['truth'])
        arms[arm] = result
    return dict(world=w, initial=initial, arms=arms)


def interval(differences):
    rng = random.Random(98011)
    n = len(differences)
    samples = sorted(mean(differences[rng.randrange(n)] for _ in range(n)) for _ in range(2000))
    return dict(mean=mean(differences), lower=samples[49], upper=samples[1949])


def summarize(cases):
    conditions = {}
    for kind in KINDS:
        rows = [c for c in cases if c['world']['kind'] == kind]
        arms = {}
        for arm in ARMS:
            arms[arm] = dict(curve={str(t):{key:mean(c['arms'][arm]['metrics'][str(t)][key] for c in rows)
                for key in ('native_loss','native_expected_loss','native_brier','mixture_loss','max_posterior','spent')}
                for t in TIMES},
                choice_seconds=mean(c['arms'][arm]['choice_seconds'] for c in rows),
                execution_seconds=mean(c['arms'][arm]['execution_seconds'] for c in rows),
                context_scores=mean(c['arms'][arm]['context_scores'] for c in rows))
        gains = {other:interval([c['arms'][other]['metrics']['64']['native_loss']-
                                c['arms']['inspector']['metrics']['64']['native_loss'] for c in rows])
                 for other in ('fixed','random','passive','native_uncertainty')}
        conditions[kind] = dict(n=len(rows), arms=arms, inspector_native_gains=gains)
    single = conditions['single']
    superiority = all(single['inspector_native_gains'][a]['mean'] >= .02 and
                      single['inspector_native_gains'][a]['lower'] > 0 for a in ('fixed','random'))
    economy = (single['arms']['inspector']['curve']['64']['spent'] <= 48 and
               single['inspector_native_gains']['fixed']['mean'] >= -.01 and
               single['inspector_native_gains']['passive']['mean'] >= .02 and
               single['inspector_native_gains']['passive']['lower'] > 0)
    robust = all(conditions[k]['inspector_native_gains']['fixed']['mean'] >= -.02 for k in ('double','null'))
    return dict(conditions=conditions, gates=dict(native_superiority=superiority,
        native_economy=economy, robustness=robust), usefulness_pending_integrity=robust and (superiority or economy))


def sources():
    paths = list((ROOT/'advaita').glob('*.py'))
    paths += [ROOT/'butterfly'/p for p in ('native_probe_protocol.md','run_native_probe.py',
                                         'audit_native_probe.py','test_native_probe.py')]
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    out = args.out
    if args.freeze:
        out.mkdir(parents=True, exist_ok=True)
        if any(out.iterdir()):
            raise SystemExit('Use a fresh directory')
        dump(out/'manifest.json', dict(date='2026-11-30', seeds=list(SEEDS), kinds=KINDS, arms=ARMS, sources=sources()))
        print('Native probe pilot sources frozen.')
        return
    frozen = json.loads((out/'manifest.json').read_text())
    assert frozen['sources'] == sources()
    if (out/'attempt.json').exists():
        raise SystemExit('Refusing to overwrite a previous attempt')
    dump(out/'attempt.json', dict(status='started', seeds=list(SEEDS)))
    cases = []
    for seed in SEEDS:
        for kind in KINDS:
            cases.append(run_case(world(seed,kind)))
        print(f'Completed seed {seed}: {len(cases)}/96 worlds', flush=True)
    payload = ''.join(json.dumps(c,sort_keys=True,allow_nan=False)+'\n' for c in cases).encode()
    compressed = gzip.compress(payload,mtime=0)
    (out/'cases.jsonl.gz').write_bytes(compressed)
    recovered = [json.loads(line) for line in gzip.decompress((out/'cases.jsonl.gz').read_bytes()).splitlines()]
    assert len(recovered) == 96 and recovered == cases
    summary = summarize(cases)
    assert frozen['sources'] == sources()
    dump(out/'summary.json',summary)
    dump(out/'artifact_hashes.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (out/'manifest.json',out/'attempt.json',out/'cases.jsonl.gz',out/'summary.json')})
    print(json.dumps(dict(saved_worlds=len(recovered), gates=summary['gates'],
                         usefulness_pending_integrity=summary['usefulness_pending_integrity']),indent=2))


if __name__ == '__main__':
    main()
