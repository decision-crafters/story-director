"""Build a local, static two-slot game from a Character Engine browser pack."""
import json
from pathlib import Path
import re
import shutil
import tempfile

from . import story
from .episode import fingerprint

PLUGIN = Path(__file__).resolve().parents[1] / 'plugins' / 'browser-fighter'
MODES = ('local', 'cpu', 'watch', 'story')
DEFAULT_KEYS = [
    'KeyW KeyS KeyA KeyD KeyF KeyG KeyH KeyV KeyB KeyN'.split(),
    'ArrowUp ArrowDown ArrowLeft ArrowRight KeyU KeyI KeyO KeyJ KeyK KeyL'.split(),
]


def source(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file() or not path.stat().st_size:
        raise ValueError(f'Missing, empty or external asset {name}')
    return path


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def settings(data, config):
    story.production_check(data)
    modes = config['modes']
    if config['format'] != 'browser-game/1' or not isinstance(modes, list) or not modes:
        raise ValueError('Expected browser-game/1 with at least one mode')
    if any(mode not in MODES for mode in modes) or len(modes) != len(set(modes)):
        raise ValueError('Unknown or repeated mode')
    if data['fighters'] > 6:
        raise ValueError('This character selector supports two to six fighters')
    humans = config.get('storyHumans', 1)
    if type(humans) is not int or humans not in (0, 1, 2):
        raise ValueError('Choose zero, one or two human controllers in Story')
    keys = config.get('keys', DEFAULT_KEYS)
    if not isinstance(keys, list) or len(keys) != 2 or any(
            not isinstance(row, list) or len(row) != 10 for row in keys):
        raise ValueError('Expected two keyboard layouts with ten keys each')
    flat = keys[0] + keys[1]
    if any(not re.fullmatch('Key[A-Z]|Digit[0-9]|Arrow(Up|Down|Left|Right)', k)
           for k in flat) or len(set(flat)) != 20:
        raise ValueError('Use distinct letter, digit or arrow key codes')
    return dict(title=data['title'], opening=data['opening'], stage=config['stage'],
                modes=modes, keys=keys, storyHumans=humans, chapter=config.get('chapter', 'Story'),
                question=data.get('question', 'What happens next?'), prompt=config.get('prompt', ''))


def story_clips(data, config, game, media, dest):
    # Match clips by identity. The first recording can be a win for either side.
    index = read(source(media, 'episode.json'))
    if index['title'] != data['title']:
        raise ValueError('Episode title does not match this story')
    clips = {}

    def copy(name, target):
        path = source(media, name)
        shutil.copyfile(path, dest / target)
        if fingerprint(dest / target) != index['sha256'][name]:
            raise ValueError(f'Episode checksum mismatch for {name}')

    dest.mkdir()
    copy(index['opening'], 'opening.mp4')
    copy(index['decision'], 'decision.jpg')
    if 'captions' in index:
        copy(index['captions'], 'opening.vtt')
        game['captions'] = (dest / 'opening.vtt').read_text(encoding='utf-8')
    for take in index['takes']:
        match = take['match']
        if match['players'] != data['opening'] or match['winner'] not in data['opening']:
            raise ValueError('Episode opening pair or winner mismatch')
        for key, route in take['outcomes'].items():
            clips[match['winner'], key] = route['clip']
    game['routes'] = []
    for winner in data['opening']:
        match = dict(players=data['opening'], winner=winner)
        routes = []
        for key in story.route(data, match)['options']:
            if (winner, key) not in clips:
                raise ValueError(f'Missing ending for {winner} / {key}')
            result = story.route(data, match, key)
            name = f'ending-{sum(map(len, game["routes"])) + len(routes) + 1}'
            copy(clips[winner, key], name + '.mp4')
            routes.append(dict(id=key, state=result['state'], clip=name,
                               label=config.get('labels', {}).get(key, key)))
        game['routes'].append(routes)


def encode(value):
    # A quoted JSON string preserves even keys like __proto__ as data.
    return 'JSON.parse(' + json.dumps(json.dumps(value, separators=(',', ':'), allow_nan=False)) + ')'


def pack_assets(data, pack, assets):
    index = read(source(pack, 'manifest.json'))
    ids = {fighter['id'] for fighter in data['roster']}
    if (index['format'] != 'browser-fighter/1' or len(index['fighters']) != len(ids)
            or set(index['fighters']) != ids):
        raise ValueError('Character pack must match the reviewed roster')

    def checked(name):
        path = source(pack, name)
        if fingerprint(path) != index['sha256'][name]:
            raise ValueError(f'Character pack checksum mismatch for {name}')
        return path

    roster = read(checked('roster.json'))
    if [f['id'] for f in roster['roster']] != index['fighters']:
        raise ValueError('Pack index and roster disagree')
    assets.mkdir()
    shutil.copyfile(checked('stage.png'), assets / 'stage.png')
    for fighter in roster['roster']:
        key = fighter['id']
        if not fighter['preview'] or not fighter['portrait'] or not 0 < fighter['scale'] <= 4:
            raise ValueError(f'Invalid selection data for {key}')
        payload = read(checked(f'fighter-{key}.json'))
        if not payload['a'] or not payload['sprites']:
            raise ValueError(f'Empty move set for {key}')
        js = f'register({json.dumps(key)},{encode(payload)})'
        (assets / f'fighter-{key}.js').write_text(js, encoding='utf-8')
    return roster


def build(data, manifest, pack, out, media=None, fonts=None):
    config = read(Path(manifest))
    game = settings(data, config)
    if 'story' in game['modes'] and not media:
        raise ValueError('Story mode requires --media with a complete episode')
    out = Path(out)
    if out.exists():
        raise ValueError('Choose a new output directory')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp) / 'game'
        root.mkdir()
        for file in ('index.html', 'style.css', 'duel.js', 'play.js'):
            shutil.copyfile(PLUGIN / file, root / file)
        if 'story' in game['modes']:
            story_clips(data, config, game, Path(media), root / 'story')
        assets = root / 'assets'
        roster = pack_assets(data, Path(pack), assets)
        if fonts:
            for file in ('OpenSans-ExtraBoldItalic.ttf', 'OpenSans-CondBold.ttf',
                         'Apache-2.0', 'font-notice.txt'):
                shutil.copyfile(source(Path(fonts), file), assets / file)
        else:
            css = root / 'style.css'
            css.write_text(re.sub(r'@font-face\s*\{[^}]+\}', '', css.read_text(encoding='utf-8')),
                           encoding='utf-8')
        js = 'const {roster,sounds}=' + encode(roster) + ',game=' + encode(game)
        (assets / 'roster.js').write_text(js, encoding='utf-8')
        hashes = {p.relative_to(root).as_posix(): fingerprint(p)
                  for p in sorted(root.rglob('*')) if p.is_file()}
        (root / 'checksums.json').write_text(json.dumps(hashes, indent=2), encoding='utf-8')
        root.rename(out)
    return dict(player=str(out / 'index.html'), modes=game['modes'], fighters=data['fighters'])
