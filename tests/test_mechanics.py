import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from story_director import draft, mechanics, review, story


class MechanicsTest(unittest.TestCase):
    def setUp(self):
        self.story = story.load('examples/the-open-door/story.json')

    def test_local_recommendation(self):
        result = mechanics.plan(self.story, 'auto')
        self.assertEqual(set(result['fighters']['vesper']['rules']), {'transformation'})
        self.assertNotIn('transformation', result['fighters'].get('arin', {}).get('rules', {}))

    def test_routing(self):
        self.story['prompt'] = 'Marvel vs. Capcom style matches with aerial combos'
        result = mechanics.plan(self.story, 'auto')
        self.assertEqual(len(result['fighters']), 6)
        self.assertEqual(len(result['team']), 4)
        for fighter in result['fighters'].values():
            self.assertIn('air-combo', fighter['rules'])
            self.assertNotIn('team-assist', fighter['rules'])
        self.assertEqual(result['fighters']['arin']['rules']['air-combo']['support'], 'design-only')
        self.assertTrue(all(r['support']=='design-only' for r in result['team'].values()))

    def test_explicit_sidecar(self):
        result = mechanics.plan(self.story, 'transformation,crossover,air-combo', 'vesper')
        example = Path('examples/the-open-door/vesper-mechanics.json')
        self.assertEqual(result, json.loads(example.read_text()))
        self.assertEqual(mechanics.plan(self.story, 'off')['fighters'], {})
        with self.assertRaises(ValueError):
            mechanics.plan(self.story, 'auto', 'unknown')
        with self.assertRaises(ValueError):
            mechanics.selection('off,flight')

    def test_draft_roundtrip_and_review(self):
        args = SimpleNamespace(prompt="Two fighters test their power.", title=None, fighters=2,
                               players=2, cast=None, brief=False, out=None, response=None, ollama=None)
        original = draft.generate(args)
        self.assertNotIn('mechanics', original)
        args.mechanics = 'crossover'
        generated = draft.generate(args)
        self.assertEqual(original['roster'], generated['roster'])
        self.assertIn('team-assist', review.sheet(generated))
        with TemporaryDirectory() as tmp:
            export = SimpleNamespace(out=Path(tmp)/'rules.json', mechanics=None, fighter=None)
            self.assertEqual(mechanics.export(generated, export), generated['mechanics'])
            with self.assertRaises(FileExistsError):
                mechanics.export(generated, export)
        args.brief = True
        self.assertIn('crossover', draft.generate(args))
