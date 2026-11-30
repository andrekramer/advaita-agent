"""Optional binary-hypothesis inspection. Never invokes native learning or commands."""
import copy
import hashlib
import json
import math

from .direction_strength import DirectionStrengthLearner
from .state import EvidenceLedger, canonical, fingerprint

EPS = 1e-12


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{name} must be a nonempty string')
    return value


def _integer(value, name, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f'{name} must be an integer >= {minimum}')
    return value


def _number(value, name, minimum=0):
    if type(value) not in (int, float) or not math.isfinite(value) or value < minimum:
        raise ValueError(f'{name} must be finite and >= {minimum}')
    return value


def _normalise(logs):
    peak = max(logs)
    offset = peak + math.log(sum(math.exp(x-peak) for x in logs))
    return [x-offset for x in logs]


def _weights(logs):
    peak = max(logs)
    raw = [math.exp(x-peak) for x in logs]
    total = sum(raw)
    return [x/total for x in raw]


def _loss(p, outcome):
    return -math.log2(p if outcome else 1-p)


class ProposalInspector:
    """A sidecar bound to one DirectionStrengthLearner, valid until its next review.

    Callers supply hypotheses and obtain observations. Inspection/select/record
    never call observe, review, configure or any steering method on the learner.
    Checkpoints are for trusted local state and must be paired with native bytes.
    """

    SCHEMA = 'proposal-inspector-1'

    def __init__(self, learner, *, hypotheses, probes, history_ids, assumptions,
                 budget, through_tick, minimum_gain_bits=.01):
        if not isinstance(learner, DirectionStrengthLearner):
            raise TypeError('A DirectionStrengthLearner is required')
        _integer(budget, 'budget')
        _integer(through_tick, 'through_tick', learner.tick)
        _number(minimum_gain_bits, 'minimum_gain_bits')
        if not isinstance(assumptions, list) or not assumptions:
            raise ValueError('Explicit assumptions are required')
        for assumption in assumptions:
            _text(assumption, 'assumption')
        if not isinstance(probes, list) or not probes:
            raise ValueError('At least one probe is required')
        for p in probes:
            if not isinstance(p, dict) or set(p) != {'id', 'question', 'channel', 'x', 'action', 'cost'}:
                raise ValueError('Invalid probe fields')
            _text(p['id'], 'probe id')
            _text(p['question'], 'question')
            _integer(p['cost'], 'cost', 1)
            # The existing public cell inspector validates the native address.
            learner.inspect_cell(p['channel'], p['x'], p['action'])
        probe_ids = [p['id'] for p in probes]
        if len(set(probe_ids)) != len(probe_ids):
            raise ValueError('Duplicate probe id')
        if not isinstance(hypotheses, list) or len(hypotheses) < 2:
            raise ValueError('At least two explicit hypotheses are required')
        for h in hypotheses:
            if not isinstance(h, dict) or set(h) != {'id', 'explanation', 'prior', 'probabilities'}:
                raise ValueError('Invalid hypothesis fields')
            _text(h['id'], 'hypothesis id')
            _text(h['explanation'], 'explanation')
            if _number(h['prior'], 'prior') == 0:
                raise ValueError('Priors must be positive')
            if not isinstance(h['probabilities'], dict) or set(h['probabilities']) != set(probe_ids):
                raise ValueError('Each hypothesis must forecast every probe')
            for value in h['probabilities'].values():
                if not EPS <= _number(value, 'probability') <= 1-EPS:
                    raise ValueError('Probabilities must lie in [1e-12, 1-1e-12]')
        if len({h['id'] for h in hypotheses}) != len(hypotheses):
            raise ValueError('Duplicate hypothesis id')
        if not isinstance(history_ids, list):
            raise ValueError('history_ids must be a list of evidence identities')
        ledger = EvidenceLedger()
        ledger.add_main(history_ids)
        self._learner = learner
        self._state = copy.deepcopy(dict(
            probes=sorted(probes, key=lambda p: p['id']),
            hypotheses=sorted(hypotheses, key=lambda h: h['id']),
            assumptions=assumptions, budget=budget, spent=0, through_tick=through_tick,
            minimum_gain_bits=minimum_gain_bits, created_at=learner.tick,
            requests={}, pending=None, assessments={}, evidence=ledger.state(), closed_reason=None))
        self._state['log_weights'] = _normalise([math.log(h['prior']) for h in self._state['hypotheses']])
        cells, review = self._native()
        self._state['bindings'] = {key: value['binding'] for key, value in cells.items()}
        self._state['dependency'] = self._fingerprint(cells)
        self._state['review_index'] = review
        self._state['native_anchor_sha256'] = self._native_hash()

    def _native_hash(self):
        return hashlib.sha256(self._learner.checkpoint().encode()).hexdigest()

    def _native(self):
        cells = {p['id']: self._learner.inspect_cell(p['channel'], p['x'], p['action'])
                 for p in self._state['probes']}
        review = self._learner.inspect()['last_review']
        return cells, None if review is None else review['index']

    @staticmethod
    def _fingerprint(cells):
        return fingerprint([dict(name=key, domain=value['poles'], meaning=value['binding'])
                            for key, value in cells.items()])

    def _status(self, cells, review):
        s = self._state
        if s['closed_reason'] is not None:
            return 'closed'
        if self._learner.tick < s['created_at']:
            return 'clock_rewound'
        if self._fingerprint(cells) != s['dependency']:
            return 'meaning_changed'
        if review != s['review_index']:
            return 'review_boundary'
        if self._learner.tick > s['through_tick']:
            return 'expired'
        return 'ready'

    def _probabilities(self, probe_id):
        return [h['probabilities'][probe_id] for h in self._state['hypotheses']]

    def _mixture(self, logs, probe_id):
        return sum(w*p for w, p in zip(_weights(logs), self._probabilities(probe_id)))

    def _pairs(self, probabilities):
        ids = [h['id'] for h in self._state['hypotheses']]
        return [dict(hypotheses=[ids[i], ids[j]], difference=probabilities[i]-probabilities[j])
                for i in range(len(ids)) for j in range(i+1, len(ids))]

    def inspect(self):
        """Detached diagnostics; native and companion checkpoints stay unchanged."""
        s = self._state
        cells, review = self._native()
        status = self._status(cells, review)
        reserved = 0 if s['pending'] is None else s['requests'][s['pending']]['cost']
        remaining = s['budget']-s['spent']-reserved
        weights = _weights(s['log_weights'])
        forecasts = []
        for probe in s['probes']:
            probabilities = self._probabilities(probe['id'])
            mixture = self._mixture(s['log_weights'], probe['id'])
            gain = max(0., sum(w*(p*math.log2(p/mixture)+(1-p)*math.log2((1-p)/(1-mixture)))
                               for w, p in zip(weights, probabilities)))
            forecasts.append(dict(probe=probe, native=cells[probe['id']],
                                  candidate_distributions=[[1-p, p] for p in probabilities],
                                  pairwise_probability_differences=self._pairs(probabilities),
                                  mixture_distribution=[1-mixture, mixture], expected_information_bits=gain,
                                  information_per_cost=gain/probe['cost'], affordable=probe['cost'] <= remaining))
        eligible = [f for f in forecasts if f['affordable'] and
                    f['expected_information_bits'] > s['minimum_gain_bits']]
        proposal = None
        if status == 'ready' and s['pending'] is None and eligible:
            chosen = min(eligible, key=lambda f: (-f['information_per_cost'], f['probe']['id']))
            proposal = dict(probe_id=chosen['probe']['id'], cost=chosen['probe']['cost'],
                            expected_information_bits=chosen['expected_information_bits'],
                            objective='full_hypothesis_information_per_cost')
        abstention = (None if proposal is not None else status if status != 'ready' else
                      'pending_request' if s['pending'] is not None else
                      'insufficient_budget' if not any(f['affordable'] for f in forecasts) else
                      'insufficient_expected_information')
        return copy.deepcopy(dict(schema=self.SCHEMA, tick=self._learner.tick, status=status,
                                  closed_reason=s['closed_reason'], dependency=s['dependency'],
                                  hypotheses=[dict(h, posterior_weight=w) for h, w in zip(s['hypotheses'], weights)],
                                  assumptions=s['assumptions'], evidence=s['evidence'], forecasts=forecasts,
                                  budget=dict(total=s['budget'], spent=s['spent'], reserved=reserved, remaining=remaining),
                                  pending=None if s['pending'] is None else s['requests'][s['pending']], proposal=proposal,
                                  abstention_reason=abstention,
                                  native_forecast_timing='current state, before any next-tick decay'))

    def select(self, request_id, *, reason, probe_id=None):
        """Reserve a caller-selected observation; no environment action is performed."""
        _text(request_id, 'request_id')
        _text(reason, 'reason')
        if request_id in self._state['requests']:
            raise ValueError('Request identity already used')
        view = self.inspect()
        if view['status'] != 'ready' or self._state['pending'] is not None:
            raise ValueError('Selection needs a live binding and no pending request')
        if probe_id is None:
            if view['proposal'] is None:
                raise ValueError('Inspector abstained')
            probe_id = view['proposal']['probe_id']
        chosen = next((f for f in view['forecasts'] if f['probe']['id'] == probe_id), None)
        if chosen is None or not chosen['affordable']:
            raise ValueError('Unknown or unaffordable probe')
        event = dict(request_id=request_id, probe_id=probe_id, reason=reason, status='pending',
                     selected_at=view['tick'], cost=chosen['probe']['cost'], dependency=view['dependency'],
                     before_log_weights=self._state['log_weights'],
                     probabilities=self._probabilities(probe_id),
                     mixture_probability=chosen['mixture_distribution'][1],
                     native_snapshot_probability=chosen['native']['probability'],
                     expected_information_bits=chosen['expected_information_bits'],
                     history_ids=self._state['evidence']['main'])
        self._state['requests'][request_id] = copy.deepcopy(event)
        self._state['pending'] = request_id
        return copy.deepcopy(event)

    def record(self, request_id, *, outcome_id, outcome):
        """Score once, charge delivered cost, and update only a live sidecar binding."""
        if type(outcome) is not int or outcome not in (0, 1):
            raise ValueError('Outcome must be integer 0 or 1')
        if self._state['pending'] != request_id or request_id is None:
            raise ValueError('No such pending request')
        state = copy.deepcopy(self._state)
        event = state['requests'][request_id]
        ledger = EvidenceLedger.from_state(state['evidence'])
        ledger.add_main([outcome_id])
        cells, review = self._native()
        status = self._status(cells, review)
        before = event['before_log_weights']
        proposed = _normalise([w+math.log(p if outcome else 1-p) for w, p in zip(before, event['probabilities'])])
        after = proposed if status == 'ready' else before.copy()
        kl = sum(w*(b-a)/math.log(2) for w, a, b in zip(_weights(after), before, after))
        likelihoods = [p if outcome else 1-p for p in event['probabilities']]
        pairs = self._pairs(likelihoods)
        index = 0
        for i, a in enumerate(likelihoods):
            for b in likelihoods[i+1:]:
                pairs[index].update(ratio=(a-b)/(a+b), log_likelihood_gain_bits=math.log2(a/b))
                index += 1
        event.update(status='recorded' if status == 'ready' else 'discarded', binding_status=status,
                     recorded_at=self._learner.tick, outcome_id=outcome_id, outcome=outcome,
                     used_for_update=status == 'ready', after_log_weights=after,
                     candidate_logloss_bits=[_loss(p, outcome) for p in event['probabilities']],
                     pairwise_observed_comparisons=pairs,
                     mixture_logloss_bits=_loss(event['mixture_probability'], outcome),
                     native_snapshot_logloss_bits=_loss(event['native_snapshot_probability'], outcome),
                     posterior_kl_bits=max(0., kl))
        state['spent'] += event['cost']
        state['pending'] = None
        state['log_weights'] = after
        state['evidence'] = ledger.state()
        self._state = state
        return copy.deepcopy(event)

    def cancel(self, request_id, *, cost_incurred, reason):
        _text(reason, 'reason')
        if type(cost_incurred) is not bool:
            raise ValueError('Specify whether probe cost was incurred')
        if self._state['pending'] != request_id or request_id is None:
            raise ValueError('No such pending request')
        event = self._state['requests'][request_id]
        event.update(status='cancelled', reason_cancelled=reason, cost_incurred=cost_incurred,
                     cancelled_at=self._learner.tick)
        self._state['spent'] += event['cost'] if cost_incurred else 0
        self._state['pending'] = None
        return copy.deepcopy(event)

    def assess(self, request_id, *, task, observations):
        """Record held-out before/after predictive gain, without posterior updating."""
        _text(task, 'task')
        view = self.inspect()
        event = self._state['requests'].get(request_id)
        if view['status'] != 'ready' or event is None or not event.get('used_for_update'):
            raise ValueError('Assessment needs a recorded update under a live binding')
        if request_id in self._state['assessments']:
            raise ValueError('This update already has an assessment')
        if not isinstance(observations, list) or not observations:
            raise ValueError('Held-out observations are required')
        probe_ids = {p['id'] for p in self._state['probes']}
        for row in observations:
            if not isinstance(row, dict) or set(row) != {'id', 'probe_id', 'outcome'}:
                raise ValueError('Invalid assessment observation')
            if row['probe_id'] not in probe_ids or type(row['outcome']) is not int or row['outcome'] not in (0, 1):
                raise ValueError('Invalid assessment probe or outcome')
        ledger = EvidenceLedger.from_state(self._state['evidence'])
        ids = [r['id'] for r in observations]
        ledger.validate_selection(ids, f'proposal-assessment/{request_id}')
        if set(ids) & ledger.selection:
            raise ValueError('Assessment evidence was already used')
        ledger.select(ids, f'proposal-assessment/{request_id}')
        scores = []
        for row in observations:
            before = self._mixture(event['before_log_weights'], row['probe_id'])
            after = self._mixture(event['after_log_weights'], row['probe_id'])
            scores.append(dict(row, before_probability=before, after_probability=after,
                               before_loss_bits=_loss(before, row['outcome']),
                               after_loss_bits=_loss(after, row['outcome'])))
        n = len(scores)
        old = sum(r['before_loss_bits'] for r in scores)/n
        new = sum(r['after_loss_bits'] for r in scores)/n
        result = dict(request_id=request_id, task=task, assessed_at=self._learner.tick,
                      observations=scores, before_loss_bits=old, after_loss_bits=new,
                      predictive_gain_bits=old-new, updates_posterior=False)
        self._state['assessments'][request_id] = result
        self._state['evidence'] = ledger.state()
        return copy.deepcopy(result)

    def close(self, reason):
        self._state['closed_reason'] = _text(reason, 'reason')

    def checkpoint(self):
        return canonical(dict(schema=self.SCHEMA, native_sha256=self._native_hash(), state=self._state))

    @classmethod
    def restore(cls, learner, serialized):
        """Restore trusted companion data against its exact paired native checkpoint."""
        if not isinstance(learner, DirectionStrengthLearner):
            raise TypeError('A DirectionStrengthLearner is required')
        value = json.loads(serialized)
        if value.get('schema') != cls.SCHEMA:
            raise ValueError('Unsupported proposal inspector checkpoint')
        if value['native_sha256'] != hashlib.sha256(learner.checkpoint().encode()).hexdigest():
            raise ValueError('Companion and native checkpoints do not match')
        result = cls.__new__(cls)
        result._learner = learner
        result._state = value['state']
        EvidenceLedger.from_state(result._state['evidence'])
        return result
