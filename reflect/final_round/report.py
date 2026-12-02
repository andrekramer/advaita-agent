"""Render the audited result and seal the final-round artifact manifest."""
import csv
import hashlib
import json
from pathlib import Path
import sys


def main(out):
    summary=json.loads((out/"summary.json").read_text())
    audit=json.loads((out/"audit.json").read_text())
    assert audit["status"]=="pass"
    validation=json.loads((out/"numerical-validation.json").read_text())
    snapshots=json.loads((out/"recovery-snapshots.json").read_text())
    lines=["Reflective learner: final experiment of the round", "2 December 2026", "",
           "Question: can continued checking or valuing future prediction recover a confidently wrong explanation?", "",
           "Frozen seed 20261203. Three policies on 1,000 paired episodes of 100 steps.",
           "The source and sensor laws, hazard, and simulator are unchanged from the first experiment.",
           "All original experiment files and results are preserved.", "",
           "Policies:",
           "  adaptive: original one-step information gain minus 0.25 per probe.",
           "  adaptive_recheck: original policy plus a probe after ten steps without calibration.",
           "  future_value: ten-decision receding-horizon planner minimizing expected cumulative",
           "    physical-bit log loss plus 0.25 per probe. It considers both actions at every future",
           "    step. Belief-grid interpolation has spacing 1/200; this is approximate planning.", "",
           "The planner's charge defines a new predictive utility. The original adaptive rule still",
           "uses its original hidden-cause information objective. Prediction loss, probe use and the",
           "new charged objective are all reported separately; the objectives are not interchangeable.", "",
           "ALL EPISODES", "",
           "Policy             loss/bit   expected loss/bit  probes  charged loss/episode  wrong-cause steps  final cause accuracy"]
    for policy,r in summary["main"]["policies"].items():
        mean=lambda key:r[key]["mean"]
        lines.append(f"{policy:18s} {mean('cumulative_loss')/100:.6f}    {mean('expected_loss')/100:.6f}           "
                     f"{mean('probes'):6.3f}  {mean('charged_loss'):8.4f}              {mean('wrong_cause_steps'):7.3f}            {mean('final_cause_accuracy'):.4f}")
    lines += ["",f"World counts: {summary['cause_counts']}.",
              "Wrong-cause steps mean posterior >=0.9 on the incorrect W/S cause after a change,",
              "or on either W/S cause while unchanged. Confidence in U after a change is excluded.",
              "Final cause accuracy compares W with S in changed episodes; ties receive half credit.", "",
              "PAIRED RECOVERY DIAGNOSTIC", "",
              f"Eligible snapshots: {summary['recovery_episodes']}; by cause: {summary['recovery_cause_counts']}.",
              "Every eligible baseline episode contributes its first wrong-cause confidence >=0.9",
              "after a change, provided at least 20 steps remain. Each policy starts from that same",
              "posterior, step, and calibration clock. Truth and the selection reason are never inputs.",
              "Recovery requires true-cause posterior >=0.9 for three consecutive steps within 20.",
              "This is a baseline-selected conditional diagnostic, not a population-wide recovery rate.", "",
              "Policy             recovered  capped latency  probes  loss/bit   charged loss  final true probability  final accuracy"]
    for policy,r in summary["recovery"]["policies"].items():
        mean=lambda key:r[key]["mean"]
        lines.append(f"{policy:18s} {mean('recovered'):.4f}     {mean('recovery_latency_capped'):7.3f}         "
                     f"{mean('probes'):5.3f}  {mean('cumulative_loss')/20:.6f}  {mean('charged_loss'):8.4f}      "
                     f"{mean('final_true_probability'):.4f}                  {mean('final_cause_accuracy'):.4f}")
    lines += ["", "Latency is the step completing the three-step confidence streak; non-recovery is capped at 21.",
              "A lower mean capped latency can reflect more recoveries as well as faster recovery.", "",
              "PAIRED DIFFERENCES VERSUS ORIGINAL ADAPTIVE", "",
              "Each interval is a descriptive mean +/-1.96 sample SE across paired episodes.",
              "No multiplicity correction or equivalence claim is made. Loss is cumulative bits per episode."]
    for phase in ("main","recovery"):
        lines.append("\n"+phase.upper())
        for policy,fields in summary[phase]["paired_minus_adaptive"].items():
            for field in ("cumulative_loss","probes","charged_loss","expected_charged_loss","wrong_cause_steps","recovered","recovery_latency_capped"):
                if field not in fields:continue
                r=fields[field]
                lines.append(f"  {policy:18s} {field:24s} {r['mean']:+.6f} [{r['low']:+.6f}, {r['high']:+.6f}] n={r['n']}")
    if snapshots:
        first=snapshots[0]
        lines += ["", "FIRST ELIGIBLE RECOVERY TRACE", "",
                  f"Episode {first['episode']}, cause {first['cause']}, snapshot after step {first['onset']}.",
                  f"Starting belief (U,W,S): {first['belief']}; last calibration step {first['last_calibration']}.",
                  "Selection is by episode order, independent of which follow-up succeeds. Full 20-step CSV traces are supplied.",
                  "The following lines show every calibration and each policy's final posterior:"]
        for policy in summary["recovery"]["policies"]:
            with (out/f"recovery-trace-{policy}.csv").open() as f:rows=list(csv.DictReader(f))
            for row in rows:
                if row["action"]=="calibration" or row is rows[-1]:
                    lines.append(f"  {policy:18s} step {row['step']:3s} {row['action']:11s} y={row['observed']} "
                                 f"P(true)={float(row['true_probability']):.4f} prior forecast={float(row['physical_forecast']):.4f}; {row['reason']}")
    lines += ["", "VALIDATION AND LIMITS", "",
              "Six deterministic tests verify interpolation, terminal costs, known-state values,",
              "small-horizon exhaustive planning, exact original-policy behavior, probe-clock timing,",
              "snapshot continuation, pending observations and the three-step recovery definition.",
              f"Fixed synthetic 200/400-grid comparison: maximum action-value difference {validation['max_action_value_difference']:.8f} bits;",
              f"{validation['grid_200_vs_400_choice_differences']} action differences across 69 beliefs and three horizons.",
              f"Independent audit passed all {audit['decisions']} decisions, 100000 world steps, all episode metrics and paired intervals.",
              f"Grid refinement changed {audit['grid_refinement_action_flips']} of {audit['planner_decisions']} recorded planner choices;",
              f"maximum action-value difference on encountered beliefs was {audit['max_grid_refinement_action_value_difference']:.8f} bits.",
              "The refinement is a numerical sensitivity check at recorded beliefs, not a rerun of an alternative policy.",
              "The results concern this fixed world and ten-step planning approximation. No policy is",
              "claimed globally optimal, and no finite-cost policy is guaranteed to repair every error.",
              "Hypotheses, reference reliability, likelihoods, hazard and goal remain supplied.",
              "No tuning, new seeds, or follow-on experimental conditions were added after seeing results.",
              "This concludes the planned experimental round.", "",
              "REPRODUCE from repository root (choose an unused output directory):", "",
              "python3 -B reflect/final_round/run.py --out /tmp/reflect-final-reproduction",
              "python3 -B reflect/final_round/audit.py /tmp/reflect-final-reproduction",
              "python3 -B reflect/final_round/report.py /tmp/reflect-final-reproduction"]
    (out/"report.txt").write_text("\n".join(lines)+"\n")
    completion=json.loads((out/"completion.json").read_text())
    for name in ("audit.json","report.txt"):
        completion["artifacts"][name]=hashlib.sha256((out/name).read_bytes()).hexdigest()
    completion["status"]="complete"
    (out/"completion.json").write_text(json.dumps(completion,indent=2)+"\n")
    print((out/"report.txt").read_text())


if __name__=="__main__":main(Path(sys.argv[1]).resolve())
