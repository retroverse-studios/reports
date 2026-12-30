# How AI was used to make Game reports

Some people in the Atari 2600 scene would rather not use or support work made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the work goes on.

## What generative AI models did

- **Design.** Proposed one short address for all the games. Laid out the report and what a link holds.
- **The book.** Worked out how to pack a whole town into a code or two, and laid out the book: the cover, the survey map and a page for each block, with the lines that say what a block is like.
- **The tale.** Worked out how to send a whole run of *Many Worlds* in nine letters, and laid out its booklet: the cover, the four bars as charts, and each card with the answer given.
- **The gravestone.** Worked out how to send a *Phosphor Deep* hero in one code, and laid out the page: the stone, the floor they fell on, the road and the tally of what they killed. The words cut into the stone were written by a model.
- **The case file.** Worked out how to send a closed case of *Please Go On* in one code by keeping only the questions that changed something, how to tell which of them the case needed, and the five measures of its radar plot. Laid out the page in the look of each book's year.
- **The county paper.** Worked out how to send a game of *County Seat* in one code, and what to leave out when a long one does not fit. Laid out the page: the lead month by month, the board at the turn, the six measures of its radar plot, and the lines on what is worth another look.
- **The page of history.** Worked out how to send every move of a game of *Stake & Claim* in one code, and wrote the map that plays it again. Laid out the page: how the home fell or where the lead was won, the six measures of its radar plot, and the chances it points out.
- **The trade paper.** Worked out how to send a game of *Arcade* in one code, with every machine bought in it. Laid out the page: the takings against the bills, the crowd, what each machine made, the five measures of its radar plot, and the lines on what to look at again.
- **The study book of cases.** Wrote *Eight Cases*, and the programs that measure what it says: how many sentences each case was from closed after every question, and 5,000 more cases asked by habit alone.
- **The study book of counties.** Wrote *Eight Counties*, and the programs that measure what it says: each town's chance of winning every ten months, what one change would have done, and what each habit is worth.
- **The study book of realms.** Wrote *Eight Realms*, and the programs that measure what it says: red's chance of winning on every turn, what one change would have done, what each habit is worth, and which habits beat the computer. Michael looked at it before it was published.
- **The park's poster and day book.** Worked out how to send ten years of *Paddock* in one code: every animal bought, sold or lost, every fence and every escape. Laid out the page: the poster, the five pens season by season, the takings, what each animal brought in, and the lines on what to look at again.
- **The field from the air.** Worked out how to send ten years of *Airfield* in one code: everything built, the planes that landed and flew on, and exact sums of the money. Laid out the page: the field from the air, what was built over the takings, the planes year by year, what each building brought in, where it turned, and the lines on what to look at again.
- **The railway's report.** Worked out how to send ten years of *Junction* in one code: the engine on each track in every season, what was sold where, and exact sums of the money. Laid out the page: the map of the line, the engines over the takings, what each track earned, how long its engine stood, where it turned, and the lines on what to look at again.
- **The navigator's chart.** Worked out how to send a voyage of *Long Haul* in one code: the route, what was made at each stop, and what every good, job and cost came to. Laid out the page: the chart with the route on it, the ship's books, and the lines on what they say.
- **The strategy guide to Airfield.** Wrote *Eight Fields* and the programs that measure what it says: what each simulated field was heading for in every season, what one change would have done, and what 55 habits are worth.
- **The strategy guide to Arcade.** Wrote *Eight Arcades* and the programs that measure what it says: what each simulated arcade was heading for in every month, what one change would have done, and what 53 habits are worth.
- **The strategy guide to Paddock.** Wrote *Eight Parks* and the programs that measure what it says: what each simulated park was heading for in every season, what one change would have done, and what 52 habits are worth.
- **The heroes' book.** Planned and wrote *Eight Heroes*, and the study behind it: a program that plays on from moments in the simulated heroes' lives, to see where each was won or lost.
- **Code.** Wrote the page, the simulator and the small server. The saved list grew from the one in our *NUMERON for the Atari 2600*, which was also written with generative AI models.
- **Words.** Wrote the page's text and the lines that say how a town went. The page picks those lines by the report's numbers.
- **Look.** Chose the page's layout and colours. The building pictures are *Lot & Block*'s own, which a model drew as shapes in a script. The card pictures are *Many Worlds*' own, made the same way, and the paintings on its covers came from a generative image model on Michael's own machine. *County Seat*'s building pictures are the game's own too. *Phosphor Deep*'s letters and chart are the game's own, and the scene with the stone is drawn by a script a model wrote.
- **Tests.** Wrote the checks described below.

