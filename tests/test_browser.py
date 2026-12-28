import json
from pathlib import Path
import tempfile
import unittest

from story_director import browser, episode, story


class BrowserTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.out = self.path / 'game'
        self.cfg = self.path / 'game.json'
        self.data = story.load('examples/six.json')
        self.data.update(review='approved', fighters=2, roster=self.data['roster'][:2])
        self.spec = dict(format='browser-game/1', modes=['local'], stage='Training')
        self.pack = self.path / 'pack'
        self.pack.mkdir()
        ids = ['blue', 'red']
        roster = [dict(id=k, preview=[1], portrait=[1], scale=.88) for k in ids]
        (self.pack / 'roster.json').write_text(json.dumps(dict(roster=roster, sounds=[])))
        for key in ids:
            (self.pack / f'fighter-{key}.json').write_text('{"a":{"0":1},"sprites":{"1":2}}')
        (self.pack / 'stage.png').write_bytes(b'stage')
        hashes = {p.name: episode.fingerprint(p) for p in self.pack.iterdir()}
        index = dict(format='browser-fighter/1', fighters=ids, sha256=hashes)
        (self.pack / 'manifest.json').write_text(json.dumps(index))

    def build(self, media=None):
        self.cfg.write_text(json.dumps(self.spec))
        return browser.build(self.data, self.cfg, self.pack, self.out, media)

    def test_arcade_only(self):
        self.data['title'] = '</script><b>game</b>'
        self.assertEqual(self.build()['fighters'], 2)
        self.assertFalse((self.out / 'story').exists())
        self.assertNotIn(self.data['title'], (self.out / 'index.html').read_text())
        for name, digest in browser.read(self.out / 'checksums.json').items():
            self.assertEqual(episode.fingerprint(self.out / name), digest)
        with self.assertRaisesRegex(ValueError, 'new output'):
            self.build()

    def test_review_roster_checksum_and_partial_output(self):
        self.data['review'] = 'draft'
        with self.assertRaisesRegex(ValueError, 'pending'):
            self.build()
        self.data['review'] = 'approved'
        (self.pack / 'fighter-blue.json').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            self.build()
        self.data['roster'][0]['id'] = 'other'
        self.data['opening'][0] = 'other'
        with self.assertRaisesRegex(ValueError, 'roster'):
            self.build()
        self.assertFalse(self.out.exists())

    def test_controller_modes(self):
        for update in [dict(modes=[]), dict(modes=['invalid']), dict(storyHumans=3),
                       dict(keys=[['KeyA'] * 10] * 2), dict(modes=['story'])]:
            with self.subTest(update=update), self.assertRaises(ValueError):
                self.spec.update(update)
                self.build()
            self.spec = dict(format='browser-game/1', modes=['local'], stage='Test')

    def test_story_uses_identity_instead_of_recording_order(self):
        self.spec.update(modes=['story'], storyHumans=2)
        media = self.path / 'episode'
        media.mkdir()
        takes = []
        for winner in ['blue', 'red']:
            match = dict(players=['red', 'blue'], winner=winner)
            outcomes = {key: dict(clip=winner + key) for key in ['south', 'north']}
            for info in outcomes.values():
                (media / info['clip']).write_text(info['clip'])
            takes.append(dict(match=match, outcomes=outcomes))
        for name in ['opening', 'decision']:
            (media / name).write_text(name)
        hashes = {p.name: episode.fingerprint(p) for p in media.iterdir()}
        index = dict(title=self.data['title'], takes=takes[:1], opening='opening',
                     decision='decision', sha256=hashes)
        (media / 'episode.json').write_text(json.dumps(index))
        with self.assertRaisesRegex(ValueError, 'Missing ending'):
            self.build(media)
        self.assertFalse(self.out.exists())
        index['takes'] = takes
        (media / 'episode.json').write_text(json.dumps(index))
        self.build(media)
        for i, name in enumerate(['rednorth', 'redsouth', 'bluenorth', 'bluesouth'], 1):
            self.assertEqual((self.out / 'story' / f'ending-{i}.mp4').read_text(), name)

    def test_reference_example(self):
        folder = Path('examples/the-open-door')
        data = story.load(folder / 'story.json')
        config = browser.settings(data, browser.read(folder / 'game.json'))
        self.assertEqual(config['opening'], ['arin', 'tavi'])
        self.assertEqual(len(data['roster']), 6)
        self.assertEqual(set(config['modes']), set(browser.MODES))

    def test_outside_asset_directory(self):
        with self.assertRaisesRegex(ValueError, 'external'):
            browser.source(self.pack, '../outside')
