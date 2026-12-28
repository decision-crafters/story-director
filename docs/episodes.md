# From an Ikemen round to an interactive episode

The `episode` command packages a single story duel with a decision after the result. It uses the opening pair and outcomes in a reviewed rehearsal such as [six.json](../examples/six.json). The [episode graph](../examples/episode.json) remains a separate tool for longer timelines.

## Supply the recordings

1. Prepare the story and approve the cast. Set `review` to `approved` after review. The optional `question` field supplies the choice screen prompt.
2. Record a decisive single round in Ikemen GO. Keep the video and log together. The fighters must match the opening order. Use `ids` to map story IDs to the exact names in the log.
3. Supply the opening, cover and decision stills, and one clip per choice for each winner represented in the recordings. Use browser-compatible H.264/AAC MP4, JPEG stills and optionally English WebVTT opening captions. The player displays 16:9 video and crops stills to that aspect ratio.
4. Save a trusted local manifest, for example `private/my-story/media.json`. Relative paths start at the manifest directory. This example uses the Red and Blue rehearsal with two recordings and assumes each fighter won once.

```json
{
  "ids": {"red": "unit_red", "blue": "unit_blue"},
  "opening": "intro.mp4",
  "captions": "english.vtt",
  "poster": "poster.jpg",
  "decision": "fork.jpg",
  "takes": [
    {"log": "first.txt", "video": "first.mp4"},
    {"log": "second.txt", "video": "second.mp4"}
  ],
  "labels": {"north": "Go north", "south": "Go south"},
  "endings": {
    "red": {"north": "red-n.mp4", "south": "red-s.mp4"},
    "blue": {"north": "blue-n.mp4", "south": "blue-s.mp4"}
  }
}
```

The first take plays by default. Remove the second entry if you have only one recording. The optional `labels` map changes the button text. Keys still match the decisions in the story.

## Build and test

Run from the repository root. Choose a new output directory for each build.

```sh
python3 -m story_director --file private/my-story/story.json episode private/my-story/media.json --out private/my-story/player
python3 -m http.server 8765 --bind 127.0.0.1 --directory private/my-story/player
```

Open [the local player](http://127.0.0.1:8765/). The whole folder can also be copied to a machine whose browser allows opening local HTML and MP4 files. The page needs no external services. Over HTTP it buffers one clip at a time for seeking on simple file servers. For best results, keep clips short.

Watch the opening and check caption timing. Compare the winner and life in the fight to the log. Play every choice and use **Save result** to check the recorded winner, story decision and next state. Use **Change choice** to keep the same result or **Watch rematch** to cycle through the other takes. A restart returns to the first take. No votes are uploaded or tallied.

## What the files establish

The existing Ikemen parser checks the names, sides, win flags and remaining life. Draws, multi-round results and conflicting logs stop the build. Each take goes through the same story routing function as the text rehearsal. Files are copied into a temporary directory before the finished directory appears.

The manifest can reference any readable local file. Review its paths before running the command. Pair each recording with the correct log yourself. The packager checks for nonempty assets and records SHA-256 digests. It cannot inspect footage, prove a recording belongs to a particular log or authenticate the source. The player includes every reachable ending, the original logs, their filenames in receipts and the story states in clear text. Inspect the folder before distributing it.
