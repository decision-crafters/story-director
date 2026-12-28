import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from story_director import episode, story


class EpisodeTests(unittest.TestCase):
    def setUp(self):
        self.data = story.load("examples/six.json")
        self.data["review"] = "approved"
        # Use a relative manifest path like the CLI examples.
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve().relative_to(Path.cwd())
        self.out = self.root / "player"
        self.manifest = self.root / "media.json"
        self.log = self.root / "one.txt"
        self.log.write_text(Path("examples/round.txt").read_text()
                            .replace('"red"', '"unit_a"').replace('"blue"', '"unit_b"'))
        (self.root / "two.txt").write_text(
            '["LastRound"] => 1\n["Draws"] => 0\n["WinSide"] => 1\n'
            '["Name"] => "unit_a"\n["Life"] => 0\n["Win"] => false\n'
            '["Name"] => "unit_b"\n["Life"] => 205\n["Win"] => true\n')
        self.config = {
            "opening": "intro.mp4", "poster": "poster.jpg", "decision": "choice.jpg",
            "ids": {"red": "unit_a", "blue": "unit_b"},
            "takes": [{"log": f"{key}.txt", "video": f"{key}.mp4"} for key in ("one", "two")],
            "labels": {"north": "Go north"},
            "endings": {who: {key: f"{who}-{key}.mp4" for key in ("north", "south")}
                        for who in ("red", "blue")}
        }
        for name in ("intro.mp4", "poster.jpg", "choice.jpg", "one.mp4", "two.mp4"):
            (self.root / name).write_text(name)
        for pair in self.config["endings"].values():
            for name in pair.values():
                (self.root / name).write_text(name)

    def build(self):
        self.manifest.write_text(json.dumps(self.config))
        return episode.build(self.data, self.manifest, self.out)

    def test_both_winners_and_choices(self):
        self.config["takes"].append(self.config["takes"][0])
        result = self.build()
        self.assertEqual((result["takes"], result["endings"]), (3, 4))
        bundle = json.loads((self.out / "episode.json").read_text())
        for i, winner in enumerate(["red", "blue", "red"]):
            take = bundle["takes"][i]
            self.assertEqual(take["match"]["winner"], winner)
            self.assertEqual(take["receipt"]["winner"], self.config["ids"][winner])
            self.assertEqual(bundle["sha256"][take["log"]], take["receipt"]["sha256"])
            self.assertEqual(take["outcomes"]["north"]["label"], "Go north")
            for choice in ("north", "south"):
                outcome = take["outcomes"][choice]
                self.assertEqual((self.out / outcome["clip"]).read_text(), f"{winner}-{choice}.mp4")
                self.assertEqual(outcome["state"], {"continue_to": choice})
                self.assertEqual(outcome["decision"], choice)
        for file, digest in bundle["sha256"].items():
            self.assertEqual(digest, hashlib.sha256((self.out / file).read_bytes()).hexdigest())
        with self.assertRaisesRegex(ValueError, "new output"):
            self.build()

    def test_one_recording_and_safe_offline_json(self):
        self.config["takes"].pop()
        del self.config["endings"]["blue"]
        self.data["title"] = "</script><b>title</b>"
        self.config["captions"] = "track.vtt"
        (self.root / "track.vtt").write_text("WEBVTT\n")
        self.assertEqual(self.build()["endings"], 2)
        page = (self.out / "index.html").read_text()
        self.assertNotIn(self.data["title"], page)
        embedded = json.loads(page.split('id="data">')[1].split("</script>")[0])
        self.assertEqual(embedded["title"], self.data["title"])
        self.assertEqual(embedded["vtt"], "WEBVTT\n")

    def test_reject_ambiguous_or_wrong_pair(self):
        for a, b in [("unit_b", "unit_a"), ("unit_b", "unit_b"), ("unit_a", "other")]:
            self.config["ids"] = {"red": a, "blue": b}
            with self.assertRaises(ValueError):
                self.build()
            self.assertFalse(self.out.exists())

    def test_draw_multiround_or_conflicting_winner(self):
        original = self.log.read_text()
        for key in ["Draws", "LastRound", "WinSide"]:
            self.log.write_text(original.replace(f'["{key}"] => ', f'["{key}"] => 2'))
            with self.assertRaises(ValueError):
                self.build()
            self.assertFalse(self.out.exists())

    def test_review_and_media_checks_leave_no_partial_package(self):
        self.data["review"] = "draft"
        with self.assertRaisesRegex(ValueError, "pending"):
            self.build()
        self.data["review"] = "approved"
        (self.root / "blue-south.mp4").write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "empty"):
            self.build()
        self.assertFalse(self.out.exists())
        self.config["takes"] = []
        with self.assertRaisesRegex(ValueError, "recorded fight"):
            self.build()
