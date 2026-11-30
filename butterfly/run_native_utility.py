"""Native one-step predictive utility, model averaging and mandatory coverage."""
import argparse
import copy
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean
import time

import run_native_probe as base

ROOT = base.ROOT
OUT = ROOT/'butterfly/results/native-utility-v1'
SEEDS = range(75000,75032)
KINDS = ('single','double','null','graded')
BASELINES = ('fixed','random','native_uncertainty','inspector_spend')
NEW = ('utility_closed','utility_open','utility_mixture','utility_no_coverage')
ARMS = BASELINES+NEW


def world(seed,kind):
    w = base.world(seed,'double' if kind=='graded' else kind)
    if kind == 'graded':
        w['kind'] = kind
        w['truth'] = [.55 if c in w['faults'] else .1 for c in range(8)]
        rng = random.Random(seed*100+4)
        w['potential'] = [[base.row(c,[int(rng.random()<.5),int(rng.random()<.5)],
            int(rng.random()<w['truth'][c])) for c in range(8)] for _ in range(64)]
        rng = random.Random(seed*100+5)
        w['heldout'] = [[int(rng.random()<p) for _ in range(256)] for p in w['truth']]
    return w


def coverage_cell(tick,order):
    if tick <= 16:
        return order[(tick-1)%8]
    if tick%4 == 0:
        return order[((tick-20)//4)%8]
    return None


class Observer:
    def __init__(self):
        self.counts = [[0,0] for _ in range(8)]
        self.log_models = [0.,0.]

    def closed_weight(self):
        top = max(self.log_models)
        values = [math.exp(v-top) for v in self.log_models]
        return values[0]/sum(values)

    def moments(self,ws,model):
        result = []
        share = self.closed_weight()
        for c,(s,n) in enumerate(self.counts):
            a,b = 1+s,1+n-s
            op = (a/(a+b),a*(a+1)/((a+b)*(a+b+1)))
            cl = tuple(sum(w*base.probability(h,c)**power for h,w in enumerate(ws)) for power in (1,2))
            result.append(list(cl if model=='closed' else op if model=='open' else
                               tuple(share*x+(1-share)*y for x,y in zip(cl,op))))
        return result

    def update(self,c,y,ws):
        closed = sum(w*base.probability(h,c) for h,w in enumerate(ws))
        s,n = self.counts[c]
        opened = (s+1)/(n+2)
        for i,p in enumerate((closed,opened)):
            self.log_models[i] += math.log(p if y else 1-p)
        self.counts[c][0] += y
        self.counts[c][1] += 1

    def state(self):
        return dict(counts=copy.deepcopy(self.counts),log_models=self.log_models.copy(),
                    closed_weight=self.closed_weight())


def projection(cell):
    mass,success = 0.,0.
    for name in ('fast','slow'):
        bank = cell[name]
        decayed = bank['strength']*2**(-1/cell[name+'_half_life'])
        mass += decayed
        success += decayed*(bank['direction'] if bank['direction'] is not None else 0.)
    return [(success+1)/(mass+2),(success+1)/(mass+3),(success+2)/(mass+3)]


def utility(projected,moments):
    pnone,p0,p1 = projected
    m,v = moments
    before = base.loss(pnone,m)
    after = m*base.loss(p1,v/m)+(1-m)*base.loss(p0,(m-v)/(1-m))
    return (before-after)/8


def decision(native,observer,ws,arm,tick,order):
    model = 'closed' if arm=='utility_closed' else 'open' if arm=='utility_open' else 'mixture'
    moments = observer.moments(ws,model)
    projected = [projection(native.inspect_cell(2,[c//2,0],c%2)) for c in range(8)]
    values = [utility(p,m) for p,m in zip(projected,moments)]
    forced = None if arm=='utility_no_coverage' else coverage_cell(tick,order)
    chosen = forced if forced is not None else min(range(8),key=lambda c:(-round(values[c],12),c))
    return dict(cell=chosen,mode='coverage' if forced is not None else 'utility',
                moments=moments,projected=projected,utilities=values,closed_weight=observer.closed_weight())


def run_policy(arm,initial,reveal,schedules):
    if arm in BASELINES:
        return base.run_policy(arm,initial,reveal,schedules)
    assert arm in NEW
    start = time.perf_counter()
    native = base.DirectionStrengthLearner.restore(initial)
    side = base.companion(native,arm)
    observer = Observer()
    ws = [1/9]*9
    events = []
    snapshots = {'0':dict(native=initial,weights=ws.copy(),spent=0,observer=observer.state())}
    elapsed = 0.
    for tick in range(1,65):
        began = time.perf_counter()
        choice = decision(native,observer,ws,arm,tick,schedules['fixed'][:8])
        elapsed += time.perf_counter()-began
        c = choice['cell']
        request = side.select(f'query/{tick}',reason=f'Predeclared {arm}',probe_id=f'c{c}')
        row = reveal(tick,c)
        assert row['x']==[c//2,0] and row['a']==c%2
        observer.update(c,row['y'],ws)
        result = side.record(f'query/{tick}',outcome_id=f'query/{tick}/label',outcome=row['y'])
        assert result['used_for_update']
        ws = [math.exp(v) for v in result['after_log_weights']]
        before = native.observe(tick,row)
        checkpoint = native.checkpoint()
        events.append(dict(tick=tick,cell=c,row=row,native_pre=before,
            expected_information=request['expected_information_bits'],weights=ws.copy(),spent=tick,
            native_sha256=base.digest(checkpoint),decision=choice,observer=observer.state()))
        if tick in base.TIMES:
            snapshots[str(tick)] = dict(native=checkpoint,weights=ws.copy(),spent=tick,observer=observer.state())
    assert side.inspect()['budget']['spent']==64
    return dict(arm=arm,events=events,snapshots=snapshots,spent=64,context_scores=512,
                choice_seconds=elapsed,execution_seconds=time.perf_counter()-start)


def evaluate(trace,heldout,truth):
    values = base.evaluate(trace,heldout,truth)
    if trace['arm'] in NEW:
        for t,snap in trace['snapshots'].items():
            observer = Observer()
            observer.counts = copy.deepcopy(snap['observer']['counts'])
            observer.log_models = snap['observer']['log_models'].copy()
            values[t]['closed_model_weight'] = observer.closed_weight()
            for model in ('open','mixture'):
                ps = [m[0] for m in observer.moments(snap['weights'],model)]
                values[t][model+'_observer_loss'] = mean(base.loss(p,mean(ys)) for p,ys in zip(ps,heldout))
    return values


def run_case(w):
    initial = base.acquire(w['acquisition'])
    arms = {}
    for arm in ARMS:
        trace = run_policy(arm,initial,lambda t,c:w['potential'][t-1][c],w['schedules'])
        trace['metrics'] = evaluate(trace,w['heldout'],w['truth'])
        arms[arm] = trace
    return dict(world=w,initial=initial,arms=arms)


def interval(xs):
    rng = random.Random(98012)
    samples = sorted(mean(xs[rng.randrange(len(xs))] for _ in xs) for _ in range(2000))
    return dict(mean=mean(xs),lower=samples[49],upper=samples[1949])


def summarize(cases):
    conditions = {}
    for kind in KINDS:
        rows = [c for c in cases if c['world']['kind']==kind]
        arms = {}
        for arm in ARMS:
            keys = ['native_loss','native_expected_loss','native_brier','mixture_loss','max_posterior','spent']
            if arm in NEW:
                keys += ['closed_model_weight','open_observer_loss','mixture_observer_loss']
            arms[arm] = dict(curve={str(t):{k:mean(c['arms'][arm]['metrics'][str(t)][k] for c in rows)
                               for k in keys} for t in base.TIMES},
                choice_seconds=mean(c['arms'][arm]['choice_seconds'] for c in rows),
                execution_seconds=mean(c['arms'][arm]['execution_seconds'] for c in rows))
        gains = {a:interval([c['arms'][a]['metrics']['64']['native_loss']-
                            c['arms']['utility_mixture']['metrics']['64']['native_loss'] for c in rows])
                 for a in ARMS if a!='utility_mixture'}
        conditions[kind] = dict(n=len(rows),arms=arms,gains=gains)
    paired = {}
    for c in cases:
        if c['world']['kind'] in ('single','double'):
            paired.setdefault(c['world']['seed'],[]).append(c['arms']['utility_open']['metrics']['64']['native_loss']-
                c['arms']['utility_mixture']['metrics']['64']['native_loss'])
    assert all(len(v)==2 for v in paired.values())
    attribution = interval([mean(v) for _,v in sorted(paired.items())])
    gain = all(conditions[k]['gains'][a]['mean']>=.02 and conditions[k]['gains'][a]['lower']>0
               for k in ('single','double') for a in ('fixed','random'))
    robust = all(conditions[k]['gains']['fixed']['mean']>=-.02 for k in ('null','graded'))
    added = attribution['mean']>=.005 and attribution['lower']>0
    return dict(conditions=conditions,attribution=attribution,
                gates=dict(native_gain=gain,robustness=robust,hypothesis_added_value=added),
                useful_pending_integrity=gain and robust)


def sources():
    result = base.sources()
    for name in ('native_utility_protocol.md','run_native_utility.py','audit_native_utility.py','test_native_utility.py'):
        p = ROOT/'butterfly'/name
        result[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=OUT)
    parser.add_argument('--freeze',action='store_true')
    args = parser.parse_args()
    out = args.out
    if args.freeze:
        out.mkdir(parents=True,exist_ok=True)
        if any(out.iterdir()):
            raise SystemExit('Use a fresh directory')
        base.dump(out/'manifest.json',dict(date='2026-11-30',seeds=list(SEEDS),kinds=KINDS,arms=ARMS,sources=sources()))
        print('Native utility sources frozen.')
        return
    manifest = json.loads((out/'manifest.json').read_text())
    assert manifest['sources']==sources()
    if (out/'attempt.json').exists():
        raise SystemExit('Refusing to overwrite a previous attempt')
    base.dump(out/'attempt.json',dict(status='started',seeds=list(SEEDS)))
    cases = []
    for seed in SEEDS:
        for kind in KINDS:
            cases.append(run_case(world(seed,kind)))
        print(f'Completed seed {seed}: {len(cases)}/128 worlds',flush=True)
    payload = ''.join(json.dumps(c,sort_keys=True,allow_nan=False)+'\n' for c in cases).encode()
    (out/'cases.jsonl.gz').write_bytes(gzip.compress(payload,mtime=0))
    recovered = [json.loads(line) for line in gzip.decompress((out/'cases.jsonl.gz').read_bytes()).splitlines()]
    assert len(recovered)==128 and recovered==cases
    summary = summarize(cases)
    assert manifest['sources']==sources()
    base.dump(out/'summary.json',summary)
    base.dump(out/'artifact_hashes.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (out/'manifest.json',out/'attempt.json',out/'cases.jsonl.gz',out/'summary.json')})
    print(json.dumps(dict(worlds=128,trajectories=1024,gates=summary['gates']),indent=2))


if __name__=='__main__':
    main()
