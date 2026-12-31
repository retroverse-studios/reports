// "Open my report": a button that appears on a game's page when there is a finished game to report.
//
//   ReportButton.watch({ stellerator, rom, base, el, className })
//
// stellerator: the running emulator (6502.ts's Stellerator, started with report-worker.js as its worker); rom: the
// cartridge's bytes; base: the folder with report-worker.js and report.json; el: an empty element for the button to
// appear in; className: the page's own class for a button. Call it once, when the game has started.
import { RpcProvider } from 'worker-rpc';

const SITE = 'https://reports.retroverse.studio/#';

function make(worker, rom, spec, was) {
  return new Promise((resolve, reject) => {
    const w = new Worker(worker), rpc = new RpcProvider((m, t) => w.postMessage(m, t));
    w.onmessage = (e) => rpc.dispatch(e.data);
    w.onerror = reject;
    rpc.rpc('/report/letters', { rom, spec, was }).then(resolve, reject).finally(() => w.terminate());
  });
}

function show(el, className, words, link) {
  const p = document.createElement('p');
  p.textContent = words;
  p.style.cssText = 'margin:0;flex:1 1 14rem';
  el.replaceChildren(p);
  if (link) {                                   // a plain link, so that no browser takes it for a pop-up
    const a = document.createElement('a');
    Object.assign(a, { className, href: link, target: '_blank', rel: 'noopener', textContent: 'Open my report' });
    el.prepend(a);
  }
  el.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:.6rem 1rem;margin:.9rem 0';
  el.hidden = false;
}

async function watch({ stellerator, rom, base = '', el, className = 'btn' }) {
  const r = await fetch(base + 'report.json', { cache: 'no-cache' }).catch(() => null);
  if (!r || !r.ok) return;
  const spec = await r.json(), worker = base + 'report-worker.js';
  const ask = (all) => stellerator._emulationService._rpc.rpc('/report/peek', { spec, all });
  let wasOver = true, busy = false;             // true: whatever is in the memory at the start is not a game's end
  setInterval(async () => {
    if (busy) return;
    busy = true;
    try {
      const now = await ask(false), over = !!(now && now.over), ended = over && !wasOver;
      wasOver = over;
      if (ended) {
        const was = await ask(true);
        show(el, className, spec.making || 'The game is over. Your report is being made...');
        const code = await make(worker, rom, spec, was).catch(() => null);
        if (code) show(el, className, spec.ready || 'Your report is ready. It opens in a new tab, and you can keep it there.', SITE + code);
        else show(el, className, 'The report could not be made here. The game still shows it as a QR code.');
      }
    } catch (e) { /* the console is off, or between games: ask again */ }
    busy = false;
  }, 500);
}

window.ReportButton = { watch };
