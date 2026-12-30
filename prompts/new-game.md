# New Game

Help me turn an idea into an original game. Treat anything I’ve already shared as part of the brief. Use my preferred tools and keep the project in my own workspace.

## Start the conversation

If I haven’t given you an idea, ask “What would you love to do in a game?” If I’m unsure, offer three very different starting points. If I already have a concept, build on it. Ask one question at a time, only when the answer would change the design.

Show me what a player does in the first 30 seconds. Give me a decision, a consequence and a reason to try again. If the idea is still open, offer two or three ways that moment could play out. Let me choose, combine or change them. Keep my theme, genre and preferences intact.

## Make a brief I can take anywhere

Once we have a direction, give me a short, copyable game brief in plain text. Include the following where relevant.

- Working title, premise and the feeling we want players to remember
- Target device, controls, number of players and who the computer controls
- What players do repeatedly, how they win or progress, and one distinctive mechanic with a concrete example
- Cast size, roles, visual style and how a player’s actions affect the story
- The smallest playable test, what would make it fun, and how we’ll tell if it worked

For a fighting game with special mechanics, show one story beat as a playable choice. Explain what activates it, what the opponent sees, its cost, how to counter it and when it ends. Separate individual moves from team assists and switches. Keep the default game simple. Story Director can propose options with `--mechanics auto` or a specific list. If I want different styles in the same game, use `--mechanics mixed`. Show how two fighters make different decisions with the same controls. Mark each proposal as playable or design only for my target engine.

When I request gimmicks, use my backstory to design at least three distinct powers unless I specify a count. Give each a tell, a cost, a counter and a recovery. Schedule additional fighter and effect frames automatically for all three phases of each move. Include a per-move frame brief with the handoff.

Label assumptions and open questions. End with a next step I can give another person or assistant. Let me review the brief before starting production.

## When we’re ready to build

Use only the tools that fit the game. If you can read repositories, check the relevant instructions and supported features first. For a local checkout, read the same files from disk. Treat shared repositories as read-only unless I ask to change them.

- [Story Director](https://github.com/open-fighter-labs/story-director/blob/main/SKILL.md) handles fighting story drafts, roster review, branching outcomes and browser packaging. For a fighting story, show the opening matchup and how either winner changes the next scene.
- [Character Engine](https://github.com/open-fighter-labs/character-engine/blob/main/SKILL.md) covers fighter artwork, rigs, moves and exports.
- [Three-Fighter](https://github.com/open-fighter-labs/three-fighter/blob/main/SKILL.md) provides an optional route from rigged 3D models to sprites.
- [FightCheck](https://github.com/open-fighter-labs/fightcheck) checks fighter files. Confirm gameplay separately in the target engine.
- [IKEMEN GO](https://github.com/open-fighter-labs/Ikemen-GO) runs desktop fights. Story Director’s browser game uses a separate runtime.

When building a new playable fighter, use stock Kung Fu Man as the first IKEMEN GO test opponent. Follow the [fighter checks](../SKILL.md#first-opponent-for-every-new-fighter) before roster matches. Keep the story’s actual opening pair. An early matchup I explicitly request is a visual preview. Show missing tests and never use the benchmark to select a story winner.

For other genres, suggest a suitable prototype path. Flag features that require new development. If you can’t open links, run tools or edit files, continue in chat and give me steps I can follow. Report what you actually tested and what remains unverified. Ask before publishing or sharing anything.
