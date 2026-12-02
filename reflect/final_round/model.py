"""Final-round policies and a deterministic belief-grid planner; no world access."""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from learner import choose, condition, forecast, LAWS, PHYSICAL, transition


def binary_entropy(p):
    return -p * math.log2(p) - (1-p) * math.log2(1-p)


class Planner:
    def __init__(self, divisions=200, horizon=10, cost=.25, hazard=.01):
        self.n, self.horizon, self.cost, self.hazard = divisions, horizon, cost, hazard
        self.beliefs = [(1-(i+j)/divisions, i/divisions, j/divisions)
                        for i in range(divisions+1) for j in range(divisions-i+1)]
        # All interpolation stencils are data-independent and reusable.
        self.edges = []
        for b in self.beliefs:
            actions = []
            for action in ("ordinary", "calibration"):
                q = forecast(b, LAWS[action])
                actions.append([(py, self.stencil(transition(condition(b, action, y), hazard)))
                                for y, py in ((0,1-q), (1,q))])
            self.edges.append(actions)
        self.values = [[0.] * len(self.beliefs)]
        risks = [binary_entropy(forecast(b, PHYSICAL)) for b in self.beliefs]
        for _ in range(horizon):
            last = self.values[-1]
            level = []
            for risk, actions in zip(risks, self.edges):
                qs = [cost * k + sum(py * sum(weight*last[index] for index,weight in stencil)
                                    for py,stencil in branches)
                      for k,branches in enumerate(actions)]
                level.append(risk+min(qs))
            self.values.append(level)

    def index(self, i, j):
        return i*(self.n+1)-i*(i-1)//2+j

    def stencil(self, b):
        w, s = max(0.,b[1]), max(0.,b[2])
        if w+s>1:
            scale=w+s
            w,s=w/scale,s/scale
        x,y=w*self.n,s*self.n
        i,j=int(math.floor(x)),int(math.floor(y))
        dx,dy=x-i,y-j
        if i+j>=self.n:
            return ((self.index(i,min(j,self.n-i)),1.),)
        if dx+dy<=1+1e-12:
            weights=((i,j,max(0.,1-dx-dy)),(i+1,j,dx),(i,j+1,dy))
        else:
            weights=((i+1,j,1-dy),(i,j+1,1-dx),(i+1,j+1,dx+dy-1))
        total=sum(v for _,_,v in weights)
        return tuple((self.index(a,c),v/total) for a,c,v in weights if v>0)

    def continuation(self, b, horizon):
        return sum(weight*self.values[horizon][index] for index,weight in self.stencil(b))

    def action_values(self, b, horizon):
        """Expected future loss + probe charge, excluding common current risk."""
        result=[]
        for action,cost in (("ordinary",0.),("calibration",self.cost)):
            q=forecast(b,LAWS[action])
            value=cost
            for y,py in ((0,1-q),(1,q)):
                posterior=condition(b,action,y)
                value+=py*self.continuation(transition(posterior,self.hazard),horizon-1)
            result.append(value)
        return tuple(result)


class FinalLearner:
    def __init__(self, policy, planner, steps=100, gap=10, belief=(1.,0.,0.), step=0, last_calibration=0):
        if policy not in ("adaptive", "adaptive_recheck", "future_value"):
            raise ValueError(policy)
        self.policy,self.planner,self.steps,self.gap=policy,planner,steps,gap
        self.b,self.step,self.last_calibration=tuple(belief),step,last_calibration
        self.pending=None

    def decide(self):
        if self.pending is not None or self.step>=self.steps:
            raise RuntimeError("Invalid decision timing")
        self.step+=1
        self.b=transition(self.b,self.planner.hazard)
        horizon=min(self.planner.horizon,self.steps-self.step+1)
        qo=qc=None
        if self.policy=="future_value":
            qo,qc=self.planner.action_values(self.b,horizon)
            action="calibration" if qc<qo-1e-12 else "ordinary"
            reason="future prediction value" if action=="calibration" else "ordinary has lower planned cost"
        else:
            action=choose(self.b,self.planner.cost)
            reason="immediate information" if action=="calibration" else "information below cost"
            if self.policy=="adaptive_recheck" and self.step-self.last_calibration>=self.gap:
                action,reason="calibration","maximum probe gap"
        result=dict(step=self.step,action=action,prior=self.b,physical_forecast=forecast(self.b,PHYSICAL),
                    sensor_forecast=forecast(self.b,LAWS[action]),last_calibration=self.last_calibration,
                    horizon=horizon,ordinary_value=qo,calibration_value=qc,reason=reason)
        self.pending=action
        return result

    def observe(self,y):
        if self.pending is None or y not in (0,1):
            raise ValueError("Expected one chosen binary observation")
        if self.pending=="calibration":
            self.last_calibration=self.step
        self.b=condition(self.b,self.pending,y)
        self.pending=None
        return self.b


def exact_value(b,horizon,cost=.25,hazard=.01):
    """Small-horizon exhaustive reference for fixtures only."""
    if horizon==0:
        return 0.
    values=[]
    for action,charge in (("ordinary",0.),("calibration",cost)):
        q=forecast(b,LAWS[action])
        values.append(charge+sum(py*exact_value(transition(condition(b,action,y),hazard),horizon-1,cost,hazard)
                                 for y,py in ((0,1-q),(1,q))))
    return binary_entropy(forecast(b,PHYSICAL))+min(values)