## What Michael Borck did

The idea of reports from the games is his: a certificate for a town, plots of its years, a radar plot, a printout, and the town as a book with a page for each block. So is the gravestone for *Phosphor Deep*. So is a history kept in each player's own browser, to sort, filter, print and archive. For *Please Go On* he asked for turning points and important questions, a score against the fewest questions needed, and the radar plot. For *County Seat* he saw that the game already kept its turning point, and wanted a report to analyse afterwards. He asked whether the simulated heroes could make a book for players to learn from, and that became *Eight Heroes*. He asked for the same from *County Seat*, as a book of tactics and strategy. For *Arcade* he had asked for a ledger of each machine while the game was being made, and its report has one. He asked for simulated towns first, and for a page of its own for each game.

He is a long-time watcher of the 2600 scene who makes things with AI. He is not an expert.

## What AI did not make

The fonts: Anton by Vernon Adams, Barlow by Jeremy Tribby, Rokkitt by Vernon Adams, Courier Prime by Alan Dague-Greene for Quote-Unquote Apps, Press Start 2P by CodeMan38, VT323 by Peter Hull, IM Fell English by Igino Marini, and Petit Formal Script by Pablo Impallari, Brenda Gallo and Rodrigo Fuenzalida. Python, Node, and the QR code standard.

## How the work is checked

- Michael checks the work by using it. He does not review the code line by line; the automated checks below do that job.
- `make test` compares the page's reading of fifteen simulated towns with the games they came from, year by year and lot by lot. The town's codes are given to it in different orders, and each time it must put the same town together. It checks that part of a link is refused, and that saving, deleting and archives work. For *Paddock* it reads 104 simulated games back, and holds the worth, the rank, the badges, each season's bills and each animal's part of the takings to the game's own. For *Airfield* it reads 104 more, and holds every sum of money, the worth, the rank, the planes of each year and each season's bills to the game's own. For *Junction* it reads 104 more, and holds the money, the worth, the rank, the engines of each season, what was sold where and each season's bills to the game's own. For *Many Worlds* it plays 3,608 simulated runs again from their links, and compares every card, bar and ending with the game's own rules. For *Phosphor Deep* it reads the links of 427 simulated heroes and compares every number, each floor letter by letter, and what had been seen of it, with the game the hero came from. For *Please Go On* it plays 1,625 simulated cases again and compares every reply at a turning point, letter for letter, and the words, facts, trust and ending with the game's own engine. For *County Seat* it reads the links of 248 simulated games and compares the people, the lots taken, the crossroads and halls, and every lot of both boards with the game they came from. For *Stake & Claim* it plays 248 simulated games again from their links and compares every square, what each player had seen, both stores and both report cards after each of 19,227 moves with the game's own rules. For *Arcade* it reads the links of 104 simulated games and compares the takings, the till, the loan and every machine with the game they came from, and the monthly bills the page works out with the ones the game charged. For *Long Haul* it compares 168 simulated voyages with the page's reading of them, the names of the worlds included, and checks that the books add up.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/reports/issues) or send a pull request.

## The project history

Commits made with a model's help carry a co-author line. Treat the whole project as made with AI help.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
