import json
from pathlib import Path
import unittest

from story_director.graph import direct


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.episode = json.loads(Path("examples/episode.json").read_text())
        self.logs = ["examples/round.txt"]

    def test_choice_preserves_match(self):
        bow = direct(self.episode, self.logs, {"gesture": "bow"})
        leave = direct(self.episode, self.logs, {"gesture": "leave"})
        self.assertEqual(bow["matches"], leave["matches"])
        self.assertTrue(bow["state"]["rematch"])
        self.assertFalse(leave["state"]["rematch"])
        self.assertEqual(leave["scenes"], [{"clip": "bell"}, {"fight": 1},
                                          {"clip": "podium"}, {"clip": "lights-out"}])

    def test_incomplete_or_extra_inputs(self):
        for matches, choices in [([], {}), (self.logs, {}), (self.logs, {"gesture": "invalid"}),
                                 (self.logs * 2, {"gesture": "bow"})]:
            with self.assertRaises(ValueError):
                direct(self.episode, matches, choices)

    def test_cycle(self):
        self.episode["nodes"]["arena"]["next"]["red"] = "arena"
        with self.assertRaisesRegex(ValueError, "Cycle"):
            direct(self.episode, self.logs)
