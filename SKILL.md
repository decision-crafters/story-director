---
name: story-director
description: Help someone start a new game from an idea. Rehearse an original fighting story, plan mixed fighting styles, review its roster, review fighter profiles and Kung Fu Man benchmarks, route verified Ikemen GO results, and package recorded episodes or playable browser games with a Character Engine roster. Use The Open Door as the first working example.
---

# Story Director

For a new game idea, start with [New Game](prompts/new-game.md). The conversation can run in any chat. Carry the reviewed brief into the applicable workflows below.

Work from the repository root. Use Python 3.10+ for the director, Node 24 for combat tests and a trusted Character Engine checkout for sprite conversion. Read the [reference build](examples/the-open-door/README.md) before packaging.

## First opponent for every new fighter

Default to **stock Kung Fu Man (`kfm`) first** for IKEMEN GO gameplay, including new bosses, variants and roster members. Test one fighter at a time. Solo artwork and motion review can come first.

1. Run a static [FightCheck scan](https://github.com/open-fighter-labs/fightcheck) and inspect the 63 required sprite IDs, including the 11 throw IDs. Resolve missing poses and check anchors.
2. With Kung Fu Man as P1 and the challenger as P2, check guard, damage, throw action 820, landing and return to control at center and near the edge.
3. Run one clean CPU round with the challenger as P1 against Kung Fu Man. Use level 8 on both sides, Training Room and 99 seconds. Review it separately.
4. Run ten fresh level-8 rounds with five starts per side. Keep losses and draws. No minimum wins. Review missing observations and warnings before moving to roster matchups. Certification is optional.

If the creator explicitly requests another opponent for an early visual review, label it **preview only**. Leave untested checks pending. If stock KFM or IKEMEN GO is unavailable, report the gap without substituting another fighter. Keep KFM out of exported packs and story casts. Browser matches cannot satisfy desktop checks.

## Optional fighter mechanics

Leave mechanics off unless requested. Use [the mechanics guide](docs/mechanics.md) for auto suggestions, explicit rules and mixed styles. Keep each fighter’s art, narrative fighting style and combat profile intact.

For different styles in one fight, use `--mechanics mixed` and repeat `--fighter-style ID=STYLE` to select just the requested fighters. Review each fighter’s input, cost, visible change, counterplay and reset. Export the approved plan with its stable IDs. Check the target adapter before promising gameplay. Arin supports powerhouse and Vesper supports crossover or patina. Other pairings can be proposed for review. Hand the plan to Character Engine with `--roster`. Keep team mechanics, team size and controller count separate. Pause at the requested matchup before extending the cast.

## When a creator asks for gimmicks

Default to at least three distinct, playable ideas for the requested fighter. Use more if the backstory supports them and honor an explicit count. Connect every move to a story cue, input, cost or cooldown, visible tell, counter and recovery. Explain any extrapolation. Keep abilities on the intended fighter.

Use [the Last Warden workflow](docs/mechanics.md#gimmicks-and-additional-animation-frames). Export the plan and `--frame-brief` together. Include the extra artwork automatically in the handoff. Each move adds four distinct fighter poses and four separate effect PNGs for each of anticipation, active motion and recovery. With three moves that is 72 additional images. Keep ordinary movement and reaction frames. Ask the rendering agent to create and verify the sequences before claiming a playable kit. Use a controlled match to show each move and pause for review.

## Keep fighter benchmarks separate from story outcomes

Use `benchmark` without reports to list the roster checks. Pass Character Engine’s single-round report with `--smoke` and the ten-round report as a positional argument. A stored combat profile alone is never proof of testing. Review ten rounds, five from each side. Run the [benchmark intake](README.md#review-a-fighter-benchmark) with the evidence directory intact. Keep the fighter's combo target, power-up level and move IDs with their own cast entry. Use --save-cast and reuse the saved file with draft --cast. Show untested characters explicitly. A benchmark win cannot decide a scene, grant approval or replace the browser tests. Pause at any requested roster or fighter review.

## Decide what to produce

- For a story prompt, use the [draft workflow](docs/drafts.md). Check the requested fighter count, human controllers, game modes and intended device. The game uses two fighter slots, with two to six fighters in its selection screen.
- For a recording, use the [episode workflow](docs/episodes.md). A log determines the winner. The viewer makes a separate story decision.
- For a playable game, use the [browser fighter plugin](plugins/browser-fighter/README.md). Run combat live with keyboard, touch or standard controllers. Label the runtime accurately. A browser result cannot substitute for an Ikemen log.

## Review before production

1. Show the premise, roster, two opening IDs, distinct move sets and a consequence for each winner and choice. Favor action and visible consequences over explanatory dialogue. Respect the user's review checkpoints.
2. Keep new rehearsals in draft until approved. Use `python3 -m story_director --file STORY review --html private/review.html` and then the `check` command. The reference approval applies only to the supplied example.
3. Use the Character Engine skill for artwork, guard pose, rig, contacts, signatures and power-ups. Reuse approved material. Check the face, limb overlap, jump and landing, contact points and both player orientations. Match fighter IDs across repositories.
4. Build a local browser pack from the reviewed Ikemen kit. Keep large assets under ignored directories. For arcade play, an opening film and endings are optional. For Story mode, verify that the episode has footage for both winners and every decision. Reuse the approved opening and captions.
5. Run the test suite, check the real pack with `node plugins/browser-fighter/check.cjs PACK`, and exercise selection, both controllers, pause, victory, restart and saved results. Review each ending and confirm that changing a choice preserves the winner. Distinguish simulated inputs from hardware tests.
6. Deliver a playable local folder or ZIP. Record the tested revision, missing assets and limitations. Include links only for destinations actually used. Keep hosting and publication separate from local production.
