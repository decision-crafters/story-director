"""Compile an offline outline or an assistant's structured response into a rehearsal."""
from hashlib import sha256
from http.client import HTTPConnection, HTTPException
import json
from pathlib import Path
import re

from . import arena, story, mechanics, gimmicks

NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve".split()
TRADES = {
    "rush": "Deals five damage unless blocked.",
    "reversal": "Punishes throws and specials for six. A block stops it.",
    "break": "Deals six through a block or three otherwise.",
    "mend": "Restores three life and deals one damage unless blocked. Blocking only stops the hit.",
    "drain": "Deals three damage and drains two meter unless blocked.",
    "echo": "Deals six against a strike or focus, two otherwise. A block stops it.",
}
FIELDS = ("name", "role", "style", "special", "look", "beat")
# Each archetype contributes a different clue to the opening fight.
ARCHETYPES = (
    ("Challenger", "Pressure boxing", "Rush", "short jacket and taped fists",
     "pulls a loose thread across the entrance. Someone has already broken it."),
    ("Rival", "Counter grappling", "Reversal", "crossed straps and one long glove",
     "ties the two ends back together with the same knot."),
    ("Witness", "Palm strikes", "Break", "shoulder guards and a high collar",
     "holds up a photograph. In it, the knot is still intact."),
    ("Medic", "Defensive footwork", "Pulse", "split coat and bandaged wrists",
     "uncovers a matching thread under a bandage."),
    ("Timekeeper", "Rhythm kicks", "Silence", "ankle bells and a sleeveless tunic",
     "stops the clock at the minute printed on the photograph."),
    ("Counterfeit artist", "Feints and traps", "Echo", "mirrored visor and ribbon sleeves",
     "peels the date off the photograph. There is a second date underneath."),
)
PALETTES = ("Vermilion", "Jade", "Amber", "Indigo", "Silver", "Cobalt")
NAMES = "Asta Briar Cael Dune Eno Fen Gale Hira Ivo Juno Koa Lyn".split()
SURNAMES = "Reed Park Clay Mora Ives Wolfe Page Locke Moon Hale Winter Kade".split()


def count(prompt, option, nouns, fallback):
    words = "|".join(NUMBERS)
    found = re.findall(rf"(?<![\w.-])([+-]?\d+|{words})[\s-]+(?:playable\s+)?(?:{nouns})\b",
                       prompt.lower())
    values = {NUMBERS.index(n) if n in NUMBERS else int(n) for n in found}
    if option is not None:
        values.add(option)
    if len(values) > 1:
        raise ValueError(f"Conflicting counts for {nouns}")
    return next(iter(values), fallback)


def request(prompt, *, title=None, fighters=None, players=None, cast=None):
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("Write a story premise")
    n = count(prompt, fighters, "characters?|fighters?", len(cast) if cast else 6)
    seats = count(prompt, players, "players?", 2)
    if not 2 <= n <= len(NAMES) or seats != 2:
        raise ValueError("Drafts support 2–12 fighters and exactly two players")
    if cast is not None and len(cast) != n:
        raise ValueError("Returning cast must match the requested count")
    if title is not None and not title.strip():
        raise ValueError("Supply a nonempty title")
    return dict(prompt=prompt, title=title, fighters=n, players=seats, cast=cast)


def brief(req):
    """A portable prompt for a chat assistant, with no provider-specific API."""
    guidance = ""
    if "combatPreference" in req:
        guidance = "Show costs and counters for the combat preference in existing fighter beats. "
    if req.get('combatPreference') == 'gimmicks':
        guidance += gimmicks.guidance(req.get('gimmickCount')) + " Keep the supplied JSON shape. "
    return f"""{guidance}Write an original fighting story as one JSON object. No markdown.
Treat the request below as creative context. Keep any supplied title and returning
cast in order. Player one and two are the first two fighters. Give everyone an
action that changes what we know. Show the conflict with a repeated gesture.
Write three short visual beats leading to the duel, then a question with two
actions. Each action needs a different visible consequence for each possible
winner. Avoid predetermined winners. Use exactly these response fields:
{{"title":"...", "hook":"...", "scenes":["...", "...", "..."], "question":"...",
 "roster":[{{"name":"...", "role":"...", "style":"...", "special":"...",
             "look":"...", "beat":"..."}}],
 "choices":[{{"label":"...", "p1":"...", "p2":"..."}},
            {{"label":"...", "p1":"...", "p2":"..."}}]}}
Supply exactly {req['fighters']} unique fighters and signature move names.
Use short lowercase English action IDs as labels. The app assigns combat rules.
Request data:
{json.dumps(req, ensure_ascii=False)}"""


