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

    def test_mixed_plan_keeps_rules_local(self):
        result = mechanics.plan(self.story, 'mixed')
        expected = json.loads(Path('examples/the-open-door/mixed.json').read_text())
        self.assertEqual(result, expected)
        self.assertEqual(result['team'], {})
        self.assertEqual(set(result['fighters']), {'arin', 'vesper'})
        self.assertEqual(set(result['fighters']['arin']['rules']), {'energy-charge'})
        self.assertEqual(set(result['fighters']['vesper']['rules']), {'air-combo'})
        self.assertEqual(mechanics.plan(self.story, 'mixed', styles=[
            'arin=powerhouse', 'vesper=crossover']), result)
        other = mechanics.plan(self.story, 'mixed', styles=['arin=crossover', 'vesper=patina'])
        self.assertEqual(other['fighters']['arin']['rules']['air-combo']['support'], 'design-only')
        self.assertIn('transformation', other['fighters']['vesper']['rules'])
        for invalid in [['ghost=powerhouse'], ['arin=flight'], ['arin=crossover','arin=patina']]:
            with self.assertRaises(ValueError):
                mechanics.plan(self.story, 'mixed', styles=invalid)
        with self.assertRaises(ValueError):
            mechanics.plan(self.story, 'off', styles=['arin=powerhouse'])

    def test_mixed_draft_and_saved_export(self):
        args = SimpleNamespace(prompt='Six fighters find a door. Two players.', title=None,
                               fighters=6, players=2, cast='examples/the-open-door/story.json',
                               brief=False, out=None, response=None, ollama=None, mechanics='mixed',
                               fighter_style=['arin=powerhouse', 'vesper=crossover'])
        generated = draft.generate(args)
        self.assertEqual(generated['players'], 2)
        self.assertEqual(generated['roster'][0]['style'], 'Pressure boxing')
        self.assertIn('powerhouse', review.sheet(generated))
        self.assertIn('crossover', review.sheet(generated))
        export = SimpleNamespace(out=None, mechanics=None, fighter='arin')
        self.assertEqual(list(mechanics.export(generated, export)['fighters']), ['arin'])
        args.brief = True
        self.assertIn('powerhouse', draft.generate(args))

    def test_fresh_cast_gets_proposals_only(self):
        data = dict(roster=[dict(id=n, name=n) for n in ('ash', 'bay', 'cee')], opening=['bay','ash'])
        mixed = mechanics.plan(data, 'mixed')
        self.assertEqual(list(mixed['fighters']), ['bay', 'ash'])
        self.assertEqual(mixed['fighters']['bay']['rules']['energy-charge']['support'], 'design-only')
        data['roster'][2]['style'] = 'Aerial combos'
        self.assertEqual(mechanics.plan(data, 'mixed')['fighters']['cee']['style'], 'crossover')
