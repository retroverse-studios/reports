// The saved reports. They are kept in this browser's own storage and nowhere
// else. A saved report is its link's letters, a name and a date: everything
// else is worked out again each time. Grown from NUMERON's shelf.js.
export const MOST = 60;                 // letters in a name

const clean = (r) => ({ id: r.id, code: r.code, key: r.key, line: r.line, name: r.name, saved: r.saved });

export function read(box, key) {        // the newest first
  try {
    const list = JSON.parse(box.getItem(key) || "[]");
    return Array.isArray(list) ? list.filter((r) => r && typeof r.code === "string" && typeof r.id === "string") : [];
  } catch { return []; }
}
const write = (box, key, list) => box.setItem(key, JSON.stringify(list));

// Save a report. The same game scanned again later takes the place of the
// one there. It throws if the
// browser will not store it.
export function put(box, key, r) {
  const list = read(box, key), at = list.findIndex((o) => o.id === r.id || o.key === r.key), old = list[at];
  const one = clean({ ...r, name: String(r.name || "").trim().slice(0, MOST), saved: (old && old.saved) || new Date().toISOString(),
    id: old ? old.id : Date.now().toString(36) + Math.random().toString(36).slice(2, 8) });
  if (at < 0) list.unshift(one); else list[at] = one;
  write(box, key, list);
  return one;
}

export function take(box, key, id) {    // delete one, and give it back in case it is wanted
  const list = read(box, key), at = list.findIndex((r) => r.id === id);
  if (at < 0) return null;
  const [gone] = list.splice(at, 1);
  write(box, key, list);
  return { ...gone, at };
}
export function back(box, key, gone) {
  const list = read(box, key);
  list.splice(gone.at, 0, clean(gone));
  write(box, key, list);
}

export const pack = (list, game) => JSON.stringify({ kind: "retroverse-game-reports", game, version: 1, made: new Date().toISOString(), reports: list.map(clean) }, null, 1);

// Add an archive's reports. `check` gives a code's key and line, or null if
// it is no report. Games already here are left as they are.
export async function merge(box, key, text, check, game) {
  const file = JSON.parse(text);
  if (!file || file.kind !== "retroverse-game-reports" || (file.game && file.game !== game) || !Array.isArray(file.reports)) throw new Error("not an archive");
  const list = read(box, key), have = new Set(list.map((r) => r.key)), n = { added: 0, had: 0, bad: 0 };
  for (const r of file.reports) {
    const ok = r && typeof r.code === "string" && r.code.length < 2000 ? await check(r.code) : null;
    if (!ok) n.bad++;
    else if (have.has(ok.key)) n.had++;
    else {
      list.push({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 8), code: r.code, ...ok, name: String(r.name || "").slice(0, MOST),
        saved: isNaN(Date.parse(r.saved)) ? new Date().toISOString() : r.saved });
      have.add(ok.key);
      n.added++;
    }
  }
  list.sort((a, b) => (a.saved < b.saved ? 1 : -1));
  write(box, key, list);
  return n;
}
