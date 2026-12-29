"""Optional, offline combat suggestions. Only reviewed plans belong in a game build."""
import json
from pathlib import Path
import re

# Patterns are evidence for a suggestion, never executable rules.
OPTIONS = {
    "transformation": (r"transform\w*|second form|hidden form|shapeshift\w*|cracked bronze|sheds? (?:its |his |her )?armou?r",
                       "At low health, trade defense for faster movement for the rest of the round."),
    "air-combo": (r"(?:air|airborne|aerial) (?:combo|chain|combat)s?|launcher|juggle\w*",
                  "Confirm a heavy hit and press light to launch and pursue. A block stops the chain."),
    "stance-switch": (r"stances|stance[- ]switch|switch(?:es)? stance|two styles", "Swap reach for speed with a stance change."),
    "flight": (r"fly|flies|flight|wings", "Spend energy to stay airborne."),
    "awakening": (r"awakening|awaken(?:s|ed)?", "Spend a full gauge for a temporary burst. Signal when it expires."),
    "boss-phase": (r"boss phase|second phase", "Give the boss a new pattern after a visible phase change."),
    "time-control": (r"time (?:stop|freeze|control)|stop time", "Spend meter for a short slowdown with a visible windup."),
    "summon": (r"summon\w*|familiar|spirit companion", "Call a companion with a recovery window."),
    "corruption": (r"corrupt\w*|cursed?|forbidden power", "Stronger attacks build a dangerous second gauge."),
    "supernatural": (r"supernatural|magic|elemental", "Choose a power, a cost and a visible warning."),
    "team-assist": (r"assists?|sidekick", "A reserve fighter attacks briefly, then enters cooldown."),
    "active-switch": (r"tag[- ]team|active switch", "Switch partners mid-attack. Lock switching during overlap."),
    "counter-switch": (r"counter switch|defensive tag", "Spend team meter to escape pressure. Exclude supers."),
    "team-finisher": (r"team (?:super|finisher)s?", "Spend shared meter for a coordinated finisher."),
    "fusion": (r"fusion|fuse together", "Give up both fighters' separate tools for a combined form."),
}
TEAM = ("team-assist", "active-switch", "counter-switch", "team-finisher", "fusion")
CROSSOVER = ('air-combo', *TEAM[:4])
ADAPTERS = {'vesper': ('transformation', 'air-combo')}


def selection(value):
    if value in ('off', 'auto'):
        return value
    result = []
    for token in value.lower().split(','):
        name = token.strip()
        if name not in OPTIONS and name != 'crossover':
            raise ValueError(f"Unknown mechanic {name!r}. Choose off, auto, crossover or {', '.join(OPTIONS)}")
        for item in CROSSOVER if name == 'crossover' else [name]:
            if item not in result:
                result.append(item)
    return result


def recommend(text):
    matches = [name for name, (pattern, _) in OPTIONS.items()
               if re.search(r'\b(?:' + pattern + r')\b', text, re.I)]
    if re.search(r'\b(?:crossover|mvc[23]?|marvel\s+vs\.?\s+capcom)\b', text, re.I):
        matches.extend(CROSSOVER)
    return list(dict.fromkeys(matches))


def plan(data, value, fighter=None):
    selected = selection(value)
    cast = [f for f in data['roster'] if fighter is None or fighter == f['id']]
    if not cast:
        raise ValueError(f'Unknown fighter {fighter}')
    auto = selected == 'auto'
    shared = recommend(data.get('prompt', '')) if auto else selected
    if selected == 'off':
        shared = []
    teams = [x for x in shared if x in TEAM]
    fighters = {}
    for f in cast:
        bio = ' '.join(f.get(k, '') for k in ('role', 'look', 'style', 'beat', 'special'))
        choices = list(shared)
        if auto:
            choices.extend(recommend(bio))
        rules = {}
        for name in dict.fromkeys(choices):
            if name in TEAM:
                if name not in teams:
                    teams.append(name)
                continue
            rules[name] = dict(description=OPTIONS[name][1],
                               support='ikemen-kit' if name in ADAPTERS.get(f['id'], ()) else 'design-only')
            if name == 'transformation':
                rules[name].update(healthPercent=30, speedPercent=125, damageTakenPercent=120)
        if rules:
            evidence = ' '.join(f.get(k, '') for k in ('look', 'beat')).strip()
            fighters[f['id']] = dict(name=f['name'], evidence=evidence, rules=rules)
    return dict(format='combat-mechanics/1', mode='custom' if isinstance(selected, list) else selected,
                fighters=fighters, team={n:dict(description=OPTIONS[n][1], support='design-only') for n in teams})


def export(data, args):
    if args.mechanics is None and "mechanics" in data:
        result = data["mechanics"]
        if args.fighter:
            if args.fighter not in result["fighters"]:
                raise ValueError(f"No saved rules for {args.fighter}")
            result = dict(result, fighters={args.fighter: result["fighters"][args.fighter]})
    else:
        result = plan(data, args.mechanics or "auto", args.fighter)
    if args.out:
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('x', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
            f.write('\n')
    return result
