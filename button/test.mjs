// Play a game to an end with no window, asking twice a second whether it is over, as the page does; then have the
// report's letters made, and print the link.
//
//   node test.mjs GAME [SEED [MOST_MINUTES [WAIT,KEYS...]]]
//
// The player presses at random, after KEYS if there are any: F U D L R for fire and the stick, a number for so many
// frames of nothing, NAME=n to put a number in the cartridge's memory (so that a long game is nearly over), and at the
// end a . for no presses by chance after them. MOST_MINUTES is of the console's time.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { buildSync } from 'esbuild';
import { execFileSync } from 'node:child_process';

const [game, seed = '1', minutes = '30', keys = ''] = process.argv.slice(2);
const WHERE = JSON.parse(execFileSync('python3', ['-B', '-c', 'import games,json; print(json.dumps(games.WHERE))'], { encoding: 'utf8' }));
const [, romAt, dir] = WHERE[game], root = path.resolve('../..', JSON.parse(execFileSync('python3', ['-B', '-c', 'import games,json; print(json.dumps(games.FOLDER))'], { encoding: 'utf8' }))[game] || game);
buildSync({ entryPoints: ['report.js'], bundle: true, platform: 'node', format: 'cjs', outfile: 'build/report.cjs', logLevel: 'error' });
const require = createRequire(import.meta.url), { peek, letters } = require('./build/report.cjs');
const open = (m) => m.default ?? m;
const Board = open(require('6502.ts/lib/machine/stella/Board')), Config = open(require('6502.ts/lib/machine/stella/Config')), Factory = open(require('6502.ts/lib/machine/stella/cartridge/CartridgeFactory'));
const rom = new Uint8Array(fs.readFileSync(path.join(root, romAt))), spec = JSON.parse(fs.readFileSync(path.join(root, dir, 'report.json')));

const cart = await new Factory().createCartridge(rom, 'bankswitch_3E'), board = new Board(Config.create({ tvMode: 0, enableAudio: false, randomSeed: Number(seed) }), cart).boot();
const video = board.getVideoOutput(), w = video.getWidth(), h = video.getHeight(), pixels = new Uint32Array(w * h);
const surface = { getWidth: () => w, getHeight: () => h, getBuffer: () => pixels, getByteOrder: () => 0, fill: () => surface };
video.setSurfaceFactory(() => surface);
let frames = 0, wasOver = true, x = Number(seed) * 7919 + 1, ends = 0;
video.newFrame.addHandler(() => { frames++; });
const run = (n) => { for (const end = frames + n; frames < end;) board.tick(228); };
const rnd = (n) => { x = (x * 1103515245 + 12345) % 2147483648; return Math.floor(x / 65536) % n; };
const j = board.getJoystick0(), sw = { F: j.getFire(), U: j.getUp(), D: j.getDown(), L: j.getLeft(), R: j.getRight() };
const press = (k) => { sw[k].toggle(true); run(4); sw[k].toggle(false); run(4); };
const chord = (k) => { sw.F.toggle(true); run(8); [...k].forEach(press); sw.F.toggle(false); run(4); };   // F+RR: fire held, right twice
const script = keys.split(',').filter(Boolean);
const syms = (n) => parseInt(new RegExp(`^${n}\\s+([0-9a-f]{4})`, 'm').exec(fs.readFileSync(path.join(root, WHERE[game][0] + '.sym'), 'utf8'))[1], 16);
run(90);
while (frames < minutes * 3600) {
  const k = script[0] === '.' ? '30' : script.shift();
  if (k?.includes('=')) { const [n, v] = k.split('='); board._pia.ram[syms(n) - 0x80] = Number(v); continue; }
  if (k && Number(k)) run(Number(k)); else if (k?.startsWith('F+')) chord(k.slice(2)); else press(k ?? 'FFUDLR'[rnd(6)]);
  if (frames % 30 < 8 || script[0] === '.') {
    const { over } = peek(board, spec), ended = over && !wasOver;
    wasOver = over;
    if (!ended) continue;
    const at = Date.now(), code = await letters(rom, spec, peek(board, spec, true));
    console.log(`${game}: over after ${(frames / 3600).toFixed(1)} minutes; ${code ? 'https://reports.retroverse.studio/#' + code : 'NO LETTERS'} (${Date.now() - at} ms)`);
    if (++ends === 1) process.exit(code ? 0 : 1);
  }
}
console.log(`${game}: not over after ${minutes} minutes`);
process.exit(2);
