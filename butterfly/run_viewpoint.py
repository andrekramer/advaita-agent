"""Viewpoint pilot: learned temporal components and unknown visibility assignment."""
import argparse
from functools import lru_cache
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean

import run_lighthouse as temporal

HERE = Path(__file__).resolve().parent
ARMS = ('base_only', 'fixed_eight', 'random_eight', 'adaptive_joint', 'adaptive_class', 'alternating_all')
KINDS = ('single', 'separated', 'colocated')
STRATA = ('overlap', 'disjoint')
SOURCES = ('viewpoint_protocol.md', 'run_viewpoint.py', 'audit_viewpoint.py', 'test_viewpoint.py',
           'run_lighthouse.py', 'audit_lighthouse.py')
SD = .2
LN2 = math.log(2)
LOG_NORMALIZER = -math.log(SD*math.sqrt(2*math.pi))
PRIOR = (-math.log(4),)*4


def logsumexp(xs):
    top = max(xs)
    return top+math.log(sum(math.exp(x-top) for x in xs))


def weights(logw):
    scaled = [math.exp(x-max(logw)) for x in logw]
    total = sum(scaled)
    return [x/total for x in scaled]


def class_probability(logw):
    return .5 if logw is None else sum(weights(logw)[2:])


def pulse(atom, t):
    p,phase = atom
    return int(t % p == phase)


def means_for(atoms, t, view):
    a,b = [pulse(atom,t) for atom in atoms]
    total = a+b
    return (total,)*4 if view == 0 else (total,0,a,b) if view == 1 else (0,total,b,a)


def forecast(logw, means, y):
    logs = [l+LOG_NORMALIZER-(y-m)**2/(2*SD**2) for l,m in zip(logw,means)]
    return sum(w*m for w,m in zip(weights(logw),means)), -logsumexp(logs)/LN2


def update(logw, means, y):
    if len(set(means)) == 1:
        return logw
    raw = [l-(y-m)**2/(2*SD**2) for l,m in zip(logw,means)]
    normalizer = logsumexp(raw)
    return tuple(l-normalizer for l in raw)


@lru_cache(maxsize=8)
def density_grid(step=.025):
    xs = [-1.6+(i+.5)*step for i in range(round(5.2/step))]
    return tuple(tuple(math.exp(LOG_NORMALIZER-(x-m)**2/(2*SD**2)) for m in range(3)) for x in xs)


@lru_cache(maxsize=50000)
def information(logw, means, target, step=.025):
    """Numerical expected KL gain before observing the queried label."""
    ws = weights(logw)
    qs = (ws[0]+ws[1],ws[2]+ws[3])
    total = 0.
    for row in density_grid(step):
        densities = [row[m] for m in means]
        masses = [w*d for w,d in zip(ws,densities)]
        mixture = sum(masses)
        if target == 'joint':
            total += sum(m*math.log2(d/mixture) for m,d in zip(masses,densities) if m > 0)
        elif target == 'class':
            total += sum(m*math.log2(m/(q*mixture)) for m,q in
                         zip((masses[0]+masses[1],masses[2]+masses[3]),qs) if m > 0 and q > 0)
        else:
            raise ValueError(target)
    return max(0.,total*step)


def choose(policy, atoms, t, offset, logw, used, fixed, randomized):
    infos = (0.,0.)
    if policy == 'base_only':
        return 0,infos
    if policy == 'alternating_all':
        return 1+offset%2,infos
    if policy == 'fixed_eight':
        return fixed.get(offset,0),infos
    if policy == 'random_eight':
        return randomized.get(offset,0),infos
    target = 'joint' if policy == 'adaptive_joint' else 'class' if policy == 'adaptive_class' else None
    if target is None:
        raise ValueError(policy)
    infos = tuple(information(logw,means_for(atoms,t,v),target) for v in (1,2))
    best = min((1,2),key=lambda v:(-round(infos[v-1],12),v))
    return (best if used < 8 and infos[best-1] > .01 else 0),infos


def policy_run(policy, atoms, observed, randomized):
    """Selectors see learned atoms and history; only the selected potential outcome is read."""
    valid = len(atoms) == 2
    logw = PRIOR if valid else None
    active = [i for i in range(256) if sum(pulse(a,2049+i) for a in atoms) > 0][:8]
    fixed = {i:1+j%2 for j,i in enumerate(active)}
    used,records = 0,[]
    for offset in range(256):
        t = 2049+offset
        view,infos = choose(policy,atoms,t,offset,logw,used,fixed,randomized) if valid else (0,(0.,0.))
        y = observed[offset][view]
        before = class_probability(logw)
        if valid:
            mus = means_for(atoms,t,view)
            predicted,nll = forecast(logw,mus,y)
            after = update(logw,mus,y)
        else:
            predicted = sum(pulse(a,t) for a in atoms)
            nll = (-LOG_NORMALIZER+(y-predicted)**2/(2*SD**2))/LN2
            after = None
        used += int(view != 0)
        records.append(dict(tick=t,view=view,information=infos,reading=y,mean=predicted,logloss=nll,
                            class_before=before,class_after=class_probability(after),
                            log_weights_after=after,probes=used))
        logw = after
    return dict(records=records,log_weights=logw,probability_separated=class_probability(logw),
                probes=used,valid_acquisition=valid,online_logloss=mean(r['logloss'] for r in records))


