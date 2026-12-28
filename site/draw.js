// The small tools the reports and the book are drawn with, for every game.
export function el(tag, text, cls) {
  const e = document.createElement(tag);
  if (text) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
export function s(tag, attrs, ...kids) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  e.append(...kids);
  return e;
}
export const text = (x, y, words, attrs = {}) => s("text", { x, y, ...attrs }, words);
export function table(heads, rows, cls) {
  const t = el("table", "", cls), h = t.createTHead().insertRow(), b = t.createTBody();
  heads.forEach((v) => { const c = el("th"); c.scope = "col"; c.append(v); h.append(c); });
  rows.forEach((r) => { const tr = b.insertRow(); r.forEach((v, i) => { const c = el(i ? "td" : "th", String(v)); if (!i) c.scope = "row"; tr.append(c); }); });
  return t;
}
export const count = (n) => n.toLocaleString("en");
export const and = (list) => (list.length < 2 ? list.join("") : list.slice(0, -1).join(", ") + " and " + list.at(-1));
