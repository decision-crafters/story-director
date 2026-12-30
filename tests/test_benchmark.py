import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from story_director import benchmark, draft, ikemen, review, story


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "report.json"
        self.cast = story.load("examples/the-open-door/story.json")
        self.p = dict(
            format="fighter-profile/1",
            id="arin",
            name="Arin Vale",
            engineName="od_arin",
            special="Exit Rush",
            combo="high",
            powerUp="high",
            comboTarget=12,
        )
        self.data = dict(
            format="kfm-benchmark/1",
            profile=self.p,
            rounds=[],
            settings=dict(
                opponent="Kung Fu Man", aiLevel=8, rounds=10, seconds=99, stage="stages/stage0.def"
            ),
            summary=dict(wins=5, losses=5, draws=0),
            sprites={},
            observed={},
        )
        for i in range(10):
            n = i + 1
            folder = self.root / f"round-{n:02d}"
            folder.mkdir()
            names = ["od_arin", "Kung Fu Man"][:: (-1 if i % 2 else 1)]
            text = f'''["Name"] => "{names[0]}"
["Name"] => "{names[1]}"
["LastRound"] => 1
["RoundTime"] => 5940
["LifeMax"] => 1000
["LifeMax"] => 1200
["Draws"] => 0
["WinSide"] => 0
["Win"] => true
["Win"] => false
["AILevel"] => 8
["AILevel"] => 8
["Life"] => {n}
["Life"] => 0'''
            trace = f"trace {i}"
            (folder / "result.txt").write_text(text)
            (folder / "engine.log").write_text(trace)
            self.data["rounds"].append(
                dict(
                    round=n,
                    side=i % 2 + 1,
                    ai=[8, 8],
                    players=names,
                    life=[n, 0],
                    outcome="loss" if i % 2 else "win",
                    traceSha256=hashlib.sha256(trace.encode()).hexdigest(),
                    logSha256=hashlib.sha256(text.encode()).hexdigest(),
                )
            )
        self.path.write_text(json.dumps(self.data))

    def test_review_never_routes_and_preserves_preferences_on_cast_reuse(self):
        dest = self.root / "cast.json"
        report = benchmark.review(self.cast, [self.path], dest)
        self.assertEqual(len(report["untested"]), 5)
        self.assertNotIn("combatProfile", self.cast["roster"][0])
        saved = story.load(dest)
        self.assertEqual(saved["outcomes"], self.cast["outcomes"])
        self.assertIn("12 hits", review.sheet(saved))
        req = draft.request("Six fighters meet at dawn", cast=saved["roster"])
        copy = draft.compile_story(req, draft.outline(req))
        self.assertEqual(copy["roster"][0]["combatProfile"], self.p)
        self.assertNotIn("combatProfile", copy["roster"][1])
        with self.assertRaises(FileExistsError):
            benchmark.review(self.cast, [self.path], dest)

    def test_reject_wrong_side_difficulty_profile_and_missing_evidence(self):
        for k, v in [
            ("round", 2),
            ("side", 2),
            ("ai", [8, 5]),
            ("outcome", "loss"),
            ("traceSha256", "0" * 64),
        ]:
            changed = json.loads(json.dumps(self.data))
            changed["rounds"][0][k] = v
            self.path.write_text(json.dumps(changed))
            with self.assertRaises(ValueError):
                benchmark.review(self.cast, [self.path])
        self.data["profile"]["id"] = "tavi"
        self.path.write_text(json.dumps(self.data))
        with self.assertRaises(ValueError):
            benchmark.review(self.cast, [self.path])

    def test_timeout_uses_life_fraction_and_draw_never_advances_story(self):
        log = self.root / "round-01/result.txt"
        pair = ["od_arin", "Kung Fu Man"]
        text = (
            log.read_text()
            .replace('["Life"] => 1', '["Life"] => 500')
            .replace('["Life"] => 0', '["Life"] => 550')
        )
        log.write_text(text)
        self.assertEqual(ikemen.result(log, pair, allow_draw=True)["winner"], "od_arin")
        draw = (
            text.replace("550", "600")
            .replace('["Draws"] => 0', '["Draws"] => 1')
            .replace('["WinSide"] => 0', '["WinSide"] => -1')
            .replace("true", "false")
        )
        log.write_text(draw)
        self.assertIsNone(ikemen.result(log, pair, allow_draw=True)["winner"])
        with self.assertRaises(ValueError):
            ikemen.result(log, pair)

    def test_first_opponent_plan_does_not_change_opening_or_promote_smoke(self):
        plan = benchmark.review(self.cast, [])
        self.assertEqual(len(plan["validation"]), 6)
        for entry in plan["validation"].values():
            self.assertEqual(entry["firstOpponent"], "Kung Fu Man")
            self.assertEqual(entry["smoke"], "no-evidence")
        self.assertNotIn("Kung Fu Man", self.cast["opening"])
        self.data.update(format="kfm-smoke/1", rounds=self.data["rounds"][:1],
                         fighterFiles={"arin.def": "a" * 64},
                         summary=dict(wins=1, losses=0, draws=0))
        self.data["settings"]["rounds"] = 1
        self.path.write_text(json.dumps(self.data))
        result = benchmark.review(self.cast, [], smoke_paths=[self.path])
        self.assertEqual(result["validation"]["arin"]["smoke"], "review-required")
        self.assertEqual(result["validation"]["arin"]["benchmark"], "no-evidence")
        self.assertIn("arin", result["untested"])
        with self.assertRaises(ValueError):
            benchmark.review(self.cast, [self.path])
        self.data["rounds"][0]["players"][1] = "Tavi"
        self.path.write_text(json.dumps(self.data))
        with self.assertRaises(ValueError):
            benchmark.review(self.cast, [], smoke_paths=[self.path])

    def test_first_round_cannot_be_reused_or_mixed_between_builds(self):
        self.data["fighterFiles"] = {"arin.def": "a" * 64}
        self.path.write_text(json.dumps(self.data))
        single = self.root / "first.json"
        self.data.update(format="kfm-smoke/1", rounds=self.data["rounds"][:1],
                         summary=dict(wins=1, losses=0, draws=0))
        self.data["settings"]["rounds"] = 1
        single.write_text(json.dumps(self.data))
        with self.assertRaisesRegex(ValueError, "reused"):
            benchmark.review(self.cast, [self.path], smoke_paths=[single])
        self.data["fighterFiles"]["arin.def"] = "b" * 64
        single.write_text(json.dumps(self.data))
        with self.assertRaisesRegex(ValueError, "different fighter builds"):
            benchmark.review(self.cast, [self.path], smoke_paths=[single])
