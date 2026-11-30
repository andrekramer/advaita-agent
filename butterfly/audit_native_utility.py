"""Independent utility/model reconstruction; no runner or adapter imports."""
import argparse
import copy
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean

import audit_native_probe as old

ROOT = old.ROOT
ARMS = ('fixed','random','native_uncertainty','inspector_spend',
        'utility_closed','utility_open','utility_mixture','utility_no_coverage')


def generate_tables(seed,truth):
    rng = random.Random(seed*100+4)
    table = []
    for _ in range(64):
        batch = []
        for c in range(8):
            local = [int(rng.random()<.5),int(rng.random()<.5)]
            batch.append(dict(x=[c//2,0],a=c%2,local=local,y=int(rng.random()<truth[c])))
        table.append(batch)
    rng = random.Random(seed*100+5)
    return table,[[int(rng.random()<p) for _ in range(256)] for p in truth]


def world_audit(w):
    if w['kind']!='graded':
        old.world_audit(w)
        return
    control = copy.deepcopy(w)
    control['kind'] = 'double'
    control['truth'] = [.9 if c in w['faults'] else .1 for c in range(8)]
    control['potential'],control['heldout'] = generate_tables(w['seed'],control['truth'])
    old.world_audit(control)
    assert w['truth']==[.55 if c in w['faults'] else .1 for c in range(8)]
    table,heldout = generate_tables(w['seed'],w['truth'])
    assert table==w['potential'] and heldout==w['heldout']


def state(counts,scores):
    peak = max(scores)
    closed = peak+math.log(sum(math.exp(x-peak) for x in scores))-math.log(9)
    opened = sum(math.lgamma(s+1)+math.lgamma(n-s+1)-math.lgamma(n+2) for s,n in counts)
    top = max(closed,opened)
    share = math.exp(closed-top)/(math.exp(closed-top)+math.exp(opened-top))
    return dict(counts=copy.deepcopy(counts),log_models=[closed,opened],closed_weight=share)


def moments(counts,scores,model):
    ws = old.weights(scores)
    share = state(counts,scores)['closed_weight']
    result = []
    for c,(s,n) in enumerate(counts):
        closed = [.1+.8*ws[c+1],.01+.8*ws[c+1]]
        opened = [(s+1)/(n+2),(s+1)*(s+2)/((n+2)*(n+3))]
        result.append(closed if model=='closed' else opened if model=='open' else
                      [share*a+(1-share)*b for a,b in zip(closed,opened)])
    return result


def calculate(native,counts,scores,arm):
    model = 'closed' if arm=='utility_closed' else 'open' if arm=='utility_open' else 'mixture'
    ms = moments(counts,scores,model)
    projected,utilities = [],[]
    for c,(m,v) in enumerate(ms):
        cell = native.inspect_cell(2,[c//2,0],c%2)
        totals = [cell[b]['strength']*math.exp(-math.log(2)/cell[b+'_half_life']) for b in ('fast','slow')]
        n = sum(totals)
        s = sum(t*(cell[b]['direction'] or 0) for t,b in zip(totals,('fast','slow')))
        p = (1+s)/(2+n)
        zero = p*(n+2)/(n+3)
        one = zero+1/(n+3)
        projected.append([p,zero,one])
        # Four joint probabilities for (query outcome, fresh target outcome).
        after = (-v*math.log2(one)-(m-v)*math.log2(1-one)
                 -(m-v)*math.log2(zero)-(1-2*m+v)*math.log2(1-zero))
        before = -m*math.log2(p)-(1-m)*math.log2(1-p)
        utilities.append((before-after)/8)
    return ms,projected,utilities


def score(native,counts,scores,spent,w):
    result = old.score(native,old.weights(scores),spent,w)
    result['closed_model_weight'] = state(counts,scores)['closed_weight']
    for model in ('open','mixture'):
        ps = [m[0] for m in moments(counts,scores,model)]
        result[model+'_observer_loss'] = mean(mean(-math.log2(p if y else 1-p) for y in labels)
                                             for p,labels in zip(ps,w['heldout']))
    return result


def case_audit(case):
    w = case['world']
    world_audit(w)
    core = old.StructuralLearner([3,5],7,variant='raw')
    core.train_upper([f'acquisition/{i}' for i in range(128)],w['acquisition'])
    assert old.DirectionStrengthLearner(core).checkpoint()==case['initial']
    assert set(case['arms'])==set(ARMS)
    for arm,trace in case['arms'].items():
        assert trace['arm']==arm and len(trace['events'])==64
        assert set(trace['snapshots'])=={'0','8','16','32','64'}
        native = old.DirectionStrengthLearner.restore(case['initial'])
        counts,scores = [[0,0] for _ in range(8)],[0.]*9
        new = arm.startswith('utility')
        snap = trace['snapshots']['0']
        assert snap['native']==native.checkpoint() and snap['spent']==0
        old.close(snap['weights'],[1/9]*9)
        if new:
            old.close(snap['observer'],state(counts,scores))
            old.close(trace['metrics']['0'],score(native,counts,scores,0,w))
        else:
            old.close(trace['metrics']['0'],old.score(native,old.weights(scores),0,w))
        coverage = 0
        for tick,e in enumerate(trace['events'],1):
            assert e['tick']==tick and e['spent']==tick
            c = e['cell']
            assert type(c) is int and 0<=c<8
            if new:
                ms,ps,us = calculate(native,counts,scores,arm)
                forced = None
                if arm!='utility_no_coverage' and (tick<=16 or tick%4==0):
                    forced = w['schedules']['fixed'][coverage%8]
                    coverage += 1
                expected = forced if forced is not None else min(range(8),key=lambda i:(-round(us[i],12),i))
                assert c==expected,(arm,tick,c,expected)
                old.close(e['decision'],dict(cell=c,mode='coverage' if forced is not None else 'utility',
                    moments=ms,projected=ps,utilities=us,closed_weight=state(counts,scores)['closed_weight']))
            elif arm in ('fixed','random'):
                assert c==w['schedules'][arm][tick-1]
            elif arm=='native_uncertainty':
                hs = [old.entropy(native.predict([i//2,0],i%2)['active'][2]) for i in range(8)]
                assert c==min(range(8),key=lambda i:(-hs[i],i))
            else:
                info = old.information(old.weights(scores))
                assert info[c]>=max(info)-1e-11
            observed = w['potential'][tick-1][c]
            assert e['row']==observed
            old.close(e['expected_information'],old.information(old.weights(scores))[c])
            y = observed['y']
            counts[c][0] += y
            counts[c][1] += 1
            for h in range(9):
                p = .9 if h==c+1 else .1
                scores[h] += math.log(p if y else 1-p)
            if new:
                old.close(e['observer'],state(counts,scores))
            assert native.observe(tick,observed)==e['native_pre']
            old.close(e['weights'],old.weights(scores))
            checkpoint = native.checkpoint()
            assert hashlib.sha256(checkpoint.encode()).hexdigest()==e['native_sha256']
            if str(tick) in trace['snapshots']:
                snap = trace['snapshots'][str(tick)]
                assert snap['native']==checkpoint and snap['spent']==tick
                old.close(snap['weights'],old.weights(scores))
                if new:
                    old.close(snap['observer'],state(counts,scores))
                    old.close(trace['metrics'][str(tick)],score(native,counts,scores,tick,w))
                else:
                    old.close(trace['metrics'][str(tick)],old.score(native,old.weights(scores),tick,w))
                assert native.checkpoint()==checkpoint
        if new and arm!='utility_no_coverage':
            assert coverage==28 and min(n for s,n in counts)>=3
        assert trace['spent']==64 and sum(n for s,n in counts)==64
        assert trace['context_scores']==(0 if arm in ('fixed','random') else 512)
        assert trace['execution_seconds']>=trace['choice_seconds']>=0


def interval(xs):
    rng = random.Random(98012)
    values = sorted(sum(xs[rng.randrange(len(xs))] for _ in xs)/len(xs) for _ in range(2000))
    return dict(mean=mean(xs),lower=values[49],upper=values[1949])


def summary_audit(cases,summary):
    gains = {}
    for kind in ('single','double','null','graded'):
        rows = [c for c in cases if c['world']['kind']==kind]
        part = summary['conditions'][kind]
        assert part['n']==len(rows)
        gains[kind] = {}
        for arm in ARMS:
            agg = part['arms'][arm]
            for t,values in agg['curve'].items():
                for key,value in values.items():
                    old.close(value,mean(c['arms'][arm]['metrics'][t][key] for c in rows))
            for key in ('choice_seconds','execution_seconds'):
                old.close(agg[key],mean(c['arms'][arm][key] for c in rows))
            if arm!='utility_mixture':
                gains[kind][arm] = interval([c['arms'][arm]['metrics']['64']['native_loss']-
                    c['arms']['utility_mixture']['metrics']['64']['native_loss'] for c in rows])
        old.close(gains[kind],part['gains'])
    pairs = {}
    for c in cases:
        if c['world']['kind'] in ('single','double'):
            pairs.setdefault(c['world']['seed'],[]).append(c['arms']['utility_open']['metrics']['64']['native_loss']-
                c['arms']['utility_mixture']['metrics']['64']['native_loss'])
    assert all(len(v)==2 for v in pairs.values())
    added = interval([mean(v) for _,v in sorted(pairs.items())])
    old.close(added,summary['attribution'])
    gain = all(gains[k][a]['mean']>=.02 and gains[k][a]['lower']>0
               for k in ('single','double') for a in ('fixed','random'))
    robust = all(gains[k]['fixed']['mean']>=-.02 for k in ('null','graded'))
    attribution = added['mean']>=.005 and added['lower']>0
    gates = dict(native_gain=gain,robustness=robust,hypothesis_added_value=attribution)
    assert gates==summary['gates'] and summary['useful_pending_integrity']==(gain and robust)
    return dict(integrity=True,**gates,useful_in_supplied_tasks=gain and robust)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'butterfly/results/native-utility-v1')
    out = parser.parse_args().out
    for name,expected in json.loads((out/'manifest.json').read_text())['sources'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name
    for name,expected in json.loads((out/'artifact_hashes.json').read_text()).items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==expected,name
    cases = [json.loads(line) for line in gzip.decompress((out/'cases.jsonl.gz').read_bytes()).splitlines()]
    assert len(cases)==128
    assert {(c['world']['seed'],c['world']['kind']) for c in cases}=={
        (s,k) for s in range(75000,75032) for k in ('single','double','null','graded')}
    for i,c in enumerate(cases,1):
        case_audit(c)
        if i%16==0:
            print(f'Independently reconstructed {i}/128 worlds',flush=True)
    gates = summary_audit(cases,json.loads((out/'summary.json').read_text()))
    result = dict(passed=True,worlds=128,trajectories=1024,choices=65536,
                  native_checkpoint_replays=65536,gates=gates,
                  scope='Independent models, joint-outcome utility and scoring; frozen native-engine replay.')
    (out/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
