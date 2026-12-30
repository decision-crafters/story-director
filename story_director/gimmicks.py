"""A fighter-specific storyboard for extra move art. No image service needed."""
import re

# Cue, input, wind-up, active effect, recovery, counterplay.
MOVES = {
    'threshold': (r'door\w*|portal\w*|threshold|gate\w*', 'D+x', 'Draw a vertical seam of light',
                  'Fold through the doorway toward the opponent', 'Step out and plant both feet',
                  'Strike during the wind-up or punish the arrival.'),
    'toll': (r'bells?|knock\w*|chimes?|sound|echo\w*', 'D+y', 'Raise the palm as three rings gather',
             'Send a ringing shockwave along the ground', 'Lower the ringing hand',
             'Jump the wave or guard low.'),
    'borrowed-time': (r'clocks?|time|seconds?|minutes?|hours?', 'D+z', 'Wind a clock dial backward',
                      'Stop the opponent briefly and land a close palm', 'Break the dial and recoil',
                      'Block before the flash or stay out of reach.'),
    'reflection': (r'mirror\w*|reflect\w*|glass', 'D+a', 'Raise a shard', 'Reflect a projectile',
                   'Scatter the glass', 'Wait for the reflection to end or use a throw.'),
    'root': (r'roots?|chains?|vines?|bind\w*', 'D+b', 'Mark the floor', 'Bind the opponent’s feet',
             'Release the hold', 'Jump before the mark closes.'),
    'ember': (r'flames?|fires?|ash\w*|burn\w*', 'D+c', 'Bank sparks between both hands',
              'Leave a burning patch', 'Open the fists and vent smoke', 'Leave the marked ground.'),
}
WARDEN = ('threshold', 'toll', 'borrowed-time')
PHASES = ('anticipation', 'active', 'recovery')


def guidance(count):
    if count is not None and not 1 <= count <= len(MOVES):
        raise ValueError(f'Choose 1 to {len(MOVES)} gimmicks')
    amount = str(count) if count else 'at least 3'
    return (f'Give the boss {amount} distinct gimmicks rooted in the backstory. '
            'Show the cues in the boss role, look and beat. For each, create 12 additional fighter '
            'frames and 12 separate effect frames, four each for anticipation, active and recovery. '
            'Keep the feet anchored, show counterplay and never count a rename or a tint as a new move.')


def requested(prompt):
    return bool(re.search(r'\bgimmicks?\b', prompt, re.I) and
                not re.search(r"\b(?:no|without|avoid|skip) (?:\w+ ){0,2}gimmicks?\b", prompt, re.I))


def plan(data, fighter=None, count=None):
    guidance(count)
    roster = data['roster']
    if fighter:
        matches = [f for f in roster if f['id'] == fighter]
        if not matches:
            raise ValueError(f'Unknown fighter {fighter}')
        row = matches[0]
    else:
        row = next((f for f in roster if re.search(r'\bboss\b', f.get('role', ''), re.I)), roster[-1])
    bio = ' '.join(row.get(k, '') for k in ('role', 'look', 'beat', 'special'))
    story = (bio + ' ' + data.get('prompt', '') + ' ' + data.get('hook', '')).strip()
    cues = {key: re.search(r'\b(?:' + move[0] + r')\b', story, re.I) for key, move in MOVES.items()}
    ranked = sorted(MOVES, key=lambda key: cues[key].start() if cues[key] else len(story)+1)
    chosen = ranked[:count or max(3, sum(bool(value) for value in cues.values()))]
    playable = row['id'] == 'warden' and set(chosen) == set(WARDEN)
    moves = []
    for key in chosen:
        _, button, start, effect, end, counter = MOVES[key]
        phases = [dict(phase=p, action=action, fighterFrames=4, effectFrames=4)
                  for p, action in zip(PHASES, (start, effect, end))]
        moves.append(dict(id=key, input=button, cue=cues[key].group() if cues[key] else 'proposal',
                          phases=phases, counter=counter))
    rule = dict(support='ikemen-kit' if playable else 'design-only',
                description=f'{len(moves)} gimmicks · {len(moves)*24} additional frames',
                moves=moves)
    entry = dict(name=row['name'], style='supernatural', evidence=story, rules={'gimmicks': rule})
    return dict(format='combat-mechanics/1', mode='custom', fighters={row['id']: entry}, team={})


def frame_brief(result):
    lines = ['Create the additional PNG sequences below. Use the approved design and transparent '
             'backgrounds. Maintain scale, facing and foot origin. Keep effects on their own layer. '
             'Draw four distinct poses per phase. Review contact, interruptibility and recovery.']
    for fighter, entry in result['fighters'].items():
        rule = entry['rules'].get('gimmicks')
        if not rule:
            continue
        lines.append(f"{entry['name']} ({fighter}) — {entry['evidence']}")
        for move in rule['moves']:
            lines.append(f"\n{move['id']} ({move['input']}) · {move['cue']} · {move['counter']}")
            for phase in move['phases']:
                lines.append(f"{fighter}/{move['id']}/{phase['phase']}/ — {phase['action']}. "
                             "Create fighter-01.png through fighter-04.png and effect-01.png through effect-04.png.")
    if len(lines) == 1:
        raise ValueError('No gimmick frame plan. Choose --mechanics gimmicks.')
    return '\n'.join(lines)
