"""A portable review, readable without scripts or a web server."""
from html import escape
from pathlib import Path
from string import Template


def sheet(data):
    if not all(k in data for k in ("hook", "scenes", "question")):
        raise ValueError("Use a generated story with scenes for HTML review")
    beats, cards, routes = [], [], []
    for i, scene in enumerate(data["scenes"], 1):
        beats.append(f'<li><span>0{i}</span>{escape(scene)}</li>')
    for i, row in enumerate(data["roster"], 1):
        name, role, style, move, look, beat, trade = (escape(row[k]) for k in
            ("name", "role", "style", "special", "look", "beat", "trade"))
        profile = row.get("combatProfile")
        settings = ""
        if profile:
            settings = (f'<p>Combo · {escape(profile["combo"])} ({int(profile["comboTarget"])} hits)'
                        f' · Power-up · {escape(profile["powerUp"])}</p>')
        plan = data.get("mechanics", {})
        entry = plan.get("fighters", {}).get(row["id"], {})
        if entry.get("style"):
            settings += f'<p>Combat style · <b>{escape(entry["style"])}</b></p>'
        proposals = entry.get("rules", {})
        for key, item in proposals.items():
            status = "IKEMEN kit" if item["support"] == "ikemen-kit" else "Design only"
            settings += f'<p><b>{escape(key)}</b> · {status}<br>{escape(item["description"])}</p>'
            if key == "gimmicks":
                for move in item["moves"]:
                    settings += (f'<p><b>{escape(move["id"])} · {escape(move["input"])}</b><br>'
                                 f'{escape(move["phases"][1]["action"])}. {escape(move["counter"])}</p>')
            if key == "energy-charge":
                settings += (f'<p>+{int(item["powerPerTick"])} meter per tick · '
                             f'{int(item["durationTicks"])} ticks · '
                             f'{int(item["normalDamagePercent"])}% normal damage</p>')
            if key == "transformation":
                settings += (f'<p>At {int(item["healthPercent"])}% life or below · '
                             f'{int(item["speedPercent"])}% walk speed · '
                             f'{int(item["damageTakenPercent"])}% damage taken</p>')
        cards.append(f"""<article>
          <small>{i:02} &nbsp; / &nbsp; {role}</small><h3>{name}</h3>
          <p class="beat">{beat}</p><p>{look}</p>
          <div class="skill"><small>{style}</small><strong>{move}</strong><p>{trade}</p>{settings}</div>
          <label>Cast decision for {name}
          <select><option>Pending</option><option>Keep</option><option>Revise</option>
          <option>Replace</option></select></label></article>""")
    for key, item in data.get("mechanics", {}).get("team", {}).items():
        cards.append(f'<article><small>Team proposal · design only</small><h3>{escape(key)}</h3><p>{escape(item["description"])}</p></article>')
    for i, fighter in enumerate(data["opening"], 1):
        name = escape(next(f["name"] for f in data["roster"] if f["id"] == fighter))
        options = "".join(f'<details><summary>{escape(choice.capitalize())}</summary>'
                          f'<p>{escape(branch["ending"])}</p></details>'
                          for choice, branch in data["outcomes"][f"p{i}"].items())
        routes.append(f'<section><small>Player {i} wins</small><h3>{name}</h3>{options}</section>')
    template = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    return Template(template).substitute(title=escape(data["title"]), hook=escape(data["hook"]),
        status=escape(data["review"]), fighters=len(data["roster"]), players=data["players"],
        scenes="".join(beats), roster="".join(cards), routes="".join(routes),
        question=escape(data["question"]), prompt=escape(data["prompt"]))
