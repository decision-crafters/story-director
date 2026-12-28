"""Package an approved rehearsal with recorded Ikemen fights and filmed endings."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

from . import ikemen, story


def fingerprint(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def resolve(data, ids, log):
    """Keep the original receipt alongside a match in story coordinates."""
    pair = data['opening']
    names = [ids[key] for key in pair]
    if any(not isinstance(name, str) or not name.strip() for name in names) or names[0] == names[1]:
        raise ValueError('The two opening fighters need distinct Ikemen names')
    receipt = ikemen.result(log, names)
    winner = pair[names.index(receipt['winner'])]
    match = dict(players=pair, winner=winner)
    return dict(receipt=receipt, match=match, outcomes={
        key: story.route(data, match, key) for key in story.route(data, match)['options']
    })


def build(data, manifest, out):
    """Read a trusted local production manifest. Never modify source files."""
    story.production_check(data)
    manifest, out = Path(manifest), Path(out)
    config = json.loads(manifest.read_text(encoding='utf-8'))
    if out.exists():
        raise ValueError('Choose a new output directory')
    if not isinstance(config['takes'], list) or not config['takes']:
        raise ValueError('Supply at least one recorded fight')
    bundle = dict(title=data['title'], question=data.get('question', 'What happens next?'),
                  fighters={f['id']: f['name'] for f in data['roster'] if f['id'] in data['opening']},
                  takes=[], sha256={})
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        root = Path(temp) / 'episode'
        root.mkdir()

        def include(source, name):
            path = manifest.parent / source
            if not path.is_file() or not path.stat().st_size:
                raise ValueError(f'Missing or empty episode asset: {path.name}')
            shutil.copyfile(path, root / name)
            bundle['sha256'][name] = fingerprint(root / name)
            return name

        bundle['opening'] = include(config['opening'], 'opening.mp4')
        for key in ['poster', 'decision']:
            bundle[key] = include(config[key], key + '.jpg')
        if config.get('captions'):
            bundle['captions'] = include(config['captions'], 'opening.vtt')
            bundle['vtt'] = (root / bundle['captions']).read_text(encoding='utf-8')
        endings = {}
        for i, take in enumerate(config['takes'], 1):
            log = manifest.parent / take['log']
            entry = resolve(data, config['ids'], log)
            name = include(take['log'], f'round-{i}.txt')
            if bundle['sha256'][name] != entry['receipt']['sha256']:
                raise ValueError('Match log changed during packaging')
            entry['log'] = name
            entry['fight'] = include(take['video'], f'fight-{i}.mp4')
            winner = entry['match']['winner']
            for key, outcome in entry['outcomes'].items():
                route = (winner, key)
                if route not in endings:
                    endings[route] = include(config['endings'][winner][key],
                                             f'ending-{len(endings) + 1}.mp4')
                outcome['clip'] = endings[route]
                outcome['label'] = config.get('labels', {}).get(key, key)
            bundle['takes'].append(entry)

        payload = json.dumps(bundle, ensure_ascii=False, indent=2)
        (root / 'episode.json').write_text(payload, encoding='utf-8')
        template = Path(__file__).with_name('episode.html').read_text(encoding='utf-8')
        # Embed JSON for offline playback. Keep story text out of HTML syntax.
        page = template.replace('<!--episode-->', payload.replace('<', r'\u003c'))
        (root / 'index.html').write_text(page, encoding='utf-8')
        root.rename(out)
    return dict(player=str(out / 'index.html'), takes=len(bundle['takes']), endings=len(endings))
