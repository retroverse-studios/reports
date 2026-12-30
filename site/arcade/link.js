// What an Arcade link holds. The keepers repo's games/01-arcade/tools/report.py writes the same letters and says what each bit is.
// The rules' numbers are here too, so what a machine cost, and how strongly it pulled, is worked out and not sent.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const CLOSED = 1, OPEN = 2, SOLD = 3;

export function parse(code) {               // the report, or null if it is not a whole one
  try {
    if (!/^G[0-9A-V]+$/.test(code)) return null;
    const v = [...code.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
    if (v.reduce((c, x) => (5 * c + x) & 31, 0) !== last) return null;
    const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
    let at = 0;
    const n = (k) => { if (at + k > bits.length) throw new Error("short"); at += k; return parseInt(bits.slice(at - k, at), 2); };
    const edition = n(3), R = EDITIONS[edition];
    if (!R) return null;
    const r = { code, edition, R, level: n(2), over: n(2), months: n(6), left: n(2), wide: n(1), cash: (n(11) - 100) * 10, debt: n(11) * 10, worth: (n(12) - 1500) * 10, name: n(8), short: n(6), first: n(6) };
    if (r.level > 2 || !r.over || r.months < 1 || r.months > 36) return null;
    const list = (k, f) => Array.from({ length: k }, (_, i) => f(i)), step = r.left ? 6 : 3, whole = r.months - (r.over === SOLD ? 1 : 0);
    r.takings = list(r.months, () => n(6) * 100);
    r.books = list(Math.floor(whole / step), (i) => ({ month: (i + 1) * step - 1, cash: n(5) * (r.wide ? 600 : 300), debt: n(5) * 300 }));
    r.years = list(Math.ceil(r.months / 12), () => ({ broken: n(5) / 64, full: n(5) / 64, went: n(6) * 2 }));
    r.gone = r.left === 3 ? { machines: n(6), took: n(8) * 200 } : { machines: 0, took: 0 };
    r.machines = [];
    for (let month = 0; month < r.months; month++) while (n(1)) {
      const kind = n(3), sold = n(1) ? n(6) : null;
      r.machines.push({ kind, month, sold, took: n(7) * 100, fixes: r.left < 2 ? n(4) * 4 : null, dear: r.left < 2 ? !!n(1) : null });
      if (sold !== null && (sold < month || sold >= r.months)) return null;
    }
    if (bits.length - at > 4 || /1/.test(bits.slice(at))) return null;
    return Object.assign(r, sums(r));
  } catch { return null; }
}
export const key = (r) => r.code;

// ---------------------------------------------------------------- the rules, as sims/arcade_model.py has them
const floor = Math.floor;
export function pull(R, kind, month) {
  const [, out, , base, fade] = R.kinds[kind], age = Math.max(0, month - out);
  return age < fade ? Math.max(1, floor(base * (fade - age) / fade)) : 1;
}
export const cost = (R, kind, month) => floor(floor(R.kinds[kind][2] * pull(R, kind, month) / R.kinds[kind][3]) / 20) * 20;
export const resale = (R, kind, month) => floor(cost(R, kind, month) / 2);
export const draw = (R, m, month) => Math.max(0, pull(R, m.kind, month) - (m.dear ? R.dear : 0) - R.over);      // what a machine adds to the crowd that comes in
export const FULL_HOUSE = 28;                // what all the machines must add up to, to draw every child there is
const draws = (R, total) => Math.min(16, 2 + floor(total / R.per)) / 16;

function sums(r) {
  const { R } = r, end = r.months - 1, there = (m, month) => m.month <= month && (m.sold === null || m.sold > month);
  for (const m of r.machines) {
    const last = m.sold === null ? end : m.sold;
    m.cost = cost(R, m.kind, m.month);
    m.back = resale(R, m.kind, last);         // what it sold for, or would have at the end. A broken one is half this
    m.stood = last - m.month + (m.sold === null && r.over !== SOLD ? 1 : 0);      // the months it paid for power
    m.made = m.took + m.back - m.cost - (m.fixes || 0) * R.fix - m.stood * R.power;
  }
  const [, , ...rents] = R.levels[r.level], debtAt = (month) => {       // between the months the link has, in a straight line
    const pts = [{ month: -1, debt: R.debt }, ...r.books, ...(r.over === SOLD ? [] : [{ month: end, debt: r.debt }])], b = pts.find((p) => p.month >= month) || pts.at(-1), a = pts.filter((p) => p.month <= month).at(-1) || pts[0];
    return b.month === a.month ? a.debt : a.debt + (b.debt - a.debt) * (month - a.month) / (b.month - a.month);
  };
  const by = r.takings.map((took, month) => {
    const here = r.machines.filter((m) => there(m, month)), total = here.reduce((t, m) => t + draw(R, m, month), 0), part = r.over === SOLD && month === end;
    return { month, took, part, machines: here.length, draw: total, crowd: R.demand[month], drew: R.demand[month] * draws(R, total), costs: part ? 0 : rents[floor(month / 12)] + R.power * here.length + Math.round(debtAt(month) * .0155 / 10) * 10 };
  });
  return { by, total: r.takings.reduce((a, b) => a + b, 0) };
}
export function rank(r) {
  if (r.over === CLOSED) return 5 + floor((r.months - 1) / 12);
  const n = r.R.worth.filter((w) => r.worth >= w).length;
  return r.over === SOLD ? Math.min(3, n) : n;
}
export const badges = (r) => [["Debt free", r.debt === 0], ["Never short", r.short === 0], ["Good name", r.name >= r.R.good], ["Every kind", r.left < 3 && new Set(r.machines.map((m) => m.kind)).size === r.R.kinds.length]].filter(([, on]) => on).map(([n]) => n);
