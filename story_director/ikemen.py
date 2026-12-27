"""Read an existing single-round Ikemen GO log without executing a game."""
import hashlib
import json
from pathlib import Path
import re

def result(file, pair):
    data = Path(file).read_bytes()
    text = data.decode("utf-8")
    def values(key):
        return re.findall(r'^\s*\["' + re.escape(key) + r'"\] => (.+?)\s*$', text, re.M)
    names = [json.loads(x) for x in values('Name')]
    sides = values('WinSide')
    if (names != list(pair) or len(set(names)) != 2 or values('LastRound') != ['1']
            or values('Draws') != ['0'] or sides not in (['0'], ['1'])):
        raise ValueError(f'Expected one decisive round between {pair} in order')
    side = int(sides[0])
    life = [int(x) for x in values('Life')]
    if (len(life) != 2 or min(life) < 0 or life[side] <= life[1-side]
            or values('Win') != (['true', 'false'] if side == 0 else ['false', 'true'])):
        raise ValueError('Incomplete or conflicting match data')
    return dict(engine="ikemen", winner=names[side], players=names, life=life,
                source=Path(file).name, sha256=hashlib.sha256(data).hexdigest())
