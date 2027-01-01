// The letters from consoles written down by a game's own tests, against the link those tests expect.
//   node snap.mjs GAME FILE.json ...        each file: { was: as peek() gives it, want: the letters }
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { buildSync } from 'esbuild';
import { execFileSync } from 'node:child_process';

const [game, ...files] = process.argv.slice(2);
const [, romAt, dir] = JSON.parse(execFileSync('python3', ['-B', '-c', 'import games,json; print(json.dumps(games.WHERE))'], { encoding: 'utf8' }))[game];
buildSync({ entryPoints: ['report.js'], bundle: true, platform: 'node', format: 'cjs', outfile: 'build/report.cjs', logLevel: 'error' });
const { letters } = createRequire(import.meta.url)('./build/report.cjs'), root = path.resolve('../..', JSON.parse(execFileSync('python3', ['-B', '-c', 'import games,json; print(json.dumps(games.FOLDER))'], { encoding: 'utf8' }))[game] || game);
const rom = new Uint8Array(fs.readFileSync(path.join(root, romAt))), spec = JSON.parse(fs.readFileSync(path.join(root, dir, 'report.json')));
let bad = 0;
for (const f of files) {
  const { was, want } = JSON.parse(fs.readFileSync(f)), at = Date.now(), ram = was.ram;
  const over = spec.over.some((t) => t.every(([a, lo, hi]) => ram[a - 0x80] >= lo && ram[a - 0x80] <= hi)), got = await letters(rom, spec, was);
  const ok = over && got === want;
  if (!ok) bad++;
  console.log(`${game} ${path.basename(f)}: ${ok ? `right, ${got.length} letters` : `WRONG, over ${over}\n  ${got}\n  ${want}`} (${Date.now() - at} ms)`);
}
process.exit(bad ? 1 : 0);