def evaluate(result, atoms, heldout, true_means, kind):
    sums = {'base_logloss':[], 'side_logloss':[], 'side_mse':[], 'side_noiseless_mse':[]}
    for offset,row in enumerate(heldout):
        t = 2305+offset
        for view,y in enumerate(row):
            if result['valid_acquisition']:
                predicted,nll = forecast(result['log_weights'],means_for(atoms,t,view),y)
            else:
                predicted = sum(pulse(a,t) for a in atoms)
                nll = (-LOG_NORMALIZER+(y-predicted)**2/(2*SD**2))/LN2
            sums['base_logloss' if view == 0 else 'side_logloss'].append(nll)
            if view:
                sums['side_mse'].append((predicted-y)**2)
                sums['side_noiseless_mse'].append((predicted-true_means[offset][view])**2)
    q = result['probability_separated']
    truth_weight = q if kind == 'separated' else 1-q
    return dict(**{key:mean(v) for key,v in sums.items()},true_class_weight=truth_weight,
                identified=bool(result['valid_acquisition'] and truth_weight >= .95))


def draw_atoms(seed, stratum):
    rng = random.Random(seed)
    if stratum == 'overlap':
        p,q = rng.choice([(p,q) for p in range(3,12) for q in range(3,12) if p != q and math.gcd(p,q) == 1])
        a,b = rng.randrange(p),rng.randrange(q)
    else:
        p,q = rng.sample((4,6,8,10),2)
        a = rng.randrange(p)
        b = rng.choice([b for b in range(q) if b%2 != a%2])
    return [(p,a),(q,b)]


def physical_means(atoms, kind, orientation, t):
    zs = [pulse(atom,t) for atom in atoms]
    s = sum(zs)
    if kind == 'separated':
        return [s,zs[orientation],zs[1-orientation]]
    return [s,s if orientation == 0 else 0,s if orientation == 1 else 0]


def potential_world(atoms, kind, orientation, noise, start):
    mus = [physical_means(atoms,kind,orientation,start+i) for i in range(256)]
    ys = [[m+e for m,e in zip(row,errors)] for row,errors in zip(mus,noise)]
    return ys,mus


def run_case(seed, stratum):
    atoms = draw_atoms(seed,stratum)
    rng = random.Random(seed+1000000)
    training = [sum(pulse(a,t) for a in atoms)+rng.gauss(0,SD) for t in range(1,2049)]
    acquisition = temporal.trajectory('signed',training,seed+3000000)
    learned = [temporal.ATOMS[i] for i in acquisition['terminal']]
    rng = random.Random(seed+2000000)
    active_noise = [[rng.gauss(0,SD) for _ in range(3)] for _ in range(256)]
    rng = random.Random(seed+4000000)
    test_noise = [[rng.gauss(0,SD) for _ in range(3)] for _ in range(256)]
    rng = random.Random(seed+5000000)
    positions = sorted(rng.sample(range(256),8))
    randomized = {i:rng.choice((1,2)) for i in positions}
    worlds = {}
    for kind in KINDS:
        observed,_ = potential_world(atoms,kind,seed%2,active_noise,2049)
        heldout,mus = potential_world(atoms,kind,seed%2,test_noise,2305)
        arms = {}
        for policy in ARMS:
            arm = policy_run(policy,learned,observed,randomized)
            arm['test'] = evaluate(arm,learned,heldout,mus,kind)
            arms[policy] = arm
        worlds[kind] = dict(physical_sources=1 if kind == 'single' else 2,
                            visibility_class='separated' if kind == 'separated' else 'common',
                            observed=observed,heldout=heldout,test_means=mus,arms=arms)
    return dict(seed=seed,stratum=stratum,atoms=atoms,orientation=seed%2,training=training,
                acquisition=acquisition,learned=learned,exact_acquisition=sorted(atoms)==sorted(learned),
                random_schedule=randomized,worlds=worlds)


def interval(values):
    rng = random.Random(97003)
    samples = sorted(mean(rng.choices(values,k=len(values))) for _ in range(2000))
    return dict(mean=mean(values),lower=samples[49],upper=samples[1949])


