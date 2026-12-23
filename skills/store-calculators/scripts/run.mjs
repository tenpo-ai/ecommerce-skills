// node run.mjs [calculator] [input=value ...]
import { TOOLS, defaults } from "./calc.js";
const [id, ...args] = process.argv.slice(2), t = TOOLS[id];
if (!id) { for (const [k, x] of Object.entries(TOOLS)) console.log(k.padEnd(46), x.about); process.exit(0); }
if (!t) { console.error(`No calculator called ${id}. Run with nothing to see the list.`); process.exit(1); }
const v = defaults(id);
for (const a of args) {
  const i = a.indexOf("="), k = a.slice(0, i), x = a.slice(i + 1);
  if (i < 1 || !(k in v)) { console.error(`${id} has no input called ${i < 1 ? a : k}. It has: ${Object.keys(v).join(", ")}`); process.exit(1); }
  if (typeof v[k] === "number" && (x === "" || !Number.isFinite(+x) || +x < 0)) { console.error(`${k} needs a number of zero or more, not ${x || "nothing"}`); process.exit(1); }
  const f = t.fields.find((f) => f.id === k); if (f?.list && !f.list.some(([n]) => n === +x)) { console.error(`${k} is one of: ${f.list.map(([n, l]) => n + " " + l).join(", ")}`); process.exit(1); }
  v[k] = typeof v[k] === "number" ? +x : x;
}
if (!args.length) { console.log("Inputs, with example values:"); for (const f of t.fields) console.log(`  ${f.id}=${v[f.id]}`.padEnd(22), f.label + (f.unit ? ` (${f.unit})` : "") + (f.list ? ": " + f.list.map(([n, l]) => n + " " + l).join(", ") : "")); console.log(); }
const r = t.run(v);
for (const l of r.lines) console.log(String(l.label).padEnd(44), l.as === "$" ? (l.v < 0 ? "-$" : "$") + Math.abs(l.v).toFixed(2) : l.v instanceof Date ? l.v.toISOString().slice(0, 10) : l.v, l.as && l.as !== "$" && typeof l.v !== "object" ? `(${l.as})` : "");
console.log("\n" + r.note);
