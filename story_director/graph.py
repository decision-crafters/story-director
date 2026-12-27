"""Replay an episode graph using ordered fight receipts and named choices."""
import argparse
import json
from pathlib import Path

from . import ikemen


def direct(story, files, choices=None, *, result=ikemen.result):
    current = story['start']
    choices = choices or {}
    scenes, matches, decisions, visited = [], [], {}, set()
    while True:
        if current in visited:
            raise ValueError('Cycle without an ending')
        visited.add(current)
        node = story['nodes'][current]
        scenes.append({'clip': node['clip']})
        if 'ending' in node:
            if len(matches) != len(files) or decisions != choices:
                raise ValueError('Unused match or choice')
            return dict(title=story['title'], ending_id=current, ending=node['ending'],
                        state=node['state'], scenes=scenes, matches=matches, choices=decisions)
        if 'fight' in node:
            if len(matches) >= len(files):
                raise ValueError('Missing fight result')
            game = result(files[len(matches)], node['fight'])
            key = game['winner']
            matches.append(game)
            scenes.append({'fight': len(matches)})
        else:
            name = node['choice']
            key = choices.get(name)
            decisions[name] = key
        if key not in node['next']:
            raise ValueError(f'Unresolved decision at {current}')
        current = node['next'][key]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story", type=Path)
    parser.add_argument("logs", nargs="*", type=Path)
    parser.add_argument("--choices", type=json.loads, default={})
    args = parser.parse_args()
    try:
        graph = json.loads(args.story.read_text(encoding="utf-8"))
        print(json.dumps(direct(graph, args.logs, args.choices), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
