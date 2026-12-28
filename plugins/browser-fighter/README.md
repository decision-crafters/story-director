# Browser fighter

This built-in plugin packages a static game for one device. The simulation runs locally at 60 ticks per second. The packager uses the Python standard library. Browser playback uses Canvas, WebP and optional H.264 video. No hosting provider, optional Python modules or online service is required.

## Assemble from an existing pack

Run in Story Director with an approved rehearsal and a local `browser-fighter/1` directory from Character Engine.

```sh
node plugins/browser-fighter/check.cjs ../character-engine/out/open-door
python3 -m story_director --file examples/the-open-door/story.json game examples/the-open-door/arcade.json --pack ../character-engine/out/open-door --out dist/arcade
```

Switch to [game.json](../../examples/the-open-door/game.json) and add `--media private/episode` for a live story. See the [full example](../../examples/the-open-door/README.md) for preparation. Point a static server at the output folder. Keep the whole folder together.

## Configuration

| Field | Meaning |
| --- | --- |
| format | `browser-game/1` |
| stage | Arena display name. The actual stage image comes from the Character Engine manifest. |
| modes | Any nonempty subset of local, cpu, watch, story. The first listed mode opens by default. |
| storyHumans | Zero for CPU vs CPU, one to control the first fighter, two for local versus. Defaults to one. |
| keys | Optional two arrays of ten distinct browser key codes. Order is up, down, left, right, light, medium, heavy, dash, signature, power. Letters, digits and arrows are supported. |
| chapter, prompt, labels | Optional chapter title, decision hint and a map from choice IDs to button text. |

The rehearsal owns the title, opening order, question and outcomes. The browser pack owns the selection order, previews, combat data, hit and guard cues, move names and power effects. The selector holds two to six fighters. A card with a counter move intercepts an incoming attack. The browser CPU uses scripted tactics. Physics, combo timing and targeting may differ from desktop Ikemen GO.

Story mode requires an episode with matching title and ordered opening pair. It maps clips by winner and decision ID, independent of recording order. Only the opening, optional captions, decision image and relevant endings are copied. The game can run without any recorded duels in its output. Branches and captions are readable in the delivered files.

Use trusted local packs. The builder checks file digests against the supplied manifests. This detects changed files but does not establish authorship or verify video content. Output files are generated in a temporary directory and moved into place upon success. The game writes no remote data. Save result downloads a local `browser-fighter/1` match record.
