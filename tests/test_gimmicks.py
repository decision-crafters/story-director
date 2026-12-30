import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from story_director import draft, gimmicks, mechanics, review, story


class GimmickTest(unittest.TestCase):
    def setUp(self):
        self.base = Path('examples/the-last-warden')
        self.data = story.load(self.base / 'story.json')

    def test_reference_round_trip(self):
        result = mechanics.plan(self.data, 'gimmicks')
        self.assertEqual(result, json.loads((self.base/'mechanics.json').read_text()))
        rule = result['fighters']['warden']['rules']['gimmicks']
        self.assertEqual(rule['support'], 'ikemen-kit')
        self.assertEqual([m['cue'] for m in rule['moves']], ['door','bell','seconds'])
        self.assertEqual(sum(p['fighterFrames']+p['effectFrames'] for m in rule['moves']
                             for p in m['phases']), 72)
        self.assertIn('72 additional frames', review.sheet(dict(self.data, mechanics=result)))
        self.assertIn('warden/threshold/recovery/', gimmicks.frame_brief(result))

    def test_backstory_extends_default_and_accepts_override(self):
        self.data['roster'][1]['beat'] += ' A mirror catches fire.'
        rule = mechanics.plan(self.data, 'gimmicks')['fighters']['warden']['rules']['gimmicks']
        self.assertEqual(len(rule['moves']), 5)
        self.assertEqual(rule['support'], 'design-only')
        result = mechanics.plan(self.data, 'gimmicks', count=2)
        self.assertEqual(len(result['fighters']['warden']['rules']['gimmicks']['moves']),2)
        for n in (0,7):
            with self.assertRaises(ValueError):
                mechanics.plan(self.data, 'gimmicks', count=n)

    def test_plain_language_and_off(self):
        args = SimpleNamespace(prompt='Two fighters. The final boss uses mirror gimmicks.',
                               title=None, fighters=2, players=2, cast=None, brief=True, out=None,
                               response=None, ollama=None)
        self.assertIn('12 additional fighter frames', draft.generate(args))
        args.brief = False
        result = draft.generate(args)
        rule = next(iter(result['mechanics']['fighters'].values()))['rules']['gimmicks']
        self.assertGreaterEqual(len(rule['moves']), 3)
        self.assertIn('reflection', [m['id'] for m in rule['moves']])
        args.mechanics = 'off'
        self.assertNotIn('mechanics', draft.generate(args))
        self.assertFalse(gimmicks.requested('No supernatural gimmicks'))
