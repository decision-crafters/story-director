"""Read a local Character Engine benchmark without playing or routing an episode."""

from copy import deepcopy
import json
import hashlib
from pathlib import Path
import re

from . import ikemen


def read_report(path, roster):
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["format"] != "kfm-benchmark/1" or data["settings"] != dict(
        opponent="Kung Fu Man", aiLevel=8, rounds=10, seconds=99, stage="stages/stage0.def"
    ):
        raise ValueError("Expected the ten-round level 8 Kung Fu Man benchmark")
    p = data["profile"]
    fighter = roster.get(p["id"])
    if (
        not fighter
        or p["format"] != "fighter-profile/1"
        or any(p[k] != fighter[k] for k in ["name", "special"])
        or p["combo"] not in ("low", "medium", "high")
        or p["powerUp"] not in ("off", "low", "medium", "high")
        or type(p["comboTarget"]) is not int
        or p["comboTarget"] < 1
    ):
        raise ValueError("Report does not match the roster or fighter profile")
    if "combatProfile" in fighter and fighter["combatProfile"] != p:
        raise ValueError("Stored combat profile differs from the tested profile")
    rows = data["rounds"]
    if len(rows) != 10:
        raise ValueError("Expected ten rounds")
    hashes = set()
    outcomes = []
    for i, row in enumerate(rows):
        side = i % 2
        names = ["Kung Fu Man", "Kung Fu Man"]
        names[side] = p["engineName"]
        digest = row["traceSha256"]
        if (
            row["side"] != side + 1
            or row["round"] != i + 1
            or row["ai"] != [8, 8]
            or row["players"] != names
            or digest in hashes
            or not re.fullmatch("[a-f0-9]{64}", digest)
        ):
            raise ValueError("Duplicate or inconsistent benchmark round")
        hashes.add(digest)
        # Evidence files are always relative to the report, never paths supplied by its JSON.
        directory = path.parent / f"round-{i + 1:02d}"
        if hashlib.sha256((directory / "engine.log").read_bytes()).hexdigest() != digest:
            raise ValueError("State trace differs from benchmark")
        match = ikemen.result(directory / "result.txt", names, allow_draw=True)
        outcome = (
            "draw"
            if match["winner"] is None
            else "win"
            if match["winner"] == p["engineName"]
            else "loss"
        )
        if (
            row["outcome"] != outcome
            or row["life"] != match["life"]
            or row["logSha256"] != match["sha256"]
            or match["ai"] != [8, 8]
        ):
            raise ValueError("Round does not match the IKEMEN log")
        outcomes.append(outcome)
    summary = data["summary"]
    if any(
        summary[label] != outcomes.count(key)
        for key, label in [("win", "wins"), ("loss", "losses"), ("draw", "draws")]
    ):
        raise ValueError("Contradictory benchmark totals")
    return dict(
        profile=p,
        summary=summary,
        sprites=data["sprites"],
        observed=data["observed"],
        review="manual-review-required",
    )


def review(story, paths, save_cast=None):
    copy = deepcopy(story)
    roster = {f["id"]: f for f in copy["roster"]}
    tested = {}
    for path in paths:
        report = read_report(path, roster)
        p = report["profile"]
        if p["id"] in tested:
            raise ValueError("Duplicate report for fighter")
        tested[p["id"]] = report
        roster[p["id"]]["combatProfile"] = p
    if save_cast:
        dest = Path(save_cast)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("x", encoding="utf-8") as file:
            json.dump(copy, file, ensure_ascii=False, indent=2)
    return dict(tested=tested, untested=[key for key in roster if key not in tested])
