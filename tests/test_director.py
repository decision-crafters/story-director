from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from story_director import arena, controllers, ikemen, story
from story_director.__main__ import run
from argparse import Namespace


class DirectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = story.load("examples/six.json")
        cls.pair = story.lineup(cls.data, cls.data["opening"])
        cls.models = controllers.train()

    def test_counts(self):
        for k, v in [("fighters", 5), ("players", 3), ("players", 1),
                     ("opening", ["red", "red"]), ("opening", ["red", "grey"])]:
            with self.assertRaises(ValueError):
                story.validate({**self.data, k: v})
        shorter = deepcopy(self.data)
        shorter["roster"].pop()
        shorter["fighters"] -= 1
        story.validate(shorter)

    def test_reject_duplicate_fighters(self):
        data = deepcopy(self.data)
        data["roster"][1]["id"] = data["roster"][0]["id"]
        with self.assertRaises(ValueError):
            story.validate(data)

    def test_review_gate(self):
        with self.assertRaisesRegex(ValueError, "review pending"):
            story.production_check(self.data)
        ready = story.production_check({**self.data, "review": "approved"})
        self.assertFalse(ready["rendered"])

    def test_two_humans_and_post_fight_decision(self):
        args = Namespace(command="duel", file="examples/six.json", choice=None,
                         pair=None, controllers=["human", "human"])
        with patch("story_director.controllers.getpass", side_effect=["strike", "throw"] * 6), \
                patch("builtins.input", return_value="north"), redirect_stdout(StringIO()):
            result = run(args)
        self.assertEqual(result["match"]["winner"], "red")
        self.assertEqual(result["story"]["ending"], "p1 north")

    def test_draw_cannot_advance(self):
        match = arena.duel(self.pair, [controllers.CPU(), controllers.CPU()])
        draw = {**match, "winner": None}
        self.assertEqual(story.route(self.data, draw), {"status": "rematch"})
        with self.assertRaises(ValueError):
            story.route(self.data, draw, "north")

    def test_mirrored_decisions(self):
        for x, y in product((*arena.MOVES, "special"), repeat=2):
            a, b = [arena.replace(f, meter=3) for f in self.pair]
            self.assertEqual(arena.resolve(a, b, x, y), arena.resolve(b, a, y, x)[::-1])

    def test_controller_packet(self):
        seen = []
        def model(packet):
            seen.append(packet)
            return {"action": "strike"}
        agent = controllers.ModelAdapter(model)
        match = arena.duel(self.pair, [agent, agent])
        self.assertEqual(match["life"], [0, 0])
        self.assertEqual(seen[0]["me"], seen[1]["rival"])
        self.assertEqual(seen[1]["rival"]["last"], "start")
        self.assertEqual(seen[0]["version"], 1)
        self.assertEqual(set(seen[0]), {"me", "rival", "turn", "version", "legal"})
        self.assertNotIn("special", seen[0]["legal"])

    def test_reject_bad_actions(self):
        for bad in [{"action": "special"}, {"action": "strike", "winner": "red"}, None]:
            agent = controllers.ModelAdapter(lambda packet: bad)
            with self.assertRaises(ValueError):
                arena.duel(self.pair, [agent, controllers.CPU()])

    def test_two_learned_models(self):
        q, predictor = self.models
        self.assertGreater(len(q.q), 100)
        self.assertGreater(len(predictor.counts), 20)
        a = story.league(self.data, q, predictor)
        b = story.league(self.data, *controllers.train())
        self.assertEqual(a, b)
        self.assertEqual(len(a), 60)
        self.assertEqual(len({(tuple(r["players"]),r["controllers"]) for r in a}), 60)
        for match in a:
            self.assertIn(match["winner"], [None, *match["players"]])
            self.assertLessEqual(len(match["turns"]), arena.LIMIT)

    def test_choices_and_free_play(self):
        results = set()
        for winner in self.data["opening"]:
            match = {"players": self.data["opening"], "winner": winner}
            self.assertEqual(story.route(self.data, match)["status"], "choice")
            for option in ("north", "south"):
                results.add(story.route(self.data, match, option)["ending"])
        self.assertEqual(len(results), 4)
        with self.assertRaises(ValueError):
            story.route(self.data, {"players":["green","red"], "winner":"red"})

    def test_ikemen_single_round(self):
        text = '''["LastRound"] => 1
["Draws"] => 0
["WinSide"] => 1
["Name"] => "red"
["Life"] => 0
["Win"] => false
["Name"] => "blue"
["Life"] => 48
["Win"] => true
'''
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "round.txt"
            path.write_text(text)
            self.assertEqual(ikemen.result(path, self.data["opening"])["winner"], "blue")
            with self.assertRaises(ValueError):
                ikemen.result(path, ["blue","red"])
            path.write_text(text.replace("48", "0"))
            with self.assertRaises(ValueError):
                ikemen.result(path, self.data["opening"])
