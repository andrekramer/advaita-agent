"""Independent visibility replay; imports no experiment runner."""
import argparse
from functools import lru_cache
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean

import audit_lighthouse as temporal_audit

HERE = Path(__file__).resolve().parent
NAMES = ('base_only','fixed_eight','random_eight','adaptive_joint','adaptive_class','alternating_all')
KINDS = ('single','separated','colocated')
STRATA = ('overlap','disjoint')
LN2 = math.log(2)
NORM = -math.log(.2*math.sqrt(2*math.pi))


def close(a,b,where=''):
    if isinstance(a,dict):
        assert set(a)==set(b),where
        for k in a:
            close(a[k],b[k],f'{where}/{k}')
    elif isinstance(a,(list,tuple)):
        assert len(a)==len(b),where
        for j,(x,y) in enumerate(zip(a,b)):
            close(x,y,f'{where}/{j}')
    elif isinstance(a,float) or isinstance(b,float):
        assert math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-9),(where,a,b)
    else:
        assert a==b,(where,a,b)


def prob(logw):
    x = [math.exp(w-max(logw)) for w in logw]
    return [v/sum(x) for v in x]


def from_errors(errors):
    ls = [-x/(2*.2**2) for x in errors]
    m = max(ls)
    n = m+math.log(sum(math.exp(x-m) for x in ls))
    return tuple(x-n for x in ls)


def expected(atoms,t,view):
    z = [int((t-phase)%period==0) for period,phase in atoms]
    s = sum(z)
    table = [(s,s,0),(s,0,s),(s,z[0],z[1]),(s,z[1],z[0])]
    return tuple(row[view] for row in table)


def entropy(xs):
    return -sum(x*math.log2(x) for x in xs if x>0)


@lru_cache(maxsize=1)
def grid():
    return [tuple(math.exp(NORM-(-1.6+(i+.5)*.025-m)**2/.08) for m in range(3)) for i in range(208)]


@lru_cache(maxsize=50000)
def info(logw,mus,mode):
    ws = prob(logw)
    prior = entropy(ws if mode=='joint' else (ws[0]+ws[1],ws[2]+ws[3]))
    posterior_entropy = 0.
    for row in grid():
        terms = [w*row[m] for w,m in zip(ws,mus)]
        density = sum(terms)
        if mode=='class':
            terms = [terms[0]+terms[1],terms[2]+terms[3]]
        posterior_entropy += density*entropy([t/density for t in terms])*.025
    return max(0.,prior-posterior_entropy)


def mixture(logw,mus,y):
    ws = prob(logw)
    logs = [w+NORM-(y-m)**2/.08 for w,m in zip(logw,mus)]
    peak = max(logs)
    ll = peak+math.log(sum(math.exp(l-peak) for l in logs))
    return sum(w*m for w,m in zip(ws,mus)),-ll/LN2


def reconstruct_environment(case):
    seed,s = case['seed'],case['stratum']
    rng = random.Random(seed)
    if s=='overlap':
        p,q = rng.choice([(p,q) for p in range(3,12) for q in range(3,12) if p!=q and math.gcd(p,q)==1])
        phases = [rng.randrange(p),rng.randrange(q)]
    else:
        p,q = rng.sample((4,6,8,10),2)
        a = rng.randrange(p)
        phases = [a,rng.choice([b for b in range(q) if b%2!=a%2])]
    atoms = list(zip((p,q),phases))
    close(case['atoms'],atoms)
    assert case['orientation']==seed%2
    def values(t):
        return [int((t-phase)%period==0) for period,phase in atoms]
    noise = random.Random(seed+1000000)
    close(case['training'],[sum(values(t))+noise.gauss(0,.2) for t in range(1,2049)])
    for start,offset,field in ((2049,2000000,'observed'),(2305,4000000,'heldout')):
        rng = random.Random(seed+offset)
        errors = [[rng.gauss(0,.2) for _ in range(3)] for _ in range(256)]
        for kind in KINDS:
            predictions = []
            for t in range(start,start+256):
                zs = values(t)
                common = sum(zs)
                side = zs[seed%2] if kind=='separated' else common*(1-seed%2)
                predictions.append([common,side,common-side])
            observed = [[m+e for m,e in zip(mus,es)] for mus,es in zip(predictions,errors)]
            close(case['worlds'][kind][field],observed)
            if field=='heldout':
                close(case['worlds'][kind]['test_means'],predictions)
    rng = random.Random(seed+5000000)
    positions = sorted(rng.sample(range(256),8))
    schedule = {i:rng.choice((1,2)) for i in positions}
    assert {int(k):v for k,v in case['random_schedule'].items()}==schedule
    for kind,w in case['worlds'].items():
        assert w['physical_sources']==(1 if kind=='single' else 2)
        assert w['visibility_class']==('separated' if kind=='separated' else 'common')
    return schedule


