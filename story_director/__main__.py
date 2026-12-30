"""Run from the repository root with python3 -m story_director."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from . import mechanics, arena, benchmark, browser, controllers, draft, episode, ikemen, review, story


def run(args):
    if args.command == "draft":
        return draft.generate(args)
    data = story.load(args.file)
    if args.command == "mechanics":
        return mechanics.export(data, args)
    if args.command == "benchmark":
        return benchmark.review(data, args.reports, args.save_cast, smoke_paths=args.smoke)
    if args.command == "game":
        return browser.build(data, args.manifest, args.pack, args.out, args.media, args.fonts)
    if args.command == "episode":
        return episode.build(data, args.manifest, args.out)
    if args.command == "review":
        if args.html:
            page = review.sheet(data)
            path = Path(args.html)
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("x", encoding="utf-8") as out:
                out.write(page)
            return {"sheet": str(path), "review": data["review"]}
        return data
    if args.command == "check":
        return story.production_check(data)
    if args.command == "league":
        models = controllers.train(args.seed)
        results = story.league(data, *models)
        wins = Counter()
        for result in results:
            w = result["winner"]
            wins["draw" if w is None else result["controllers"][result["players"].index(w)]] += 1
        summary = dict(engine="text-v1", seed=args.seed, bouts=len(results), wins=wins)
        if args.save:
            path = Path(args.save)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(dict(**summary, results=results), indent=2))
        return summary
    if args.command == "log":
        match = ikemen.result(args.path, data["opening"])
    else:
        pair = args.pair or data["opening"]
        fighters = story.lineup(data, pair)
        if pair != data["opening"] and args.choice:
            raise ValueError("Free play cannot change the story")
        factory = {"human": controllers.Human, "cpu": controllers.CPU}
        if any(x in ("q", "predictor") for x in args.controllers):
            q, p = controllers.train(args.seed)
            factory.update(q=lambda: q, predictor=lambda: p)
        agents = [factory[k]() for k in args.controllers]
        match = {"controllers": args.controllers, **arena.duel(fighters, agents)}
        if pair != data["opening"]:
            return {"match": match, "story": {"status": "free play"}}
    branch = story.route(data, match, args.choice)
    if (branch["status"] == "choice" and args.command == "duel"
            and "human" in args.controllers):
        print("Winner", match["winner"])
        options = branch["options"]
        decision = input("Story choice (" + ", ".join(options) + ") > ").strip()
        while decision not in options:
            decision = input("Choose " + " or ".join(options) + " > ").strip()
        branch = story.route(data, match, decision)
    return {"match": match, "story": branch}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--file", default="examples/six.json")
    sub = p.add_subparsers(dest="command", required=True)
    write = sub.add_parser("draft", help="Write a new rehearsal or prepare a model brief")
    build = sub.add_parser("mechanics", help="Export a combat-mechanics/1 plan from a story")
    build.add_argument("--out", help="New mechanics.json")
    build.add_argument("--mechanics", help="off, auto, mixed, gimmicks, crossover or comma-separated rules. Defaults to saved plan or auto.")
    build.add_argument("--fighter", help="Restrict the proposal to one roster ID")
    write.add_argument("--mechanics", help="off, auto, mixed, gimmicks, crossover or comma-separated rules")
    build.add_argument("--frame-brief", action="store_true", help="Print a per-move PNG generation prompt")
    for command in (write, build):
        command.add_argument("--gimmick-count", type=int, help="Override the default of at least three story-based moves")
        command.add_argument("--fighter-style", action="append", metavar="ID=STYLE",
                             help="With mixed, select fighters and styles. Repeat for each fighter: powerhouse, crossover, patina.")
    write.add_argument("prompt")
    write.add_argument("--title")
    write.add_argument("--fighters", type=int)
    write.add_argument("--players", type=int)
    write.add_argument("--cast", help="Reuse the roster of a prior draft")
    write.add_argument("--out", help="New JSON file, never overwritten")
    source = write.add_mutually_exclusive_group()
    source.add_argument("--brief", action="store_true", help="Print a prompt for a writing assistant")
    source.add_argument("--ollama", metavar="MODEL", help="Ask an installed local Ollama model")
    source.add_argument("--response", help="Compile an assistant's JSON response")
    sub.add_parser("review").add_argument("--html", help="Write a standalone draft review")
    sub.add_parser("check")
    bench = sub.add_parser("benchmark", help="Review local Character Engine evidence separately from story duels")
    bench.add_argument("reports", nargs="*", help="Ten-round reports, omit to plan the roster checks")
    bench.add_argument("--smoke", action="append", default=[], metavar="REPORT",
                       help="Separate single-round Kung Fu Man report (repeat per fighter)")
    bench.add_argument("--save-cast", help="New story copy with per-fighter combat profiles")
    tour = sub.add_parser("league")
    tour.add_argument("--save")
    tour.add_argument("--seed", type=int, default=17)
    game = sub.add_parser("game", help="Build a static browser fighter")
    game.add_argument("manifest", help="Local game settings JSON")
    game.add_argument("--pack", required=True, help="Character Engine browser-fighter/1 folder")
    game.add_argument("--media", help="Complete Story Director episode directory")
    game.add_argument("--fonts", help="Optional licensed Open Sans assets folder")
    game.add_argument("--out", required=True, help="New game directory")
    package = sub.add_parser("episode", help="Build an interactive episode from recorded rounds")
    package.add_argument("manifest", help="Trusted local JSON with media and fighter IDs")
    package.add_argument("--out", required=True, help="New directory for the offline player")
    replay = sub.add_parser("log")
    replay.add_argument("path")
    replay.add_argument("--choice")
    play = sub.add_parser("duel")
    play.add_argument("--pair", nargs=2)
    play.add_argument("--choice")
    play.add_argument("--seed", type=int, default=17)
    play.add_argument("--controllers", choices=["human", "cpu", "q", "predictor"],
                      nargs=2, default=["human", "human"])
    try:
        args = p.parse_args()
        result = run(args)
        print(result if isinstance(result, str) else json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError, EOFError) as exc:
        print(f"Cannot proceed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
