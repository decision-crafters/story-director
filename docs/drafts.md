# Prompt to rehearsal

Choose a title, an opening conflict and a decision worth making even after a win. Tell the writer what the audience should see and which details to preserve.

The draft command recognizes counts like “six fighters”, “6 characters” and “two players”. Defaults are six fighters and two player slots. You can also pass `--fighters 6 --players 2`. Conflicting counts fail. Drafts support 2–12 fighters, with six combat kits that repeat for larger casts. Each fighter gets a style, suggested appearance, clue, signature move and a rule in the text arena. A new cast receives IDs such as `fighter1`.

## Use a writing assistant

This path works with a chat assistant that can produce JSON. The following shell example keeps the brief and response outside version control.

```sh
mkdir -p private
premise="Six characters and two players. A courier and a rival fight over a letter that could end a strike. Let the stamp reveal who mailed it."
python3 -m story_director draft "$premise" --title "Last Return" --brief > private/brief.txt
```

Give the brief to the assistant. Save its JSON response as `private/reply.json` without Markdown fences. For a new story with a returning cast, add `--cast private/previous.json` to **both** draft commands. That file must be a valid rehearsal. Review the brief before sharing it because it includes the prompt and returning roster.

```sh
python3 -m story_director draft "$premise" --title "Last Return" --response private/reply.json --out private/story.json
python3 -m story_director --file private/story.json review --html private/review.html
```

## Generate directly with a local model

If Ollama is running locally with a downloaded text model, substitute its installed name for MODEL. No model is bundled. The client posts the brief to the local Ollama chat endpoint on port 11434 only when explicitly selected. Choose a local model if the material must stay on your machine.

```sh
python3 -m story_director draft "$premise" --title "Last Return" --ollama MODEL --out private/local.json
```

The model supplies prose and names. The compiler assigns IDs and legal kits, preserves returning IDs, names, specials and kits, and requires three scenes, two distinct decisions and four different ending texts. A malformed response stops the command. Use the brief workflow to revise it. Generation cannot set approval or overwrite an existing output. Review the writing for continuity and quality.

## Rehearse before artwork

In the HTML file, expand an action under either winner to compare outcomes. Save notes before closing. Choices on the page are previews. They do not update the JSON file.

```sh
python3 -m story_director --file private/story.json duel
python3 -m story_director --file private/story.json duel --controllers human cpu
python3 -m story_director --file private/story.json league --save runs/league.json
```

The duel is a turn-based text test. A draw requests a rematch. The league checks all ordered pairs with both controller assignments.

## How a future Ikemen GO launcher could work

The draft contains no game sprites or move files. A playable release needs a compatible game build, stage and installed fighter folders such as `chars/fighter1/fighter1.def`, with the associated sprite, animation, command and state files. Keep the internal names aligned with story IDs. Use a separate game folder to avoid modifying a player's existing setup.

With real fighters installed, Quick VS can load the opening pair directly. These are illustrative arguments for the game executable, run from the game folder. They do not require adding menu entries to the existing select screen.

| Mode | Arguments |
| --- | --- |
| Player vs CPU | `-p1 fighter1 -p2 fighter2 -p2.ai 4 -rounds 1 -log round.txt` |
| Two local players | `-p1 fighter1 -p2 fighter2 -rounds 1 -log round.txt` |
| CPU vs CPU | `-p1 fighter1 -p2 fighter2 -p1.ai 4 -p2.ai 4 -rounds 1 -log round.txt` |

Use a fresh log path per match. The existing `log` command can import one decisive round for the opening pair. An integrated launcher, selectable game roster, external model controls and fighter export are future work.