def identities(cases):
    for c in cases:
        single,separated,colocated = [c['worlds'][k] for k in KINDS]
        if any(a[0] != b[0] for a,b in zip(single['observed'],separated['observed'])):
            return False
        if any(single[k] != colocated[k] for k in ('observed','heldout','test_means','arms')):
            return False
        if any(w['arms']['base_only']['probability_separated'] != .5 for w in c['worlds'].values()):
            return False
    return True


def summarize(cases):
    groups,contrasts = {},{}
    for stratum in STRATA:
        subset = [c for c in cases if c['stratum']==stratum]
        groups[stratum] = dict(exact_acquisitions=sum(c['exact_acquisition'] for c in subset),
                               usable_acquisitions=sum(len(c['learned'])==2 for c in subset),arms={})
        contrasts[stratum] = {}
        for name in ARMS:
            arms = [c['worlds'][k]['arms'][name] for c in subset for k in ('single','separated')]
            groups[stratum]['arms'][name] = dict(
                probes=mean(a['probes'] for a in arms),identified=sum(a['test']['identified'] for a in arms),
                online_logloss=mean(a['online_logloss'] for a in arms),
                **{key:mean(a['test'][key] for a in arms) for key in
                   ('side_logloss','base_logloss','side_mse','side_noiseless_mse','true_class_weight')})
            if name != 'adaptive_joint':
                differences = [mean(c['worlds'][k]['arms'][name]['test']['side_logloss']-
                                    c['worlds'][k]['arms']['adaptive_joint']['test']['side_logloss']
                                    for k in ('single','separated')) for c in subset]
                contrasts[stratum][name] = interval(differences)
    gates = dict(acquisition=all(g['exact_acquisitions']>=22 for g in groups.values()),
                 identification=all(g['arms']['adaptive_joint']['identified']>=44 for g in groups.values()),
                 predictive_gain=all(c['base_only']['mean']>=.1 and c['base_only']['lower']>0 for c in contrasts.values()),
                 probe_economy=all(groups[s]['arms']['adaptive_joint']['probes']<8 and
                                   contrasts[s]['fixed_eight']['mean']>=-.05 for s in STRATA),
                 observation_identity=identities(cases),
                 myopic_limit=all(c['worlds'][k]['arms']['adaptive_class']['probes']==0 and
                                  c['worlds'][k]['arms']['adaptive_class']['probability_separated']==.5
                                  for c in cases if c['stratum']=='disjoint' and len(c['learned'])==2 for k in KINDS))
    return dict(strata=groups,gain_of_joint_over=contrasts,gates=gates,all_gates=all(gates.values()))


def dump(path,data):
    path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')


def source_hashes():
    return {name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in SOURCES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE/'results'/'viewpoint-v1')
    parser.add_argument('--freeze',action='store_true')
    args = parser.parse_args()
    out = args.out
    if args.freeze:
        out.mkdir(parents=True,exist_ok=True)
        if any(out.iterdir()):
            raise SystemExit('Refusing to overwrite an existing experiment directory.')
        dump(out/'manifest.json',dict(date='2026-11-30',protocol='viewpoint-pilot-1',sources=source_hashes(),
                                      seeds=dict(overlap=[63000,63023],disjoint=[63100,63123]),arms=ARMS,kinds=KINDS))
        print('Viewpoint protocol and sources frozen; no pilot worlds run.')
        return
    if json.loads((out/'manifest.json').read_text())['sources'] != source_hashes():
        raise SystemExit('Frozen sources changed; preserve and disclose this attempt.')
    if (out/'cases.jsonl.gz').exists():
        raise SystemExit('Refusing to overwrite existing outcomes.')
    cases = []
    with (out/'cases.jsonl.gz').open('xb') as raw:
        with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as stream:
            for stratum,start in (('overlap',63000),('disjoint',63100)):
                for seed in range(start,start+24):
                    c = run_case(seed,stratum)
                    cases.append(c)
                    stream.write((json.dumps(c,sort_keys=True,allow_nan=False)+'\n').encode())
                    if (seed-start+1)%6==0:
                        print(f'{stratum}: {seed-start+1}/24 seeds, three worlds and six policies.',flush=True)
    summary = summarize(cases)
    dump(out/'summary.json',summary)
    dump(out/'artifact_hashes.json',{name:hashlib.sha256((out/name).read_bytes()).hexdigest()
                                    for name in ('manifest.json','cases.jsonl.gz','summary.json')})
    print(json.dumps(summary['gates'],indent=2))
    print('48 seed cases / 144 physical worlds / 864 trajectories. Independent audit required.')


if __name__ == '__main__':
    main()
