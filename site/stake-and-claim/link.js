// What a Stake & Claim link holds: every move of the game. The stake-and-claim repo's game-colour/tools/report.py writes the
// same letters and says what each bit is. The rules are here too, so the game is played again from its moves.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const W = 8, H = 6, N = W * H, PLAIN = 0, HILL = 1, WOOD = 2, WATER = 3;
export const BARE = 0, FARM = 1, MINE = 2, FORT = 3;
export const NOTHING = 0, CLAIM = 1, ATTACK = 5, GAVE = 6;      // what ends a turn: 2, 3 and 4 build a farm, a mine or a fort
export const HOMES = [40, 7];                                   // red's, the first player's, and blue's

export const beside = Array.from({ length: N }, (_, i) => [[i >= W, i - W], [i % W < W - 1, i + 1], [i < N - W, i + W], [i % W > 0, i - 1]].filter(([ok]) => ok).map(([, n]) => n));
const around = Array.from({ length: N }, (_, i) => Array.from({ length: N }, (_, n) => n).filter((n) => Math.abs((n % W) - (i % W)) < 2 && Math.abs(Math.floor(n / W) - Math.floor(i / W)) < 2));

// The rules. A game g is { land, own: 0, 1 or 2 for each square, up: what is built, seen: [red's, blue's], food, gold, fresh }. p is 0 or 1.
const rules = (R) => {
  const held = (g, p) => g.own.filter((v) => v === p + 1).length, touches = (g, p, i) => beside[i].some((n) => g.own[n] === p + 1), tax = (g, p) => Math.floor(held(g, p) / R.size_per);
  const shielded = (g, i) => g.up[i] !== FORT && beside[i].some((n) => g.own[n] === g.own[i] && g.up[n] === FORT);
  const X = {
    held, touches, shielded,
    income(g, p) {
      let food = R.home_food, gold = R.home_gold;
      g.own.forEach((v, i) => { if (v !== p + 1) return; if (g.up[i] === FARM) food += g.land[i] === PLAIN ? R.farm_good : R.farm_poor; if (g.up[i] === MINE) gold += g.land[i] === HILL ? R.mine_good : R.mine_poor; });
      return [food, gold];
    },
    claimCost: (g, p) => R.claim_base + tax(g, p),
    buildCost: (g, p, what) => [R.farm_cost, R.mine_cost, R.fort_cost][what - 2] + tax(g, p),
    attackCost: (g, p, i) => R.attack_base + tax(g, p) + (g.land[i] === WOOD ? R.attack_wood : 0) + (g.up[i] === FORT ? R.attack_fort : 0) + (HOMES.includes(i) ? R.attack_home : 0) + R.attack_support * beside[i].filter((n) => g.own[n] === g.own[i]).length,
    // Can p do this to square i now?
    can(g, p, what, i) {
      const own = g.own[i];
      if (!g.seen[p][i]) return false;
      if (what === CLAIM) return !own && g.land[i] !== WATER && touches(g, p, i) && g.food[p] >= X.claimCost(g, p);
      if (what === ATTACK) return own === 2 - p && touches(g, p, i) && !g.fresh[1 - p].includes(i) && !shielded(g, i) && g.gold[p] >= X.attackCost(g, p, i);
      return own === p + 1 && g.up[i] === BARE && !HOMES.includes(i) && g.gold[p] >= X.buildCost(g, p, what);
    },
  };
  return X;
};

