"""Built-in controls and two small learned policies. No provider credentials needed."""
from collections import Counter, defaultdict
from getpass import getpass
from random import Random

from .arena import Fighter, KITS, LIMIT, Observation, resolve


class Human:
    def choose(self, view):
        print(f"Turn {view.turn} | {view.me.id} vs {view.rival.id}")
        print(f"Life {view.me.hp}/{view.rival.hp} | Meter {view.me.meter}/{view.rival.meter}")
        print(f"Last exchange {view.me.last}/{view.rival.last}")
        while True:
            move = getpass("Choose " + ", ".join(view.me.legal()) + " > ").strip().lower()
            if move in view.me.legal():
                return move
            print("Try one of the listed actions.")


class CPU:
    def choose(self, view):
        if view.me.meter == 3:
            return "special"
        if view.rival.meter == 3:
            return "block"
        return "throw" if view.rival.last == "block" else "strike"


def state(a, b):
    return (a.kit, a.meter, b.meter, a.hp <= 3, b.hp <= 3)


def reward(before, after):
    a, b = before
    c, d = after
    delta = b.hp - d.hp - (a.hp - c.hp)
    if min(c.hp, d.hp) == 0:
        delta += 6 * ((c.hp > d.hp) - (d.hp > c.hp))
    return delta


class QPolicy:
    """Tabular Q learning from exploratory fights against varied training partners."""
    def __init__(self):
        self.q = defaultdict(float)

    def choose(self, view):
        key = state(view.me, view.rival)
        return max(view.me.legal(), key=lambda x: self.q.get((key, x), 0))


class Predictor:
    """Learn action frequencies, then maximize expected immediate life swing."""
    def __init__(self):
        self.counts = defaultdict(Counter)

    def choose(self, view):
        a, b = view.me, view.rival
        freq = self.counts.get((b.meter, a.meter, b.last), {})
        def score(x):
            return sum((1 + freq.get(y, 0)) * reward((a, b), resolve(a, b, x, y))
                       for y in b.legal())
        return max(a.legal(), key=score)


def train(seed=17, bouts=1200):
    rng = Random(seed)
    q, predictor = QPolicy(), Predictor()
    cpu = CPU()
    for _ in range(bouts):
        a, b = Fighter("a", rng.choice(KITS)), Fighter("b", rng.choice(KITS))
        for tick in range(1, LIMIT + 1):
            x = rng.choice(a.legal()) if rng.random() < .4 else q.choose(Observation(tick, a, b))
            y = rng.choice(b.legal()) if rng.random() < .55 else cpu.choose(Observation(tick, b, a))
            predictor.counts[b.meter, a.meter, b.last][y] += 1
            c, d = resolve(a, b, x, y)
            terminal = min(c.hp, d.hp) == 0 or tick == LIMIT
            future = 0 if terminal else max(q.q.get((state(c, d), z), 0) for z in c.legal())
            key = (state(a, b), x)
            target = reward((a, b), (c, d)) + .8 * future
            q.q[key] += .2 * (target - q.q[key])
            if terminal:
                break
            a, b = c, d
    return q, predictor


class ModelAdapter:
    """Host-owned transport. Only a legal move from the response reaches the engine."""

    def __init__(self, decide):
        self.decide = decide

    def choose(self, view):
        response = self.decide(view.packet())
        if (not isinstance(response, dict) or set(response) != {"action"}
                or response["action"] not in view.me.legal()):
            raise ValueError("Model must return exactly one legal action")
        return response["action"]
