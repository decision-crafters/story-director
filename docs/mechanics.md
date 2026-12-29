# Optional combat mechanics

Pick one moment the player can influence. In *The Open Door*, Vesper’s shoulder cracks to reveal the harness underneath. Let the player spend the last of his meter to expose the core. His new armor is faster and more vulnerable. An opponent can bait the heavy strike and guard it.

## Mix styles in one game

Arin needs room to build meter. Vesper can interrupt that charge or save a bar to launch Arin. Both share the stage, clock and resource limits. Their decisions differ.

```sh
python3 -m story_director --file examples/the-open-door/story.json mechanics --mechanics mixed --fighter-style arin=powerhouse --fighter-style vesper=crossover --out private/mixed.json
```

The [sample output](../examples/the-open-door/mixed.json) contains only the named fighters. An explicit assignment list selects the entire export subset. The source story, its opening pair and the other fighters stay unchanged. To propose the same styles while drafting, pass the same flags to `draft` with `--cast examples/the-open-door/story.json`. Check the resulting HTML roster with `review --html` before exporting. Export with no new flags to preserve a saved plan.

| Individual style | Rule | Current IKEMEN GO kit |
| --- | --- | --- |
| powerhouse | Hold C to charge into a temporary powered form. Release or take a hit to stop charging. | Arin |
| crossover | Z on hit, then X and one bar for the aerial pursuit. No low-health gate. | Vesper |
| patina | Low-health transformation unlocks the same pursuit without spending a bar per cancel. | Vesper |

Without assignments, mixed mode starts with known fighter defaults and looks for charge or aerial-combo cues in individual bios. If nothing matches, it proposes contrasting styles for the opening pair. Check any unmatched cast members before export. Unknown combinations remain design only. Duplicate IDs, unrecognized styles and missing fighters are rejected. The roster’s descriptive `style` stays intact. The separate mechanics entry holds the gameplay preset and its parameters.

The individual crossover style adds a solo combo. The game-wide `--mechanics crossover` option below also proposes future team moves. Neither changes the number of players. Character Engine can pack a reviewed mixed roster with `npm run mechanics:pack -- PLAN.json KIT_ROOT --roster --out NEW_FOLDER`. The authoring flags do not add combat code to the browser game or text simulator.

## Start with a story

```sh
python3 -m story_director draft "Six fighters, two players. A monument breaks its armor during a crossover duel." --cast examples/the-open-door/story.json --mechanics auto --out private/story.json
python3 -m story_director --file private/story.json review --html private/roster.html
```

Draft defaults to `off`. With `auto`, local keyword matching proposes shared rules from the prompt and individual rules from each fighter’s look, move and story. It can miss context or negation. Review the roster and edit the plan. A rule in the prompt can affect everyone, so use a fighter-specific export for a single change. A portable model brief also accepts the flag.

## Try a specific mechanic

```sh
python3 -m story_director --file examples/the-open-door/story.json mechanics --fighter vesper --mechanics transformation,crossover --out private/mechanics.json
```

Compare the [sample plan](../examples/the-open-door/vesper-mechanics.json). Omitting the flag on the export uses the saved plan if present, otherwise it runs auto. A new output file protects reviewed work. The plan is optional authoring data. Existing combat profiles, player count, story branches and browser gameplay stay unchanged.

| Choice | What to review |
| --- | --- |
| transformation | Health gate, alternate form and defense cost |
| air-combo | Heavy strike into a launch on hit. Guard or evade to deny it |
| crossover | Air combo plus four team ideas below |
| team-assist | Brief partner attack with a cooldown |
| active-switch | Change partners during an attack |
| counter-switch | Spend team meter to escape pressure outside supers |
| team-finisher | Cash out shared meter for a joint attack |
| awakening, stance-switch, flight, summon, corruption, supernatural, time-control, boss-phase, fusion | Additional design proposals |

[Capcom’s Marvel vs. Capcom Infinite guide](https://game.capcom.com/manual/mvsci/en/xone/page/2/2/) distinguishes an offensive switch during a move from a defensive switch that consumes resources. Keep those options separate when deciding team size, reserve fighters, meter ownership and cooldowns.

## Hand off a reviewed plan

Character Engine accepts the story or its exported `combat-mechanics/1` JSON via `npm run mechanics:pack`. Arin’s energy charge and Vesper’s transformation and air combo have IKEMEN GO implementations. Team mechanics are proposals even in the crossover preset. A solo test cannot validate a partner assist. Design-only fighter rules need to be removed from the production plan or implemented first. Test the same inputs on the baseline, a clean hit, a guard and a miss. Record the story consequence only if the game actually reports the event.

## Gimmicks and additional animation frames

Use “gimmicks” in a draft prompt or choose `--mechanics gimmicks`. The default is at least three distinct moves. Story Director looks for doorways, bells, time, reflections, bindings and fire in the selected fighter’s bio and the premise. It includes every matched family, then fills gaps with proposals for review. Unmatched suggestions are labeled `proposal`. This is a small offline catalogue. A writing or art assistant can propose original alternatives. Review the moves and update the adapter before promising them in play.

The first fighter with “boss” in the role is the default target. Otherwise the last roster slot is used. For an existing story, choose an ID explicitly. The CLI supports an explicit `--gimmick-count` from 1 through 6. A draft with `--mechanics off` disables detection.

```sh
python3 -m story_director --file examples/the-last-warden/story.json mechanics --mechanics gimmicks --fighter warden --out private/warden.json
python3 -m story_director --file examples/the-last-warden/story.json mechanics --mechanics gimmicks --fighter warden --frame-brief --out private/warden-frames.txt
```

The [reference story](../examples/the-last-warden/story.json) and [reviewed layout](../examples/the-last-warden/mechanics.json) pair Arin with a supernatural shadow of Vesper. The door he failed to hold becomes a teleport. The bell he caught becomes a low wave. Stolen seconds become a close-range time stop. The Warden adapter needs all three. Other combinations are design proposals.

For a new concept, try `python3 -m story_director draft "Two fighters. A boss with mirror and flame gimmicks." --brief` in any writing harness. The story brief instructs the model to seed visible actions in the existing JSON structure. After drafting, run `python3 -m story_director --file STORY mechanics --frame-brief` to hand an artist or rendering agent the actual per-move file list. The text tool generates instructions, while Character Engine renders the supported reference kit.

Each move adds four illustrated poses and four transparent effects for each of anticipation, active motion and recovery. Three moves therefore require **36 fighter PNGs plus 36 effect PNGs**. These are extra assets beyond the standard movement, hit reactions and attacks. Verify anchors, facing, onset of damage, counterplay and return to guard.
