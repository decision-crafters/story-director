# The Open Door

Arin Vale receives a medal. When the cameras turn toward him, a door opens onto the night Tavi Rook saved his life. The opening duel decides who wins. The person playing decides what Arin does with the medal.

This is the reference project for Story Director and [Character Engine](https://github.com/open-fighter-labs/character-engine/tree/main/examples/the-open-door). It has six fighters, two slots, a shared keyboard layout, CPU modes and four possible endings.

## Start with a clean checkout

Python 3.10+ is sufficient for these steps. Run all commands from the Story Director root.

```sh
python3 -m story_director --file examples/the-open-door/story.json review --html private/review.html
python3 -m story_director --file examples/the-open-door/story.json check
python3 -m story_director --file examples/the-open-door/story.json duel --controllers cpu cpu --choice reveal
python3 -m unittest discover
```

Open the review sheet to inspect the cast and outcomes. This text rehearsal works without media. The browser build below requires local assets.

## Build the game and ZIP

Use Node 24. Place a trusted Character Engine checkout in `../character-engine` with the browser exporter present. The tested exporter revision is `96e88d3`. Run `npm ci` in that checkout.

| Local input | Expected contents |
| --- | --- |
| `private/kit/` | Extract The-Open-Door-Six-Fighters.zip here. Check for `chars/od_arin/od_arin.sff` and `stages/open_door.sff`. |
| `private/episode/` | For Story mode, extract The-Open-Door-Phase-9.zip here. Check for `episode.json`, the opening, stills and four ending clips. |
| `private/fonts/` | Optional. Copy OpenSans-CondBold.ttf, OpenSans-ExtraBoldItalic.ttf, font-notice.txt and Apache-2.0 from the previous browser game's assets directory. System fonts work without this folder. |

The inputs are separate from Git. The following command exports browser data, verifies combat on both sides, checks every ordered matchup, packages the browser game and tests ZIP integrity. Choose a new destination for each build.

```sh
python3 examples/the-open-door/build.py --character-engine ../character-engine --kit private/kit --media private/episode --out dist/door
python3 -m http.server 8765 --bind 127.0.0.1 --directory dist/door/game
```

Open [the local game](http://127.0.0.1:8765/). The portable archive is `dist/door/The-Open-Door.zip`. See [controls](PLAY.md). Omit `--media private/episode` for the three arcade modes. Add `--fonts private/fonts` for the original typography.

## Rebuild the recorded player

If working from the original local recordings, copy [recordings.json](recordings.json) beside the corresponding files in `private/recordings/`. Check each video against its log. Use the [episode command](../../docs/episodes.md) to build the player. Each fighter needs a decisive win to cover both sides of the live game.

```sh
python3 -m story_director --file examples/the-open-door/story.json episode private/recordings/recordings.json --out private/episode
```

The recorded player keeps the two Ikemen matches. The playable Story mode reuses the opening and endings and simulates a new duel. Its JSON result includes the match, the selected choice and the resulting story state.

## Make another story

Copy [story.json](story.json) and [game.json](game.json) to a private project and reset review to draft. Change the characters, opening pair, question, choice IDs and consequences. Use matching fighter IDs in the Character Engine pack. See the [plugin settings](../../plugins/browser-fighter/README.md) to change stage, controls and modes. The example build script is specific to this cast.
