"""Read an existing single-round Ikemen GO log without executing a game."""
import hashlib
import json
from pathlib import Path
import re

def result(file, pair, *, allow_draw=False):
    data = Path(file).read_bytes()
    text = data.decode("utf-8")
    def values(key):
        return re.findall(r'^\s*\["' + re.escape(key) + r'"\] => (.+?)\s*$', text, re.M)
    names = [json.loads(x) for x in values('Name')]
    sides = values('WinSide')
    def evidence():
        return dict(engine="ikemen", players=names, source=Path(file).name,
                    sha256=hashlib.sha256(data).hexdigest(),
                    **({"ai": [int(x) for x in values("AILevel")]} if allow_draw else {}))
    maximum = [1, 1]
    if allow_draw:
        maximum = [int(x) for x in values("LifeMax")]
        if len(maximum) != 2 or min(maximum) <= 0 or values("RoundTime") != ["5940"]:
            raise ValueError("Unexpected benchmark life limits or clock")
    if allow_draw and sides == ["-1"] and values("Draws") == ["1"]:
        life = [int(x) for x in values("Life")]
        if (names != list(pair) or len(set(names)) != 2 or values("LastRound") != ["1"] or
                values("Win") != ["false", "false"] or len(life) != 2 or min(life) < 0
                or life[0] * maximum[1] != life[1] * maximum[0] or life[0] > maximum[0]):
            raise ValueError("Invalid benchmark draw")
        return dict(**evidence(), winner=None, life=life)
    if (names != list(pair) or len(set(names)) != 2 or values('LastRound') != ['1']
            or values('Draws') != ['0'] or sides not in (['0'], ['1'])):
        raise ValueError(f'Expected one decisive round between {pair} in order')
    side = int(sides[0])
    life = [int(x) for x in values('Life')]
    if (len(life) != 2 or min(life) < 0
            or (allow_draw and any(v > m for v, m in zip(life, maximum)))
            or life[side] * maximum[1-side] <= life[1-side] * maximum[side]
            or values('Win') != (['true', 'false'] if side == 0 else ['false', 'true'])):
        raise ValueError('Incomplete or conflicting match data')
    return dict(**evidence(), winner=names[side], life=life)