export function parse(code) {
  try {
    if (!/^F[0-9A-V]+$/.test(code)) return null;
    const v = [...code.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
    if (v.reduce((c, x) => (5 * c + x) & 31, 0) !== last) return null;
    const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
    let at = 0;
    const n = (k) => { const t = bits.slice(at, at + k); if (t.length < k) throw new Error("short"); at += k; return parseInt(t, 2); };
    const edition = n(3), E = EDITIONS[edition];
    if (!E) return null;
    const R = E.rules, X = rules(R), number = n(5), level = n(2), clear = !!n(1), [name, letters] = E.lands[number];
    const land = [...letters].map(Number), g = { land, own: Array(N).fill(0), up: Array(N).fill(0), seen: [0, 1].map(() => Array(N).fill(clear)), food: [R.start_food, R.start_food], gold: [R.start_gold, R.start_gold + R.second_gold], fresh: [[], []] };
    if (!level) g.seen[1] = g.seen[0];                          // two people at one screen see the same
    const take = (p, i) => { g.own[i] = p + 1; for (const k of [i, ...beside[i]]) g.seen[p][k] = true; };
    HOMES.forEach((i, p) => take(p, i));
    const stats = [0, 1].map(() => ({ look: 0, miss: 0, idle: 0, took: 0, farm: 0, farmRich: 0, mine: 0, mineRich: 0, fort: 0, claim: 0, full: 0 }));
    const copy = () => ({ land, own: [...g.own], up: [...g.up], seen: g.seen.map((x) => [...x]), food: [...g.food], gold: [...g.gold], fresh: g.fresh.map((x) => [...x]) });
    const steps = [], begin = copy();                           // a step is one player's turn
    let turn = 1, p = 0, winner = null, how = "";
    while (winner === null) {
      const st = stats[p], step = { turn, p, look: null, what: NOTHING, at: null, paid: 0, lost: BARE, idle: false }, blind = g.seen[p].some((x) => !x);
      if (blind && n(1)) {
        const i = n(6);
        if (i >= N || g.seen[p][i] || !beside[i].some((k) => g.seen[p][k])) return null;
        step.look = i;
        step.found = around[i].filter((k) => !g.seen[p][k]);
        for (const k of around[i]) g.seen[p][k] = true;
      }
      step.before = copy();                                     // as it stood when the player chose
      const move = n(8);
      if (move === 255) step.what = GAVE;
      else if (move) {
        step.what = 1 + Math.floor((move - 1) / 48);
        const i = (step.at = (move - 1) % 48), what = step.what;
        if (what > ATTACK || !X.can(g, p, what, i)) return null;
        if (what === CLAIM) { g.food[p] -= step.paid = X.claimCost(g, p); st.claim++; take(p, i); }
        else if (what === ATTACK) { g.gold[p] -= step.paid = X.attackCost(g, p, i); st.took++; if (i === HOMES[1 - p]) { g.own[i] = p + 1; winner = p; how = "home"; } else { step.lost = g.up[i]; g.up[i] = BARE; take(p, i); g.fresh[p].push(i); } }
        else {
          g.gold[p] -= step.paid = X.buildCost(g, p, what);
          g.up[i] = what - 1;
          if (what === 2) { st.farm++; st.farmRich += land[i] === PLAIN; } else if (what === 3) { st.mine++; st.mineRich += land[i] === HILL; } else st.fort++;
        }
      } else if (g.own.some((_, i) => [1, 2, 3, 4, 5].some((k) => X.can(g, p, k, i)))) { st.idle++; step.idle = true; }   // there was something to do
      if (step.what === GAVE) { winner = 1 - p; how = "gave"; }
      if (winner === null) {
        if (step.look !== null) st.look++; else if (g.seen[p].some((x) => !x)) st.miss++;
        if (p && turn === R.turns) {
          const [a, b] = [0, 1].map((k) => X.held(g, k)), [c, d] = [0, 1].map((k) => g.food[k] + g.gold[k]);
          how = a === b ? "stores" : "squares";
          winner = a === b ? (c > d ? 0 : d > c ? 1 : 2) : a > b ? 0 : 1;
        }
      }
      step.after = copy();
      step.held = [0, 1].map((k) => X.held(g, k));
      steps.push(step);
      if (winner === null) {
        if (p) turn++;
        p = 1 - p;
        g.fresh[p] = [];
        const [food, gold] = X.income(g, p);
        if (g.food[p] + food > R.store_max || g.gold[p] + gold > R.store_max) stats[p].full++;
        g.food[p] = Math.min(R.store_max, g.food[p] + food);
        g.gold[p] = Math.min(R.store_max, g.gold[p] + gold);
      }
    }
    if (!/^0{0,4}$/.test(bits.slice(at))) return null;
    const r = { code, edition, E, X, number, name, land, level, two: !level, clear, steps, begin, turns: turn, winner, how, stats, last: steps.at(-1).after, held: steps.at(-1).held };
    r.cards = [0, 1].map((k) => card(r, k));
    return r;
  } catch { return null; }
}
export const key = (r) => r.code;

// The cartridge's report card for a player.
function card(r, p) {
  const st = r.stats[p], lost = r.stats[1 - p].took, T = r.E.tips, g = r.last, [foodIn, goldIn] = r.X.income(g, p);
  const tip = st.idle >= T.idle ? "NEVER IDLE" : st.miss >= T.miss && st.miss > st.look ? "LOOK AROUND" : lost >= st.took + T.lost ? "BUILD FORTS" : st.farm - st.farmRich >= T.poor ? "FARM PLAINS" : st.mine - st.mineRich >= T.poor ? "MINE HILLS"
    : g.gold[p] >= T.hoard ? "SPEND GOLD" : g.food[p] >= T.glut ? "MORE MINES" : r.winner === p ? "WELL PLAYED" : "TRY AGAIN";
  return { looked: st.look, chances: st.look + st.miss, idle: st.idle, rich: st.farmRich + st.mineRich, sites: st.farm + st.mine, squares: r.held[p], lost, took: st.took, food: g.food[p], gold: g.gold[p], foodIn, goldIn, tip };
}
