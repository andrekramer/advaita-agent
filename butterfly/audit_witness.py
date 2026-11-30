"""Independent replay: intentionally does not import the experiment runner."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean

HERE = Path(__file__).resolve().parent
POLICIES = ('two_only', 'disagreement', 'fixed_eight', 'random_eight', 'adaptive', 'one_only')


def close(a, b, context=''):
    if isinstance(a, dict):
        assert a.keys() == b.keys(), context
        for k in a:
            close(a[k], b[k], f'{context}/{k}')
    elif isinstance(a, list):
        assert len(a) == len(b), context
        for i, (x, y) in enumerate(zip(a, b)):
            close(x, y, f'{context}/{i}')
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        assert math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-11), (context, a, b)
    else:
        assert a == b, (context, a, b)


def score(p, y):
    return -math.log2(p if y else 1-p)


def ig(q):
    mixture = .1+.8*q
    h = -sum(v*math.log2(v) for v in (mixture, 1-mixture) if v)
    return max(0., h+.1*math.log2(.1)+.9*math.log2(.9))


def audit_absence(saved):
    expected = {}
    for name, half_life in (('A', 64), ('N', 1024), ('frequency', None)):
        ps = []
        for phase in range(7):
            # Closed-form weighted historical observations, rather than bank updates.
            visits = [t for t in range(896) if name == 'frequency' or t % 7 == phase]
            weights = [1 if half_life is None else 2**(-(895-t)/half_life) for t in visits]
            ones = sum(w for t, w in zip(visits, weights) if t % 7 != 6)
            ps.append((1+ones)/(2+sum(weights)))
        expected[name] = dict(probabilities=ps,
                              normal_logloss=mean(score(p, int(i != 6)) for i, p in enumerate(ps)),
                              normal_brier=mean((p-int(i != 6))**2 for i, p in enumerate(ps)),
                              intervention_logloss=score(ps[6], 1), intervention_brier=(ps[6]-1)**2)
    close(saved, expected, 'absence')
    return expected


def audit_persistence(case):
    rng = random.Random(case['seed'])
    assert rng.randrange(2) == case['initial_state']
    fixed = rng.random()
    close(case['p'], fixed if case['world'] == 'fixed' else None)
    ys = []
    for _ in range(1280):
        p = fixed if case['world'] == 'fixed' else rng.random()
        ys.append(int(rng.random() < p))
    assert ''.join(map(str, ys)) == case['outcomes']
    forecasts, scores = {}, {}
    for name, half_life in (('A', 64), ('N', 1024), ('cumulative', None)):
        decay = 1 if half_life is None else 2**(-1/half_life)
        ones = mass = 0.
        ps, ls, bs = [], [], []
        for t, y in enumerate(ys):
            mass *= decay
            ones *= decay
            p = (ones+1)/(mass+2)
            if t >= 256:
                ps.append(p if y else 1-p)
                ls.append(score(p, y))
                bs.append((p-y)**2)
            mass += 1
            ones += y
        forecasts[name] = ps
        scores[name] = dict(logloss=mean(ls), brier=mean(bs))
    scores['fair'] = dict(logloss=1., brier=.25)
    close(case['scores'], scores, 'persistence scores')
    ratios = [(a-n)/(a+n) for a, n in zip(forecasts['A'], forecasts['N'])]
    gains = [math.log2(a/n) for a, n in zip(forecasts['A'], forecasts['N'])]
    close(case['mean_abs_r'], mean(map(abs, ratios)))
    close(case['mean_gain'], scores['N']['logloss']-scores['A']['logloss'])
    assert max(abs(g-math.log2((1+r)/(1-r))) for g, r in zip(gains, ratios)) < 1e-10
    assert case['identity_max_error'] < 1e-10


def audit_observer(case):
    seed = case['seed']
    true_p = .1 if seed % 2 == 0 else .9
    assert true_p == case['p']
    rng = random.Random(seed)
    states = [rng.randrange(2)]
    for _ in range(128):
        states.append(states[-1] ^ int(rng.random() >= true_p))
    assert ''.join(map(str, states)) == case['states']
    rng = random.Random(seed+1000000)
    tests = [int(rng.random() < true_p) for _ in range(256)]
    assert ''.join(map(str, tests)) == case['heldout']
    positions = sorted(random.Random(seed+2000000).sample(range(32), 8))
    assert positions == case['random_positions']
    assert set(case['arms']) == set(POLICIES)
    for policy, arm in case['arms'].items():
        # Track likelihood odds as an integer count of net one-beat repeats.
        # This differs from the runner's recursive posterior computation.
        net = tick = probes = 0
        assert len(arm['records']) == 64
        for i, row in enumerate(arm['records']):
            q = 1/(1+9.**(-net))
            use = i >= 32 and (policy == 'one_only' or (probes < 8 and (
                (policy == 'adaptive' and ig(q) > .01) or
                (policy == 'fixed_eight' and i < 40) or
                (policy == 'random_eight' and i-32 in positions))))
            gap = 1 if use else 2
            assert row['gap'] == gap
            y = int(states[tick] == states[tick+gap])
            prediction = .1+.8*q if gap == 1 else .82
            net += (2*y-1) if gap == 1 else 0
            after = 1/(1+9.**(-net))
            tick += gap
            probes += int(gap == 1)
            close(row, dict(time=tick, gap=gap, state=states[tick], q_before=q,
                            repeat_probability=prediction, repeat=y, q_after=after, information=ig(q)),
                  f'observer {seed} {policy} observation {i}')
            if i < 32:
                assert row['q_after'] == .5
        q = 1/(1+9.**(-net))
        p = .1+.8*q
        expected = dict(q=q, prediction=p, probes=probes, elapsed=tick,
                        logloss=mean(score(p, y) for y in tests),
                        brier=mean((p-y)**2 for y in tests),
                        expected_logloss=true_p*score(p, 1)+(1-true_p)*score(p, 0),
                        true_weight=q if true_p == .9 else 1-q,
                        correct=int((q if true_p == .9 else 1-q) > .5))
        close({k:v for k,v in arm.items() if k != 'records'}, expected, f'{seed}/{policy}')
        assert probes <= (32 if policy == 'one_only' else 8)
    assert case['arms']['two_only'] == case['arms']['disagreement']


def ci(xs):
    rng = random.Random(97001)
    boots = sorted(sum(rng.choices(xs, k=len(xs)))/len(xs) for _ in range(2000))
    return dict(mean=mean(xs), lower=boots[49], upper=boots[1949])


def audit_summary(summary, a, ps, os):
    close(summary['absence'], a)
    for world in ('fixed', 'redrawn'):
        subset = [c for c in ps if c['world'] == world]
        for bank in ('A', 'N', 'cumulative', 'fair'):
            s = summary['persistence'][world][bank]
            close(s['logloss'], mean(c['scores'][bank]['logloss'] for c in subset))
            close(s['brier'], mean(c['scores'][bank]['brier'] for c in subset))
            close(s['gain_over_fair'], ci([1-c['scores'][bank]['logloss'] for c in subset]))
        close(summary['persistence'][world]['mean_abs_r'], mean(c['mean_abs_r'] for c in subset))
    for policy in POLICIES:
        for key in ('logloss', 'brier', 'expected_logloss', 'true_weight', 'correct', 'probes', 'elapsed'):
            close(summary['observer'][policy][key], mean(c['arms'][policy][key] for c in os))
        if policy != 'adaptive':
            close(summary['observer_gain_of_adaptive_over'][policy],
                  ci([c['arms'][policy]['logloss']-c['arms']['adaptive']['logloss'] for c in os]))
    fixed = ci([1-c['scores']['N']['logloss'] for c in ps if c['world'] == 'fixed'])
    null = ci([1-c['scores']['N']['logloss'] for c in ps if c['world'] == 'redrawn'])
    gain = ci([c['arms']['two_only']['logloss']-c['arms']['adaptive']['logloss'] for c in os])
    gates = dict(
        absence=all(a['frequency']['normal_logloss']-a[n]['normal_logloss'] >= .1 and
                    a[n]['intervention_logloss']-a['frequency']['intervention_logloss'] >= 1
                    for n in ('A', 'N')),
        persistence_fixed=fixed['mean'] >= .1 and fixed['lower'] > 0,
        persistence_redrawn=null['upper'] < .01,
        observer_gain=gain['mean'] >= .25 and gain['lower'] > 0,
        observer_identification=mean(c['arms']['adaptive']['true_weight'] for c in os) >= .9,
        observer_economy=mean(c['arms']['adaptive']['logloss']-c['arms']['fixed_eight']['logloss']
                             for c in os) <= .05 and mean(c['arms']['adaptive']['probes'] for c in os) < 8)
    assert summary['gates'] == gates
    assert summary['all_gates'] == all(gates.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE/'results'/'witness-v1')
    args = parser.parse_args()
    out = args.out
    manifest = json.loads((out/'manifest.json').read_text())
    for f, digest in manifest['sources'].items():
        assert hashlib.sha256((HERE/f).read_bytes()).hexdigest() == digest, f
    artifacts = json.loads((out/'artifact_hashes.json').read_text())
    for f, digest in artifacts.items():
        assert hashlib.sha256((out/f).read_bytes()).hexdigest() == digest, f
    records = [json.loads(line) for line in (out/'cases.jsonl').read_text().splitlines()]
    assert len(records) == 385
    a = [r['data'] for r in records if r['kind'] == 'absence']
    ps = [r['data'] for r in records if r['kind'] == 'persistence']
    os = [r['data'] for r in records if r['kind'] == 'observer']
    assert len(a) == 1 and len(ps) == 256 and len(os) == 128
    assert {(c['seed'], c['world']) for c in ps} == {(s, w) for s in range(51000,51128)
                                                   for w in ('fixed', 'redrawn')}
    assert {c['seed'] for c in os} == set(range(52000,52128))
    audit_absence(a[0])
    for c in ps:
        audit_persistence(c)
    for c in os:
        audit_observer(c)
    audit_summary(json.loads((out/'summary.json').read_text()), a[0], ps, os)
    result = dict(passed=True, cases=385, persistence_transitions=327680,
                  observer_arms=768, observer_readings=49152,
                  method='Independent sufficient-mass, closed-form phase and likelihood-odds replay',
                  verified_artifacts=artifacts)
    (out/'audit.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
