"""Run the frozen experiment once, retaining data sufficient for independent replay."""
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess

from environment import episode_world
from learner import Learner
from test_reflect import exact_checks

HERE = Path(__file__).resolve().parent


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def loss(p, y):
    return -math.log2(p if y else 1-p)


def interval(xs):
    mean = statistics.mean(xs)
    half = 1.96 * statistics.stdev(xs) / math.sqrt(len(xs)) if len(xs) > 1 else 0.
    return dict(mean=mean, low=mean-half, high=mean+half, episodes=len(xs))


def summarize(metrics, policies):
    summary = {}
    fields = ("log_loss", "expected_log_loss", "calibrations", "before_change", "after_change",
              "cause_accuracy", "checkpoint_p_u", "checkpoint_state_log_loss")
    for policy in policies:
        rows = [r for r in metrics if r["policy"] == policy]
        summary[policy] = {field: interval([r[field] for r in rows if r[field] is not None]) for field in fields}
        summary[policy]["probe_cost_bits"] = .25 * summary[policy]["calibrations"]["mean"]
        summary[policy]["by_cause"] = {
            state: {field: interval([r[field] for r in rows if r["cause"] == state and r[field] is not None])
                    for field in ("log_loss", "expected_log_loss", "calibrations")}
            for state in ("U", "W", "S")
        }
    paired = {}
    adaptive = [r for r in metrics if r["policy"] == "adaptive"]
    for control in policies:
        if control == "adaptive":
            continue
        other = [r for r in metrics if r["policy"] == control]
        paired[control] = {field: interval([a[field]-b[field] for a,b in zip(adaptive,other)
                                          if a[field] is not None and b[field] is not None])
                           for field in ("log_loss", "expected_log_loss", "calibrations", "cause_accuracy")}
    return dict(policies=summary, adaptive_minus_control=paired)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "results-v1")
    args = parser.parse_args()
    protocol = json.loads((HERE / "protocol.json").read_text())
    checks = exact_checks()  # Must pass before generating any benchmark data.
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sources = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
               for p in sorted(HERE.iterdir()) if p.suffix in (".py", ".json", ".md")}
    write_json(out / "manifest.json", dict(protocol=protocol, sources=sources,
               git_head=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HERE, text=True).strip()))
    write_json(out / "exact-checks.json", checks)
    metrics, selected, trace_samples, counts = [], {}, {}, {"U":0,"W":0,"S":0}
    disagreements, episodes_different = 0, 0
    policies = protocol["policies"]
    with gzip.open(out / "worlds.jsonl.gz", "wt") as wf, gzip.open(out / "traces.jsonl.gz", "wt") as tf:
        for episode in range(protocol["episodes"]):
            world, change, cause = episode_world(protocol["seed"], episode, protocol["steps"], protocol["hazard_each_cause"])
            counts[cause] += 1
            sample = cause in ("W", "S") and cause not in selected and change+10 <= protocol["steps"]
            if sample:
                selected[cause] = dict(episode=episode, change_step=change)
                trace_samples[cause] = []
            for row in world:
                wf.write(json.dumps(row, separators=(",", ":")) + "\n")
            actions = {}
            for policy in policies:
                agent = Learner(policy, protocol["calibration_cost_bits"], protocol["hazard_each_cause"])
                total_loss = expected_loss = 0.
                ncal = before = after = 0
                checkpoint = None
                actions[policy] = []
                for row in world:
                    d = agent.decide()
                    # The target is used here only, after decision/forecast creation.
                    p = d["physical_forecast"]
                    total_loss += loss(p, row["held_out"])
                    true_p = .2 if row["state"] == "W" else .8
                    expected_loss += true_p*loss(p,1)+(1-true_p)*loss(p,0)
                    action = d["action"]
                    y = row[action]
                    posterior = agent.observe(y)
                    actions[policy].append(action)
                    if action == "calibration":
                        ncal += 1
                        if change is None or row["step"] < change:
                            before += 1
                        else:
                            after += 1
                    if change is not None and row["step"] == change+10:
                        w, s = posterior[1:]
                        accuracy = .5 if abs(w-s) <= 1e-12 else float((s>w) == (cause=="S"))
                        checkpoint = (accuracy, posterior[0], -math.log2(posterior[("U","W","S").index(cause)]))
                    trace = dict(episode=episode, policy=policy, step=row["step"], **d,
                                 observed=y, posterior=posterior)
                    tf.write(json.dumps(trace, separators=(",", ":")) + "\n")
                    if sample and policy == "adaptive":
                        trace_samples[cause].append(dict(trace, state=row["state"],
                            annotation="change occurs" if row["step"]==change else
                                       "reference probe" if action=="calibration" else "ordinary sample"))
                metrics.append(dict(episode=episode, policy=policy, cause=cause, change_step=change,
                    log_loss=total_loss/protocol["steps"], expected_log_loss=expected_loss/protocol["steps"],
                    calibrations=ncal, before_change=before, after_change=after,
                    cause_accuracy=checkpoint[0] if checkpoint else None,
                    checkpoint_p_u=checkpoint[1] if checkpoint else None,
                    checkpoint_state_log_loss=checkpoint[2] if checkpoint else None))
            differing = sum(a!=b for a,b in zip(actions["adaptive"], actions["hazard_only"]))
            disagreements += differing
            episodes_different += differing > 0
            if (episode+1) % 250 == 0:
                print(f"Completed {episode+1}/{protocol['episodes']} paired episodes", flush=True)
    with (out / "episode-metrics.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(metrics[0]))
        writer.writeheader()
        writer.writerows(metrics)
    summary = summarize(metrics, policies)
    summary.update(causes=counts, selected_traces=selected,
                   adaptive_hazard_action_disagreements=disagreements,
                   adaptive_hazard_episodes_different=episodes_different)
    write_json(out / "summary.json", summary)
    for cause, rows in trace_samples.items():
        with (out / f"trace-{cause}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    lines = ["Reflective learner: fixed experiment", "", f"Seed {protocol['seed']}; 1000 episodes x 100 steps per policy.",
             "All five announced-change acceptance checks passed.",
             f"Maximum coordinate discrepancy: {checks['max_coordinate_error']:.3g}.",
             "Announced change: exactly one probe; expected cause accuracy 90% versus passive 50%.",
             "", "Policy        loss(bits/bit)  probes/episode  before  after  cause accuracy(tau+10)  P(U) at checkpoint  state loss",]
    for p, r in summary["policies"].items():
        lines.append(f"{p:12s}  {r['log_loss']['mean']:.6f}       {r['calibrations']['mean']:8.3f}       "
                     f"{r['before_change']['mean']:.3f}  {r['after_change']['mean']:.3f}  {r['cause_accuracy']['mean']:.4f}                  "
                     f"{r['checkpoint_p_u']['mean']:.4f}             {r['checkpoint_state_log_loss']['mean']:.4f}")
    lines += ["", "Adaptive minus control, paired descriptive 95% intervals (episode is the sampling unit):"]
    for control, fields in summary["adaptive_minus_control"].items():
        for field, r in fields.items():
            lines.append(f"  {control:12s} {field:18s}: {r['mean']:+.6f} [{r['low']:+.6f}, {r['high']:+.6f}] n={r['episodes']}")
    lines += ["", f"World counts: {counts}; trace selection: {selected}.",
              f"Adaptive and hazard-only actions differ at {disagreements}/100000 decisions, in {episodes_different}/1000 episodes.",
              "Probe charge is 0.25 bits per probe. It is an information-utility penalty; do not add it to mean per-bit prediction loss.",
              "Before-change probe counts include all probes in unchanged episodes; the change step is counted as after change.",
              "Cause accuracy compares W with S, using half credit for ties; P(U) and full-state loss expose failure to detect a change.",
              "The paired intervals are descriptive normal intervals without multiplicity correction.",
              "", "Interpretation:",
              "Algebra establishes observational indistinguishability, the reference's information, and coordinate equivalence.",
              "The benchmark measures the supplied policy's prediction/cost trade-off in a correctly specified three-state world.",
              "The hazard-only control isolates observation-dependent timing against a selector that never conditions on observations.",
              "Different probe budgets prevent attribution of performance differences solely to timing.",
              "No model structure, sensor likelihood, reference reliability or hazard is learned; these are supplied.",
              "No quantum advantage, full R-rule derivation, or physical realization is tested.",
              "", "Reproduce from repository root (choose a new output directory):",
              "python3 -B -m unittest discover -s reflect -p 'test_reflect.py' -v",
              "python3 -B reflect/run_experiment.py --out /tmp/reflect-reproduction",
              "python3 -B reflect/audit.py /tmp/reflect-reproduction"]
    (out / "report.txt").write_text("\n".join(lines)+"\n")
    artifacts = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir()) if p.is_file()}
    write_json(out / "completion.json", dict(status="complete", artifacts=artifacts, decisions=400000))
    print((out / "report.txt").read_text())


if __name__ == "__main__":
    main()
