"""Independent lighthouse replay. No imports from runner or reporting code."""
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
ATOMS = [(p, phase) for p in range(2,12) for phase in range(p)]
NAMES = ('signed','ordinary','unsigned','shuffled','amount','fixed_one','fixed_four')
HISTORIES = ('growth_retire','retime','occlusion','stable')
WINDOWS = {'online': (129,2048), 'growth': (1025,1536), 'dark': (1537,1664), 'return': (1665,2048)}
DENOM = 2*.2**2*math.log(2)
CONST = math.log2(math.sqrt(2*math.pi)*.2)


def check(a, b, where=''):
    if isinstance(a, dict):
        assert set(a) == set(b), where
        for k in a:
            check(a[k], b[k], f'{where}/{k}')
    elif isinstance(a, (list, tuple)):
        assert len(a) == len(b), where
        for j, (x,y) in enumerate(zip(a,b)):
            check(x,y,f'{where}/{j}')
    elif isinstance(a, float) or isinstance(b, float):
        assert math.isclose(a,b,abs_tol=1e-9,rel_tol=1e-10), (where,a,b)
    else:
        assert a == b, (where,a,b)


def prediction(model, t):
    return sum(1 for i in model if (t-ATOMS[i][1]) % ATOMS[i][0] == 0)


def length(model, name):
    return {'fixed_one':10,'fixed_four':31}.get(name,3+7*len(model))


def world(seed, history):
    rng = random.Random(seed)
    periods = [3,5,7] if seed == 61000 else rng.sample(range(3,12),3)
    rng.shuffle(periods)
    atoms = [(p,rng.randrange(p)) for p in periods]
    def active(t):
        on = [True, history != 'stable' and t > 512, history != 'stable' and t > 1024]
        if history == 'growth_retire' and t > 1536 or history == 'occlusion' and 1536 < t <= 1664:
            on[1] = False
        current = atoms.copy()
        if history == 'retime' and t > 1536:
            p,phase = current[0]
            current[0] = (p,(phase+1)%p)
        return sorted(ATOMS.index(atom) for atom,yes in zip(current,on) if yes)
    noise = random.Random(seed+1000000)
    ys = [prediction(active(t),t)+noise.gauss(0,.2) for t in range(1,2049)]
    noise = random.Random(seed+2000000)
    mus = [prediction(active(t),t) for t in range(2049,2305)]
    tests = [mu+noise.gauss(0,.2) for mu in mus]
    return dict(atoms=atoms, observations=ys, heldout=tests, test_means=mus, terminal_truth=active(2048))


@lru_cache(maxsize=40)
def design(end):
    # Explicit sets and a quadratic model score, rather than residual edit deltas.
    positions = [frozenset(j for j,t in enumerate(range(end-127,end+1)) if (t-phase)%p == 0)
                 for p,phase in ATOMS]
    cross = [[len(a.intersection(b)) for b in positions] for a in positions]
    return positions,cross


