// What the ride journal and the poster say. Every line comes from something the link holds.
import { RANKS, BEFORE, fmt } from "./link.js";
import { and } from "../draw.js";

export const many = (n, one, more = one + "s") => `${["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"][n] || n} ${n === 1 ? one : more}`;
const low = (t) => t[0].toLowerCase() + t.slice(1);

const STORY = [
  "Clara Vance at Redwater gave me a strip of tape. It came in on a wire that was cut three years ago.",
  "Pole Ten. The wire is cut clean and the wax on it was still warm.",
  "Old Tom knows the hand on the wire. He taught me to read it.",
  (r) => `Dug up the relay at H-5. The wire does not stop at Pole Ten. It goes under the sand.`,
  "Read the survey they sealed. I know why the company wants it lost.",
  "A man was waiting at the Splicer's Camp. He was not the splicer. I am still here and he is not.",
  "Out on the salt, going north. Nothing lives here. My horse has views.",
  "Hidden Valley. I spliced the wire. The railway is coming, and I have $250.",
  "Hidden Valley. I pulled the poles. It is on no map, and I am not going to say where it is.",
];
// a flag, and what to write on its day. The endings look at what else is true
const TOLD = {
  CW_MET: "Coyote Wells. Hattie Moss has a well, a fence across it that is not hers, and a week.",
  CW_DONE: (r) => r.has.has("CW_PEACE") ? "The fence at Coyote Wells has a gate in it. Everybody is a little unhappy, so it is fair." : r.has.has("CW_FAM") ? "Coyote Wells stays with the Moss family." : r.has.has("CW_RAIL") ? "The railway has Coyote Wells." : "It is settled at Coyote Wells, one way or another.",
  EBEN: "Eben Moss came to my fire with a pot of beans and stayed until it was empty.", MAILBAG: "Took all the mail from the stage wreck. I had a reason. I do not say it was a good one.", HATTIE_BAR: "Hattie Moss washes glasses in the Redwater saloon now. She washed mine again.",
  R_MET: "Alkali Spring. Ruth Farwater was stirring a pot and did not look up.", R_LINIMENT: "Ruth Farwater taught me liniment. It is for the horse. I asked.",
  R_ASKED: "Ruth Farwater gave me a letter for the court. It is to go by Clara Vance.", R_SENT: (r) => r.has.has("R_WIRE") ? "The doctor's letter went by wire. The company will have read it before the court does." : "The doctor's letter went on the night train.",
  R_REPLY: "The court will hear Ruth Farwater.", R_TOUGHS: "There were company men at Alkali Spring. There are not now.",
  VALLEY: "Met Silas Mercer. He says he found nothing. He was found.", FIDDLER: "A fiddler camped with me and played the same tune until it was a different tune.", PEDLAR: "A pedlar stopped by the fire.",
  BOY: (r) => `A boy of twelve walked in, off to work on the railway. ${r.has.has("BOY_HOME") ? "Bought him a ticket home." : "Fed him and let him go."}`, BOY_TOLD: (r) => r.has.has("BOY_HOME") ? "A thank you came from the boy, in two hands. One was his mother's." : "The boy is on the coaling crew at Cinder Flat. He is saving for a horse.", L_GRAVE: "Dug a grave for a rider I never met. The ground was hard.",
  L1: "Josie Bell at Cinder Flat has her letter.", L2: "Mrs. Dolan at Copper Creek has her letter.", L3: "Ed Orrin at Bitter Springs has his letter.",
  P_MET: "Nell Pike is at the stage wreck. Her father is in a cell for a robbery he was on the wrong end of.", P_SEAL: "Dutch gave me a bag with the paymaster's seal on it. There was sand in it when he stole it.",
  P_DONE: (r) => r.has.has("P_FREE") ? "Gave the seal to the Marshal. Amos Pike is out." : r.has.has("P_RANGE") ? "Red Jack printed it in seven towns. Amos Pike is out." : "Sold the seal for $80. Amos Pike is not out.",
  S_MET: "Brother Ambrose has lost forty sheep. He counted them twice.", S_FOUND: "Found the sheep. There are two families with them and it is cold up there.",
  S_DONE: (r) => r.has.has("S_CHURCH") ? "Told Brother Ambrose all of it. He took his tent to the sheep." : r.has.has("S_HOME") ? "Took the sheep back. The children had named thirty-four of them." : "Told Brother Ambrose the sheep were gone. He thanked me.",
  M_MET: "Hob and Wendell own a mine together and have stopped speaking. I carried the messages.", M_ASSAY: "The rock is ninety ounces to the ton.",
  M_DONE: (r) => r.has.has("M_BOTH") ? "Hob and Wendell are talking. I brought it on myself." : r.has.has("M_FLOOD") ? "We used the old powder. It is a lake now." : "Sold the news of the mine for $100. The company got the rest.",
  N_MET: "A man named Quill at Hangman's Notch wants Wren Tallow. $200, he says.", N_WREN: "Found Wren Tallow. She was not hard to find, and she did not run.", N_LEM: "Lem Hask is dead, everybody says. I bought him a drink.",
  N_DONE: (r) => r.has.has("N_FOUGHT") ? "Drew on Quill at Hangman's Notch. Nobody is looking for Wren Tallow now." : r.has.has("N_FREE") ? "Lem Hask told it himself. Hard to hang somebody for him after that." : "Took Quill's $100 for Wren Tallow.",
};
const say = (t, r) => (typeof t === "function" ? t(r) : t);

