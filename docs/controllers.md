# Connecting another model

A fighter defines the available moves. Each player slot has a controller. The arena settles both actions and determines the winner. Story Director uses that result to select a branch.

A trusted Python host can wrap two independent model clients. The following offline example uses simple callbacks so that the interface can be exercised without a provider account.

```python
from story_director import arena, controllers, story

data = story.load("examples/six.json")
pair = story.lineup(data, data["opening"])

def left(packet):
    return {"action": "strike"}

def right(packet):
    return {"action": "special" if "special" in packet["legal"] else "throw"}

agents = [controllers.ModelAdapter(client) for client in (left, right)]
match = arena.duel(pair, agents)
print(match["winner"], story.route(data, match))
```

Each callback receives a separate JSON-compatible object containing the pre-turn state from that player's perspective.

```json
{
  "version": 1,
  "turn": 1,
  "me": {"id":"red", "kit":"rush", "hp":12, "meter":0, "last":"start"},
  "rival": {"id":"blue", "kit":"reversal", "hp":12, "meter":0, "last":"start"},
  "legal": ["strike", "throw", "block", "focus"]
}
```

Return a decoded object such as `{"action":"strike"}`. Extra keys, missing actions and illegal moves stop the duel. The arena calls the controllers sequentially with the same starting state. Neither packet contains the opponent's current decision.

## Integration boundaries

- **Model provider.** Put authentication, request timeouts, retries, cost limits and model versions in a trusted host. Use separate sessions so the second model cannot see the first model's response. The repository ships no external provider clients or plugin discovery. A story file cannot select an executable.
- **Game result.** For an episode, pass a trusted callable to `graph.direct(graph_data, files, choices, result=reader)`. It receives a file and an ordered pair of IDs. Check the participants and decisive result before returning a receipt with players, winner, life, source and checksum. The default reader supports completed single-round Ikemen GO logs.
- **Live play.** A future game bridge needs observations, input scheduling, a decision deadline and a defined timeout outcome. A log reader alone cannot drive a fighter. Keep model evaluation in the turn-based arena until a bridge has been tested.
