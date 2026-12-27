"""Keep the fiction separate from the controller and game implementations."""
from itertools import permutations
from pathlib import Path
import json
import re

from .arena import Fighter, KITS, duel


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    validate(data)
    return data


def validate(data):
    roster = data["roster"]
    if type(data["fighters"]) is not int or len(roster) != data["fighters"] or len(roster) < 2:
        raise ValueError("Fighter count must match the roster")
    if type(data["players"]) is not int or data["players"] != 2:
        raise ValueError("This version needs two player slots")
    ids = set()
    for f in roster:
        key = f["id"]
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", key) or key in ids:
            raise ValueError("Fighter IDs must be unique slugs")
        if not f["name"].strip() or not f["special"].strip() or f["kit"] not in KITS:
            raise ValueError(f"Invalid fighter {key}")
        ids.add(key)
    pair = data["opening"]
    if len(pair) != 2 or pair[0] == pair[1] or not ids.issuperset(pair):
        raise ValueError("Opening requires two different roster members")
    if data["review"] not in ("draft", "approved"):
        raise ValueError("Unknown review status")
    for slot in ("p1", "p2"):
        branch = data["outcomes"][slot]
        if len(branch) < 2 or any(not v["ending"] or not v["state"] for v in branch.values()):
            raise ValueError("Each winner needs choices and consequences")


def production_check(data):
    validate(data)
    if data["review"] != "approved":
        raise ValueError("Roster review pending. Production is locked.")
    return {"status": "ready for asset planning", "rendered": False}


def lineup(data, pair):
    index = {f["id"]: f for f in data["roster"]}
    if len(pair) != 2 or pair[0] == pair[1] or not index.keys() >= set(pair):
        raise ValueError("Pick two distinct members of the roster")
    return [Fighter(key, index[key]["kit"]) for key in pair]


def route(data, match, choice=None):
    if list(match["players"]) != data["opening"]:
        raise ValueError("Only the designated story duel progresses the plot")
    winner = match["winner"]
    if winner is None:
        if choice is not None:
            raise ValueError("A draw cannot consume a choice")
        return {"status": "rematch"}
    if winner not in data["opening"]:
        raise ValueError("Winner did not participate")
    slot = "p1" if winner == data["opening"][0] else "p2"
    options = data["outcomes"][slot]
    if choice is None:
        return {"status": "choice", "options": list(options)}
    if choice not in options:
        raise ValueError("Unknown decision")
    return {"status": "complete", "decision": choice, **options[choice]}


def league(data, q, predictor):
    """Evaluate both assignments for each ordered two-fighter selection."""
    ids = [f["id"] for f in data["roster"]]
    results = []
    for pair in permutations(ids, 2):
        for order, agents in [(("q", "predictor"), (q, predictor)),
                              (("predictor", "q"), (predictor, q))]:
            result = duel(lineup(data, pair), agents)
            results.append({"controllers": order, **result})
    return results
