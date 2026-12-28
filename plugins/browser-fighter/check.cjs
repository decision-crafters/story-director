// Exercise a local Character Engine pack with the same simulation as the browser.
const fs = require('node:fs'),
  path = require('node:path'),
  assert = require('node:assert/strict');
const { Duel, cpu, enter } = require('./duel.js');
const root = process.argv[2];
if (!root) throw Error('Pass a trusted browser-fighter/1 folder');
const read = (name) => JSON.parse(fs.readFileSync(path.join(root, name), 'utf8'));
const { roster } = read('roster.json');
for (const def of roster) {
  assert.match(def.id, /^[a-z][a-z0-9_-]{0,47}$/);
  def.a = read('fighter-' + def.id + '.json').a;
}
for (const def of roster) {
  for (const side of [0, 1]) {
    for (const act of [0, 1, 2, 3, 4, 5, 6]) {
      const pair = [roster[0], roster[0]];
      pair[side] = def;
      const d = new Duel(pair),
        p = d.players[side],
        q = d.other(p);
      d.players[0].x = 540;
      d.players[1].x = 739;
      if (act === 5) p.power = 3000;
      if (act === 6) p.boost = 300;
      const press = act === 6 ? 4 : act;
      d.tick(side ? [{}, { button: press }] : [{ button: press }, {}]);
      if (press === 4 && def.counter) enter(q, 200);
      let peak = 0;
      for (let i = 0; i < (act === 5 ? 100 : 420); i++) {
        d.tick([{}, {}]);
        peak = Math.max(peak, p.hits);
      }
      try {
        if (act === 5) assert.ok(p.boost > 0);
        else assert.equal(peak, act === 4 ? def.hits : act === 6 ? def.boost : 1);
        assert.ok(!q.locked);
      } catch (e) {
        console.log(def.name, side, act, peak, p.boost, q.life);
        throw e;
      }
    }
  }
  console.log(def.name, def.hits, def.boost, 'ok');
}
let seed = 47,
  rand = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
let kos = 0;
for (const p of roster)
  for (const q of roster) {
    const d = new Duel([p, q]);
    for (let i = 0; i < 10000 && !d.done; i++) d.tick(d.players.map((f) => cpu(f, d.other(f), rand)));
    assert.ok(d.done);
    if (d.time > 0) kos++;
  }
console.log(kos, 'knockouts in', roster.length ** 2, 'matchups');
