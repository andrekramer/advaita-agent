"""Independent native-probe reconstruction; imports neither runner nor adapter."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from advaita.direction_strength import DirectionStrengthLearner
from advaita.structural import StructuralLearner

ARMS = ('passive','fixed','random','native_uncertainty','inspector','inspector_spend')


def close(a,b):
    if isinstance(a,dict):
        assert set(a) == set(b), (set(a),set(b))
        for k in a:
            close(a[k],b[k])
    elif isinstance(a,list):
        assert len(a) == len(b)
        for x,y in zip(a,b):
            close(x,y)
    elif isinstance(a,(int,float)) and not isinstance(a,bool):
        assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-11),(a,b)
    else:
        assert a == b,(a,b)


def world_audit(w):
    seed,kind = w['seed'],w['kind']
    rng = random.Random(seed*100+1)
    acquisition = []
    for _ in range(16):
        for c in range(8):
            local = [int(rng.random()<.5),int(rng.random()<.5)]
            acquisition.append(dict(x=[c//2,0],a=c%2,local=local,y=int(rng.random()<.1)))
    assert acquisition == w['acquisition']
    pair = random.Random(seed*100+2).sample(list(range(8)),2)
    faults = pair[:1] if kind == 'single' else pair if kind == 'double' else []
    assert faults == w['faults']
    truth = [.1+.8*int(c in faults) for c in range(8)]
    close(truth,w['truth'])
    rng = random.Random(seed*100+3)
    order = list(range(8))
    rng.shuffle(order)
    assert w['schedules'] == dict(fixed=order*8,random=[rng.randrange(8) for _ in range(64)])
    rng = random.Random(seed*100+4)
    expected = []
    for _ in range(64):
        entries = []
        for c in range(8):
            local = [int(rng.random()<.5),int(rng.random()<.5)]
            entries.append(dict(x=[c//2,0],a=c%2,local=local,y=int(rng.random()<truth[c])))
        expected.append(entries)
    assert expected == w['potential']
    rng = random.Random(seed*100+5)
    assert [[int(rng.random()<p) for _ in range(256)] for p in truth] == w['heldout']


def weights(scores):
    top = max(scores)
    vals = [math.exp(s-top) for s in scores]
    return [v/sum(vals) for v in vals]


def entropy(p):
    return -(p*math.log2(p)+(1-p)*math.log2(1-p))


def forecasts(ws):
    return [.1+.8*ws[c+1] for c in range(8)]


def information(ws):
    # Every candidate has Bernoulli entropy H(.1), so mutual information is
    # mixture entropy minus H(.1), independently of the adapter's KL formula.
    return [max(0.,entropy(p)-entropy(.1)) for p in forecasts(ws)]


def score(native, ws, spent, w):
    ps = [native.predict([c//2,0],c%2)['active'][2] for c in range(8)]
    mix = forecasts(ws)
    cell_losses, mixture_losses, briers, expected = [],[],[],[]
    for c,p in enumerate(ps):
        labels = w['heldout'][c]
        cell_losses.append(mean(-math.log2(p if y else 1-p) for y in labels))
        mixture_losses.append(mean(-math.log2(mix[c] if y else 1-mix[c]) for y in labels))
        briers.append(mean((p-y)**2 for y in labels))
        q = w['truth'][c]
        expected.append(-q*math.log2(p)-(1-q)*math.log2(1-p))
    return dict(native_probabilities=ps,mixture_probabilities=mix,native_loss=mean(cell_losses),
        native_per_cell_loss=cell_losses,native_expected_loss=mean(expected),native_brier=mean(briers),
        mixture_loss=mean(mixture_losses),max_posterior=max(ws),spent=spent)


def case_audit(case):
    w = case['world']
    world_audit(w)
    core = StructuralLearner([3,5],7,variant='raw')
    core.train_upper([f'acquisition/{i}' for i in range(128)],w['acquisition'])
    assert DirectionStrengthLearner(core).checkpoint() == case['initial']
    assert set(case['arms']) == set(ARMS)
    for arm in ARMS:
        trace = case['arms'][arm]
        assert trace['arm'] == arm and len(trace['events']) == 64
        assert set(trace['snapshots']) == {'0','8','16','32','64'}
        native = DirectionStrengthLearner.restore(case['initial'])
        log_scores,spent = [0.]*9,0
        assert trace['snapshots']['0']['native'] == native.checkpoint()
        close(trace['snapshots']['0']['weights'],[1/9]*9)
        assert trace['snapshots']['0']['spent'] == 0
        close(trace['metrics']['0'],score(native,weights(log_scores),0,w))
        for tick,event in enumerate(trace['events'],1):
            assert event['tick'] == tick
            c = event['cell']
            info = information(weights(log_scores))
            if arm == 'passive':
                assert c is None
            elif arm in ('fixed','random'):
                assert c == w['schedules'][arm][tick-1]
            elif arm == 'native_uncertainty':
                hs = [entropy(native.predict([i//2,0],i%2)['active'][2]) for i in range(8)]
                assert c == min(range(8),key=lambda i:(-hs[i],i))
            else:
                threshold = .01 if arm == 'inspector' else 0
                if c is None:
                    assert arm == 'inspector' and max(info) <= threshold+1e-11
                elif max(info) > threshold+1e-11:
                    # Independent entropy and KL implementations can differ in
                    # roundoff on exact mathematical ties. Require an optimum
                    # within 1e-11; replay the recorded tie choice exactly.
                    assert info[c] >= max(info)-1e-11
                else:
                    assert arm == 'inspector_spend' or max(info) >= threshold-1e-11
            observed = None
            if c is not None:
                assert type(c) is int and 0 <= c < 8
                observed = w['potential'][tick-1][c]
                assert event['row'] == observed
                close(event['expected_information'],info[c])
                for h in range(9):
                    p = .9 if h == c+1 else .1
                    log_scores[h] += math.log(p if observed['y'] else 1-p)
                spent += 1
            else:
                assert event['row'] is None and event['expected_information'] is None
            emitted = native.observe(tick,observed)
            assert event['native_pre'] == emitted
            close(event['weights'],weights(log_scores))
            assert event['spent'] == spent <= 64
            state = native.checkpoint()
            assert event['native_sha256'] == hashlib.sha256(state.encode()).hexdigest()
            if str(tick) in trace['snapshots']:
                snap = trace['snapshots'][str(tick)]
                assert snap['native'] == state and snap['spent'] == spent
                close(snap['weights'],weights(log_scores))
                close(trace['metrics'][str(tick)],score(native,weights(log_scores),spent,w))
                assert native.checkpoint() == state
        assert trace['spent'] == spent
        if arm in ('fixed','random','native_uncertainty','inspector_spend'):
            assert spent == 64
        assert trace['context_scores'] == (512 if arm in ('native_uncertainty','inspector','inspector_spend') else 0)
        assert trace['execution_seconds'] >= trace['choice_seconds'] >= 0


def bounds(xs):
    rng = random.Random(98011)
    draws = sorted(sum(xs[rng.randrange(len(xs))] for _ in xs)/len(xs) for _ in range(2000))
    return dict(mean=mean(xs),lower=draws[49],upper=draws[1949])


def summary_audit(cases,summary):
    gains = {}
    for kind in ('single','double','null'):
        selected = [c for c in cases if c['world']['kind'] == kind]
        declared = summary['conditions'][kind]
        assert declared['n'] == len(selected)
        gains[kind] = {}
        for other in ('fixed','random','passive','native_uncertainty'):
            xs = [c['arms'][other]['metrics']['64']['native_loss']-
                  c['arms']['inspector']['metrics']['64']['native_loss'] for c in selected]
            gains[kind][other] = bounds(xs)
        close(declared['inspector_native_gains'],gains[kind])
        for arm in ARMS:
            agg = declared['arms'][arm]
            for t,metrics in agg['curve'].items():
                for key,value in metrics.items():
                    close(value,mean(c['arms'][arm]['metrics'][t][key] for c in selected))
            for key in ('choice_seconds','execution_seconds','context_scores'):
                close(agg[key],mean(c['arms'][arm][key] for c in selected))
    g = gains['single']
    superior = all(g[a]['mean']>=.02 and g[a]['lower']>0 for a in ('fixed','random'))
    single = [c for c in cases if c['world']['kind']=='single']
    economy = (mean(c['arms']['inspector']['spent'] for c in single)<=48 and g['fixed']['mean']>=-.01
               and g['passive']['mean']>=.02 and g['passive']['lower']>0)
    robustness = all(gains[k]['fixed']['mean']>=-.02 for k in ('double','null'))
    gates = dict(native_superiority=superior,native_economy=economy,robustness=robustness)
    assert summary['gates'] == gates
    assert summary['usefulness_pending_integrity'] == (robustness and (superior or economy))
    return dict(integrity=True,**gates,useful_in_supplied_task=robustness and (superior or economy))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'butterfly/results/native-probe-v1')
    out = parser.parse_args().out
    manifest = json.loads((out/'manifest.json').read_text())
    for name,expected in manifest['sources'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name
    for name,expected in json.loads((out/'artifact_hashes.json').read_text()).items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==expected,name
    cases = [json.loads(line) for line in gzip.decompress((out/'cases.jsonl.gz').read_bytes()).splitlines()]
    assert len(cases)==96
    assert {(c['world']['seed'],c['world']['kind']) for c in cases} == {
        (s,k) for s in range(74000,74032) for k in ('single','double','null')}
    for i,case in enumerate(cases,1):
        case_audit(case)
        if i%12==0:
            print(f'Independently reconstructed {i}/96 worlds',flush=True)
    gates = summary_audit(cases,json.loads((out/'summary.json').read_text()))
    result = dict(passed=True,worlds=96,trajectories=576,choices=36864,
                  native_checkpoint_replays=36864,gates=gates,
                  note='Independent hypothesis/scoring reconstruction; native replay reuses frozen native engine.')
    (out/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