// The journal: [{ day, lines }], the first day first, and what was done on a day nobody wrote down.
export function journal(r) {
  const days = new Map(), before = [], add = (day, t) => { if (day === BEFORE || !day) before.push(t); else { if (!days.has(day)) days.set(day, []); days.get(day).push(t); } };
  r.steps.forEach((day, i) => { if (i < r.story && !(i === 7 && r.story === 9)) add(day, say(STORY[i], r)); });
  for (const f of r.E.dated) if (r.has.has(f)) add(r.when[f], say(TOLD[f], r));
  if (r.gold) add(r.gold, "Washed my first gold out of a creek. It would not fill a tooth.");
  r.ranks.forEach((day, i) => { if (i < r.rank) add(day, `People have started calling me ${["a Hand", "a Gun", "a Name", "a Legend"][i]}.`); });
  return { days: [...days].sort((a, b) => a[0] - b[0]).map(([day, lines]) => ({ day, lines })), before };
}

// The stories that are not finished, and where to go
export function open(r) {
  const h = (f) => r.has.has(f), out = [];
  const next = ["Ask Clara Vance at Redwater, H-13, about the dead wire.", "Pole Ten, H-9.", "Old Tom's cabin, D-8.", "The downed relay, H-5. Take a splicer or field glasses.", `The sealed survey. The Marshal's Annex at Brimstone, F-10, or Red Jack at N-6.`, "The Splicer's Camp, G-7. Go armed.", "Hidden Valley, H-1, over the salt.", "Hidden Valley, H-1."][r.story];
  if (next) out.push(["The dead wire", next]);
  if (h("CW_MET") && !h("CW_DONE")) out.push(["Coyote Wells", "Hattie Moss gave me a week. N-12."]);
  if (h("R_REPLY") && !h("R_ROAD")) out.push(["The doctor's letter", "Take the answer to Ruth Farwater, B-14."]); else if (h("R_ASKED") && !h("R_REPLY")) out.push(["The doctor's letter", "Clara Vance, at the Redwater depot."]);
  if (h("P_MET") && !h("P_DONE")) out.push(["The empty strongbox", h("P_SEAL") ? "Take the seal to Brimstone, F-10. Or to Red Jack, N-6." : "Ask in Horse Thief Hollow, F-7, and look at J-11."]);
  if (h("S_MET") && !h("S_DONE")) out.push(["The flock", h("S_FOUND") ? "Brother Ambrose is waiting to hear. E-12." : "The tracks go to C-6."]);
  if (h("M_MET") && !h("M_DONE")) out.push(["The old mine", h("M_ASSAY") ? "Tell them both at once. G-15." : "The assay man, in the Brimstone saloon."]);
  if (h("N_MET") && !h("N_DONE")) out.push(["The bounty", h("N_LEM") ? "Take Lem Hask to A-9." : h("N_WREN") ? "Bitter Springs saloon, M-10." : "Wren Tallow is at K-8."]);
  if (h("LETTER")) out.push(["The letter in the saddlebag", "It is for somebody. Ask a barkeep."]);
  return out;
}

export const tally = (r) => [["Day", r.day], ["Rank", RANKS[r.rank]], ["In hand", `$${r.cash}`], ["Most ever", `$${r.rich}`], ["Gold dust", r.dust ? `${r.dust} pinch${r.dust === 1 ? "" : "es"}` : "None"], ["Showdowns", `${r.won} won, ${r.lost} lost`], ["Jobs paid", r.jobs], ["Collapses", r.falls || "None"], ["Fires with Nan", r.nan || "None"], ["Ridden", `${Math.round(r.charted.size / 2.56)}% of the basin`]];