def select(name, current, ys, t, seed):
    existing = set(current)
    options = {current}
    for i in range(65):
        if i not in existing:
            if len(current) < (1 if name == 'fixed_one' else 4):
                options.add(tuple(sorted(existing | {i})))
            for old in current:
                options.add(tuple(sorted((existing-{old}) | {i})))
    options.update(tuple(sorted(existing-{old})) for old in current)
    options = sorted(options)
    old_values = [prediction(current,beat) for beat in range(t-127,t+1)]
    errors = [y-p for y,p in zip(ys,old_values)]
    rng = random.Random(seed+3000000+t)
    cost = dict(menu_models=len(options), ranked_models=0, projection_terms=0, quadratic_terms=0)
    if name == 'amount':
        if sum(e*e for e in errors)/128 > .05:
            selected = rng.choice([m for m in options if m != current])
        elif ((t-128)//64+1)%4 == 0 and current:
            selected = rng.choice([m for m in options if len(m) < len(current)])
        else:
            selected = current
        return selected,None,cost
    if name == 'unsigned':
        errors = [abs(e) for e in errors]
    if name == 'shuffled':
        rng.shuffle(errors)
    target = [p+e for p,e in zip(old_values,errors)] if name in ('unsigned','shuffled') else ys
    positions,cross = design(t)
    dots = [sum(target[j] for j in sorted(indices)) for indices in positions]
    def quadratic(m):
        return sum(cross[i][j] for i in m for j in m)-2*sum(dots[i] for i in m)
    baseline = quadratic(current)
    scored = {m:round((baseline-quadratic(m))/DENOM-length(m,name)+length(current,name),8) for m in options}
    best = min(options,key=lambda m:(-scored[m],m))
    cost['ranked_models'] = len(options)
    cost['projection_terms'] = sum(map(len,positions))
    cost['quadratic_terms'] = sum(len(m)**2 if name in ('ordinary','fixed_one','fixed_four')
                                  else len(set(m)^existing)**2 for m in options)
    return best,scored[best],cost


def structures(arm, w, history, timeline):
    ids = [ATOMS.index(tuple(a)) for a in w['atoms']]
    introductions = [1] if history == 'stable' else [1,513,1025]
    def delay(t, predicate):
        if predicate(timeline[t-1]):
            return 0
        return next((when-t for when in range(t,2049) if predicate(timeline[when])),None)
    acquisition = [delay(t,lambda m,i=i:i in m) for t,i in zip(introductions,ids)]
    eligible = ids[1] in timeline[1536]
    retirement = delay(1537,lambda m:ids[1] not in m) if eligible and history in ('growth_retire','occlusion') else None
    p,phase = w['atoms'][0]
    new = ATOMS.index((p,(phase+1)%p))
    retiming = delay(1537,lambda m:new in m and ids[0] not in m) if history == 'retime' else None
    changes = [e for e in arm['events'] if e['accepted']]
    return dict(acquisition_delays=acquisition, retirement_eligible=eligible,
                retirement_delay=retirement,retiming_delay=retiming,
                reacquisition_delay=delay(1665,lambda m:ids[1] in m) if history == 'occlusion' else None,
                retained_at_return=ids[1] in timeline[1664] if history == 'occlusion' else None,
                additions=sum(len(e['retained'])>len(e['reference']) for e in changes),
                deletions=sum(len(e['retained'])<len(e['reference']) for e in changes),
                replacements=sum(len(e['retained'])==len(e['reference']) for e in changes),
                terminal_match=list(timeline[2048]) == w['terminal_truth'],
                terminal_retimed=new in timeline[2048] and ids[0] not in timeline[2048],
                excess_capacity=any(len(timeline[t])>1 for t in range(512,2049)))


def audit_arm(name, arm, case):
    ys = case['world']['observations']
    current = ()
    decisions = {}
    total_cost = dict(menu_models=0, ranked_models=0, projection_terms=0, quadratic_terms=0)
    assert len(arm['events']) == 30
    for t,event in zip(range(128,1985,64),arm['events']):
        candidate,rank,cost = select(name,current,ys[t-128:t],t,case['seed'])
        old_sse = sum((ys[beat-1]-prediction(current,beat))**2 for beat in range(t+1,t+65))
        new_sse = sum((ys[beat-1]-prediction(candidate,beat))**2 for beat in range(t+1,t+65))
        delta = length(candidate,name)-length(current,name)
        gain = (old_sse-new_sse)/DENOM
        accepted = gain-delta > 12
        updated = candidate if accepted else current
        expected = dict(proposed_at=t,reference=current,candidate=candidate,training_rank=rank,
                        reference_sse=old_sse,candidate_sse=new_sse,work=cost,decided_at=t+64,
                        delta_code=delta,fresh_gain=gain,net_gain=gain-delta,accepted=accepted,retained=updated)
        check(event,expected,f'{case["seed"]}/{case["history"]}/{name}/{t}')
        current = updated
        decisions[t+64] = current
        assert len(current) <= (1 if name == 'fixed_one' else 4)
        for key in cost:
            total_cost[key] += cost[key]
    predictions,sizes,timeline = [],[],[()]
    current = ()
    for beat in range(1,2049):
        predictions.append(prediction(current,beat))
        sizes.append(len(current))
        current = decisions.get(beat,current)
        timeline.append(current)
    assert ''.join(map(str,predictions)) == arm['predictions']
    assert ''.join(map(str,sizes)) == arm['active_k']
    check(arm['terminal'],current)
    check(arm['work'],total_cost)
    for window,(first,last) in WINDOWS.items():
        mse = mean((ys[t-1]-predictions[t-1])**2 for t in range(first,last+1))
        encoded = 10 if name == 'fixed_one' else 31 if name == 'fixed_four' else mean(3+7*k for k in sizes[first-1:last])
        check(arm['windows'][window],dict(mse=mse,logloss=CONST+mse/DENOM,
                                         model_bits=encoded,mean_k=mean(sizes[first-1:last])))
    test_predictions = [prediction(current,t) for t in range(2049,2305)]
    mse = mean((p-y)**2 for p,y in zip(test_predictions,case['world']['heldout']))
    excess = mean((p-y)**2 for p,y in zip(test_predictions,case['world']['test_means']))/DENOM
    check(arm['test'],dict(mse=mse,logloss=CONST+mse/DENOM,excess_bits=excess))
    check(arm['structure'],structures(arm,case['world'],case['history'],timeline))


def ci(xs):
    rng = random.Random(97002)
    estimates = sorted(sum(rng.choices(xs,k=len(xs)))/len(xs) for _ in range(2000))
    return dict(mean=mean(xs),lower=estimates[49],upper=estimates[1949])


def audit_summary(summary,cases):
    histories,contrasts = {},{}
    for history in HISTORIES:
        subset = [c for c in cases if c['history']==history]
        histories[history],contrasts[history] = {},{}
        for name in NAMES:
            arms = [c['arms'][name] for c in subset]
            histories[history][name] = dict(
                windows={w:{k:mean(a['windows'][w][k] for a in arms) for k in ('mse','logloss','model_bits','mean_k')}
                         for w in WINDOWS},
                test={k:mean(a['test'][k] for a in arms) for k in ('mse','logloss','excess_bits')},
                terminal_k=mean(len(a['terminal']) for a in arms),final_two=sum(len(a['terminal'])==2 for a in arms),
                terminal_matches=sum(a['structure']['terminal_match'] for a in arms),
                retimed=sum(a['structure']['terminal_retimed'] for a in arms),
                excess_cases=sum(a['structure']['excess_capacity'] for a in arms),
                work={k:mean(a['work'][k] for a in arms) for k in arms[0]['work']})
            if name != 'signed':
                contrasts[history][name] = {w:ci([c['arms'][name]['windows'][w]['logloss']-
                                                  c['arms']['signed']['windows'][w]['logloss'] for c in subset])
                                            for w in WINDOWS}
    equivalent = True
    for case in cases:
        signed,ordinary = [case['arms'][name] for name in ('signed','ordinary')]
        equivalent &= all(signed[k]==ordinary[k] for k in ('predictions','active_k','terminal'))
        equivalent &= all(all(a[k]==b[k] for k in ('reference','candidate','accepted','retained'))
                          for a,b in zip(signed['events'],ordinary['events']))
        equivalent &= all(abs(signed['windows'][w]['logloss']-ordinary['windows'][w]['logloss'])<=1e-9
                          for w in WINDOWS)
    retirement = histories['growth_retire']['signed']
    retiming = histories['retime']['signed']
    gates = dict(growth=all(contrasts['growth_retire'][a]['growth']['mean'] >= .05 and
                            contrasts['growth_retire'][a]['growth']['lower']>0 for a in ('amount','shuffled')),
                 retirement=retirement['final_two']>=18 and retirement['test']['mse']<=.06,
                 retiming=retiming['retimed']>=18 and retiming['test']['mse']<=.06,
                 noise_guard=histories['stable']['signed']['excess_cases']<=2,
                 ordinary_equivalence=bool(equivalent))
    check(summary,dict(histories=histories,gain_of_signed_over=contrasts,gates=gates,all_gates=all(gates.values())))


def shared_prefixes(cases):
    indexed = {(c['seed'],c['history']):c for c in cases}
    for seed in range(61000,61024):
        first = indexed[seed,'growth_retire']
        for history,end in (('occlusion',1664),('retime',1536),('stable',512)):
            other = indexed[seed,history]
            assert first['world']['observations'][:end] == other['world']['observations'][:end]
            for name in NAMES:
                a,b = first['arms'][name],other['arms'][name]
                assert a['predictions'][:end] == b['predictions'][:end]
                for x,y in zip(a['events'],b['events']):
                    if x['decided_at'] <= end:
                        assert x == y
                    elif x['proposed_at'] <= end:
                        for key in ('reference','candidate','training_rank','work'):
                            assert x[key] == y[key]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE/'results'/'lighthouse-v1')
    args = parser.parse_args()
    out = args.out
    manifest = json.loads((out/'manifest.json').read_text())
    for name,digest in manifest['sources'].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,name
    artifacts = json.loads((out/'artifact_hashes.json').read_text())
    for name,digest in artifacts.items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==digest,name
    with gzip.open(out/'cases.jsonl.gz','rt') as stream:
        cases = [json.loads(line) for line in stream]
    assert len(cases)==96
    assert {(c['seed'],c['history']) for c in cases} == {(s,h) for s in range(61000,61024) for h in HISTORIES}
    for index,case in enumerate(cases,1):
        check(case['world'],world(case['seed'],case['history']),f'world {case["seed"]} {case["history"]}')
        assert set(case['arms'])==set(NAMES)
        for name,arm in case['arms'].items():
            audit_arm(name,arm,case)
        if index%24==0:
            print(f'Replayed {index}/96 cases.',flush=True)
    shared_prefixes(cases)
    audit_summary(json.loads((out/'summary.json').read_text()),cases)
    audit = dict(passed=True,world_cases=96,trajectories=672,admission_decisions=20160,
                 online_predictions=1376256,method='Independent quadratic-score, block-validation and world replay',
                 verified_artifacts=artifacts)
    (out/'audit.json').write_text(json.dumps(audit,indent=2,sort_keys=True)+'\n')
    print(json.dumps(audit,indent=2))


if __name__ == '__main__':
    main()
