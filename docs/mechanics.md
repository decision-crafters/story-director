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
