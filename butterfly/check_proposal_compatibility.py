"""Engineering compatibility on saved labels; no new active-policy usefulness claim."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'experiments')]
from advaita.direction_strength import DirectionStrengthLearner
from advaita.proposals import ProposalInspector
from advaita.structural import StructuralLearner
import memory_lifecycle as saved

OUT = ROOT/'butterfly/results/proposal-inspector-v1'
SCHEDULES = ('ordinary', 'cell', 'channel')


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def companion(learner, row):
    return ProposalInspector(learner,
        hypotheses=[dict(id='low', explanation='Supplied low-pole alternative', prior=1.,
                         probabilities={'composite':.2, 'local':.2}),
                    dict(id='high', explanation='Supplied high-pole alternative', prior=1.,
                         probabilities={'composite':.8, 'local':.8})],
        probes=[dict(id='composite', question='Inspect composite outcome', channel=2, x=row['x'], action=row['a'], cost=1),
                dict(id='local', question='Inspect local outcome', channel=0, x=row['x'], action=row['a'], cost=1)],
        history_ids=[], assumptions=['Engineering fixture: supplied stationary binary alternatives.',
                                    'Probes reuse matching saved observations; no usefulness claim.'],
        budget=3, through_tick=learner.tick+64)


def commands(learner, schedule, tick, row):
    if schedule == 'cell' and tick in (256,768,1280,1792):
        learner.open_cell(0,row['x'],row['a'],budget=None,through_tick=tick+96,reason='compatibility cell fixture')
    if schedule == 'channel':
        if tick in (256,1024):
            learner.configure(lock=[0],plastic=[2],reason='compatibility protection fixture',source='replay')
        elif tick in (512,1280):
            learner.configure(lock=[],plastic=[],reason='compatibility release fixture',source='replay')


def run_pair(world, acquired, schedule):
    core = StructuralLearner.restore(acquired)
    plain, observed = DirectionStrengthLearner(core), DirectionStrengthLearner(core)
    side = None
    selected_context = None
    unassessed = None
    segments = []
    counts = Counter()
    closures = Counter()
    prediction_hash = hashlib.sha256()
    review_hash = hashlib.sha256()
    for tick,row in enumerate(world['main'],1):
        if side is None:
            side = companion(observed,row)
            selected_context = (list(row['x']),row['a'])
        matches = (row['x'],row['a']) == selected_context
        pending = None
        assess = False
        view = side.inspect()
        counts['inspections'] += 1
        if view['status'] == 'ready' and matches:
            if unassessed is not None:
                assess = True
            elif view['proposal'] is not None:
                pending = f'request/{tick}'
                side.select(pending, reason='Matching saved input, before its label')
                counts['selections'] += 1
        # Exact native bytes before the next update also detect inspection mutations.
        assert plain.checkpoint() == observed.checkpoint()
        counts['checkpoint_equalities'] += 1
        if tick in (1,257,641,1025,1537,2048):
            native_bytes, side_bytes = observed.checkpoint(), side.checkpoint()
            observed = DirectionStrengthLearner.restore(native_bytes)
            side = ProposalInspector.restore(observed,side_bytes)
            assert observed.checkpoint() == native_bytes
            assert side.checkpoint() == side_bytes
            plain = DirectionStrengthLearner.restore(plain.checkpoint())
            counts['paired_restores'] += 1
            counts['pending_restores'] += int(pending is not None)
        a,b = plain.observe(tick,row),observed.observe(tick,row)
        assert a == b
        counts['observations'] += 1
        prediction_hash.update(json.dumps(a,separators=(',',':')).encode())
        if pending:
            event = side.record(pending,outcome_id=f'saved/{tick}/composite',outcome=row['y'])
            counts['recorded_results'] += 1
            counts['posterior_updates'] += int(event['used_for_update'])
            unassessed = pending if event['used_for_update'] else None
        if assess:
            if side.inspect()['status'] == 'ready':
                side.assess(unassessed,task='Later matching saved composite output', observations=[
                    dict(id=f'saved/{tick}/assessment',probe_id='composite',outcome=row['y'])])
                counts['assessments'] += 1
            unassessed = None
        # Deliberately edit a detached packet; the native and sidecar must not follow.
        packet = side.inspect()
        packet['forecasts'][0]['native']['fast']['strength'] = -999
        packet['hypotheses'][0]['probabilities']['composite'] = .123
        counts['inspections'] += 1
        assert plain.checkpoint() == observed.checkpoint()
        counts['checkpoint_equalities'] += 1
        if str(tick) in world['selection']:
            batch = world['selection'][str(tick)]
            first,second = plain.review(tick,batch),observed.review(tick,batch)
            assert first == second
            counts['reviews'] += 1
            review_hash.update(json.dumps(first,sort_keys=True,separators=(',',':')).encode())
            status = side.inspect()['status']
            assert status != 'ready'
            assert side.inspect()['proposal'] is None
            closures[status] += 1
            commands(plain,schedule,tick,row)
            commands(observed,schedule,tick,row)
            assert plain.checkpoint() == observed.checkpoint()
            counts['checkpoint_equalities'] += 1
            segments.append(json.loads(side.checkpoint()))
            side,unassessed = None,None
    assert counts['observations'] == 2048 and counts['reviews'] == 32
    assert counts['posterior_updates'] > 0 and counts['assessments'] > 0
    final = plain.checkpoint()
    assert final == observed.checkpoint()
    return dict(seed=world['seed'],history=world['branch'],schedule=schedule,counts=dict(counts),
                binding_closures=dict(closures),native_final_sha256=digest(final),
                prediction_sha256=prediction_hash.hexdigest(),review_sha256=review_hash.hexdigest(),
                cell_opens=sum(e['kind']=='open' for e in plain.cell_events),
                channel_commands=len(plain.inspect()['commands']),segments=segments)


def source_hashes():
    paths = list((ROOT/'advaita').glob('*.py'))
    paths += [ROOT/p for p in ('checks/test_proposals.py','butterfly/check_proposal_compatibility.py',
                               'butterfly/proposal_adapter_plan.md','docs/proposal-inspector.md',
                               'results/memory-lifecycle-v1/worlds.json')]
    # Reused acquisition imports: capture the implementation used in this check.
    paths += list((ROOT/'experiments').glob('*.py'))
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


def old_native_unchanged():
    manifest = json.loads((ROOT/'results/cell-duration-confirmation-v1/manifest.json').read_text())
    relevant = {name:h for name,h in manifest.items() if name.startswith('advaita/')}
    for name,h in relevant.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == h, name
    return len(relevant)


def dump(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=OUT)
    parser.add_argument('--freeze',action='store_true')
    args = parser.parse_args()
    out = args.out
    unchanged = old_native_unchanged()
    if args.freeze:
        out.mkdir(parents=True,exist_ok=True)
        if any(out.iterdir()):
            raise SystemExit('Use a fresh verification directory.')
        dump(out/'manifest.json',dict(date='2026-11-30',sources=source_hashes(),saved_seed=1900,
                                      histories=['repeated','forms','rare'],schedules=SCHEDULES,
                                      frozen_native_files=unchanged))
        print('Compatibility sources and saved inputs frozen.')
        return
    frozen = json.loads((out/'manifest.json').read_text())
    assert frozen['sources'] == source_hashes()
    if (out/'cases.jsonl.gz').exists():
        raise SystemExit('Refusing to overwrite a previous verification attempt.')
    worlds = [w for w in json.loads((ROOT/'results/memory-lifecycle-v1/worlds.json').read_text()) if w['seed']==1900]
    assert len(worlds)==3
    cases = []
    with (out/'cases.jsonl.gz').open('xb') as raw:
        with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as stream:
            for world in worlds:
                _, acquired = saved.legacy_run(world,1900,True)
                for schedule in SCHEDULES:
                    result = run_pair(world,acquired,schedule)
                    cases.append(result)
                    stream.write((json.dumps(result,sort_keys=True)+'\n').encode())
                    print(f'Exact compatibility: {world["branch"]}, {schedule} ({len(cases)}/9)',flush=True)
    counts = Counter()
    closures = Counter()
    for c in cases:
        counts.update(c['counts'])
        closures.update(c['binding_closures'])
    assert frozen['sources'] == source_hashes()
    result = dict(passed=True,trajectories=9,counts=dict(counts),binding_closures=dict(closures),
                  frozen_native_files=unchanged,new_task_labels=0,
                  cell_command_opens=sum(c['cell_opens'] for c in cases),
                  channel_commands=sum(c['channel_commands'] for c in cases),
                  scope='Exact non-interference under supplied schedules; no policy usefulness claim.')
    dump(out/'verification.json',result)
    dump(out/'artifact_hashes.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                                    for p in (out/'manifest.json',out/'cases.jsonl.gz',out/'verification.json')})
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
