# Journal

What was asked, what came back, what was turned down and why, in the order it happened. Newest at the bottom. In quotations only spelling and slips are changed. "The model" is the generative AI model in the session.

The plan this came from is in the studio's own notes. The steps before this folder, a test of QR codes and the charts inside the game, are in the `lot-and-block` repo.

## 2026-12-27: simulated towns

**The question.** Michael asked whether a game could be simulated, to see the report. He also asked whether there is one page for all the games with QR codes, or one for each, so that the history is only for that game.

**Came back.** The Fortune Machines each keep a page of their own. For the games the model proposed one shared page, because a browser keeps each site's storage apart, and a short address leaves more room in the code.

**His answer.** "Will one shared page get too large? I assume it needs to know a lot about the game, or Atari games are so small, adding a new game to save a report etc. is small. Thoughts? Start with the simulated towns."

**Built.** The shared page is about 18K. *Lot & Block*'s folder is 25K, and is loaded only when it is needed. Eight towns were played by the game's own simulated players.

- A whole town of 25 years is 124 letters, which is all that the fine QR code has room for. The five grades are sent for years 5, 15 and 25 only, because all of them would not fit. The game's own charts have every year.
- The first towns picked for "struggled" and "bankrupt" did neither: one of them got an A. The eight were picked again from the results of 55 games.
- Now and then a report did not load. Python's small server was turning browsers away. `tools/serve.py` lets more of them wait.
- The first printout had no bars in its charts: a rule that hides the page's header in print hid them too.

**His answer.** Michael: "The simulated game/reports look good." His phone was not on the same network as the Mac. It read the code and found the address, but could not open the page.

**Decided.** Michael said yes to a public repo and to `reports.retroverse.studio`, with the simulated towns on the page, so that a code can be scanned from anywhere. The address will be in every cartridge that makes a code, so it should not change.

**A page for each game.** The model had built one page with one list for every game. Michael: "So we are doing one 'report' page per game/app, correct? I prefer that, so Lot & Block has its own page (and for multiple games of Lot & Block), and say Many Worlds has its own report (there are different worlds but one page for the cart), etc."

Changed the same evening. Each game has a page in its own look with a list of its own, as the Fortune Machines do. The address in the codes stays as it was, and sends a code on to its game. Towns saved in the first hour move over by themselves. The question of what to call the list goes away: each game has its own word, and *Lot & Block*'s is "Your towns".

**The cartridge makes its own code.** The same evening, in the `lot-and-block` repo. What a link holds moved there with it, so that the cartridge, the simulated towns and the page follow one description.
