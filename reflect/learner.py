"""Known-model learner. No simulator, truth, evaluation target or RNG access."""
import math

STATES = ("U", "W", "S")
LAWS = {"ordinary": (.74, .26, .26), "calibration": (.9, .9, .1)}
PHYSICAL = (.8, .2, .8)


def entropy(b):
    return -sum(p * math.log2(p) for p in b if p > 0)


def transition(b, hazard=.01):
    u, w, s = b
    return ((1 - 2 * hazard) * u, w + hazard * u, s + hazard * u)


def forecast(b, law):
    return sum(p * q for p, q in zip(b, law))


def condition(b, action, y, laws=LAWS):
    weights = [p * (q if y else 1 - q) for p, q in zip(b, laws[action])]
    z = sum(weights)
    if z <= 0:
        raise ValueError("Impossible observation")
    return tuple(x / z for x in weights)


def gain(b, action, laws=LAWS):
    q = forecast(b, laws[action])
    return entropy(b) - sum(
        py * entropy(condition(b, action, y, laws))
        for y, py in ((0, 1 - q), (1, q)) if py > 0
    )


def choose(b, cost=.25, laws=LAWS):
    # Numerical ties prefer ordinary, as do exact ties.
    return "calibration" if gain(b, "calibration", laws) - cost > gain(b, "ordinary", laws) + 1e-12 else "ordinary"


class Learner:
    def __init__(self, policy, cost=.25, hazard=.01):
        if policy not in ("ordinary", "periodic", "adaptive", "hazard_only"):
            raise ValueError(policy)
        self.policy, self.cost, self.hazard = policy, cost, hazard
        self.b = (1., 0., 0.)
        self.selector = self.b
        self.step = 0
        self.pending = None

    def decide(self):
        if self.pending is not None:
            raise RuntimeError("An observation is pending")
        self.step += 1
        self.b = transition(self.b, self.hazard)
        self.selector = transition(self.selector, self.hazard)
        action_b = self.selector if self.policy == "hazard_only" else self.b
        go, gc = (gain(action_b, a) for a in ("ordinary", "calibration"))
        if self.policy == "ordinary":
            action = "ordinary"
        elif self.policy == "periodic":
            action = "calibration" if self.step % 10 == 0 else "ordinary"
        else:
            action = choose(action_b, self.cost)
        self.pending = action
        return dict(action=action, prior=self.b, selector_prior=action_b,
                    physical_forecast=forecast(self.b, PHYSICAL),
                    sensor_forecast=forecast(self.b, LAWS[action]),
                    ordinary_sensor_forecast=forecast(self.b, LAWS["ordinary"]),
                    ordinary_gain=go, calibration_gain=gc)

    def observe(self, y):
        if self.pending is None or y not in (0, 1):
            raise ValueError("Expected one chosen binary observation")
        self.b = condition(self.b, self.pending, y)
        self.pending = None
        return self.b
