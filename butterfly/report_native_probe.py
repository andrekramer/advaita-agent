"""Post-run descriptive report from hash-verified native probe artifacts."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'butterfly/results/native-probe-v1')
    out = parser.parse_args().out
    manifest = json.loads((out/'manifest.json').read_text())
    for name,expected in manifest['sources'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name
    for name,expected in json.loads((out/'artifact_hashes.json').read_text()).items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==expected,name
    audit = json.loads((out/'audit.json').read_text())
    assert audit['passed'] and audit['worlds']==96 and audit['trajectories']==576
    summary = json.loads((out/'summary.json').read_text())
    assert all(audit['gates'][k]==v for k,v in summary['gates'].items())
    cases = [json.loads(line) for line in gzip.decompress((out/'cases.jsonl.gz').read_bytes()).splitlines()]
    assert len(cases)==96
    arms = manifest['arms']
    useful = audit['gates']['useful_in_supplied_task']
    lines = ['# Native observation selection: first usefulness pilot', '',
        '30 November 2026 · Prospective protocol, frozen sources and independently reconstructed outcomes.', '',
        ('**The primary inspector policy met the bounded native usefulness criteria.**' if useful else
         '**The primary inspector policy did not meet the bounded native usefulness criteria.**'), '',
        'This tests whether selecting observations helps native prediction. Companion hypothesis',
        'confidence and mixture predictions are scored separately and never replace native outputs.', '',
        '## Design and evidence', '',
        'Thirty-two paired seed units each supply single-fault, two-fault and no-change conditions:',
        '96 worlds and 576 policy trajectories. Each begins with the same 128 acquisition rows',
        'within its seed, then receives 64 elapsed ticks and at most 64 new observations.',
        'The common held-out target has 256 fresh labels at each of eight composite contexts.',
        'Queries cost one unit; passive has zero cost and is a reference, not a matched-count arm.', '',
        'The native raw composite representation and nine candidate hypotheses are supplied.',
        'No native code or default changed. There are no structural reviews during this short',
        'fixed-meaning episode. The two-fault condition deliberately omits the truth from the',
        'candidate family. Only the selected context outcome enters either learner.', '',
        'See the [protocol](../../native_probe_protocol.md), [source manifest](manifest.json),',
        '[case records](cases.jsonl.gz), [summary](summary.json), and [independent audit](audit.json).', '',
        '## Native and companion predictions at tick 64', '',
        'All losses are mean held-out bits per composite prediction; lower is better.',
        'Queries are actual mean usage. Conditions share seed units and are analysed separately.', '']
    for kind in manifest['kinds']:
        data = summary['conditions'][kind]
        lines += [f'### {kind}', '', '| Policy | Native loss | Companion loss | Queries |',
                  '|---|---:|---:|---:|']
        for arm in arms:
            end = data['arms'][arm]['curve']['64']
            lines.append(f'| {arm} | {end["native_loss"]:.6f} | {end["mixture_loss"]:.6f} | {end["spent"]:.2f} |')
        lines += ['']
    lines += ['## Predeclared decision', '', '| Gate | Outcome |', '|---|---|']
    for name in ('integrity','native_superiority','native_economy','robustness','useful_in_supplied_task'):
        lines.append(f'| {name} | {"PASS" if audit["gates"][name] else "FAIL"} |')
    lines += ['', 'Single-fault native gain is baseline loss minus inspector loss, so positive favors',
              'the primary inspector. Intervals are paired 95% bootstrap intervals over the 32 seed',
              'units (2,000 resamples). They are exploratory and unadjusted for multiplicity.', '',
              '| Baseline | Inspector gain (bits) | Paired interval |', '|---|---:|---|']
    for arm,gain in summary['conditions']['single']['inspector_native_gains'].items():
        lines.append(f'| {arm} | {gain["mean"]:.6f} | [{gain["lower"]:.6f}, {gain["upper"]:.6f}] |')
    lines += ['', 'The superiority gate requires at least .02 bit gain with positive lower bounds versus',
              'both fixed and random. The alternative economy gate requires at most 48 queries,',
              'no more than .01 bit loss versus fixed, and at least .02 bit gain over passive with',
              'a positive lower bound. Robustness permits at most .02 bit mean harm versus fixed',
              'in each of double and null. A diagnostic arm cannot rescue a failed primary policy.', '',
              '## Learning curves and post-run diagnostics', '',
              'Single-fault native losses at common elapsed ticks (budgets have the same ceiling):', '',
              '| Policy | Tick 0 | Tick 8 | Tick 16 | Tick 32 | Tick 64 |',
              '|---|---:|---:|---:|---:|---:|']
    for arm in arms:
        curve = summary['conditions']['single']['arms'][arm]['curve']
        lines.append('| '+arm+' | '+' | '.join(f'{curve[str(t)]["native_loss"]:.6f}' for t in (0,8,16,32,64))+' |')
    diagnostics = {}
    lines += ['', 'The following fault-query counts use scorer-only truth after execution. They are',
              'descriptive diagnostics, not inputs to policies or additional success gates.', '',
              '| Policy | Queries at faulty cell | Maximum candidate posterior |', '|---|---:|---:|']
    selected = [c for c in cases if c['world']['kind']=='single']
    for arm in arms:
        count = mean(sum(e['cell'] in c['world']['faults'] for e in c['arms'][arm]['events']) for c in selected)
        confidence = mean(c['arms'][arm]['metrics']['64']['max_posterior'] for c in selected)
        tiny = mean(sum(e['cell'] is not None and e['expected_information']<1e-11
                        for e in c['arms'][arm]['events']) for c in selected)
        diagnostics[arm] = dict(mean_fault_queries=count,mean_max_posterior=confidence,
                               mean_queries_below_1e_11_bits=tiny)
        lines.append(f'| {arm} | {count:.3f} | {confidence:.6f} |')
    lines += ['', 'The inspector optimises uncertainty over explanations. Native probability estimates',
              'retain their own outcome evidence and require observations to change. Stopping after',
              'identification therefore need not provide enough evidence for native adaptation.',
              'The zero-threshold spend arm separates that stopping rule from the default policy;',
              'native uncertainty is a candidate-free adaptive control.', '',
              f'On single faults, the spend-all arm takes {diagnostics["inspector_spend"]["mean_queries_below_1e_11_bits"]:.3f} queries on average',
              'with expected information below 1e-11 bit. It deliberately keeps collecting after',
              'near-certainty. The independent policy check cannot distinguish rankings below that',
              'numerical tolerance, although native replay of the recorded choices is exact.',
              'This diagnostic is not a validated stopping or robustness policy.', '',
              '## Computation and verification', '',
              'Mean per-trajectory timings across all worlds are descriptive seconds on this run.',
              'Execution includes shared companion bookkeeping, checkpoint serialization and Python',
              'instrumentation; choice timing excludes that shared work. These are not production',
              'latency measurements. A context information score costs more than a native entropy score.', '',
              '| Policy | Choice seconds | Execution seconds | Context scores |', '|---|---:|---:|---:|']
    for arm in arms:
        records = [c['arms'][arm] for c in cases]
        lines.append(f'| {arm} | {mean(r["choice_seconds"] for r in records):.6f} | '
                     f'{mean(r["execution_seconds"] for r in records):.6f} | {mean(r["context_scores"] for r in records):.0f} |')
    lines += ['', 'Nine contract fixtures passed before pilot seeds ran. The independent auditor imports',
              'neither runner nor adapter: it reconstructs world tables, cumulative likelihoods,',
              'information through entropy differences, policy optimality, costs, metrics and gates.',
              'It reuses the frozen native engine to replay all 36,864 choices and native checkpoints.',
              'Information ties are accepted within 1e-11 bit across the independent entropy and KL',
              'calculations; the recorded tie choice is replayed exactly for native-state checks.', '',
              'The complete compressed artifact is read back and counted. Sources and artifact hashes',
              'are checked again by the auditor and this reporter. Held-out labels never update',
              'either learner. No seed is excluded or replaced, and failed gates are retained.', '',
              '## Limits and next decision', '',
              ('This supports optional observation selection only in the supplied task under these criteria.' if useful else
               'This result does not support adopting the default inspector as a useful native observation policy.'),
              'It does not negate the engineering compatibility result. Supplied representation,',
              'known .1/.9 noise, supplied candidates, eight equally weighted cells, one short',
              'episode and no structural reviews restrict the claim. The two-fault stress condition',
              'is only one form of misspecification. This is an exploratory pilot, not confirmation.', '',
              'Any follow-up should retain fixed, random and native-uncertainty controls and target',
              'downstream native prediction, including the evidence needed after identification.',
              'Freeze a new policy and protocol before new outcomes; do not retune this result.',
              'Confirmation on unseen seeds and a second task family remains separate work.', '',
              '## Reproduction', '', 'From the repository root, using a fresh output directory:', '', '```sh',
              "python3 -m unittest discover -s butterfly -p 'test_native_probe.py' -v",
              'python3 butterfly/run_native_probe.py --out /tmp/native-probe-replay --freeze',
              'python3 butterfly/run_native_probe.py --out /tmp/native-probe-replay',
              'python3 butterfly/audit_native_probe.py --out /tmp/native-probe-replay',
              'python3 butterfly/report_native_probe.py --out /tmp/native-probe-replay', '```', '',
              'The runner refuses to overwrite a started attempt. Timings vary across replays.', '']
    (out/'findings.md').write_text('\n'.join(lines))
    (out/'descriptive.json').write_text(json.dumps(diagnostics,sort_keys=True,indent=2)+'\n')
    (out/'report_hashes.json').write_text(json.dumps({
        str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (Path(__file__).resolve(),out/'audit.json',out/'findings.md',out/'descriptive.json')
    } if out.is_relative_to(ROOT) else {
        p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (Path(__file__).resolve(),out/'audit.json',out/'findings.md',out/'descriptive.json')
    },sort_keys=True,indent=2)+'\n')
    print(f'Wrote {out / "findings.md"}')


if __name__ == '__main__':
    main()
