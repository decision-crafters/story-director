# Story Director

Rehearse a fighting story with two players. The match decides who wins. A player or audience decision can still change what happens next.

This prototype runs text duels, tests two locally trained policies against each other and reads completed Ikemen GO rounds. It runs offline by default with Python 3.10+ and the standard library. It does not generate artwork, render video or send inputs to a live game.

## Start a new game

**[Open the New Game prompt](prompts/new-game.md)** · [Plain text](https://raw.githubusercontent.com/open-fighter-labs/story-director/main/prompts/new-game.md)

Bring one idea, a detailed brief, or just a desire to play something new. The prompt helps you choose a direction and plan the first playable test. You can start in a chat without installing anything.

If your assistant can read GitHub, copy this line and add your idea.

```text
Help me design a new game using https://github.com/open-fighter-labs/story-director/blob/main/prompts/new-game.md
```

If it can’t open links, paste the [full prompt](prompts/new-game.md) into your chat or coding assistant. Try adding something like *“Six rival chefs fight over the last ingredient. I want two people to play on one keyboard.”*

## Build a playable example

[The Open Door](examples/the-open-door/) is a six-fighter reference project. Review the cast or try a text duel with a clean checkout. Supply a local Character Engine kit to build a two-player browser arcade. Add a complete recorded episode to play through four possible story endings.

- [Browser game plugin](plugins/browser-fighter/) covers controller assignments, combat data and local packaging.
- [Recorded episodes](docs/episodes.md) use actual Ikemen GO results.
- [Story Director skill](SKILL.md) describes the review and handoff workflow.

## Draft a story from a prompt

Run from the repository root with Python 3.10 or newer. This example uses the offline template.

```sh
python3 -m story_director draft "Six fighters and two players. A courier races a rival to recover a missing letter." --title "Last Return" --out private/letter.json
python3 -m story_director --file private/letter.json review --html private/review.html
python3 -m story_director --file private/letter.json duel --controllers human cpu
```

Open the review file in a browser to read the opening, review the cast and explore four endings. Only the first two fighters advance the story in this rehearsal. Use `duel --pair fighter3 fighter4` for free play with a fresh cast.

The offline templates are limited to two plot structures. For original writing from a detailed premise, use [a writing assistant or a local Ollama model](docs/drafts.md). Every output starts as a draft.

## Give a boss supernatural gimmicks

[The Last Warden](docs/mechanics.md#gimmicks-and-additional-animation-frames) turns three story cues into playable moves. Ask for gimmicks and Story Director plans at least three by default. Export `--frame-brief` for the additional poses and effects.

## Mix fighting styles in one game

[Compare Arin’s powerhouse style and Vesper’s crossover style](docs/mechanics.md#mix-styles-in-one-game). Use `--mechanics mixed` on a draft or an existing story. [The two-fighter plan](examples/the-open-door/mixed.json) can build both IKEMEN GO kits together in Character Engine.

## Give a fighter an optional mechanic

[Plan a transformation or crossover combo](docs/mechanics.md) from a backstory with `draft --mechanics auto`. Use `--mechanics transformation,crossover` for an explicit proposal. The default is off. [Vesper’s example](examples/the-open-door/vesper-mechanics.json) separates playable IKEMEN GO rules from team ideas.

## Review a fighter benchmark

Start each new playable fighter against stock Kung Fu Man in IKEMEN GO. Review the [sequence](SKILL.md#first-opponent-for-every-new-fighter) before roster fights. The `benchmark` command never changes your story opener. Without reports it lists the plan. Supply a separate Character Engine `smoke` report per fighter with `--smoke`. Only ten-round evidence counts toward `tested`. The `validation` entries reflect evidence supplied on this invocation. Check throws manually. Saving the cast preserves combat profiles, never a permanent approval.

```sh
python3 -m story_director --file examples/the-open-door/story.json benchmark
python3 -m story_director --file examples/the-open-door/story.json benchmark --smoke private/arin-first/report.json
```

Run the ten-round level-8 Kung Fu Man test in Character Engine. Verify the directory there first. Copy the complete evidence folder locally, including all ten result and state logs. Use one or more reports for the selected roster.

```sh
python3 -m story_director --file examples/the-open-door/story.json benchmark private/arin-kfm/report.json --smoke private/arin-first/report.json --save-cast private/reviewed-cast.json
python3 -m story_director --file private/reviewed-cast.json review --html private/reviewed-cast.html
python3 -m story_director draft "Six fighters return to a different city" --cast private/reviewed-cast.json --out private/next-story.json
```

The reader checks identity, side order, AI levels, log digests and results. Character Engine owns the telemetry calculations. Only the profile carries forward, including the fighter’s combo target, power-up preference and state mappings. Reuse requires matching IDs, names and signature moves. A changed kit needs fresh evidence. Existing stories and decisions stay intact. The command reports untested cast members and does not route the training results to endings.

## Play the six-fighter example

Run these from the repository root.

```sh
python3 -m story_director review
python3 -m story_director duel
```

Pass the keyboard between players at each prompt. Each types a move with input hidden, then presses Enter. Both moves resolve together. You start with 12 life. Strike beats throw, throw beats block and block counters strike. Focus builds two meter. At three meter you can spend it on your fighter's special. The round ends on a knockout or after 18 turns.

Red and Blue open the story. A tie requests a rematch. After a decisive duel, pick north or south. Any other ordered pair plays an exhibition without changing the story.

| Fighter | Special | Effect |
| --- | --- | --- |
| Red | Rush | Five damage unless blocked |
| Blue | Reversal | Punishes throws and specials |
| Green | Break | Hits harder against a block |
| Gold | Mend | Restores up to three life |
| Teal | Drain | Removes meter on hit |
| Silver | Echo | Punishes strikes and focus |

## Change who controls each fighter

```sh
python3 -m story_director duel --pair gold teal --controllers human cpu
python3 -m story_director duel --controllers predictor q --choice north
python3 -m story_director league --seed 17 --save runs/trials.json
python3 -m unittest discover -v
```

The two slots independently accept a human, a scripted CPU, a tabular Q-learning policy or an opponent predictor. Training runs locally on demand. The league tests 15 pairs in both player orders with both model assignments, for 60 bouts. Mirrored bouts share the same learned policies. Treat the results as a reproducible mechanics check. See [controller and result interfaces](docs/controllers.md) for the model adapter.

## Edit a rehearsal manually

Copy [six.json](examples/six.json) into a local project. Edit the roster, fighter count, opening pair and choices for each winner. Use two player slots even when there are more playable fighters. Each fighter needs a unique lowercase ID, name, kit and special name. A written prompt can accompany the file as context. The engine uses the structured fields.

```sh
mkdir -p private/my-story
cp examples/six.json private/my-story/story.json
python3 -m story_director --file private/my-story/story.json review
python3 -m story_director --file private/my-story/story.json check
```

Keep review set to `draft` until the cast is approved. The check intentionally exits with code 2 for drafts. Setting `review` to `approved` permits asset planning. No command starts a render. Keep stories, assets and exports under ignored `private/` and match receipts under ignored `runs/`. Git ignores prevent accidental commits, but do not encrypt files.

## Replay a finished fight

Use a single-round Ikemen GO text log with the exact two opening IDs in order. The included [sample](examples/round.txt) is synthetic. A log must record one decisive round with consistent life, winner and side fields. The receipt identifies the source by filename and SHA-256.

```sh
python3 -m story_director log examples/round.txt --choice south
python3 -m story_director.graph examples/episode.json examples/round.txt --choices '{"gesture":"bow"}'
```

The first command routes a rehearsal. The second runs a separate [episode graph](examples/episode.json) for longer stories. A fight node follows the actual winner ID, a choice node follows a named decision and an ending carries state forward. Supply one log per fight in story order. The graph returns a timeline of clip IDs and fight references. Missing results, mismatched opponents, unused decisions and cycles stop the replay.

## Package an interactive episode

With an approved rehearsal, an opening film, at least one recorded duel and its Ikemen log, you can [build a browser player](docs/episodes.md). The viewer watches the duel and then decides what the winner's world looks like. Changing the choice preserves the fight result. A rematch plays another recording when available.

```sh
python3 -m story_director --file private/my-story/story.json episode private/my-story/media.json --out private/my-story/player
```

Packaging copies existing media. Keep the output private until every included branch and match log is ready to share.

## License

The source code and documentation are available under the [MIT License](LICENSE). The license covers the tools you use to build an episode. Your stories, fighter kits, fonts, and recordings keep their own terms when you package them with Story Director.