// ---------------------------------------------------------------- the poster
// Something done, what the printer made of it, and dollars. side: who minds. i the Iron Line, r the range, n nobody, but it is on the sheet
const DEEDS = [
  [(r) => r.story === 9, "Removal of ten telegraph poles, and declining to say from where", 250, "i"],
  [(r) => r.story === 8, "Letting the railway in", 250, "r"],
  [(r) => r.has.has("P_RANGE"), "Publishing the truth about a box of sand, in seven towns", 120, "i"],
  [(r) => r.has.has("N_FOUGHT"), "Interrupting a bounty hunter at his work", 100, "i"],
  [(r) => r.has.has("CW_FAM"), "Disrespect to a fence at Coyote Wells", 75, "i"],
  [(r) => r.has.has("CW_RAIL"), "Being on the side of the fence at Coyote Wells", 75, "r"],
  [(r) => r.has.has("N_DONE") && !r.has.has("N_FREE"), "Selling Wren Tallow for $100", 100, "r"],
  [(r) => r.has.has("P_DONE") && !r.has.has("P_FREE") && !r.has.has("P_RANGE"), "Selling a bag of sand to its owner, for $80", 80, "r"],
  [(r) => r.has.has("M_FLOOD"), "Making a lake without a permit", 60, "i"],
  [(r) => r.has.has("M_DONE") && !r.has.has("M_BOTH") && !r.has.has("M_FLOOD"), "Knowing about a silver mine, out loud", 60, "r"],
  [(r) => r.has.has("R_TOUGHS"), "Disagreeing with a company man at Alkali Spring", 50, "i"],
  [(r) => r.has.has("MAILBAG"), "Reading mail", 40, "i"],
  [(r) => r.has.has("S_CHURCH"), "Moving a church, with sheep", 25, "n"],
  [(r) => r.has.has("S_HOME"), "Returning forty sheep in front of children", 25, "r"],
  [(r) => r.has.has("S_DONE") && !r.has.has("S_HOME") && !r.has.has("S_CHURCH"), "Lying to a preacher, kindly", 25, "n"],
  [(r) => r.has.has("N_LEM"), "Buying a drink for a dead man", 20, "n"],
  [(r) => r.has.has("P_FREE"), "Making a Marshal read evidence", 20, "n"],
  [(r) => r.has.has("M_BOTH"), "Starting a conversation between Hob and Wendell", 15, "n"],
  [(r) => r.has.has("CW_PEACE"), "Being reasonable at Coyote Wells", 15, "n"],
  [(r) => r.has.has("R_LINIMENT"), "Smelling of horse liniment in a public place", 5, "n"],
  [(r) => r.has.has("L_GRAVE"), "Digging without being asked", 5, "n"],
  [(r) => r.won > 0, (r) => `${many(r.won, "showdown")}, all of them at the other party's insistence`, (r) => 10 * r.won, "i"],
  [(r) => r.lost > 0, (r) => `Losing ${low(many(r.lost, "showdown"))} and getting up again`, (r) => 5 * r.lost, "n"],
  [(r) => r.falls > 0, (r) => `Falling off a horse ${r.falls === 1 ? "once" : r.falls === 2 ? "twice" : `${r.falls} times`}, in good weather`, 5, "n"],
  [(r) => r.dust > 0, "Having gold and not saying where", 10, "n"],
  [(r) => r.jobs > 0, (r) => `Turning up for work, ${r.jobs === 1 ? "once" : r.jobs === 2 ? "twice" : low(many(r.jobs, "time"))}`, 5, "n"],
  [() => true, "Loitering in open country", 2, "n"],
];
export function poster(r) {
  const did = DEEDS.filter(([is]) => is(r)).map(([, t, n, side]) => ({ text: say(t, r), worth: say(n, r), side }));
  const side = r.iron > r.range ? "r" : r.range > r.iron ? "i" : did.find((d) => d.side !== "n")?.side || "i";      // whoever thinks less of them prints it
  const worst = [...did].sort((a, b) => (b.side === side) - (a.side === side) || b.worth - a.worth).slice(0, 4), sum = did.reduce((a, d) => a + d.worth, 0), real = did.some((d) => d.worth >= 40);
  const horse = ["a tired pony", "a fair trail horse", "a mustang", "a thoroughbred nobody has asked about"][r.horse], place = r.E.places.reduce((a, p) => (Math.abs(p.x - r.x) + Math.abs(p.y - r.y) < Math.abs(a.x - r.x) + Math.abs(a.y - r.y) ? p : a)), near = place.x === r.x && place.y === r.y;
  return {
    side, sum, head: real ? "Wanted" : "Mildly wanted", charges: worst.map((d) => d.text), sign: side === "i" ? "By order of the Iron Line Syndicate, East Spur" : "Printed by Red Jack, on a borrowed press",
    kind: real ? (side === "i" ? "Dead or alive. Alive is less paperwork." : "Alive. We only want a word.") : "No hurry.",
    seen: `Last seen ${near ? "at" : "near"} ${place.name}, ${fmt(r.x, r.y).replace("-", "\u2060-\u2060")}, on day ${r.day}, riding ${horse}.`,
    known: `Known as ${["nobody in particular", "a Hand", "a Gun", "a Name", "a Legend"][r.rank]}.${r.tools.length ? ` Carries ${and(r.tools)}.` : " Carries nothing of interest."}`,
  };
}
export const title = (r) => (r.story > 7 ? "A ride to Hidden Valley" : `${r.day} day${r.day === 1 ? "" : "s"} in the basin`);
export const line = (r) => `Day ${r.day}, ${low(RANKS[r.rank])}, $${r.cash}. ${r.story === 9 ? "Pulled the poles" : r.story === 8 ? "Spliced the wire" : r.story ? "Following the dead wire" : "Riding"}`;
