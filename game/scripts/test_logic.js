// Checks the built prototype's puzzle logic against the embedded pieces. usage: node game/scripts/test_logic.js
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'prototype', 'index.html'), 'utf8');
const grab = id => html.split(`<script id="${id}">`)[1].split('</script>')[0];
const { DATA, PG } = new Function(grab('data') + ';' + grab('logic').replace("if (typeof module !== 'undefined') module.exports = PG;", '') + ';return {DATA, PG};')();
const P = PG.prep(DATA), ids = Object.keys(P); let bad = 0;
for (const p of ids) {
  const row = ids.map(s => PG.GROUP.filter(g => PG.fits(P, p, g.M, s)).length);
  console.log(p.padEnd(4), row.join(' '));
  ids.forEach((s, i) => { if ((p === s) !== (row[i] > 0)) bad++; });
}
console.log('pieces that fit a wrong slot, or miss their own:', bad);
const start = ['ESA', 'SAM'].filter(id => P[id]);
for (const seed of [1, 2, 3, 4, 5]) {
  const d = PG.deal(P, start, seed); const costs = Object.keys(d.Q).map(id => (PG.solve(P, id, d.Q[id], id) || { cost: -1 }).cost);
  if (costs.some(c => c < 1)) bad++;
  console.log('seed', seed, 'presses to solve each piece:', costs.join(','));
}
if (JSON.stringify(PG.deal(P, start, 7)) !== JSON.stringify(PG.deal(P, start, 7))) { bad++; console.log('layout is not deterministic'); }
for (const id of ids) if (!P[P[id].twin] || P[P[id].twin].twin !== id) { bad++; console.log('twin link broken for', id); }
const reach = new Set(start); for (let i = 0; i < ids.length; i++) for (const id of ids) if (PG.touching(DATA, id).some(n => reach.has(n))) reach.add(id);
if (reach.size !== ids.length) { bad++; console.log('pieces not reachable from the house:', ids.filter(i => !reach.has(i)).join(' ')); }
console.log(bad ? 'FAIL' : 'OK'); process.exit(bad ? 1 : 0);
