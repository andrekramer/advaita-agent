"""Evaluator-owned world. Generate potential outcomes before running learners."""
import hashlib


def uniform(seed, episode, step, stream):
    key = f"reflect-v1:{seed}:{episode}:{step}:{stream}".encode()
    number = int.from_bytes(hashlib.blake2b(key, digest_size=8).digest(), "big") >> 11
    return number / 2**53


def episode_world(seed, episode, steps, hazard=.01):
    state, change_step, rows = "U", None, []
    for step in range(1, steps + 1):
        if state == "U":
            draw = uniform(seed, episode, step, "transition")
            if draw < hazard:
                state, change_step = "W", step
            elif draw < 2 * hazard:
                state, change_step = "S", step
        source = .2 if state == "W" else .8
        correct = .1 if state == "S" else .9
        x = int(uniform(seed, episode, step, "ordinary-source") < source)
        sensor_correct = uniform(seed, episode, step, "ordinary-sensor") < correct
        rows.append(dict(episode=episode, step=step, state=state,
                         ordinary=int(x if sensor_correct else 1-x),
                         calibration=int(uniform(seed, episode, step, "calibration-sensor") < correct),
                         held_out=int(uniform(seed, episode, step, "held-out-source") < source)))
    return rows, change_step, state
