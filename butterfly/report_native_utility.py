"""Post-run tables and interpretation from verified predictive-utility artifacts."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'butterfly/results/native-utility-v1')
    out = parser.parse_args().out
    manifest = json.loads((out/'manifest.json').read_text())
    for name,expected in manifest['sources'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name
    for name,expected in json.loads((out/'artifact_hashes.json').read_text()).items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==expected,name
    audit = json.loads((out/'audit.json').read_text())
    assert audit['passed'] and audit['worlds']==128 and audit['trajectories']==1024
    summary = json.loads((out/'summary.json').read_text())
    assert all(audit['gates'][k]==v for k,v in summary['gates'].items())
    cases = [json.loads(line) for line in gzip.decompress((out/'cases.jsonl.gz').read_bytes()).splitlines()]
    assert len(cases)==128
    kinds,arms = manifest['kinds'],manifest['arms']
    gates = audit['gates']
    useful,added = gates['useful_in_supplied_tasks'],gates['hypothesis_added_value']
    lines = ['# Native predictive utility and coverage: follow-up findings','',
        '30 November 2026 · Fresh seeds, prospective protocol, frozen sources and independent reconstruction.','',
        ('**The primary policy passed the bounded native usefulness criteria.**' if useful else
         '**The primary policy failed the bounded native usefulness criteria.**'),'',
        ('The supplied hypothesis family also passed the separate added-value criterion.' if added else
         'The supplied hypothesis family did not pass the separate added-value criterion.'),'',
        'These are exploratory results on a supplied synthetic task. They do not establish',
        'general agent usefulness, unique value from butterfly coordinates, or automatic adoption.','',
        '## What changed and what stayed fixed','',
        'The previous [native probe pilot](../native-probe-v1/findings.md) remains unchanged.',
        'This new policy estimates one-step improvement in native predictive log loss,',
        'continues acquiring after hypothesis identification, reserves coverage of every cell,',
        'and compares the closed no/one-fault family with independent Beta cell models.',
        'Model weights follow selected-label predictive likelihoods, starting at equal priors.',
        'Native forecasts never use posterior substitution. Native sources and defaults are unchanged.','',
        'There are 32 fresh seed units (75000–75031), four paired conditions and eight arms:',
        '128 worlds, 1,024 trajectories and 65,536 query decisions. Each arm gets the same',
        '128 acquisition rows within a seed, then exactly 64 observations and elapsed ticks.',
        'The held-out target has 256 fresh labels at each of eight equally weighted contexts.',
        'The new graded condition has two .55-probability cells; it is a stress condition in',
        'the same task family, not a separate independent task family.','',
        'See the [protocol](../../native_utility_protocol.md), [manifest](manifest.json),',
        '[case records](cases.jsonl.gz), [summary](summary.json) and [audit](audit.json).','',
        '## Native held-out loss at tick 64','',
        'Bits per composite prediction; lower is better. Every entry uses 64 query units.','',
        '| Policy | Single | Double | Null | Graded |','|---|---:|---:|---:|---:|']
    for arm in arms:
        lines.append('| '+arm+' | '+' | '.join(f'{summary["conditions"][k]["arms"][arm]["curve"]["64"]["native_loss"]:.6f}'
                                              for k in kinds)+' |')
    lines += ['', '`utility_mixture` is primary. `utility_closed` and `utility_open` use the same',
              'native objective and coverage with only the closed or flexible model driving selection.',
              '`utility_no_coverage` removes mandatory coverage. The four baseline policies reuse',
              'the original implementations. `inspector_spend` retains its zero-threshold behavior.','',
              '## Predeclared criteria and paired comparisons','', '| Criterion | Outcome |','|---|---|']
    for name in ('integrity','native_gain','robustness','hypothesis_added_value','useful_in_supplied_tasks'):
        lines.append(f'| {name} | {"PASS" if gates[name] else "FAIL"} |')
    lines += ['', 'Positive gain means baseline loss minus primary-policy loss. Paired 95% percentile',
              'bootstrap intervals resample 32 seed units 2,000 times (RNG 98012). Conditions',
              'are separate; intervals are exploratory and unadjusted for multiplicity.','',
              '| Condition | Baseline | Native gain | Paired interval |','|---|---|---:|---|']
    for kind in kinds:
        for arm in ('fixed','random'):
            g = summary['conditions'][kind]['gains'][arm]
            lines.append(f'| {kind} | {arm} | {g["mean"]:.6f} | [{g["lower"]:.6f}, {g["upper"]:.6f}] |')
    at = summary['attribution']
    lines += ['', 'Native gain requires at least .02 bit with positive lower bounds versus fixed and',
              'random in both single and double. Robustness permits at most .02 bit mean harm',
              'versus fixed in null and graded. Both criteria and integrity are needed for usefulness.','',
              f'Added value versus `utility_open`, averaging single and double within seed, is **{at["mean"]:.6f} bits**',
              f'with paired interval **[{at["lower"]:.6f}, {at["upper"]:.6f}]**. Its separate threshold is',
              '.005 bit with a positive lower bound. A useful acquisition policy can fail this',
              'attribution criterion; that would not justify crediting the closed hypothesis family.','',
              f'The mean gain over the flexible-only control is {summary["conditions"]["single"]["gains"]["utility_open"]["mean"]:.6f} bits on single faults',
              f'and {summary["conditions"]["double"]["gains"]["utility_open"]["mean"]:.6f} bits on double faults. Inspect these separately:',
              'the aggregate attribution result does not imply equal benefit in both conditions.',
              'No criterion requires the primary policy to outperform every ablation in every condition.','',
              '## Model weights and separate observer forecasts','',
              'These primary-policy diagnostics are distinct from native prediction scores.','',
              '| Condition | Closed model weight | Closed forecast loss | Flexible forecast loss | Averaged forecast loss |',
              '|---|---:|---:|---:|---:|---:|']
    for kind in kinds:
        end = summary['conditions'][kind]['arms']['utility_mixture']['curve']['64']
        lines.append(f'| {kind} | {end["closed_model_weight"]:.6f} | {end["mixture_loss"]:.6f} | '
                     f'{end["open_observer_loss"]:.6f} | {end["mixture_observer_loss"]:.6f} |')
    lines += ['', 'The inherited `mixture_loss` field in the machine-readable metrics is always the',
              'original closed-family forecast. `mixture_observer_loss` is the new model average.',
              'Neither supplies native predictions. Equal model priors and Beta(1,1) cell priors',
              'are supplied assumptions. The flexible model learns only selected post-change labels.','',
              '## Native learning curves','',
              '| Condition / policy | Tick 0 | Tick 8 | Tick 16 | Tick 32 | Tick 64 |',
              '|---|---:|---:|---:|---:|---:|']
    for kind in kinds:
        for arm in ('fixed','utility_open','utility_mixture','utility_no_coverage'):
            curve = summary['conditions'][kind]['arms'][arm]['curve']
            lines.append(f'| {kind} / {arm} | '+' | '.join(f'{curve[str(t)]["native_loss"]:.6f}'
                                                        for t in (0,8,16,32,64))+' |')
    diagnostic = {}
    lines += ['', '## Coverage and computation','',
              'The coverage variants reserve 28 of 64 slots and guarantee at least three',
              'observations per cell. Only remaining slots maximise the rounded utility score.',
              'The following minimum cell counts are post-run diagnostics, averaged across all',
              'worlds. Timing includes Python instrumentation and common companion bookkeeping;',
              'it is not a production latency benchmark.','',
              '| Policy | Minimum cell count | Choice seconds | Execution seconds |',
              '|---|---:|---:|---:|']
    for arm in arms:
        records = [c['arms'][arm] for c in cases]
        minima = [min(sum(e['cell']==cell for e in r['events']) for cell in range(8)) for r in records]
        diagnostic[arm] = dict(mean_minimum_cell_count=mean(minima),
                              mean_choice_seconds=mean(r['choice_seconds'] for r in records),
                              mean_execution_seconds=mean(r['execution_seconds'] for r in records))
        d = diagnostic[arm]
        lines.append(f'| {arm} | {d["mean_minimum_cell_count"]:.3f} | {d["mean_choice_seconds"]:.6f} | {d["mean_execution_seconds"]:.6f} |')
    lines += ['', '## Verification and limits','',
              'Nine fixtures passed before pilot seeds ran. They validate native lookahead against',
              'actual cloned updates, second-moment effects, model evidence and rejection, coverage,',
              'causal and held-out isolation, all-arm replay, corruption rejection and separate',
              'attribution gates. The independent auditor imports neither runner nor adapter.',
              'It reconstructs model evidence using cumulative likelihoods and Beta normalisers,',
              'utility using joint query/target outcome probabilities, and all metrics and gates.',
              'The unchanged native engine replays all 65,536 actual updates and checkpoints.',
              'The old zero-threshold information arm retains its 1e-11 ranking tolerance; new',
              'utility choices use the predeclared 12-decimal ranking and cell-ID tie-break.',
              'The saved artifact is counted and hash-checked in separate processes.','',
              'This is a myopic one-step objective with known native smoothing/decay, fixed raw',
              'representation and a supplied change boundary. It includes no structural reviews,',
              'steering, hypothesis discovery or task-dependent query costs. Four paired conditions',
              'are one task family. Any broader claim needs untouched confirmation seeds and a',
              'second task family; multi-review integration and production compute costs remain open.',
              'No native promotion follows automatically, and the previous negative pilot is retained.','',
              '## Reproduction','', 'Run from the repository root with a fresh output directory:','', '```sh',
              "python3 -m unittest discover -s butterfly -p 'test_native_utility.py' -v",
              'python3 butterfly/run_native_utility.py --out /tmp/native-utility-replay --freeze',
              'python3 butterfly/run_native_utility.py --out /tmp/native-utility-replay',
              'python3 butterfly/audit_native_utility.py --out /tmp/native-utility-replay',
              'python3 butterfly/report_native_utility.py --out /tmp/native-utility-replay','```','',
              'The runner refuses to overwrite a started attempt. Timings vary on replay.','']
    (out/'findings.md').write_text('\n'.join(lines))
    (out/'descriptive.json').write_text(json.dumps(diagnostic,sort_keys=True,indent=2)+'\n')
    paths = [Path(__file__).resolve(),out/'audit.json',out/'findings.md',out/'descriptive.json']
    hashes = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p):
              hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    (out/'report_hashes.json').write_text(json.dumps(hashes,sort_keys=True,indent=2)+'\n')
    print(f'Wrote {out / "findings.md"}')


if __name__=='__main__':
    main()
