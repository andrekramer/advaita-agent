"""Independent trace replay: imports neither learner nor simulator nor runner."""
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import statistics
import sys


def close(a, b, tol=1e-11):
    assert abs(a-b) <= tol, (a, b)


def h(p):
    return -sum(v*math.log2(v) for v in (p, 1-p) if v)


def mean_ci(xs):
    m = sum(xs)/len(xs)
    sd = math.sqrt(sum((x-m)**2 for x in xs)/(len(xs)-1)) if len(xs)>1 else 0.
    radius = 1.96*sd/math.sqrt(len(xs))
    return dict(mean=m, low=m-radius, high=m+radius, episodes=len(xs))


def main(out):
    manifest = json.loads((out/"manifest.json").read_text())
    protocol = manifest["protocol"]
    for name, digest in manifest["sources"].items():
        assert hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest() == digest, name
    completion = json.loads((out/"completion.json").read_text())
    for name, digest in completion["artifacts"].items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest() == digest, name
    with (out/"episode-metrics.csv").open() as f:
        metrics = {(int(r["episode"]),r["policy"]):r for r in csv.DictReader(f)}
    summary = json.loads((out/"summary.json").read_text())
    laws = {"ordinary":(.74,.26,.26), "calibration":(.9,.9,.1)}
    audited = []
    counts = dict(U=0,W=0,S=0)
    disagree = different = decisions = 0
    selections = {}
    with gzip.open(out/"worlds.jsonl.gz", "rt") as wf, gzip.open(out/"traces.jsonl.gz", "rt") as tf:
        for episode in range(protocol["episodes"]):
            world = [json.loads(next(wf)) for _ in range(protocol["steps"])]
            state, change = "U", None
            for step,row in enumerate(world,1):
                assert (row["episode"],row["step"]) == (episode,step)
                def u(stream):
                    key=f"reflect-v1:{protocol['seed']}:{episode}:{step}:{stream}".encode()
                    raw=hashlib.blake2b(key,digest_size=8).digest()
                    return (int.from_bytes(raw,"big")//2048)/(2**53)
                if state=="U" and u("transition") < .02:
                    state="W" if u("transition") < .01 else "S"
                    change=step
                assert row["state"]==state
                prob=.2 if state=="W" else .8
                correct=.1 if state=="S" else .9
                x=int(u("ordinary-source")<prob)
                assert row["ordinary"]==(x if u("ordinary-sensor")<correct else 1-x)
                assert row["calibration"]==int(u("calibration-sensor")<correct)
                assert row["held_out"]==int(u("held-out-source")<prob)
            counts[state]+=1
            if state!="U" and state not in selections and change+10<=protocol["steps"]:
                selections[state]=dict(episode=episode,change_step=change)
            actions={}
            for policy in protocol["policies"]:
                posterior=[1.,0.,0.]
                total=expected=0.
                ncal=before=after=0
                checkpoint=None
                actions[policy]=[]
                for step,row in enumerate(world,1):
                    trace=json.loads(next(tf))
                    assert (trace["episode"],trace["policy"],trace["step"])==(episode,policy,step)
                    prior=[.98*posterior[0],posterior[1]+.01*posterior[0],posterior[2]+.01*posterior[0]]
                    for x,y in zip(prior,trace["prior"]): close(x,y)
                    selector=[.98**step, (1-.98**step)/2, (1-.98**step)/2] if policy=="hazard_only" else prior
                    for x,y in zip(selector,trace["selector_prior"]): close(x,y)
                    # Independent MI identity: outcome entropy minus conditional
                    # outcome entropy, rather than hypothetical posteriors.
                    gains={a:h(sum(p*q for p,q in zip(selector,law)))-sum(p*h(q) for p,q in zip(selector,law))
                           for a,law in laws.items()}
                    close(gains["ordinary"],trace["ordinary_gain"])
                    close(gains["calibration"],trace["calibration_gain"])
                    if policy=="ordinary": action="ordinary"
                    elif policy=="periodic": action="calibration" if step%10==0 else "ordinary"
                    else: action="calibration" if gains["calibration"]-.25>gains["ordinary"]+1e-12 else "ordinary"
                    assert trace["action"]==action
                    actions[policy].append(action)
                    p=.8-.6*prior[1]
                    close(p,trace["physical_forecast"])
                    close(sum(v*q for v,q in zip(prior,laws[action])),trace["sensor_forecast"])
                    close(.26+.48*prior[0],trace["ordinary_sensor_forecast"])
                    total-=math.log2(p if row["held_out"] else 1-p)
                    truth_p=.2 if row["state"]=="W" else .8
                    expected-=truth_p*math.log2(p)+(1-truth_p)*math.log2(1-p)
                    y=row[action]
                    assert trace["observed"]==y
                    weights=[v*(q if y else 1-q) for v,q in zip(prior,laws[action])]
                    posterior=[v/sum(weights) for v in weights]
                    for x,z in zip(posterior,trace["posterior"]): close(x,z)
                    if action=="calibration":
                        ncal+=1
                        if change is None or step<change: before+=1
                        else: after+=1
                    if change is not None and step==change+10:
                        delta=posterior[2]-posterior[1]
                        acc=.5 if abs(delta)<=1e-12 else float((delta>0)==(state=="S"))
                        checkpoint=(acc,posterior[0],-math.log2(posterior[1 if state=="W" else 2]))
                    decisions+=1
                recomputed=dict(log_loss=total/protocol["steps"],expected_log_loss=expected/protocol["steps"],
                                calibrations=ncal,before_change=before,after_change=after,
                                cause_accuracy=checkpoint[0] if checkpoint else None,
                                checkpoint_p_u=checkpoint[1] if checkpoint else None,
                                checkpoint_state_log_loss=checkpoint[2] if checkpoint else None)
                saved=metrics[(episode,policy)]
                assert saved["cause"]==state
                assert saved["change_step"]==("" if change is None else str(change))
                for key,value in recomputed.items():
                    if value is None: assert saved[key]==""
                    else: close(value,float(saved[key]))
                audited.append(dict(policy=policy,episode=episode,cause=state,**recomputed))
            diff=sum(a!=b for a,b in zip(actions["adaptive"],actions["hazard_only"]))
            disagree+=diff
            different+=diff>0
        assert wf.read()=="" and tf.read()==""
    assert counts==summary["causes"]
    assert selections==summary["selected_traces"]
    assert disagree==summary["adaptive_hazard_action_disagreements"]
    assert different==summary["adaptive_hazard_episodes_different"]
    for policy,r in summary["policies"].items():
        rows=[x for x in audited if x["policy"]==policy]
        for field,saved in r.items():
            if field in ("by_cause","probe_cost_bits"): continue
            got=mean_ci([x[field] for x in rows if x[field] is not None])
            for key,v in got.items(): close(v,saved[key])
        close(r["probe_cost_bits"],.25*statistics.mean(x["calibrations"] for x in rows))
        for cause,fields in r["by_cause"].items():
            for field,saved in fields.items():
                got=mean_ci([x[field] for x in rows if x["cause"]==cause])
                for key,v in got.items(): close(v,saved[key])
    a=[x for x in audited if x["policy"]=="adaptive"]
    for control,fields in summary["adaptive_minus_control"].items():
        b=[x for x in audited if x["policy"]==control]
        for field,saved in fields.items():
            got=mean_ci([x[field]-y[field] for x,y in zip(a,b) if x[field] is not None and y[field] is not None])
            for key,v in got.items(): close(v,saved[key])
    result=dict(status="pass",world_steps=protocol["episodes"]*protocol["steps"],
                decisions_replayed=decisions,episode_metrics_checked=len(audited),
                checks="source/artifact hashes; counter RNG and world transitions; prior timing; alternative MI identity; actions; forecasts; chosen observations; posterior updates; held-out scoring; metrics; paired intervals; trace selection")
    (out/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
