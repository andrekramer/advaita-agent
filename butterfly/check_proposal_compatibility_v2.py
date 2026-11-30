"""Repeat the frozen compatibility check with verified, buffered artifact writes."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

import check_proposal_compatibility as original

ROOT = original.ROOT
OUT = ROOT/'butterfly/results/proposal-inspector-v2'


def source_hashes():
    result = original.source_hashes()
    for name in ('butterfly/check_proposal_compatibility_v2.py',
                 'butterfly/proposal_recording_correction.md'):
        result[name] = hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    out = args.out
    unchanged = original.old_native_unchanged()
    if args.freeze:
        out.mkdir(parents=True, exist_ok=True)
        if any(out.iterdir()):
            raise SystemExit('Use a fresh verification directory.')
        original.dump(out/'manifest.json', dict(date='2026-11-30', sources=source_hashes(),
            saved_seed=1900, histories=['repeated','forms','rare'], schedules=original.SCHEDULES,
            frozen_native_files=unchanged,
            correction='Buffered artifact publication and decompressed record-count verification.'))
        print('Corrected recording sources frozen.')
        return
    frozen = json.loads((out/'manifest.json').read_text())
    assert frozen['sources'] == source_hashes()
    if (out/'cases.jsonl.gz').exists() or (out/'verification.json').exists():
        raise SystemExit('Refusing to overwrite a previous verification attempt.')
    worlds = [w for w in json.loads((ROOT/'results/memory-lifecycle-v1/worlds.json').read_text())
              if w['seed'] == 1900]
    assert len(worlds) == 3
    cases = []
    for world in worlds:
        _, acquired = original.saved.legacy_run(world, 1900, True)
        for schedule in original.SCHEDULES:
            result = original.run_pair(world, acquired, schedule)
            cases.append(result)
            print(f'Exact compatibility: {world["branch"]}, {schedule} ({len(cases)}/9)', flush=True)
    assert len(cases) == 9 and all(len(c['segments']) == 32 for c in cases)
    # Keep no output descriptor open during the long replay. Publish complete bytes,
    # then check the actual pathname contents before certifying the run.
    payload = ''.join(json.dumps(c, sort_keys=True)+'\n' for c in cases).encode()
    compressed = gzip.compress(payload, mtime=0)
    (out/'cases.jsonl.gz').write_bytes(compressed)
    saved = (out/'cases.jsonl.gz').read_bytes()
    assert saved == compressed and gzip.decompress(saved) == payload
    recovered = [json.loads(line) for line in gzip.decompress(saved).splitlines()]
    assert len(recovered) == 9 and recovered == cases
    counts, closures = Counter(), Counter()
    for case in recovered:
        counts.update(case['counts'])
        closures.update(case['binding_closures'])
        states = [s['state'] for s in case['segments']]
        assert all(s['pending'] is None for s in states)
        assert sum(s['spent'] for s in states) == case['counts']['recorded_results']
        assert sum(len(s['assessments']) for s in states) == case['counts']['assessments']
    assert frozen['sources'] == source_hashes()
    result = dict(passed=True, trajectories=9, saved_case_records=len(recovered),
        saved_companion_segments=sum(len(c['segments']) for c in recovered),
        compressed_bytes=len(saved), counts=dict(counts), binding_closures=dict(closures),
        frozen_native_files=unchanged, new_task_labels=0,
        cell_command_opens=sum(c['cell_opens'] for c in recovered),
        channel_commands=sum(c['channel_commands'] for c in recovered),
        scope='Exact non-interference under supplied schedules; no policy usefulness claim.')
    original.dump(out/'verification.json', result)
    original.dump(out/'artifact_hashes.json', {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (out/'manifest.json', out/'cases.jsonl.gz', out/'verification.json')})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
