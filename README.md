# Game reports

One web page for the reports of RetroVerse Studios' Atari 2600 games. A game shows a QR code on the television. A phone opens it here, and the page draws how the game went. The player can name it, print it, and keep it with their other games in the browser.

**The page:** https://reports.retroverse.studio/

**Status, 2026-12-27:** the page works with one game, *Lot & Block*, and with [eight towns played by a program](https://reports.retroverse.studio/samples.html). The cartridge does not make the code yet.

## See it

```
make show     the site on this computer, at http://localhost:8137/
make samples  play the simulated towns again
make pages    make the site's page of AI-USE.md again, with the studio's landing kit
make test     check the links and the history
```

`make show` needs only Python. `make samples` and `make test` need the `lot-and-block` repo beside this one, whose rules play the towns, and `make test` needs Node as well.

## How it is put together

| File | What |
| --- | --- |
| `site/index.html`, `site/shell.js` | The page round every report: open, save, print, sort, archive |
| `site/history.js` | The saved games, in the browser's own storage |
| `site/games.js` | The games the page knows. The first letter of a link says which one it is from |
| `site/games/lot-and-block/` | Everything about *Lot & Block*: what its link holds, its charts, its words and its look |
| `tools/link.py` | What a *Lot & Block* link holds, byte by byte. The cartridge will write the same |
| `tools/simulate.py`, `tools/serve.py` | The simulated towns, and a small server to show them |

**Will it get too large?** The shared page is about 18K. A game's folder is loaded only when one of its reports is opened, or when its saved games are sorted. *Lot & Block*'s is 25K. So another game makes the page no slower for anybody who does not play it.

**To add a game:** a folder in `site/games/` with a `game.js`, and a line in `site/games.js`. `game.js` gives the page:

| Name | What |
| --- | --- |
| `parse(code)` | The report, from the link's letters, or null if it is not a whole one |
| `key(report)` | The same for one game however often it is scanned, so it is saved once |
| `title(report)`, `line(report)` | What to call it with no name, and one line for the list |
| `draw(root, report, options)` | The report itself |
| `sorts`, `filters`, `bests` | How this game's reports are sorted and sifted, and its best ones. Games are never ranked against each other |
| `css`, `resize` | Its style sheet, and what to do when the window changes width. Both may be left out |

## Private

What a report says is in the part of the link after the `#`, which a browser does not send to a server. Saved games stay in the browser. The page sends nothing anywhere.

A link can be made up by hand, so a report is a keepsake and not proof of a score.

## Who made this, and how

This was made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts and how the work is checked.

## Licence

Code: MIT, in [`LICENSE`](LICENSE). Writing and pictures: CC BY-NC-SA 4.0, in [`LICENSE-DOCS`](LICENSE-DOCS). The fonts are under the SIL Open Font License, beside them in `site/fonts/`.
