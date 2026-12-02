"""Independent environment, Bellman, policy and scoring replay; no experiment imports."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

LAWS=((.74,.26,.26),(.9,.9,.1))


def close(x,y):
    assert abs(x-y)<1e-9,(x,y)


def H(q):return -(q*math.log2(q)+(1-q)*math.log2(1-q))


def advance(b):return (.98*b[0],b[1]+.01*b[0],b[2]+.01*b[0])


def update(b,a,y):
    v=[b[k]*(LAWS[a][k] if y else 1-LAWS[a][k]) for k in range(3)]
    z=sum(v)
    return tuple(x/z for x in v)


def q(b,a):return sum(b[k]*LAWS[a][k] for k in range(3))


class IndependentGrid:
    def __init__(self,n):
        self.n=n
        self.coords=[(w,s) for w in range(n+1) for s in range(n-w+1)]
        self.tables=[dict.fromkeys(self.coords,0.)]
        transitions={}
        for w,s in self.coords:
            b=(1-(w+s)/n,w/n,s/n)
            transitions[w,s]=[[(py,self.weights(advance(update(b,a,y))))
                                for y,py in ((0,1-q(b,a)),(1,q(b,a)))] for a in range(2)]
        for h in range(1,11):
            table={}
            prev=self.tables[-1]
            for w,s in self.coords:
                costs=[.25*a+sum(py*sum(prev[c]*v for c,v in weights) for py,weights in branches)
                       for a,branches in enumerate(transitions[w,s])]
                table[w,s]=H(.8-.6*w/n)+min(costs)
            self.tables.append(table)

    def weights(self,b):
        w,s=max(b[1],0.),max(b[2],0.)
        if w+s>1:
            denominator=w+s
            w,s=w/denominator,s/denominator
        x,y=w*self.n,s*self.n
        i,j=math.floor(x),math.floor(y)
        a,c=x-i,y-j
        if i+j>=self.n:return (((i,min(j,self.n-i)),1.),)
        if a+c<=1+1e-12:
            entries=[((i,j),max(0.,1-a-c)),((i+1,j),a),((i,j+1),c)]
        else:
            entries=[((i+1,j),1-c),((i,j+1),1-a),((i+1,j+1),a+c-1)]
        total=sum(v for _,v in entries)
        return tuple((coord,v/total) for coord,v in entries if v>0)

    def values(self,b,h):
        return tuple(.25*a+sum(py*sum(self.tables[h-1][coord]*weight
                       for coord,weight in self.weights(advance(update(b,a,y))))
                       for y,py in ((0,1-q(b,a)),(1,q(b,a)))) for a in range(2))


def mean_ci(xs):
    if not xs:return dict(n=0,mean=None,low=None,high=None)
    m=sum(xs)/len(xs)
    se=math.sqrt(sum((x-m)**2 for x in xs)/(len(xs)-1)/len(xs)) if len(xs)>1 else 0.
    return dict(n=len(xs),mean=m,low=m-1.96*se,high=m+1.96*se)


def main(out):
    root=Path(__file__).resolve().parents[2]
    manifest=json.loads((out/"manifest.json").read_text())
    for name,digest in manifest["sources"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
    completion=json.loads((out/"completion.json").read_text())
    for name,digest in completion["artifacts"].items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==digest,name
    assert hashlib.sha256((root/"reflect/results-v1/completion.json").read_bytes()).hexdigest()==manifest["previous_round_completion_sha256"]
    cfg=manifest["protocol"]
    assert cfg["seed"]==20261203 and cfg["episodes"]==1000 and cfg["steps"]==100
    assert cfg["probe_cost"]==.25 and cfg["planning_horizon"]==10 and cfg["grid_subdivisions"]==200 and cfg["recheck_gap"]==10
    policies=cfg["policies"]
    grid=IndependentGrid(200)
    fine=IndependentGrid(400)
    with (out/"main-metrics.csv").open() as f:
        main_saved={(int(r["episode"]),r["policy"]):r for r in csv.DictReader(f)}
    with (out/"recovery-metrics.csv").open() as f:
        recovery_saved={(int(r["episode"]),r["policy"]):r for r in csv.DictReader(f)}
    snapshots=json.loads((out/"recovery-snapshots.json").read_text())
    expected_snapshots=[]
    main_records,recovery_records=[],[]
    decisions=planner_decisions=flips=0
    max_refinement_difference=0.
    counts=dict(U=0,W=0,S=0)
    with gzip.open(out/"worlds.jsonl.gz","rt") as wf,gzip.open(out/"traces.jsonl.gz","rt") as tf:
        for episode in range(1000):
            world=[json.loads(next(wf)) for _ in range(100)]
            state="U"
            for step,row in enumerate(world,1):
                assert (row["episode"],row["step"])==(episode,step)
                def draw(stream):
                    key=f"reflect-v1:20261203:{episode}:{step}:{stream}".encode()
                    return (int.from_bytes(hashlib.blake2b(key,digest_size=8).digest(),"big")>>11)/2**53
                if state=="U" and draw("transition")<.02:
                    state="W" if draw("transition")<.01 else "S"
                assert row["state"]==state
                source=.2 if state=="W" else .8
                correct=.1 if state=="S" else .9
                x=int(draw("ordinary-source")<source)
                assert row["ordinary"]==(x if draw("ordinary-sensor")<correct else 1-x)
                assert row["calibration"]==int(draw("calibration-sensor")<correct)
                assert row["held_out"]==int(draw("held-out-source")<source)
            counts[state]+=1
            trigger=None
            baseline=[]
            for phase in ("main","recovery"):
                if phase=="recovery" and trigger is None:continue
                for policy in policies:
                    post=(1.,0.,0.) if phase=="main" else tuple(trigger["belief"])
                    last_cal=0 if phase=="main" else trigger["last_calibration"]
                    onset=0 if phase=="main" else trigger["onset"]
                    rows=world if phase=="main" else world[onset:onset+20]
                    losses=expected=0.
                    probes=wrong_steps=streak=0
                    recovered=None
                    for offset,truth in enumerate(rows,1):
                        trace=json.loads(next(tf))
                        step=onset+offset
                        assert (trace["episode"],trace["policy"],trace["phase"],trace["step"])==(episode,policy,phase,step)
                        prior=advance(post)
                        for x,y in zip(prior,trace["prior"]):close(x,y)
                        assert trace["last_calibration"]==last_cal
                        horizon=min(10,101-step)
                        assert trace["horizon"]==horizon
                        if policy=="future_value":
                            values=grid.values(prior,horizon)
                            close(values[0],trace["ordinary_value"])
                            close(values[1],trace["calibration_value"])
                            action=int(values[1]<values[0]-1e-12)
                            refined=fine.values(prior,horizon)
                            flips+=action!=int(refined[1]<refined[0]-1e-12)
                            max_refinement_difference=max(max_refinement_difference,*[abs(a-b) for a,b in zip(values,refined)])
                            planner_decisions+=1
                        else:
                            gains=[H(q(prior,a))-sum(prior[k]*H(LAWS[a][k]) for k in range(3)) for a in range(2)]
                            action=int(gains[1]-.25>gains[0]+1e-12)
                            if policy=="adaptive_recheck" and step-last_cal>=10:action=1
                            assert trace["ordinary_value"] is None and trace["calibration_value"] is None
                        name=("ordinary","calibration")[action]
                        assert trace["action"]==name
                        close(.8-.6*prior[1],trace["physical_forecast"])
                        close(q(prior,action),trace["sensor_forecast"])
                        y=truth[name]
                        assert trace["observed"]==y
                        post=update(prior,action,y)
                        for x,z in zip(post,trace["posterior"]):close(x,z)
                        if action:last_cal=step
                        p=trace["physical_forecast"]
                        losses-=math.log2(p if truth["held_out"] else 1-p)
                        true_p=.2 if truth["state"]=="W" else .8
                        expected-=true_p*math.log2(p)+(1-true_p)*math.log2(1-p)
                        probes+=action
                        wrong=max(post[1:])>=.9 if truth["state"]=="U" else post[2 if truth["state"]=="W" else 1]>=.9
                        wrong_steps+=wrong
                        idx=("U","W","S").index(truth["state"])
                        streak=streak+1 if post[idx]>=.9 else 0
                        if phase=="recovery" and streak>=3 and recovered is None:recovered=offset
                        if phase=="main" and policy=="adaptive":
                            baseline.append(trace)
                            if trigger is None and step<=80 and truth["state"]!="U" and wrong:
                                trigger=dict(episode=episode,cause=state,onset=step,belief=list(post),last_calibration=last_cal)
                        if phase=="recovery" and policy=="adaptive":
                            original=baseline[step-1]
                            assert original["action"]==name
                            for x,z in zip(original["posterior"],post):close(x,z)
                        decisions+=1
                    acc=None if state=="U" else (.5 if abs(post[1]-post[2])<=1e-12 else float((post[2]>post[1])==(state=="S")))
                    record=dict(episode=episode,policy=policy,cause=state,cumulative_loss=losses,expected_loss=expected,
                        probes=probes,charged_loss=losses+.25*probes,expected_charged_loss=expected+.25*probes,
                        wrong_cause_steps=wrong_steps,final_cause_accuracy=acc,final_true_probability=post[("U","W","S").index(state)])
                    if phase=="recovery":
                        record.update(onset=onset,recovered=float(recovered is not None),recovery_latency_capped=recovered or 21)
                        saved=recovery_saved[(episode,policy)]
                        recovery_records.append(record)
                    else:
                        saved=main_saved[(episode,policy)]
                        main_records.append(record)
                    for key,value in record.items():
                        if key in ("policy","cause"):assert saved[key]==value
                        elif value is None:assert saved[key]==""
                        else:close(float(saved[key]),value)
            if trigger:expected_snapshots.append(trigger)
        assert wf.read()=="" and tf.read()==""
    assert len(snapshots)==len(expected_snapshots)
    for a,b in zip(snapshots,expected_snapshots):
        assert all(a[k]==b[k] for k in ("episode","cause","onset","last_calibration"))
        for x,y in zip(a["belief"],b["belief"]):close(x,y)
    summary=json.loads((out/"summary.json").read_text())
    assert summary["cause_counts"]==counts
    assert summary["total_decisions"]==decisions
    assert summary["recovery_episodes"]==len(snapshots)
    assert summary["selected_recovery_episode"]==(snapshots[0]["episode"] if snapshots else None)
    assert summary["recovery_cause_counts"]=={cause:sum(s["cause"]==cause for s in snapshots) for cause in ("W","S")}
    for phase,records in (("main",main_records),("recovery",recovery_records)):
        base={r["episode"]:r for r in records if r["policy"]=="adaptive"}
        for policy,fields in summary[phase]["policies"].items():
            rows=[r for r in records if r["policy"]==policy]
            for field,saved in fields.items():
                recalculated=mean_ci([r[field] for r in rows if r[field] is not None])
                for key,value in recalculated.items():
                    if value is None:assert saved[key] is None
                    else:close(value,saved[key])
            if policy!="adaptive":
                for field,saved in summary[phase]["paired_minus_adaptive"][policy].items():
                    values=[r[field]-base[r["episode"]][field] for r in rows if r[field] is not None and base[r["episode"]][field] is not None]
                    for key,value in mean_ci(values).items():
                        if value is None:assert saved[key] is None
                        else:close(value,saved[key])
    result=dict(status="pass",world_steps=100000,decisions=decisions,main_episode_metrics=len(main_records),
                recovery_episode_metrics=len(recovery_records),paired_recovery_snapshots=len(snapshots),
                planner_decisions=planner_decisions,grid_refinement_action_flips=flips,
                max_grid_refinement_action_value_difference=max_refinement_difference,
                checks="source/artifact hashes; previous round unchanged; independent RNG/world; Bellman grid; action/forecast/update timing; exact baseline continuation; earliest eligible snapshots; all scores; recovery streaks; paired intervals; 400-grid numerical sensitivity")
    (out/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":main(Path(sys.argv[1]).resolve())
