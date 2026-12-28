---
name: story-director
description: Rehearse an original fighting story, review its roster, route verified Ikemen GO results, and package recorded episodes or playable browser games with a Character Engine roster. Use The Open Door as the first working example.
---

# Story Director

Work from the repository root. Use Python 3.10+ for the director, Node 24 for combat tests and a trusted Character Engine checkout for sprite conversion. Read the [reference build](examples/the-open-door/README.md) before packaging.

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
