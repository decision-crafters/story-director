"""Run from the repository root with python3 -m story_director."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from . import arena, controllers, ikemen, story


def run(args):
    data = story.load(args.file)
    if args.command == "review":
        return {k: data[k] for k in ("title", "review", "players", "fighters", "opening", "roster")}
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
    sub.add_parser("review")
    sub.add_parser("check")
    tour = sub.add_parser("league")
    tour.add_argument("--save")
    tour.add_argument("--seed", type=int, default=17)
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
        print(json.dumps(run(p.parse_args()), indent=2, ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError, EOFError) as exc:
        print(f"Cannot proceed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
