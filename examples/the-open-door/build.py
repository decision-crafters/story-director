"""Build the reference arcade from trusted local assets and two source checkouts."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--character-engine', type=Path, required=True, help='Trusted checkout with npm ci completed')
    parser.add_argument('--kit', type=Path, required=True, help='Extracted six-fighter Ikemen kit')
    parser.add_argument('--media', type=Path, help='Extracted, complete episode. Omit for arcade only.')
    parser.add_argument('--fonts', type=Path, help='Optional Open Sans directory with notices')
    parser.add_argument('--out', type=Path, required=True, help='New local output directory')
    args = parser.parse_args()
    out = args.out.resolve()
    if out.exists():
        parser.error('Choose a new output directory')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        work = Path(temp)
        pack = work / 'pack'
        release = work / 'release'
        release.mkdir()
        game = release / 'game'
        ce = args.character_engine.resolve()
        example = ce / 'examples' / 'the-open-door' / 'pack.json'
        subprocess.run(['node', ce / 'src/exporters/browser/pack.mjs', example,
                        args.kit.resolve(), pack], cwd=ce, check=True)
        subprocess.run(['node', ROOT / 'plugins/browser-fighter/check.cjs', pack], check=True)
        manifest = HERE / ('game.json' if args.media else 'arcade.json')
        command = [sys.executable, '-m', 'story_director', '--file', HERE / 'story.json',
                   'game', manifest, '--pack', pack, '--out', game]
        if args.media:
            command.extend(['--media', args.media.resolve()])
        if args.fonts:
            command.extend(['--fonts', args.fonts.resolve()])
        subprocess.run(command, cwd=ROOT, check=True)
        shutil.copyfile(HERE / 'PLAY.md', game / 'PLAY.md')
        archive = release / 'The-Open-Door.zip'
        with ZipFile(archive, 'x', compression=ZIP_DEFLATED, compresslevel=3) as zipped:
            for path in sorted(game.rglob('*')):
                if path.is_file():
                    zipped.write(path, path.relative_to(game))
        with ZipFile(archive) as zipped:
            bad = zipped.testzip()
            if bad:
                raise ValueError(f'Corrupt archive member {bad}')
        release.rename(out)
    print(out / 'The-Open-Door.zip')


if __name__ == '__main__':
    main()
