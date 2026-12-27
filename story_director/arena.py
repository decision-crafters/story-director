"""Simultaneous decisions for testing player controllers without running a renderer."""
from dataclasses import asdict, dataclass, replace
from typing import Protocol

MOVES = ("strike", "throw", "block", "focus")
KITS = ("rush", "reversal", "break", "mend", "drain", "echo")
LIFE = 12
LIMIT = 18


@dataclass(frozen=True)
class Fighter:
    id: str
    kit: str
    hp: int = LIFE
    meter: int = 0
    last: str = "start"

    def legal(self):
        return MOVES + (("special",) if self.meter == 3 else ())


@dataclass(frozen=True)
class Observation:
    turn: int
    me: Fighter
    rival: Fighter

    def packet(self):
        return {"version": 1, **asdict(self), "legal": list(self.me.legal())}


class Controller(Protocol):
    def choose(self, view: Observation) -> str: ...


def effect(kit, move, other):
    """Damage, self-healing and enemy meter drain before simultaneous settlement."""
    if move == "strike":
        return (0 if other == "block" else 2), 0, 0
    if move == "throw":
        return (0 if other == "strike" else 3), 0, 0
    if move == "block":
        return int(other == "strike"), 0, 0
    if move == "focus":
        return 0, 0, 0
    if kit == "break":
        return (6 if other == "block" else 3), 0, 0
    if kit == "mend":
        return int(other != "block"), 3, 0
    if other == "block":
        return 0, 0, 0
    if kit == "rush":
        return 5, 0, 0
    if kit == "reversal":
        return (6 if other in ("throw", "special") else 2), 0, 0
    if kit == "drain":
        return 3, 0, 2
    if kit == "echo":
        return (6 if other in ("focus", "strike") else 2), 0, 0
    raise ValueError("Unknown fighter kit")


def resolve(a, b, x, y):
    if x not in a.legal() or y not in b.legal():
        raise ValueError("Illegal controller action")
    da, ha, sa = effect(a.kit, x, y)
    db, hb, sb = effect(b.kit, y, x)

    def apply(f, move, damage, heal, drain):
        gain = 2 if move == "focus" else 1
        meter = 0 if move == "special" else min(3, max(0, f.meter + gain - drain))
        return replace(f, hp=max(0, min(LIFE, f.hp + heal - damage)), meter=meter, last=move)

    return apply(a, x, db, ha, sb), apply(b, y, da, hb, sa)


def duel(pair, controllers):
    a, b = pair
    left, right = controllers
    if a.id == b.id or a.kit not in KITS or b.kit not in KITS:
        raise ValueError("Choose two distinct fighters with known kits")
    turns = []
    for tick in range(1, LIMIT + 1):
        # Both immutable observations precede either decision.
        p1, p2 = Observation(tick, a, b), Observation(tick, b, a)
        x, y = left.choose(p1), right.choose(p2)
        a, b = resolve(a, b, x, y)
        turns.append({"turn": tick, "moves": [x, y], "hp": [a.hp, b.hp],
                      "meter": [a.meter, b.meter]})
        if min(a.hp, b.hp) == 0:
            break
    winner = None if a.hp == b.hp else max((a, b), key=lambda f: f.hp).id
    return {"engine": "text-v1", "players": [a.id, b.id], "winner": winner,
            "life": [a.hp, b.hp], "turns": turns}
