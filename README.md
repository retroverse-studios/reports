# Game reports

The reports of RetroVerse Studios' Atari 2600 games, a page for each game. A game shows a QR code on the television. A phone opens it on that game's page, which draws how the game went. The player can name it, print it, and keep it there with their other plays of the same game.

**The pages:** https://reports.retroverse.studio/

**Status, 2026-12-30:** seven games have a page. The first is [*Lot & Block*](https://reports.retroverse.studio/lot-and-block/), with [fifteen towns played by a program](https://reports.retroverse.studio/lot-and-block/samples.html). The cartridge on the game's page makes the report's code, and then codes for the town itself, which the page shows as a book with a page for each block. A town in several parts gets a page of its districts, each with its own colour and count. A game can be 10, 25, 50 or 99 years, and in the long ones a column of the charts is two years or four. What a link holds, byte by byte, is in that repo: `grow-test/tools/report.py` and `city.py`.

[*Many Worlds*](https://reports.retroverse.studio/many-worlds/) has its page too, with [eight tales played by a program](https://reports.retroverse.studio/many-worlds/samples.html). Its cartridge draws the code when a run has ended and the joystick is pushed right. A link there is nine letters: the page has the cartridge's decks and rules, plays the run again from the player's answers, and tells it as a booklet. What the letters hold is in that repo's `tools/report.py`.

[*Phosphor Deep*](https://reports.retroverse.studio/phosphor-deep/) has its page, with [eight heroes played by a program](https://reports.retroverse.studio/phosphor-deep/samples.html). A dead hero gets a gravestone, every floor of the last dungeon as far as they had seen it, and the password to go back with. Its cartridge draws the code when the joystick is pushed right at the tombstone or the win, and on the map for a hero still on the road. What a link holds is in that repo's `tools/report.py`.

[*Please Go On*](https://reports.retroverse.studio/please-go-on/) has its page, with [eight cases closed by a program](https://reports.retroverse.studio/please-go-on/samples.html). A closed case opens as a file in the look of its year: how you asked, against the fewest questions the ending can take, the turning points, and what each witness said at them. Its cartridge draws the code when a case is closed and the joystick is pushed right on the report. What a link holds is in that repo's `tools/report.py`.

[*County Seat*](https://reports.retroverse.studio/county-seat/) has its page, with [eight games played by a program](https://reports.retroverse.studio/county-seat/samples.html). A game opens as the county paper: who was ahead month by month, who held the crossroads, the county at the turn and at the end, and the two towns side by side. A long game does not all fit in one code, so some detail is left out, and the report says what. Its cartridge draws the code when a game is over and QR CODE is chosen from the menu, and a conceded game has a report too. The eight games are also a book to learn from, [*Eight Counties*](https://county-seat.retroverse.studio/eight-counties.html). What a link holds is in that repo's `game/tools/report.py`.

[*Stake & Claim*](https://reports.retroverse.studio/stake-and-claim/) has its page, with [eight games played by a program](https://reports.retroverse.studio/stake-and-claim/samples.html). A link holds every move, and nothing is ever left out, so the page has a map that plays the game again turn by turn. Round it is a page of history: how the home fell or where the lead was won, both realms side by side, and what is worth another look. Its cartridge draws the code from the menu after a game. What a link holds is in that repo's `game-colour/tools/report.py`.

*Arcade*, the first game of *Keepers*, has [a page](https://reports.retroverse.studio/arcade/) with [eight arcades run by a program](https://reports.retroverse.studio/arcade/samples.html). The cartridge makes the code. A game opens as a trade paper for arcade owners: the takings against the bills month by month, how much of the crowd the machines could draw, and a ledger of what each machine cost and made, which the cartridge has never had the memory for. What a link holds is in the `keepers` repo's `games/01-arcade/tools/report.py`.

*Paddock*, the third game of *Keepers*, has [a page](https://reports.retroverse.studio/paddock/) with [eight parks kept by a program](https://reports.retroverse.studio/paddock/samples.html). The cartridge makes the code. A game opens as a county park's poster, and then the five pens one above the other with ten years along them: which animal stood in each, its fence, and when one got out. Below are the takings against the bills, what each animal brought in, and a day book in words. What a link holds is in the `keepers` repo, in `games/03-paddock/tools/report.py`.

*Junction*, the second game of *Keepers*, has [a page](https://reports.retroverse.studio/junction/) with [eight railways run by a program](https://reports.retroverse.studio/junction/samples.html). The cartridge makes the code. A game opens as a small railway company's report, with a map of the line under its name, and then the engine on each track season by season over the takings and the bills. Below are what was sold where and what the glut took, what each track earned and what its engine did with its time, the breakdowns and washouts, the till and the loan, and a logbook in words. What a link holds is in the `keepers` repo, in `games/02-junction/tools/report.py`.

*Airfield*, the sixth game of *Keepers*, has [a page](https://reports.retroverse.studio/airfield/) with [eight fields kept by a program](https://reports.retroverse.studio/airfield/samples.html). The cartridge makes the code. A game opens as the field from the air, with its name in white letters on the grass, and then what was built season by season over the takings and the bills. Below are the planes that landed and the ones that flew on, where the money came from and went, what each place, hangar, runway and the hand brought in, and a logbook in words. What a link holds is in the `keepers` repo, in `games/06-airfield/tools/report.py`.

*Points & Crossings* has [a page](https://reports.retroverse.studio/points-and-crossings/) with [simulated runs](https://reports.retroverse.studio/points-and-crossings/samples.html), which a program played on the cartridge itself. The cartridge makes the code after GAME OVER. A run opens as a strip of the places it went through, in the cartridge's own pictures, with a pin where each crash was, and then the coins of each place and what the numbers say.

*Long Haul* has [a page](https://reports.retroverse.studio/long-haul/) with [eight voyages flown by programs](https://reports.retroverse.studio/long-haul/samples.html). The cartridge keeps a ledger as the ship goes, and makes the code from the bridge, and when a voyage ends. A voyage opens as a navigator's chart with the route on it, which can be flown again stop by stop, and then the ship's books: what each good made after its cost, the jobs, the fuel, the repairs and the upgrades. The link has the seed of the galaxy, and the page works out the names of the worlds from it. What a link holds is in that repo's `rom/tools/report.py`.

*Wake Diver* has [a page](https://reports.retroverse.studio/wake-diver/) with [eight dives swum by programs](https://reports.retroverse.studio/wake-diver/samples.html). The cartridge writes down every turn as it is taken, and makes the code from the title's menu once you have come back from a dive, with the salvage or without it. A dive opens as a page of a diver's log book, and goes into the log by itself: the way swum on her two decks, which can be swum again turn by turn, what happened and when, what the air went on, and a salvage slip. A dive without the salvage gets a few lines for next time. Only the squares that were swum are drawn. What a link holds is in the `wake-diver` repo, in `tools/report.py`.

*Last Spur* has [a page](https://reports.retroverse.studio/last-spur/) with [five rides made by programs](https://reports.retroverse.studio/last-spur/samples.html). The cartridge notes the day of each thing done and keeps it with the saved game. Its code, from the Camp menu, opens as a Wanted poster to put your name on, a journal by day, and the map as far as you have ridden. The land is grown again from the seed, so the link does not carry it. A ride goes on the shelf by itself, and scanning again later in the same game brings it up to date.

*Last Lamp Down* has [a page](https://reports.retroverse.studio/last-lamp-down/) with [eight games played on the cartridge by programs](https://reports.retroverse.studio/last-lamp-down/samples.html). The cartridge keeps a ledger as you play, and its code comes after the last furnace, or at any time from the ledger in Wren's home. Press Down there and the code holds her survey: maps of the fifteen caverns, drawn only where she has walked. Every scan adds to one survey. It opens as a Lamplighter's Log: what stopped her, the save code to go on with, what is still down there, when each fire caught and what the smith sold on one line of time, each part of the shaft, where every cinder went, and what to try next time. If her survey is in the same browser, its maps are in the log too. The eight games are told in [*Eight Descents*](https://last-lamp-down.retroverse.studio/eight-descents.html).

*Roadside*, the fourth game of *Keepers*, has [a page](https://reports.retroverse.studio/roadside/) with [eight towns run by a program](https://reports.retroverse.studio/roadside/samples.html). The cartridge makes the code. A game opens as a large-letter postcard of the 1950s, with the town's name in the letters, and then the street lot by lot and when each building went up. Below are the takings against the bills, what each building and its hired hand earned, what became of every car that turned off, how busy the road was before and after the bypass, the till and the loan, and a logbook in words. What a link holds is in the `keepers` repo, in `games/04-roadside/tools/report.py`.

*Island*, the fifth game of *Keepers*, has [a page](https://reports.retroverse.studio/island/) with [eight islands governed by a program](https://reports.retroverse.studio/island/samples.html). The cartridge makes the code. A game opens as an engraved chart of the 1720s, with the thirty squares and what stood on each, and then a small map for each year. Below are the people, the food and the mood over ten years with the rate of tax under them, what was gathered and by whom, what the storms broke and the sea walls kept off, what each kind of building gave for what it cost, the Company's books, and a log in words. What a link holds is in the `keepers` repo, in `games/05-island/tools/report.py`.

*Pick & Mix* has [a page](https://reports.retroverse.studio/pick-and-mix/) with [eight parties the cartridge played by itself](https://reports.retroverse.studio/pick-and-mix/samples.html). A party opens as the winner's certificate, ready to print, with one for each of the others. Below it are the medals, where the points came from, and the special mentions. The cartridge makes the code: push right after CHAMPION, and right again. What a link holds is in that repo's `tools/report.py`.

## See it

```
make show     the site on this computer, at http://localhost:8137/
make samples  play the simulated towns again
make towns    make the book of the simulated towns, Ten Towns, for the game's own site
make worlds   fetch the decks of Many Worlds, when that game has a new edition of them
make tales    play the simulated tales of Many Worlds again
make deeps    fetch the rules of Phosphor Deep, when that game has a new edition of them
make heroes   play the simulated heroes of Phosphor Deep again
make books    fetch the books of Please Go On, when that game has a new edition of them
make cases    close the simulated cases of Please Go On again
make asking   work out what those cases can teach
make eightcases   make them a book for the game's own site
make study    play on from hundreds of moments in their lives, and thousands of whole adventures
make eight    make the book of the simulated heroes, Eight Heroes, for the game's own site
make lands    fetch the lands of County Seat, when that game has a new edition of them
make counties play the simulated games of County Seat again
make countystudy  work out what those games can teach
make rules    fetch the lands and rules of Stake & Claim, when that game has a new edition of them
make realms   play the simulated games of Stake & Claim again
make arcaderules  fetch the rules of Arcade, when that game has a new edition of them
make arcades  play the simulated games of Arcade again
make parkstudy  work out what the games of Paddock can teach, about ten minutes with PyPy (`make parkstudy PY=pypy3`)
make eightparks  make them a guide, in build/ to look at (`python3 -B tools/eightparks.py publish` puts it in keepers)
make arcadestudy  work out what the games of Arcade can teach, about half an hour
make eightarcades  make them a guide, in build/ to look at (`python3 -B tools/eightarcades.py publish` puts it in keepers)
make parkrules  fetch the rules and the animals of Paddock, when that game has a new edition of them
make parks    play the simulated games of Paddock again
make linerules  fetch the rules and the engines of Junction, when that game has a new edition of them
make lines    play the simulated games of Junction again
make linestudy  what one habit at a time is worth in Junction, about three minutes with PyPy (`make linestudy PY=pypy3`)
make linecourse  work out what the games of Junction can teach, about a quarter of an hour with PyPy (`make linecourse PY=pypy3`)
make eightlines  make them a guide, in build/ to look at (`python3 -B tools/eightlines.py publish` puts it in keepers)
make roadrules  fetch the rules and the buildings of Roadside, when that game has a new edition of them
make roads    play the simulated games of Roadside again
make roadstudy  what one habit at a time is worth in Roadside, about a quarter of an hour with PyPy (`make roadstudy PY=pypy3`)
make roadcourse  work out what the games of Roadside can teach, about an hour with PyPy (`make roadcourse PY=pypy3`)
make eighttowns  make them a guide, in build/ to look at (`python3 -B tools/eighttowns.py publish` puts it in keepers)
make islerules  fetch the rules and the buildings of Island, when that game has a new edition of them
make isles    play the simulated games of Island again
make islestudy  what one habit at a time is worth in Island, about a quarter of an hour with PyPy (`make islestudy PY=pypy3`)
make islecourse  work out what the games of Island can teach, about an hour with PyPy (`make islecourse PY=pypy3`)
make eightislands  make them a guide, in build/ to look at (`python3 -B tools/eightislands.py publish` puts it in keepers)
make fieldrules  fetch the rules and the planes of Airfield, when that game has a new edition of them
make fields   play the simulated games of Airfield again
make fieldstudy  work out what the games of Airfield can teach, about ten minutes with PyPy (`make fieldstudy PY=pypy3`)
make eightfields  make them a guide, in build/ to look at (`python3 -B tools/eightfields.py publish` puts it in keepers)
make eightcounties   make them a book, as a draft in build/
make realmstudy   work out what the games of Stake & Claim can teach
make eightrealms  make them a book, as a draft in build/
make partyrules  fetch the sweets, the games and the bags of Pick & Mix, when that game has a new edition of them
make parties  make up the parties of Pick & Mix again
make runrules  fetch the places of Points & Crossings, when that game has a new edition of them
make runs     play the simulated runs of Points & Crossings again, some minutes
make voyagerules  fetch the galaxy of Long Haul, when that game has a new edition of it
make diverules  fetch the wrecks of Wake Diver, when that game has a new edition of them
make dives    swim the simulated dives of Wake Diver again, ten seconds
make riderules  fetch the basin and the stories of Last Spur, when that game has a new edition of them
make rides    ride the simulated rides of Last Spur again, a second
make descents  the simulated descents of Last Lamp Down again, a second
make voyages  fly the simulated voyages of Long Haul again, five seconds with PyPy (`make voyages PY=pypy3`)
make pages    make the site's page of AI-USE.md again, with the studio's landing kit
make test     check the links and the history
```

`make show` needs only Python. The rest need the `lot-and-block`, `many-worlds`, `phosphor-deep`, `please-go-on`, `county-seat`, `stake-and-claim`, `long-haul`, `last-spur`, `lamp-down`, `wake-diver`, `points-and-crossings`, `pick-and-mix` and `keepers` repos beside this one, whose rules play the towns, the tales, the heroes, the cases, the counties, the realms, the arcades, the parks, the airfields, the railways, the roadside towns, the islands and the voyages, and `make test` needs Node as well.

## How it is put together

| File | What |
| --- | --- |
| `site/index.html` | The front door. The codes on the television open this short address, and the first letter after the `#` says which game's page to go on to |
| `site/lot-and-block/` | *Lot & Block*'s page: what its link holds, its charts, its words and its look. `land.js` draws the bare land from its number, `city.js` unpacks the town, and `book.js` makes the book |
| `site/many-worlds/` | *Many Worlds*' page. `link.js` has the game's rules, and `edition-1.js` its decks: the words, effects and pictures. A link says which edition it was played with, and an edition is never changed, so an old tale reads the same after the decks do |
| `site/phosphor-deep/` | *Phosphor Deep*'s page. `link.js` makes a floor from its seed as the cartridge does, and `edition-1.js` has the game's tables, its chart and its letters. The same rule holds: an edition is never changed |
| `site/please-go-on/` | *Please Go On*'s page. `link.js` has the game's conversation engine, and `edition-1.js` its four books, so every reply is worked out again from what the player said. The same rule holds: an edition is never changed |
| `site/county-seat/` | *County Seat*'s page. `link.js` reads the two towns and the boards, and `edition-1.js` has the game's 255 lands and its pictures. The same rule holds: an edition is never changed |
| `site/stake-and-claim/` | *Stake & Claim*'s page. `link.js` has the game's rules and plays the game again from its moves, and `edition-1.js` has the 32 lands, the prices and the pictures. The same rule holds: an edition is never changed |
| `site/arcade/` | *Arcade*'s page. `link.js` works out what each machine cost and how strongly it pulled, and `edition-1.js` has the machines, the crowd and the rents. The same rule holds: an edition is never changed |
| `site/paddock/` | *Paddock*'s page. `link.js` works out what stood in each pen in every season, what the park was worth and what each animal brought in. `edition-1.js` has the rules, and `animals.js` the animals as the cartridge draws them |
| `site/junction/` | *Junction*'s page. `link.js` works out what the line was worth, what each season cost and what each track earned. `edition-1.js` has the rules, and `engines.js` the engines as the cartridge draws them |
| `site/roadside/` | *Roadside*'s page. `link.js` works out what the town was worth, what each season cost and what each building and its hand made. `edition-1.js` has the rules, and `buildings.js` the six buildings as the cartridge draws them |
| `site/island/` | *Island*'s page. `link.js` works out what the island was worth, what each season cost and what was eaten. `edition-2.js` has the rules, `edition-1.js` the rules before the storms were mended, for links made with them, and `buildings.js` the six buildings and the rubble as the cartridge draws them |
| `site/airfield/` | *Airfield*'s page. `link.js` works out what stood on the field in every season, what it was worth and what each building brought in. `edition-1.js` has the rules, and `planes.js` the planes as the cartridge draws them |
| `site/long-haul/` | *Long Haul*'s page. `link.js` makes the galaxy's names again from the seed, `count.js` adds up the books, and `edition-1.js` has the syllables and the written worlds. The same rule holds: an edition never changes |
| `site/shell.js`, `site/shell.css`, `site/draw.js` | What every game's page shares: open, save, print, sort, archive |
| `site/history.js` | The saved games, in the browser's own storage. Each game has a list of its own |
| `tools/towns.py` | Makes [Ten Towns](https://lot-and-block.retroverse.studio/towns.html), a page and a PDF in the `lot-and-block` repo, from the same drawing code |
| `tools/worlds.py`, `tools/tales.py` | Fetch the decks of *Many Worlds*, and play its simulated tales |
| `tools/heroes.py` | Fetches the rules of *Phosphor Deep*, and plays its simulated heroes |
| `tools/cases.py` | Fetches the books of *Please Go On*, and closes its simulated cases |
| `tools/asking.py`, `tools/eightcases.py` | How far each case was from closed after every question, and which habits of asking help, by playing thousands more. Then [*Eight Cases*](https://please-go-on.retroverse.studio/eight-cases.html), the book about them, a page and a PDF in the `please-go-on` repo |
| `tools/counties.py` | Fetches the lands of *County Seat*, and plays its simulated games |
| `tools/county_study.py`, `tools/county_words.py`, `tools/eightcounties.py` | Each town's chance of winning through each simulated game, what one change would have done, and what each habit is worth, by playing thousands more. Then [*Eight Counties*](https://county-seat.retroverse.studio/eight-counties.html), the book about them, a page and a PDF in the `county-seat` repo |
| `tools/realm_study.py`, `tools/realm_words.py`, `tools/eightrealms.py` | The same for *Stake & Claim*, with the habits played against the cartridge's own rival too. Then [*Eight Realms*](https://stake-and-claim.retroverse.studio/eight-realms.html), the book about them, a page and a PDF in the `stake-and-claim` repo |
| `tools/realms.py` | Fetches the lands and rules of *Stake & Claim*, and plays its simulated games |
| `tools/arcades.py` | Fetches the rules of *Arcade*, and plays its simulated games |
| `tools/parks.py` | Fetches the rules and the animals of *Paddock*, and plays its simulated games |
| `tools/arcade_study.py`, `tools/arcade_words.py`, `tools/eightarcades.py` | The same for *Arcade*: how each simulated game was heading in every month, what one change would have done, and what 53 habits are worth. Then [*Eight Arcades*](https://keepers.retroverse.studio/arcade/eight-arcades.html), the strategy guide, a page and a PDF in the `keepers` repo |
| `tools/park_study.py`, `tools/park_words.py`, `tools/eightparks.py` | The same for *Paddock*, season by season, with 52 habits. It makes [*Eight Parks*](https://keepers.retroverse.studio/paddock/eight-parks.html), the strategy guide, a page and a PDF in the `keepers` repo |
| `site/wake-diver/` | *Wake Diver*'s dive log. `link.js` swims a dive again from its turns, `words.js` writes the log, `plan.js` draws the decks, and `edition-1.js` has the six wrecks. The same rule holds: an edition never changes |
| `site/last-spur/` | *Last Spur*'s ride journal. `link.js` reads a ride and grows the land from its seed, `words.js` writes the journal and the poster, and `edition-1.js` has the places and the stories' flags. The same rule holds: an edition never changes |
| `site/last-lamp-down/` | *Last Lamp Down*'s Lamplighter's Log. `link.js` reads a descent, `code.js` works out its save code, `words.js` writes the opening, the sums and the advice, and `edition-1.js` has the game's prices. `survey.js` reads, joins and draws the surveys, and `caverns-65.js` has the caverns, made by `tools/draw_maps.py` in the `lamp-down` repo. The same rule holds: an edition never changes |
| `site/points-and-crossings/` | *Points & Crossings*' page. `link.js` reads a run, `count.js` puts it into words, and `edition-1.js` has the places as the cartridge draws them. The same rule holds: an edition never changes |
| `site/pick-and-mix/` | *Pick & Mix*'s page. `link.js` reads a party and works out the places, `count.js` puts it into words, and `edition-1.js` has the sweets, the games and the bags. The same rule holds: an edition never changes |
| `tools/parties.py` | Fetches the sweets, the games and the bags of *Pick & Mix*, and makes up its parties |
| `tools/runs.py` | Fetches the places of *Points & Crossings*, has the game repo's `tools/runs.mjs` play the simulated runs, and makes their codes |
| `tools/dives.py` | Fetches the wrecks of *Wake Diver*, and swims its simulated dives |
| `tools/rides.py` | Fetches the places and flags of *Last Spur*, and rides its simulated rides |
| `tools/descents.py` | Makes simulated descents and surveys of *Last Lamp Down* from the game's prices, and keeps books to test the page with. Puts the eight games from the `lamp-down` repo's `book/descents.json` on the samples page |
| `tools/voyages.py` | Fetches the galaxy of *Long Haul*, and flies its simulated voyages |
| `tools/lines.py`, `tools/line_study.py` | *Junction*'s simulated games, and what 46 habits are worth, one at a time |
| `tools/line_course.py`, `tools/line_words.py`, `tools/eightlines.py` | How each of those games was heading in every season, what one change would have done, and the habits again. They make [*Eight Lines*](https://keepers.retroverse.studio/junction/eight-lines.html), the strategy guide, a page and a PDF in the `keepers` repo |
| `tools/roads.py`, `tools/road_study.py` | *Roadside*'s simulated games, and what 98 habits are worth, one at a time |
| `tools/road_course.py`, `tools/road_words.py`, `tools/eighttowns.py` | How each of those games was heading in every season, what one change would have done, and 60 of the habits again with the till the cartridge has. They make [*Eight Towns*](https://keepers.retroverse.studio/roadside/eight-towns.html), the strategy guide, a page and a PDF in the `keepers` repo |
| `tools/isles.py`, `tools/isle_study.py` | *Island*'s simulated games, and what 83 habits are worth, one at a time |
| `tools/isle_course.py`, `tools/isle_words.py`, `tools/eightislands.py` | How each of those games was heading in every season, what one change would have done, and 61 habits with the governor the study found to be best. They make [*Eight Islands*](https://keepers.retroverse.studio/island/eight-islands.html), the strategy guide, a page and a PDF in the `keepers` repo |
| `tools/field_study.py`, `tools/field_words.py`, `tools/eightfields.py` | The same for *Airfield*, with 55 habits. It makes [*Eight Fields*](https://keepers.retroverse.studio/airfield/eight-fields.html), the strategy guide, a page and a PDF in the `keepers` repo |
| `tools/study.py`, `tools/eight.py` | Find where each simulated hero was won or lost, and make [Eight Heroes](https://phosphor-deep.retroverse.studio/heroes.html), a page and a PDF in the `phosphor-deep` repo |
| `tools/simulate.py`, `tools/serve.py`, `tools/tiles.py` | The simulated towns, a small server to show the site, and the game's pictures for the page |

One short address for every cartridge leaves the most room in the code, and a fix to the shared part reaches every game.

**To add a game:** a folder in `site/` with an `index.html` like *Lot & Block*'s and a `game.js`, a line in the front door's list, and its letter there. `game.js` gives the page:

| Name | What |
| --- | --- |
| `id`, `name`, `yours` | The folder, the game's name, and what to call the saved ones, such as Your towns |
| `parse(code)` | The report, from the link's letters, or null if it is not a whole one |
| `key(report)` | The same for one game however often it is scanned, so it is saved once |
| `title(report)`, `line(report)` | What to call it with no name, and one line for the list |
| `draw(root, report, options)` | The report itself |
| `sorts`, `filters`, `bests` | How the saved ones are sorted and sifted, and the best of them |
| `resize` | What to do when the window changes width. It may be left out |
| `gather(code, scans, saved)` | For a game with more than one code: puts them together, and says what is still to scan. It may be left out |
| `book(report)` | Whether there is a book to print as well. It may be left out |

## Private

What a report says is in the part of the link after the `#`, which a browser does not send to a server. Saved games stay in the browser. The page sends nothing anywhere.

A link can be made up by hand, so a report is a keepsake and not proof of a score.

## "Open my report", beside a browser player

A page that plays a game does not need a phone to read its code. `button/` has a button that appears under the screen when a game is over. It takes the console's memory at that moment and lets a second, hidden console go on from there, press what a player would press, and make the code. The letters are read from the message the cartridge made, so there is no second packer to keep in step. *Lot & Block*, *Many Worlds*, *Phosphor Deep*, *Please Go On*, *County Seat*, *Stake & Claim* and *Wake Diver* use it. *Keepers* has its own, in its player.

`make button` builds it and copies it to those games, with a `report.json` for each that says where to look. The addresses move whenever a cartridge changes, so run it again when a new cartridge goes on a page. It needs `npm install` in `button/` once.

## Who made this, and how

This was made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts and how the work is checked.

## Licence

Code: MIT, in [`LICENSE`](LICENSE). Writing and pictures: CC BY-NC-SA 4.0, in [`LICENSE-DOCS`](LICENSE-DOCS). The fonts are under the SIL Open Font License, beside them in `site/fonts/`.