def audit_acquisition(case):
    """Reuse the previous independent selector, never the temporal runner."""
    saved,ys = case['acquisition'],case['training']
    current,decisions = (),{}
    total_work = dict(menu_models=0,ranked_models=0,projection_terms=0,quadratic_terms=0)
    assert len(saved['events'])==30
    for t,event in zip(range(128,1985,64),saved['events']):
        candidate,rank,work = temporal_audit.select('signed',current,ys[t-128:t],t,case['seed'])
        old = sum((ys[b-1]-temporal_audit.prediction(current,b))**2 for b in range(t+1,t+65))
        new = sum((ys[b-1]-temporal_audit.prediction(candidate,b))**2 for b in range(t+1,t+65))
        delta = 7*(len(candidate)-len(current))
        gain = (old-new)/temporal_audit.DENOM
        adopted = gain-delta>12
        after = candidate if adopted else current
        close(event,dict(proposed_at=t,reference=current,candidate=candidate,training_rank=rank,work=work,
                         reference_sse=old,candidate_sse=new,decided_at=t+64,delta_code=delta,
                         fresh_gain=gain,net_gain=gain-delta,accepted=adopted,retained=after))
        for k,v in work.items():
            total_work[k]+=v
        current = after
        decisions[t+64]=current
    current,predictions,sizes = (),[],[]
    for t in range(1,2049):
        predictions.append(temporal_audit.prediction(current,t))
        sizes.append(len(current))
        current=decisions.get(t,current)
    assert saved['predictions']==''.join(map(str,predictions))
    assert saved['active_k']==''.join(map(str,sizes))
    close(saved['terminal'],current)
    close(saved['work'],total_work)
    for w,(first,last) in temporal_audit.WINDOWS.items():
        mse=mean((ys[t-1]-predictions[t-1])**2 for t in range(first,last+1))
        close(saved['windows'][w],dict(mse=mse,logloss=temporal_audit.CONST+mse/temporal_audit.DENOM,
                                       model_bits=mean(3+7*k for k in sizes[first-1:last]),
                                       mean_k=mean(sizes[first-1:last])))
    learned=[temporal_audit.ATOMS[i] for i in current]
    close(case['learned'],learned)
    assert case['exact_acquisition']==(sorted(map(tuple,case['atoms']))==sorted(learned))


def audit_policy(case,kind,name,schedule):
    atoms=case['learned']
    valid=len(atoms)==2
    w=case['worlds'][kind]
    arm=w['arms'][name]
    errors=[0.]*4
    logw=from_errors(errors) if valid else None
    opportunities=[i for i in range(256) if sum(int((2049+i-ph)%p==0) for p,ph in atoms)>0][:8]
    fixed={i:1+j%2 for j,i in enumerate(opportunities)}
    used=0
    losses=[]
    assert len(arm['records'])==256
    for i,row in enumerate(arm['records']):
        t=2049+i
        infos=(0.,0.)
        if not valid or name=='base_only':
            view=0
        elif name=='alternating_all':
            view=1+i%2
        elif name=='fixed_eight':
            view=fixed.get(i,0)
        elif name=='random_eight':
            view=schedule.get(i,0)
        else:
            mode='joint' if name=='adaptive_joint' else 'class'
            infos=tuple(info(logw,expected(atoms,t,v),mode) for v in (1,2))
            side=min((1,2),key=lambda v:(-round(infos[v-1],12),v))
            view=side if used<8 and infos[side-1]>.01 else 0
        y=w['observed'][i][view]
        before=sum(prob(logw)[2:]) if valid else .5
        if valid:
            mus=expected(atoms,t,view)
            mu,nll=mixture(logw,mus,y)
            # Accumulate observation SSE, then rebuild the entire posterior.
            if len(set(mus))>1:
                errors=[e+(y-m)**2 for e,m in zip(errors,mus)]
            logw=from_errors(errors)
        else:
            mu=sum(int((t-phase)%p==0) for p,phase in atoms)
            nll=(-NORM+(y-mu)**2/.08)/LN2
        used+=int(view!=0)
        after=sum(prob(logw)[2:]) if valid else .5
        close(row,dict(tick=t,view=view,information=infos,reading=y,mean=mu,logloss=nll,
                       class_before=before,class_after=after,log_weights_after=logw,probes=used),
              f'{case["seed"]}/{kind}/{name}/{t}')
        losses.append(nll)
    close(arm['log_weights'],logw)
    close(arm['probability_separated'],sum(prob(logw)[2:]) if valid else .5)
    assert arm['probes']==used
    assert used<=(256 if name=='alternating_all' else 8)
    assert arm['valid_acquisition']==valid
    close(arm['online_logloss'],mean(losses))
    results={k:[] for k in ('base_logloss','side_logloss','side_mse','side_noiseless_mse')}
    for i,row in enumerate(w['heldout']):
        t=2305+i
        for view,y in enumerate(row):
            if valid:
                mu,nll=mixture(logw,expected(atoms,t,view),y)
            else:
                mu=sum(int((t-phase)%p==0) for p,phase in atoms)
                nll=(-NORM+(y-mu)**2/.08)/LN2
            results['base_logloss' if view==0 else 'side_logloss'].append(nll)
            if view:
                results['side_mse'].append((mu-y)**2)
                results['side_noiseless_mse'].append((mu-w['test_means'][i][view])**2)
    q=sum(prob(logw)[2:]) if valid else .5
    true_weight=q if kind=='separated' else 1-q
    close(arm['test'],dict(**{k:mean(v) for k,v in results.items()},true_class_weight=true_weight,
                           identified=bool(valid and true_weight>=.95)))