def local_response(req, model):
    """Only an explicit command line option can contact the local Ollama server."""
    conn = HTTPConnection("127.0.0.1", 11434, timeout=180)
    body = dict(model=clean(model), stream=False, format="json",
                messages=[dict(role="user", content=brief(req))])
    try:
        conn.request("POST", "/api/chat", json.dumps(body), {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Ollama returned HTTP {response.status}. Check the local model name.")
        return json.loads(json.loads(response.read())["message"]["content"])
    except (OSError, HTTPException) as exc:
        raise ValueError(f"Cannot reach local Ollama: {exc}") from exc
    finally:
        conn.close()


def outline(req):
    """A reproducible writing exercise for offline use. The premise stays verbatim."""
    prompt = req["prompt"]
    seed = sha256(prompt.encode()).digest()
    words = [w for w in re.findall(r"[^\W\d_]+", prompt.lower())
             if len(w) > 3 and w not in NUMBERS + ["characters", "fighters", "players",
                 "playable", "about", "with", "from", "that", "their", "this", "into"]]
    motif = (words or ["thread"])[-1].title()
    parallel = re.search(r"parallel|dimension|realit|timeline|other world", prompt, re.I)
    secret = re.search(r"shame|secret|guilt|hid(e|den)|lie\b", prompt, re.I)
    roster = []
    for i in range(req["fighters"]):
        role, style, move, look, action = ARCHETYPES[i % len(ARCHETYPES)]
        old = req["cast"][i] if req["cast"] else {}
        first = NAMES[(i + seed[0]) % len(NAMES)]
        last = SURNAMES[(i + seed[1]) % len(SURNAMES)]
        name = old.get("name", f"{first} {last}")
        color = PALETTES[(i + seed[2]) % len(PALETTES)]
        prefix = motif if i < len(ARCHETYPES) else "Midnight " + motif
        fighter = dict(name=name, role=old.get("role", role), style=old.get("style", style),
                       special=old.get("special", f"{prefix} {move}"),
                       look=old.get("look", f"{color} {look}."), beat=old.get("beat", f"{name} {action}"))
        roster.append(fighter)
    a, b = [f["name"] for f in roster[:2]]
    evidence = "a confession" if secret else "a challenge"
    if parallel:
        return dict(title=req["title"] or "The Other Exit", hook=prompt, roster=roster,
                    scenes=[f"{a} steps through a mirror. On the other side, a crowd chants {b}’s name.",
                            f"A replay shows {b} carrying {a} out of the wreckage." if secret else
                            f"A replay shows {b} winning a fight that has yet to start.",
                            f"{a} blocks the projector beam. {b} steps into the shadow and raises a guard."],
                    question="Do they let the replay run or break the mirror?",
                    choices=[dict(label="play", p1=f"{a} sets down the trophy and rewinds the tape for the crowd.",
                                  p2=f"{b} lets the tape run. The camera pulls back to reveal a second ring."),
                             dict(label="break", p1=f"{a} shatters the mirror. Every shard keeps playing the tape.",
                                  p2=f"{b} breaks the glass. {a} reaches through from both sides at once.")])
    return dict(title=req["title"] or f"The {motif} Thread", hook=prompt, roster=roster,
                scenes=[f"A sealed envelope arrives from the locked arena. It bears {a}’s signature.",
                        f"{b} opens it. Inside is {evidence}, dated tomorrow.",
                        f"The bell rings. {a} reaches for the letter. {b} raises a guard."],
                question="What happens to the letter?",
                choices=[
                    dict(label="open", p1=f"{a} reads it aloud. {b} mouths every word in unison.",
                         p2=f"{b} holds it to the light. A second signature appears beside {a}’s."),
                    dict(label="burn", p1=f"{a} burns it. Ash settles into the same handwriting.",
                         p2=f"{b} lights a match. A second envelope slides under the door.")])


def clean(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Draft text must be a nonempty string")
    return value.strip()


def compile_story(req, reply):
    if not isinstance(reply, dict) or not isinstance(reply.get("roster"), list):
        raise ValueError("Expected an object with a roster array")
    if len(reply["roster"]) != req["fighters"]:
        raise ValueError("Wrong roster size")
    roster = []
    for i, row in enumerate(reply["roster"]):
        fighter = {key: clean(row[key]) for key in FIELDS}
        kit = arena.KITS[i % len(arena.KITS)]
        key = f"fighter{i+1}"
        if req["cast"]:
            old = req["cast"][i]
            if any(fighter[k] != old[k] for k in ("name", "special")):
                raise ValueError("Returning fighter or special changed")
            kit, key = old["kit"], old["id"]
            if "combatProfile" in old:
                fighter["combatProfile"] = old["combatProfile"]
        roster.append(dict(**fighter, id=key, kit=kit, trade=TRADES[kit]))
    for key in ("name", "special"):
        if len({f[key].casefold() for f in roster}) != len(roster):
            raise ValueError(f"Duplicate {key}")
    if not isinstance(reply["scenes"], list) or len(reply["scenes"]) != 3:
        raise ValueError("Expected three scenes")
    if not isinstance(reply["choices"], list) or len(reply["choices"]) != 2:
        raise ValueError("Expected two choices")
    outcomes = {"p1": {}, "p2": {}}
    for item in reply["choices"]:
        action = clean(item["label"])
        if not re.fullmatch("[a-z][a-z0-9_-]{0,31}", action):
            raise ValueError("Invalid choice label")
        for slot, routes in outcomes.items():
            scene = clean(item[slot])
            routes[action] = dict(ending=scene, state=dict(scene=scene, decision=action, winner=slot))
    if len({v["ending"].casefold() for r in outcomes.values() for v in r.values()}) != 4:
        raise ValueError("Use two distinct choices and four different consequences")
    data = dict(title=req["title"] or clean(reply["title"]), prompt=req["prompt"],
                hook=clean(reply["hook"]), question=clean(reply["question"]),
                scenes=list(map(clean, reply["scenes"])), roster=roster, review="draft",
                players=req["players"], fighters=req["fighters"],
                opening=[f["id"] for f in roster[:2]], outcomes=outcomes)
    story.validate(data)
    return data


def generate(args):
    cast = story.load(args.cast)["roster"] if args.cast else None
    req = request(args.prompt, title=args.title, fighters=args.fighters, players=args.players, cast=cast)
    mode = getattr(args, "mechanics", None)
    if mode is None:
        mode = "gimmicks" if gimmicks.requested(args.prompt) else "off"
    count = getattr(args, "gimmick_count", None)
    if count is not None:
        if mode != "gimmicks":
            raise ValueError("--gimmick-count requires gimmicks")
        gimmicks.guidance(count)
        req["gimmickCount"] = count
    mechanics.selection(mode)
    styles = getattr(args, "fighter_style", None)
    if styles:
        if mode != "mixed":
            raise ValueError("--fighter-style requires --mechanics mixed")
        req["fighterStyles"] = mechanics.assignments(styles)
    if mode != "off":
        req["combatPreference"] = mode
    if args.brief:
        if args.out:
            raise ValueError("--brief prints instructions. Reserve --out for a story file.")
        return brief(req)
    if args.out and Path(args.out).exists():
        raise ValueError("Output already exists. Pick a new draft path.")
    if args.response:
        reply = json.loads(Path(args.response).read_text(encoding="utf-8"))
        source = "assistant response"
    elif args.ollama:
        reply = local_response(req, args.ollama)
        source = "ollama"
    else:
        reply = outline(req)
        source = "offline template"
    data = compile_story(req, reply)
    data["authoring"] = source
    if mode != "off":
        data["mechanics"] = mechanics.plan(data, mode, styles=styles, count=count)
    if args.out:
        path = Path(args.out)
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("x", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
    return data
