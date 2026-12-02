"""Evaluator-only scoring, including the predeclared recovery definition."""
import math
import statistics


def wrong_cause(b,state):
    if state=="U":
        return max(b[1:])>=.9
    return b[2 if state=="W" else 1]>=.9


def accuracy(b,state):
    if state=="U":
        return None
    w,s=b[1:]
    return .5 if abs(w-s)<=1e-12 else float((s>w)==(state=="S"))


def score(rows,world,cost=.25,recovery=False):
    loss=expected=0.
    probes=wrong=streak=0
    recovered=None
    for offset,(trace,truth) in enumerate(zip(rows,world),1):
        p=trace["physical_forecast"]
        loss-=math.log2(p if truth["held_out"] else 1-p)
        q=.2 if truth["state"]=="W" else .8
        expected-=q*math.log2(p)+(1-q)*math.log2(1-p)
        probes+=trace["action"]=="calibration"
        wrong+=wrong_cause(trace["posterior"],truth["state"])
        true_index=("U","W","S").index(truth["state"])
        streak=streak+1 if trace["posterior"][true_index]>=.9 else 0
        if recovery and streak>=3 and recovered is None:
            recovered=offset
    last=rows[-1]["posterior"]
    state=world[-1]["state"]
    result=dict(cumulative_loss=loss,expected_loss=expected,probes=probes,
                charged_loss=loss+cost*probes,expected_charged_loss=expected+cost*probes,
                wrong_cause_steps=wrong,final_cause_accuracy=accuracy(last,state),
                final_true_probability=last[("U","W","S").index(state)])
    if recovery:
        result.update(recovered=float(recovered is not None),recovery_latency_capped=recovered or 21)
    return result


def interval(xs):
    if not xs:
        return dict(n=0,mean=None,low=None,high=None)
    m=statistics.mean(xs)
    radius=1.96*statistics.stdev(xs)/math.sqrt(len(xs)) if len(xs)>1 else 0.
    return dict(n=len(xs),mean=m,low=m-radius,high=m+radius)


def summarize(records,policies):
    if not records:
        return dict(policies={},paired_minus_adaptive={})
    fields=[key for key in records[0] if key not in ("episode","policy","cause","onset")]
    output=dict(policies={},paired_minus_adaptive={})
    baseline={r["episode"]:r for r in records if r["policy"]=="adaptive"}
    for policy in policies:
        rows=[r for r in records if r["policy"]==policy]
        output["policies"][policy]={field:interval([r[field] for r in rows if r[field] is not None]) for field in fields}
        if policy!="adaptive":
            output["paired_minus_adaptive"][policy]={field:interval([r[field]-baseline[r["episode"]][field]
                    for r in rows if r[field] is not None and baseline[r["episode"]][field] is not None]) for field in fields}
    return output
