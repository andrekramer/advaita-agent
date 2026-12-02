"""Frozen final experiment; refuses to overwrite an existing result directory."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

from model import Planner, FinalLearner
from environment import episode_world
from metrics import wrong_cause, score, summarize

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path,value):path.write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")


def csv_write(path,rows):
    if not rows:
        path.write_text("")
        return
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def rollout(agent,world,episode,phase,stream):
    rows=[]
    for truth in world:
        decision=agent.decide()
        y=truth[decision["action"]]
        posterior=agent.observe(y)
        row=dict(episode=episode,policy=agent.policy,phase=phase,**decision,
                 observed=y,posterior=posterior)
        stream.write(json.dumps(row,separators=(",",":"))+"\n")
        rows.append(row)
    return rows


def numerical_validation(planner):
    fine=Planner(divisions=400,horizon=planner.horizon,cost=planner.cost,hazard=planner.hazard)
    beliefs=[(1-(i+j)/10,i/10,j/10) for i in range(11) for j in range(11-i)]
    beliefs += [(0.,.01,.99),(.003,.073,.924),(.001,.4991,.4999)]
    max_error=0.
    flips=0
    for b in beliefs:
        for horizon in (1,4,10):
            a=planner.action_values(b,horizon)
            c=fine.action_values(b,horizon)
            max_error=max(max_error,*[abs(x-y) for x,y in zip(a,c)])
            flips+=(a[1]<a[0]-1e-12)!=(c[1]<c[0]-1e-12)
    assert max_error<.005, "Grid refinement failed the fixed numerical tolerance"
    return dict(beliefs=len(beliefs),horizons=[1,4,10],max_action_value_difference=max_error,
                grid_200_vs_400_choice_differences=flips,tolerance=.005)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=HERE/"results-v1")
    args=parser.parse_args()
    config=json.loads((HERE/"protocol.json").read_text())
    # Run deterministic contracts before reading any experimental outcome.
    subprocess.run(["python3","-B","-m","unittest","discover","-s",str(HERE),"-p","test_final.py","-v"],check=True,cwd=ROOT)
    planner=Planner(config["grid_subdivisions"],config["planning_horizon"],config["probe_cost"],config["hazard_each_cause"])
    validation=numerical_validation(planner)
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    source_paths=sorted(HERE.glob("*.py"))+[HERE/"protocol.json",HERE.parent/"learner.py",HERE.parent/"environment.py"]
    sources={str(p.relative_to(ROOT)):sha(p) for p in source_paths}
    dump(out/"manifest.json",dict(protocol=config,sources=sources,
        git_head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        previous_round_completion_sha256=sha(HERE.parent/"results-v1/completion.json")))
    dump(out/"numerical-validation.json",validation)
    # Finish and verify the world archive before opening a second output stream.
    worlds=[]
    with gzip.open(out/"worlds.jsonl.gz","wt") as stream:
        for episode in range(config["episodes"]):
            world,change,cause=episode_world(config["seed"],episode,config["steps"],config["hazard_each_cause"])
            worlds.append((world,change,cause))
            for row in world:stream.write(json.dumps(row,separators=(",",":"))+"\n")
    with gzip.open(out/"worlds.jsonl.gz","rt") as stream:
        assert sum(1 for _ in stream)==config["episodes"]*config["steps"]
    main_rows,diagnostic_rows,snapshots=[],[],[]
    selected=None
    counts=dict(U=0,W=0,S=0)
    with gzip.open(out/"traces.jsonl.gz","wt") as stream:
        for episode,(world,change,cause) in enumerate(worlds):
            counts[cause]+=1
            trigger=None
            for policy in config["policies"]:
                agent=FinalLearner(policy,planner,config["steps"],config["recheck_gap"])
                rows=rollout(agent,world,episode,"main",stream)
                main_rows.append(dict(episode=episode,policy=policy,cause=cause,**score(rows,world,config["probe_cost"])))
                if policy=="adaptive":
                    last_cal=0
                    for row,truth in zip(rows,world):
                        if row["action"]=="calibration":last_cal=row["step"]
                        if truth["state"]!="U" and row["step"]<=config["steps"]-20 and wrong_cause(row["posterior"],truth["state"]):
                            trigger=dict(episode=episode,cause=cause,onset=row["step"],belief=row["posterior"],last_calibration=last_cal)
                            break
            if trigger:
                snapshots.append(trigger)
                if selected is None:selected=episode
                onset=trigger["onset"]
                continuation=world[onset:onset+20]
                for policy in config["policies"]:
                    agent=FinalLearner(policy,planner,config["steps"],config["recheck_gap"],trigger["belief"],onset,trigger["last_calibration"])
                    rows=rollout(agent,continuation,episode,"recovery",stream)
                    diagnostic_rows.append(dict(episode=episode,policy=policy,cause=cause,onset=onset,
                                                **score(rows,continuation,config["probe_cost"],recovery=True)))
                    if episode==selected:
                        annotated=[dict(row,state=truth["state"],elapsed=row["step"]-onset,
                                        true_probability=row["posterior"][1 if cause=="W" else 2]) for row,truth in zip(rows,continuation)]
                        csv_write(out/f"recovery-trace-{policy}.csv",annotated)
            if (episode+1)%250==0:print(f"Completed {episode+1}/1000 episodes; {len(snapshots)} recovery snapshots",flush=True)
    csv_write(out/"main-metrics.csv",main_rows)
    csv_write(out/"recovery-metrics.csv",diagnostic_rows)
    dump(out/"recovery-snapshots.json",snapshots)
    summary=dict(main=summarize(main_rows,config["policies"]),recovery=summarize(diagnostic_rows,config["policies"]),
                 cause_counts=counts,recovery_episodes=len(snapshots),selected_recovery_episode=selected,
                 recovery_cause_counts={cause:sum(s["cause"]==cause for s in snapshots) for cause in ("W","S")},
                 total_decisions=300000+len(snapshots)*60)
    dump(out/"summary.json",summary)
    with gzip.open(out/"traces.jsonl.gz","rt") as stream:
        assert sum(1 for _ in stream)==summary["total_decisions"]
    artifacts={p.name:sha(p) for p in sorted(out.iterdir()) if p.is_file()}
    dump(out/"completion.json",dict(status="run_complete_pending_audit",artifacts=artifacts))
    print(json.dumps(summary,indent=2))


if __name__=="__main__":main()
