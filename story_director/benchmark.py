"""Read a local Character Engine benchmark without playing or routing an episode."""

from copy import deepcopy
import json
import hashlib
from pathlib import Path
import re

from . import ikemen

KFM = "Kung Fu Man"


def read_report(path, roster, *, smoke=False):
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    count = 1 if smoke else 10
    expected = "kfm-smoke/1" if smoke else "kfm-benchmark/1"
    if data["format"] != expected or data["settings"] != dict(
        opponent=KFM, aiLevel=8, rounds=count, seconds=99, stage="stages/stage0.def"
    ):
        raise ValueError(f"Expected {expected} against level 8 Kung Fu Man")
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
    if len(rows) != count:
        raise ValueError(f"Expected {count} round(s)")
    hashes = set()
    outcomes = []
    for i, row in enumerate(rows):
        side = i % 2
        names = [KFM, KFM]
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
        fighterFiles=data.get("fighterFiles"),
        traces=sorted(hashes),
        summary=summary,
        sprites=data["sprites"],
        observed=data["observed"],
        review="manual-review-required",
    )


def review(story, paths, save_cast=None, *, smoke_paths=()):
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
    smoke = {}
    for path in smoke_paths:
        report = read_report(path, roster, smoke=True)
        key = report["profile"]["id"]
        if key in smoke:
            raise ValueError("Duplicate first round for fighter")
        if not report["fighterFiles"]:
            raise ValueError("First round is missing the fighter file inventory")
        if key in tested:
            if tested[key]["fighterFiles"] != report["fighterFiles"]:
                raise ValueError("First round and benchmark use different fighter builds")
            if set(report["traces"]) & set(tested[key]["traces"]):
                raise ValueError("First round reused in benchmark")
        smoke[key] = report
    # Keep the CLI output compact and retain the original ten-round result shape.
    for entry in [*smoke.values(), *tested.values()]:
        del entry["traces"], entry["fighterFiles"]
    if save_cast:
        dest = Path(save_cast)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("x", encoding="utf-8") as file:
            json.dump(copy, file, ensure_ascii=False, indent=2)
    # Status describes supplied evidence only. A remembered profile proves no tests.
    validation = {}
    for key in roster:
        validation[key] = dict(
            firstOpponent=KFM,
            controlledThrow="manual-review-required",
            smoke="review-required" if key in smoke else "no-evidence",
            benchmark="review-required" if key in tested else "no-evidence",
        )
    return dict(validation=validation, tested=tested, smoke=smoke,
                untested=[key for key in roster if key not in tested])
