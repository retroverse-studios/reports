# How AI was used to make Game reports

Some people in the Atari 2600 scene would rather not use or support work made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the work goes on.

## What generative AI models did

- **Design.** Proposed one short address for all the games. Laid out the report and what a link holds.
- **Code.** Wrote the page, the simulator and the small server. The saved list grew from the one in our *NUMERON for the Atari 2600*, which was also written with generative AI models.
- **Words.** Wrote the page's text and the lines that say how a town went. The page picks those lines by the report's numbers.
- **Look.** Chose the page's layout and colours. The building pictures are *Lot & Block*'s own, which a model drew as shapes in a script.
- **Tests.** Wrote the checks described below.

## What Michael Borck did

The idea of reports from the games is his: a certificate for a town, plots of its years, a radar plot, and a printout. So is a history kept in each player's own browser, to sort, filter, print and archive. He asked for simulated towns first, and for a page of its own for each game.

He is a long-time watcher of the 2600 scene who makes things with AI. He is not an expert.

## What AI did not make

The fonts: Barlow by Jeremy Tribby, Rokkitt by Vernon Adams, and Courier Prime by Alan Dague-Greene for Quote-Unquote Apps. Python, Node, and the QR code standard.

## How the work is checked

- Michael checks the work by using it. He does not review the code line by line; the automated checks below do that job.
- `make test` compares the page's reading of eight simulated towns with the games they came from, year by year. It checks that part of a link is refused, and that saving, deleting and archives work.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/reports/issues) or send a pull request.

## The project history

Commits made with a model's help carry a co-author line. Treat the whole project as made with AI help.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
