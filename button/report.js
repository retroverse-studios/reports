// The report of a finished game, taken from the cartridge while it runs in a page.
//
// A cartridge that makes a report draws it as a QR code, when the player asks for it. A page needs no camera: when
// the game is over, peek() takes the console's and the cartridge's memory, and letters() puts it into a second
// console. That one goes on by itself, presses what a player would press to have the code drawn, and the report's
// letters are read from the message it made. The game on the page is not touched.
//
// From our Keepers. There every game ends with the same menu; here each game has its own way to its code, and the
// spec says what it is (games.py makes it, from the cartridge's own symbols):
//
//   over   any of these being so means there is a finished game to report. Each is a list of tests that must all
//          pass: [address, least, most] in the console's memory, or [[bank, offset], least, most] in the cartridge's
//   keys   looked at in turn every KEYS_EVERY frames: { when: tests, press: fire, left, right, up or down }.
//          The first whose tests pass is pressed
//   poke   numbers put into the second console's memory before it goes on: { address: number }
//   done   the tests that say the code's message is there
//   message: [bank, offset]   where: the bytes of a QR code of version 7
//   letters: { at, first }    or, for Many Worlds, whose code is smaller: eight letters, each across two bytes
import * as boardModule from '6502.ts/lib/machine/stella/Board';
import * as configModule from '6502.ts/lib/machine/stella/Config';
import * as factoryModule from '6502.ts/lib/machine/stella/cartridge/CartridgeFactory';

const open = (m) => { while (m && typeof m === 'object' && 'default' in m) m = m.default; return m; };
const Board = open(boardModule), Config = open(configModule), CartridgeFactory = open(factoryModule);

const BANKS = 32, FETCH = 1, KEYS_EVERY = 24, MOST_FRAMES = 3600, MESSAGE = 156;
const PIA = ['_timerValue', '_subTimer', '_timerDivide', '_interruptFlag', '_timerWrapped'];

const holds = (board, tests) => tests.every(([at, least, most]) => {
  const v = Array.isArray(at) ? board._cartridge._ramBanks[at[0]][at[1]] : board._pia.ram[at - 0x80];
  return v >= least && v <= most;
});

export function peek(board, spec, all) {
  const over = spec.over.some((tests) => holds(board, tests));
  if (!all) return { over };
  const cpu = board._cpu, cart = board._cartridge;
  for (let i = 0; cpu.executionState !== FETCH && i < 100; i++) board.tick(3);   // see out the instruction
  const { a, x, y, s, p, flags } = cpu.state;
  return {
    over, cpu: { a, x, y, s, p, flags }, ram: board._pia.ram.slice(), pia: PIA.map((k) => board._pia[k]),
    banks: cart._ramBanks.slice(0, BANKS).map((b) => b.slice()),
    slice: cart._banks.indexOf(cart._bank0), ramSelect: cart._ramSelect, ramBank: Math.max(0, cart._ramBanks.indexOf(cart._ramBank)),
  };
}

// What comes after the # in the link, or null if the cartridge did not get there.
export async function letters(rom, spec, was) {
  const cart = await new CartridgeFactory().createCartridge(rom, 'bankswitch_3E');
  const board = new Board(Config.create({ tvMode: 0, enableAudio: false }), cart).boot();
  Object.assign(board._cpu.state, was.cpu);
  board._pia.ram.set(was.ram);
  PIA.forEach((k, i) => { board._pia[k] = was.pia[i]; });
  was.banks.forEach((b, i) => cart._ramBanks[i].set(b));
  cart._bank0 = cart._banks[was.slice]; cart._ramSelect = was.ramSelect; cart._ramBank = cart._ramBanks[was.ramBank];

  for (const [at, v] of Object.entries(spec.poke || {})) board._pia.ram[at - 0x80] = v;

  const video = board.getVideoOutput(), stick = board.getJoystick0();
  const sw = { fire: stick.getFire(), left: stick.getLeft(), right: stick.getRight(), up: stick.getUp(), down: stick.getDown() };
  let frames = 0;
  video.newFrame.addHandler(() => { frames++; });
  video.setSurfaceFactory(blank(video));
  const run = (n) => { for (const end = frames + n, stop = Date.now() + 30000; frames < end && Date.now() < stop;) board.tick(228); };
  while (frames < MOST_FRAMES) {
    run(KEYS_EVERY);
    if (holds(board, spec.done)) return spec.message ? fromMessage(cart, spec.message) : fromLetters(board, spec.letters);
    const key = spec.keys.find((k) => holds(board, k.when));
    if (key) { sw[key.press].toggle(true); run(4); sw[key.press].toggle(false); }
  }
  return null;
}

// The text in a QR code's message: runs of capitals and digits, eleven bits to two, and runs of bytes.
export function text(bytes) {
  const ALNUM = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:', bits = [...bytes].map((b) => b.toString(2).padStart(8, '0')).join('');
  let at = 0, out = '';
  const take = (n) => { const v = parseInt(bits.slice(at, at + n), 2); at += n; return v; };
  while (at + 4 <= bits.length) {
    const mode = take(4);
    if (mode === 2) {
      let n = take(9);
      for (; n > 1; n -= 2) { const v = take(11); out += ALNUM[Math.floor(v / 45)] + ALNUM[v % 45]; }
      if (n) out += ALNUM[take(6)];
    } else if (mode === 4) for (let n = take(8); n; n--) out += String.fromCharCode(take(8));
    else break;
  }
  return out;
}

function fromMessage(cart, [bank, at]) {
  const m = /^HTTPS:\/\/REPORTS\.RETROVERSE\.STUDIO\/#([\w-]{8,})$/i.exec(text(cart._ramBanks[bank].slice(at, at + MESSAGE)));
  return m && m[1];
}

function fromLetters(board, { at, first }) {
  const b = [...board._pia.ram.slice(at - 0x80, at - 0x80 + 9)];
  const code = first + b.slice(0, 8).map((v, i) => String.fromCharCode((v & 15) << 4 | b[i + 1] >> 4)).join('');
  return /^[\w-]{9}$/.test(code) ? code : null;
}

function blank(video) {
  const w = video.getWidth(), h = video.getHeight(), pixels = new Uint32Array(w * h);
  const surface = { getWidth: () => w, getHeight: () => h, getBuffer: () => pixels, getByteOrder: () => 0, fill: () => surface };
  return () => surface;
}
