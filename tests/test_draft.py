from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from story_director import draft, review, story
from story_director.__main__ import main


class DraftTests(unittest.TestCase):
    def setUp(self):
        self.prompt = "Six playable fighters, 2 players. A bell rings in two parallel worlds."
        self.req = draft.request(self.prompt)
        self.reply = draft.outline(self.req)

    def cli(self, *args, code=0):
        out, err = StringIO(), StringIO()
        with patch("sys.argv", ["story_director", *args]), redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(main(), code, err.getvalue())
        return out.getvalue()

    def test_counts_and_determinism(self):
        for count in range(2, 13):
            req = draft.request(f"{count} characters for two-player combat")
            data = draft.compile_story(req, draft.outline(req))
            self.assertEqual(len(data["roster"]), count)
            self.assertEqual(data["players"], 2)
        self.assertEqual(self.req["fighters"], 6)
        self.assertEqual(draft.outline(self.req), self.reply)
        other = draft.outline(draft.request("Four fighters race for the last train."))
        self.assertNotEqual(other["scenes"], self.reply["scenes"])
        self.assertNotEqual(other["roster"][0]["special"], self.reply["roster"][0]["special"])

    def test_invalid_or_conflicting_counts(self):
        for prompt in [" ", "one fighter", "0 players", "13 fighters", "3 players",
                       "two fighters and five characters", "-3 fighters"]:
            with self.subTest(prompt=prompt), self.assertRaises(ValueError):
                draft.request(prompt)
        with self.assertRaises(ValueError):
            draft.request(self.prompt, fighters=4)

    def test_compile_and_route(self):
        self.reply.update(review="approved", opening=["fake", "fake"], authoring="spoofed")
        data = draft.compile_story(self.req, self.reply)
        self.assertEqual(data["review"], "draft")
        with self.assertRaises(ValueError):
            story.production_check(data)
        endings = set()
        for winner in data["opening"]:
            match = {"players": data["opening"], "winner": winner}
            for choice in story.route(data, match)["options"]:
                endings.add(story.route(data, match, choice)["ending"])
        self.assertEqual(len(endings), 4)

    def test_invalid_responses(self):
        for mutate in [lambda d: d["roster"].pop(),
                       lambda d: d["roster"][0].update(name=d["roster"][1]["name"].upper()),
                       lambda d: d["roster"][0].update(beat=" "),
                       lambda d: d["roster"][0].update(special=d["roster"][1]["special"]),
                       lambda d: d["scenes"].pop(),
                       lambda d: d["choices"][0].update(label="bad label"),
                       lambda d: d["choices"][0].update(label=d["choices"][1]["label"]),
                       lambda d: d["choices"][0].update(p1=d["choices"][1]["p2"])]:
            invalid = deepcopy(self.reply)
            mutate(invalid)
            with self.assertRaises(ValueError):
                draft.compile_story(self.req, invalid)

    def test_returning_cast(self):
        roster = story.load("examples/six.json")["roster"]
        req = draft.request(self.prompt, cast=roster)
        reply = draft.outline(req)
        result = draft.compile_story(req, reply)
        for old, new in zip(roster, result["roster"]):
            self.assertTrue(old.items() <= new.items())
        reply["roster"][1]["name"] = "Different actor"
        with self.assertRaises(ValueError):
            draft.compile_story(req, reply)
        with self.assertRaises(ValueError):
            draft.request("4 characters", cast=roster)

    def test_script_in_prompt_is_inert(self):
        self.reply["hook"] = "</p><script>alert(1)</script>"
        page = review.sheet(draft.compile_story(self.req, self.reply))
        self.assertIn("&lt;script&gt;alert", page)
        self.assertNotIn("<script>alert", page)

    def test_end_to_end_with_assistant_reply(self):
        with TemporaryDirectory() as folder:
            out, reply, html = [str(Path(folder) / f) for f in ("d.json", "reply.json", "sheet.html")]
            self.assertIn(self.prompt, self.cli("draft", self.prompt, "--brief"))
            Path(reply).write_text(json.dumps(self.reply))
            args = ("draft", self.prompt, "--out", out, "--response", reply)
            data = json.loads(self.cli(*args))
            self.assertEqual(story.load(out), data)
            self.cli("--file", out, "review", "--html", html)
            self.assertEqual(Path(html).read_text().count("<article>"), 6)
            self.cli(*args, code=2)
            self.cli("--file", out, "review", "--html", html, code=2)
            self.assertEqual(story.load(out), data)

    @patch("story_director.draft.HTTPConnection")
    def test_optional_local_client(self, connection):
        self.cli("draft", self.prompt)
        connection.assert_not_called()
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps({"message": {"content": json.dumps(self.reply)}})
        output = self.cli("draft", self.prompt, "--ollama", "local-model")
        self.assertEqual(json.loads(output)["authoring"], "ollama")
        connection.assert_called_once_with("127.0.0.1", 11434, timeout=180)
        payload = json.loads(connection.return_value.request.call_args.args[2])
        self.assertIn(self.prompt, payload["messages"][0]["content"])
        response.status = 503
        self.cli("draft", self.prompt, "--ollama", "local-model", code=2)