def case_audit(case):
    schedule=reconstruct_environment(case)
    audit_acquisition(case)
    assert set(case['worlds'])==set(KINDS)
    for kind,w in case['worlds'].items():
        assert set(w['arms'])==set(NAMES)
        for name in NAMES:
            audit_policy(case,kind,name,schedule)
    a,b,c=[case['worlds'][k] for k in KINDS]
    assert [r[0] for r in a['observed']]==[r[0] for r in b['observed']]
    assert [r[0] for r in a['heldout']]==[r[0] for r in b['heldout']]
    assert all(a[key]==c[key] for key in ('observed','heldout','test_means','arms'))
    assert all(w['arms']['base_only']['probability_separated']==.5 for w in case['worlds'].values())


def ci(values):
    rng=random.Random(97003)
    draws=sorted(sum(rng.choices(values,k=len(values)))/len(values) for _ in range(2000))
    return dict(mean=mean(values),lower=draws[49],upper=draws[1949])


def audit_summary(saved,cases):
    groups,contrasts={},{}
    for stratum in STRATA:
        selected=[c for c in cases if c['stratum']==stratum]
        groups[stratum]=dict(exact_acquisitions=sum(c['exact_acquisition'] for c in selected),
                             usable_acquisitions=sum(len(c['learned'])==2 for c in selected),arms={})
        contrasts[stratum]={}
        for name in NAMES:
            arms=[c['worlds'][k]['arms'][name] for c in selected for k in ('single','separated')]
            groups[stratum]['arms'][name]=dict(
                probes=mean(a['probes'] for a in arms),identified=sum(a['test']['identified'] for a in arms),
                online_logloss=mean(a['online_logloss'] for a in arms),
                **{key:mean(a['test'][key] for a in arms) for key in
                   ('side_logloss','base_logloss','side_mse','side_noiseless_mse','true_class_weight')})
            if name!='adaptive_joint':
                diffs=[mean(c['worlds'][k]['arms'][name]['test']['side_logloss']-
                            c['worlds'][k]['arms']['adaptive_joint']['test']['side_logloss']
                            for k in ('single','separated')) for c in selected]
                contrasts[stratum][name]=ci(diffs)
    identity=all(all(c['worlds']['single'][k]==c['worlds']['colocated'][k]
                     for k in ('observed','heldout','test_means','arms')) and
                 [r[0] for r in c['worlds']['single']['observed']]==[r[0] for r in c['worlds']['separated']['observed']]
                 and all(w['arms']['base_only']['probability_separated']==.5 for w in c['worlds'].values()) for c in cases)
    gates=dict(acquisition=all(g['exact_acquisitions']>=22 for g in groups.values()),
               identification=all(g['arms']['adaptive_joint']['identified']>=44 for g in groups.values()),
               predictive_gain=all(c['base_only']['mean']>=.1 and c['base_only']['lower']>0 for c in contrasts.values()),
               probe_economy=all(groups[s]['arms']['adaptive_joint']['probes']<8 and contrasts[s]['fixed_eight']['mean']>=-.05
                                 for s in STRATA),
               observation_identity=identity,
               myopic_limit=all(c['worlds'][k]['arms']['adaptive_class']['probes']==0 and
                                c['worlds'][k]['arms']['adaptive_class']['probability_separated']==.5
                                for c in cases if c['stratum']=='disjoint' and len(c['learned'])==2 for k in KINDS))
    close(saved,dict(strata=groups,gain_of_joint_over=contrasts,gates=gates,all_gates=all(gates.values())))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE/'results'/'viewpoint-v1')
    args=parser.parse_args()
    out=args.out
    manifest=json.loads((out/'manifest.json').read_text())
    for name,digest in manifest['sources'].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,name
    artifacts=json.loads((out/'artifact_hashes.json').read_text())
    for name,digest in artifacts.items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==digest,name
    with gzip.open(out/'cases.jsonl.gz','rt') as stream:
        cases=[json.loads(line) for line in stream]
    assert len(cases)==48
    assert {(c['seed'],c['stratum']) for c in cases}=={(s,h) for h,start in (('overlap',63000),('disjoint',63100))
                                                    for s in range(start,start+24)}
    for i,c in enumerate(cases,1):
        case_audit(c)
        if i%12==0:
            print(f'Independently replayed {i}/48 seed cases.',flush=True)
    audit_summary(json.loads((out/'summary.json').read_text()),cases)
    audit=dict(passed=True,seed_cases=48,physical_worlds=144,trajectories=864,
               viewpoint_decisions=221184,temporal_admissions=1440,
               method='Independent temporal selection, cumulative-error posterior and entropy quadrature replay',
               verified_artifacts=artifacts)
    (out/'audit.json').write_text(json.dumps(audit,indent=2,sort_keys=True)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':
    main()
