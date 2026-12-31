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

## 2026-12-28: the town as a book

**The question.** Michael scanned the cartridge's own code: "It scanned, put it on the web page and update the manual. Then let's start on the book." The book is his idea: the town printed, with a page for each block, because the survey map alone is only a dot a lot.

**Packing the town.** The page draws the bare land itself from its number, so only what was built is sent. 78 towns were played to measure it: some by the tidy simulated players, and some by a new one that lets its streets turn and branch, more as a person might. A town came to 42 to 150 bytes, and the middle one to 81. A code has room for 90, so most towns need one code after the report's, and a sprawling one two. The plan had guessed up to three. The sums are small enough for the Atari's own processor.

**Left out to save room.** Woods that were cleared and then left bare come back as woods in the book.

**Built.** A cover, the survey map in colour, and a page for each block: the block large, in the game's own pictures, a list of what stands there, and which services reach it. The codes can be scanned in any order, and the page says which is missing. It prints one block to a page on A4 and on US Letter; the first printouts ran over on to extra sheets.

**Next.** Michael to say what he thinks of the book. Then the cartridge makes the town's codes.

**His answer.** The book is meant to be of the player's own town, and he had not seen that it is: the page showed only the simulated ones. He asked for those as one book with chapters, to study and to download from the game's page. Made the same morning as [Ten Towns](https://lot-and-block.retroverse.studio/towns.html), 70 pages, by the same drawing code. Each chapter says how the town was played and what to look for, and those claims were checked against the towns: in the one that mixed everything, 21 of the 22 cottages stand beside a works or a power station.

**The cartridge sends the town.** The same day the cartridge learned to pack its own town, and the player's book is real: scan the report's code, then the one or two after it. The page needed only new words, since the simulated towns had tested the rest.

**Districts.** Michael imagined a middle with roads out to country towns, and asked whether the parts could be told apart. The game has one purse and one count, so the page works the parts out from the map: lots that touch, or are no more than two apart, are one district, and a road makes two of them one. The rule is his: a road is what joins them. An eleventh simulated town, a city with country towns round it, was made to look at. Of forty games played that way 29 went bankrupt, most with only the middle built, so that says more about the program that played than about the idea. Five colours were picked by a program that checks them for colour-blind readers, and every district has its number on the map too.

**Games of 10, 25, 50 and 99 years.** Michael asked for short and long games of *Lot & Block*, and chose the lengths. The code has room for 25 columns, so a column of the charts is two years in a game of 50 and four in one of 99. The page says so, and its story of the town talks of stretches of years and not of years. Two spare bits in the report hold the length. They were 0 in every report made before, and 0 means 25 years, so the old links read as they did: the first eleven simulated towns came out with the same letters. Four more towns were played to look at, one of each new length and one that went bankrupt on the way to year 99.

**Many Worlds.** Michael: "Let's start on the Many Worlds report page." It went the same way as *Lot & Block*: the page first, with simulated runs, and the cartridge after.

A run is decided by the world, its tale (a number from 0 to 255), the difficulty and the answers, so those are all the link carries: six bytes, nine letters. The page has the decks and the rules and plays the run again. The code is 29 squares across, where *Lot & Block*'s is 45.

The catch is that a changed deck would tell an old link another way. So a link also says which edition of the decks it was played with. The page keeps every edition, and a release of the game stops if its decks have changed and the edition has not.

The plan had left open whether to show the answers not taken. The page shows both answers, since the player saw both on the television, but not what the other one would have done. A button shows that, with a word that it gives some of the world away.

The test plays 3,608 runs again and finds every card, bar and ending as the game's own rules have them. Among them are all 66 endings and all 145 cards.

**His answer, and the cartridge.** Michael: "Reports look good. Yes, start on the cartridge making the code." Build 0.5 of *Many Worlds* does it the same day. It keeps the answers in two bytes, and pushing right at an ending draws the code. The code was small enough to be drawn as the Fortune Machines draw theirs, with squares as big as the screen allows, so the way of making it came from *HEXON*. The test plays two runs of each world and compares the code at each ending with the one this repo's tool makes, square for square.

**He tried it.** "That works. I am impressed that the big squares QR code had enough data." It has enough because the code does not carry the tale, only the nine letters needed to play it again. Published the same day.

**Phosphor Deep.** Michael: "Let's do Phosphor Deep." He had just finished the game's colours. The plan had said a gravestone, with how deep and what killed you. The page came first again, with simulated heroes, and the cartridge will follow.

A dungeon is drawn from seeds, so a link can carry the seeds, and the page makes the floors again as the cartridge does. So the page can show the floor where the hero fell, only as far as they had seen it. A button shows the rest: the potion in the next room, and what was asleep there. The six dungeons on the road never change, so the button warns about those. The Phosphor Deep is new every time, so its floors are drawn as a keepsake, since nobody will walk them again.

The link is 48 to 96 letters, too many for the big squares, so this one uses the fine code of *Lot & Block*. A password holds the hero but not the adventure, so a report after CONTINUE says "since your last password".

A program had to play whole adventures to have something to show. The first one walked into the same sleeping zombie every time. It learned to leave rooms alone when what sleeps there would likely kill it. Then the rested heroes never died on the way back up, so some of them now hurry home, and those make the sadder stones.

The test reads 424 links and draws 2,101 floors, letter for letter as the game makes them.

**His answer, and the cartridge.** Michael: "Overall looks great." He also asked whether the simulated heroes could make a book for players to learn from. That comes after the cartridge. Prototype 11 of *Phosphor Deep* makes the code itself. It writes a log in a spare bank of memory as the game goes, and works out the rest when the joystick is pushed right at the tombstone. A test plays seven adventures on the cartridge beside the rules and compares each code square for square.

Playing them side by side found two mistakes. The simulated heroes rested on the stairs, where the real game's button would have taken them down, so they were played again. And the page refused a report opened straight after CONTINUE, because no floor had been walked yet. It now says "You have only just come back".

**The whole way.** Michael: "Okay so we only see the final level where we die, is that correct, is it possible to see the entire path or too hard/too much data". Every step would be too much: an adventure is 240 to 2,700 turns, and a code has room for about 95 bytes. But the cartridge keeps every floor of a dungeon until the next one, with what was seen of it. So the link now says, for each floor, which rooms and corridors had been seen. "Yes, add the earlier floors before we publish I think that will make for more interesting report."

Nine floors of the Deep do not fit, so there the link has only every other tile of a corridor, and the page fills in the ones between. In the test that is wrong for 3 tiles of 3,501. The page now draws the way down, floor by floor, and says what was left behind in rooms nobody looked into. A hero home with a shard gets the floors too.

**Published.** Michael scanned the code and it is live: "It scanned, publish it and start on the book".

**Eight Heroes.** The book for players to learn from, a chapter for each simulated hero. The claim in each chapter, that something would have saved them, had to be measured. So a program plays each life again exactly as it was, stops at moments in the last dungeon, and plays on from each one 200 times with new dice: once as that hero played, and once as a careful one. The words in the book take their numbers from those files.

Two of the eight turned out to be lost before their first step. One went into the Deep with four shards. One had left the sword and armour behind in the first dungeon. Neither came out once in 9,000 tries.

The best thing in the book came from a number that looked wrong. In the Sunken Well a hero with both the sword and the armour did worse than one with only the sword. The better hero dared to wake a zombie, walked up to it, and so took the first blow every time. Standing still and letting it come takes that dungeon from 74% to 98%, and a whole adventure from 38% to 69%. The program had to learn the rest of it too: a monster can stop on the slant by a doorway, and then you step back into the corridor. The game's manual now says so.

One lesson came out smaller than expected. Hurrying home killed two of the eight, but over a thousand adventures it costs a careful hero almost nothing. The book says that as well.

**Published.** Michael asked whether it should have a title page, contents and an introduction with its purpose. It should, and it has them now. Live the same day.

## Please Go On: the case file, 28 December 2026

*Last Spur* waits until the changes to that game are finished, so *Please Go On* is next. Michael asked what a turning point is in that game, and which questions are the important ones. The engine can answer both. A turning point is a question after which something is different: a new word, more or less trust, something admitted. An important one is a question the case could not have closed without, and the page finds those by playing the case again with each one left out.

That also settled the size. A whole conversation is far too long for a code. The questions that change nothing can go, and the page still works out every reply that mattered, letter for letter.

He then asked for a score against the fewest questions needed, for charts and a radar plot, and for a short report in the game with the code for the long one. The game's solver gave the fewest as 9 or 10. A simulated player did it in 8, by putting two jobs in one question: a word that calms a witness beside the word they are being asked about. The solver never tried that. It does now, and the fewest is 8 or 9.

**The cartridge.** "Yes, start on the cartridge making the code. And like other game, turn the 'examples' in to a study reference book (HTML and PDF)". The cartridge now keeps the turning points as a case goes. When the case ends, fire shows a short report, and right draws the code. The tests play twelve cases on the cartridge and on the model, and the two codes must match square for square.

**Eight Cases.** The book needed one number that nothing had: after each question, how many more would close the case. There are few enough states to work it out for all of them, 23,712 in the largest book. Drawn as a line, it shows where a case stood still. In the longest one, a word learned at question 67 was the answer, and the man who needed to hear it was not told until question 136.

A program that understands nothing then asked 5,000 cases by habit alone. Taking each new word to all four witnesses helps a little, and so does a kind word. The two together get most cases of three books to one sentence from closed in 100 questions. The fourth book, *The Dark Light*, needs two words said together, and habit alone never gets there.

**It scanned.** On 29 December Michael read the cartridge's code from a picture of its screen with a phone, and the case file opened. The cartridge, its manual and a section on the game's page went live the same day. A program also played a whole case in the page's own player, and the code read from there too.

***Eight Cases* is out.** Michael said to publish it, and it went on the game's page the same day.

## County Seat: the county paper, 29 December 2026

Michael asked which other games might gain from a report, "not trying to add just because we can, but one that might benifit from having a report to analyse at the end". He thought of *County Seat* himself, because its cartridge already replays the turning point. The model agreed, and put *Stake & Claim* after it. *Wake Diver* and *Last Spur* are to be keepsakes only, and *Pick & Mix* a certificate for the winner.

**What did not fit.** The first way of packing a game came to 202 letters on average, and a code has room for 183 after the first. People now go in twos, and the lots taken every ten months. Average money was dropped. If a game is still too long, parts are left out in a fixed order: first the sizes of buildings, then what stood on each lot at the turn, then every other count of people. In 240 simulated games, 139 fitted whole and none lost the board at the turn. The page says what was left out.

**A mistake the test found.** The link's last letter is a check. The first way of working it out missed some wrong letters, those an even number of places along. Another way catches any one wrong letter, and the test now changes a letter in every link.

**A mistake seen on the page.** One simulated game was won in the last month. The headline gave the winner three crossroads and the table gave two, because the page took a crossroads that changed hands in the final month as not yet held. It is right now, and tested.

**What a long game leaves out.** Michael is happy for a long game to lose detail "so long as that is mentioned somewhere". The page said so for the buildings but not for the rarer cases. Now the front page of a report lists whatever was left out, and the test checks that it does.

**Eight Counties.** Michael asked for the eight games as "a tactical and strategic study reference". The question for each chapter is when the game was really won. A program goes back to every tenth month and lets the same two players finish it 100 times. In all eight the game was as good as won before the lead changed for the last time, in one of them 115 months before.

Some first guesses were wrong, and measuring showed it:

- In the first game blue had shut itself out of an empty corner with two shops. That looked like the reason it lost. Opened up, it still won only 2 games in 100. The reason was yellow's open land: with water there instead, yellow went from winning every time to never.
- Turning idle shops and works into houses looked like a good habit. Done all game it won 30 games in 100. Left to the last ten months it won 61, one of the best habits tried.
- The poor player with $99 looked as if it should have bought works. That hardly helped. A quicker hand did.

The strongest result is one the manual gives a single paragraph: a player who never rallies wins 18 in 100. The book checks each claim against the games when it is built, and that stopped four loose sentences.

**Published.** "Yes happy with book and report page." *Eight Counties* went on the game's page the same day. The cartridge's code came next.

**The County Seat cartridge makes the code.** It comes after the turn's page and before the game shown again, one more press of fire. Still 32K. Two slices of code came from *Please Go On*. The packing is new, because here a report can be too long: the console writes it, counts the letters, and begins again with more left out until it fits. It takes about five seconds.

Three mistakes, all found by comparing with the Python version: a letter's number over 128 taken for a negative one, squares written to the wrong bank of RAM, and a piece of work that could run past its time. Five whole games and 60 made-up endings then agreed in every square. A code drawn by a second emulator was read by a QR reader and opened the right game here.

**Giving up.** Michael found that a game he could not win had no way out that kept the report, and those are the games most worth a look. A player can now concede: hold fire and pull down for a second, and the cartridge stops and asks, his idea, so it is never by accident. The report says who conceded. That is two bits more, so its links are edition 2, and links from before open as they did. After a game there is now a menu for the card, the turn, the replay and the code, also his idea, in place of one screen after another.

**Tried and published.** Michael scanned a code with his phone and it opened the report. The ROM went on the game's page the same day. The manual says how to get the report, how to concede, and that a long game loses detail.

**Stake & Claim, every move.** The same way again: the page first, with simulated games, and the cartridge after. The idea on the list was "the same as County Seat, and a page of history".

*County Seat* runs in real time, so its report is samples. *Stake & Claim* takes turns, one action each and 40 at most, and that changes what a code can hold. A turn is what was done and to which square: 241 choices, so one byte. A look round is six bits more. The worry was the longest game. No square beside one looked at can be looked at again, so on 48 squares there is room for only 12 looks each, and the longest game there could ever be is 176 letters of the 183 there is room for. So nothing is left out, and the page plays the game again.

That gave a map to step through or let run, with a choice of the whole land or what each side had seen at the time. The words come from the rules, not from guesses. In one simulated game the rival came to stand beside the home on turn 17 and took it on turn 18. The page says that in between there was an answer: the square could have been taken back for 12 gold, there were 48, and the turn went on a claim at the other end of the land. In another, the losing player could have taken the rival's home eleven turns before losing their own.

**A fault it found in the cartridge.** The cartridge's report card says NEVER IDLE to a player who ended three turns with nothing done and the store to pay for something. It does not ask whether there was anything to do. In 248 simulated games it gave that tip 125 times, and 42 of those players had fewer than three turns they could have used. The page's own notes ask. The cartridge's card should too.

**"That looks great."** Michael's word on the page, and with it two requests: the eight games as a book of tactics and strategy, and the cartridge to make the code.

**The cartridge.** *Stake & Claim* had half its 32K empty, so nothing had to grow but the fixed part, which had 15 bytes left. Six copies of one ending became one, and that paid for the rest. The console keeps two bytes for each turn, what was looked at and what was done, and the report is those bytes and nothing worked out. The code's screen, the message and the correction came over from *County Seat*. After a game there is the same menu: report card, QR code, new game.

The NEVER IDLE fault is put right in the same build. When a turn ends with nothing done, the rules are asked whether anything could have been, a few squares a frame. The page uses the same rule.

Twelve whole games and 36 that nobody would play agreed with the Python in every letter and square. One test kept failing on every second game, and that was a real fault: RESET did nothing on the menu, nor had it ever on the settings page. It goes to the title now.

**The book: *Eight Realms*.** The same method as *Eight Counties*: finish each game hundreds of times from every turn, then change one thing. *Stake & Claim* plays fast in Python, so there could be more of everything. What it turned up:

- The page's advice on the first game was wrong. It said there was an answer, to take a square back for 12 gold. Tried 200 times, it never once saved the game. The page now says there was something to try. What did win, every time, was to walk to the other home first.
- In the game settled by the stores, the losing side built a mine with its last move. There were 59 things it could have done. The 48 that built something lost, and the 11 others, doing nothing among them, won.
- One fort on the square across the corner from a home guards both squares beside it. In one lost game it took red from 0 chances in 100 to 95.
- Forts all along the border are the worst habit of all, at 9 wins in 100. Mines before farms is the best single one, at 62.
- In a one-player game the second player is the cartridge's own rival, so telling it to play in another style did nothing at all. The first results for blue that said "no change" were that mistake.

The check that holds the words to the games stopped the book twice, over an income and a count of empty squares.

**"Happy, please publish."** Michael's word, 30 December. The book and the cartridge went on the game's page, with the how-to-play page and the manual to match.

A picture of the code's screen, taken for that page, showed a fault the tests had passed. The two lines of words under the code were garbled: half the letters were drawn on top of the other half. This game's own pictures do not use the kit's text, so nothing had set it to the steady picture that *County Seat* has. The tests had compared the words in memory and the code on the screen, and never the words on the screen. One setting mended it, and `make shot` now reads the words back from the picture.

## 2026-12-30: Arcade, the first of Keepers

"Let's start on the Keepers series." Michael had put Arcade first, and a page with simulated games comes before any change to a cartridge.

**What to send.** The game runs in real time for 36 months, so it cannot be sent move by move. Michael had asked for a ledger of each machine on 12 December, what it cost and what it earned, and the cartridge had 2 bytes of memory spare for the 54 it wanted. So the ledger is the middle of the report. A code has room for every machine of a usual game, about 20, with each month's takings and the till and the loan every three months. What a machine cost, its pull and its power are worked out by the page from the rules.

**Two sizes guessed wrong.** Three bits seemed plenty for repairs, and a busy machine is repaired 50 times and more. A machine at 50c can take $12,000, twice what the link first allowed, and a good player's till also ran over. The test found the last one.

**What the ledger showed.** In seven of the eight simulated arcades the best machine was the cheapest, the Silverball: $500, and about $5,000 taken. So a player was made to buy nothing else. It stayed open in 48 games of 48, and on hard its middle game was worth $8,715, an ARCADE KING. The player who buys the machine with the most pull stayed open in 33 of the 48. New machines are what the game is meant to be about, so the numbers need another look. Making the Silverball dearer or quicker to fade is no cure by itself: every other plan leans on it too, and they all did worse. Nothing in the rules has been changed.

**The retune, the same day.** Michael said to retune *Arcade* first. Machines and rent now cost less, and only a machine's pull above 3 brings children in ([the numbers](https://github.com/retroverse-studios/keepers/blob/main/games/01-arcade/docs/02-balance.md)). He remembered the Keepers games as balanced already, and they had been, but by a handful of code players who all shopped sensibly. Nobody had tried to beat the rules on purpose. He had the new version put on the game's page, and asked for the other five to be searched in the same way.

Edition 1 of *Arcade*'s rules was written again to match. That is allowed only because no cartridge had made a code yet. The eight arcades were played again too, each in its own style: keeping up with the hits, too much too soon, nothing but Silverballs, buying into the crash, selling at the top, and so on. The Silverball arcade now closes in its last month.

**The guide: *Eight Arcades*, a draft.** Michael liked the report and asked for the strategy guide. It uses the method of the other books: finish each game from every month, change one thing at a time, then change one habit at a time over whole games. Two pieces of our own advice turned out to be wrong.

- The manual said to sell a machine after three repairs. A player who does that closes in 98 games of 100 or more, on every level. A busy machine is repaired dozens of times, and a repair costs $30. The manual and the report's page now say to go on repairing.
- The best single habit is to sell a machine when its pull drops to 3. On normal it takes the middle game from $5,355 to $7,430.

An arcade is worth most at the end of April 1983, on all three levels.

**The cartridge makes the code.** *Arcade* was a Superchip cartridge with two bytes to spare, and the report needs about a thousand. It is now type 3E, like *Lot & Block* and the others. Nearly all of its code moved over as it was, cut into slices of 2K, and the check against the Python rules held it to the same games tick by tick.

- **A crash, found by playing whole games.** Selling a machine was one call too deep, and the stack ran into the pointer used to write the ledger. It took more than a year of game time to show up. The check now watches the stack all the time the shop is open.
- **A hole in the format, found by made-up games.** With 96 machines the link could need to say that 71 were only counted, and it had room for 63. It now notes 88 machines at most.
- **A false alarm.** A whole game failed at one tick out of 32,000. The cartridge was right. The emulator ends its frame a little before the console does, and the check was reading too soon.

Michael scanned it and the report opened. The cartridge, the manual and *Eight Arcades* went on the game's page the same day. The code's screen and the code maker are in `keepers/shared/qr`, for the other five Keepers games.

## 2026-12-30: Paddock

**The next Keepers game.** Michael played the test cartridges of *Paddock* and *Airfield* and was happy with both, so they went on their pages, and the reports went on to *Paddock*.

**What to send.** A park has few animals and a long story, so the code carries the story: each pen built, each animal bought, sold or lost, each better fence, and each escape with what the player did, how long the animal was out and who was hurt. With the takings of forty seasons, a look at the books each year, and how often animals were hungry and fences weak, a careful game of ten years takes about 175 of the 184 letters. In 117 simulated games, only parks with a great many escapes lost their first years.

**How it looks.** *Arcade* was a trade paper. This one is a county park's poster of the 1930s, with the animals as the cartridge draws them. Under it are the five pens one above the other, as on the television, with the seasons along them.

**What the page works out.** The code does not say what each animal brought in. The page shares each season's takings out by the animals' draws, and is out by 2% in the middle case. Its first sum for the feed was out by a third, because players feed at different times. The code has all the other money in it, so what is left over must be feed, mending and the vet, and the page now uses that. The middle case is out by 16%, and the page says these two columns are near and not exact.

**The guide: *Eight Parks*, a draft.** Michael liked the report and asked for the guide. The method is that of *Eight Arcades*, by the season. The study plays more than 50,000 games, some from the start and some from part of the way through. With PyPy that takes minutes, not hours. It found three pieces of our own advice that were wrong.

- The manual said to feed an animal on the way past, as soon as it will eat. A feed costs the same whether the animal is a little hungry or very hungry, so that keeper pays for three feeds where one would do. On normal it takes the middle game from $87,605 to $21,420. The time to feed is a little before the animal turns grey.
- It said to mend every fence while you are out there. A mend costs the same too. Two rails is the time.
- It said to sell the stegosaur to make room for the tyrannosaur. The triceratops is the one to sell. It draws a little less, and it costs more to feed and to look after. On hard that takes the middle game from $45,930 to $64,655.

The biggest mistake in the book is not one that any of the eight parks made: a ticket one dollar over the fair price closes every park, on every level.

## 2026-12-30: Airfield, the sixth of Keepers

The same steps as *Paddock*: a page with simulated games first, for Michael to look at, before any change to the cartridge.

**What a link holds.** Everything built and when, the seasons a hand worked, each season's takings, and each year's planes: landed, left without what they came for, and flown on for want of a place or because of the grass. The sums for the whole game are exact, so the page can say to the dollar where the money came from and went. The interest is not sent. It is what is left when everything else is known, and it came out right in all 104 test games. A whole game of forty seasons is about 180 letters of the 184 there are.

**What a parking place is worth.** A plane parks at the first free place from the left, so what the sixth place took is money that would have flown on without it. The page shows that for each place and each hangar.

**A fault the test caught.** The game's players built through a side door that the notes did not see, so the first links said nothing was built. The check that read them back agreed with itself, because both sides were wrong in the same way. The page's test did not agree. Both now compare what was built with what stands on the field at the end.

**The advice was tested before it was written.** Forty or sixty games on each level, one habit changed at a time. On normal, with six places, a tank, a paved runway and two hangars, the middle game was worth $46,170. The differences:

| Changed | Easy | Normal | Hard |
| --- | --- | --- | --- |
| No hand | -$49,085 | -$41,165 | -$30,575 |
| Only the first small tank | -$51,740 | closed in 23 of 40 | closed in 33 of 40 |
| Never makes the runway longer | -$29,465 | -$23,025 | -$14,815 |
| Four places and no more | -$22,690 | -$19,025 | -$17,045 |
| Never paves | -$11,695 | -$9,190 | -$4,850 |
| A hangar over all six places | -$5,240 | -$8,165 | -$9,720 |
| Orders parts only when there are none | -$8,000 | -$5,080 | -$5,895 |
| Stops building at the start of 1950 | -$3,825 | -$5,365 | -$5,220 |
| Keeps the hand in winter | -$5,235 | -$4,720 | -$3,570 |
| Orders fuel at half a tank, not three-quarters | -$3,590 | -$4,580 | -$2,675 |
| Takes no new loan | -$3,740 | -$4,825 | -$3,405 |

So the page does not repeat every tip in the manual.

**The guide: *Eight Fields*, a draft.** Michael said the report looks great and asked for the guide. The method is that of *Eight Parks*, over more than 25,000 games. What it found:

- A field that is finished by the end of 1950 makes nearly two thirds of its money in the lean years. A park does not: it stands still.
- The game closed by its loan was closed by its till. Borrowing nearly all the bank will lend and keeping a season's bills in hand, 99 games in 100 stay open. Without the bills in hand, 1 does.
- Without a hand it is the grass that loses the field, not the fuel.

Five of the manual's tips were changed to agree: when to order fuel, letting the hand go every autumn, how many hangars, when to have finished building, and paving on hard. One of our first comparisons was unfair: in the field that built its runway first, the changed game also paved it. Both are measured now, and the guide gives the fair one.

## 2026-12-30: Junction, the second of Keepers

The same steps again: a page with simulated games first, for Michael to look at, before any change to the cartridge.

**What a link holds.** The engine on each track at the end of every season, each season's takings, what each good brought in at each place, and for each track the trips, the weeks its engine stood at the platform and the weeks it stood out on the line. The sums for the whole game are exact, and the interest is what is left when all the rest is known. It came out right in all 104 test games. A full game is about 180 letters of the 184 there are, and a busy one is sent with the books of every second year.

**What a track earned.** A wagon of coal for the port is pulled by the mine's train and then by the port's. The page puts half its price to each.

**Two faults the tests caught.** The notes counted the engines bought under a name the referee in the players' program used as well, so each was counted twice. The page then did the same with the engines sold.

**The advice was tested before it was written.** A hundred games on each level, one habit changed at a time, by `tools/line_study.py`. The good player's middle line was worth $74,800 on easy, $52,240 on normal and $33,370 on hard, where 5 in 100 closed. The differences:

| Changed | Easy | Normal | Hard |
| --- | --- | --- | --- |
| One track | -$50,010 | -$37,190 | -$20,300 |
| Two tracks | -$45,850 | -$34,740 | -$19,920 |
| Everything sold in the town | -$51,790 | closed in 87 of 100 | closed in all |
| Coal split between the farm and the port | -$21,530 | -$23,230 | -$21,040 |
| Tank engines first | -$24,430 | -$48,310 | closed in all |
| Stands still for a third of the time, not an eighth | -$6,630 | -$14,460 | -$23,270 |
| Never services | -$12,760 | -$15,500 | -$22,100 |
| Never repays the loan | -$8,790 | -$7,180 | closed in 94 of 100 |
| No Heavy engine | -$15,810 | -$12,050 | -$4,310 |
| A Heavy to the mine too | -$4,150 | -$5,710 | -$4,210 |
| Loads whatever sells best that day | -$6,300 | -$9,180 | -$9,150 |
| Summer mail to the farm and the forest | +$6,330 | +$5,840 | +$7,620 |
| Grain kept back in autumn | +$5,310 | +$4,310 | +$4,370 |

Borrowing to the bank's limit closed every line, on every level. The good player never owed more than about $8,000, and that opened all four tracks on every level.

Three of the manual's tips do not hold as they are written:

- It says to turn every train that is in before walking out to a washout. Done from the platforms it makes no difference. Walking back to do it loses $680, $1,390 and $4,010. The nearest job first is the rule.
- It says to repay before buying in the slump. On normal that loses $2,850. On easy and hard it makes little difference.
- It says 1894 is the worst time to buy a Heavy. On easy and normal, buying nothing until 1895 loses $3,020 and $2,160. On hard it gains $2,970, so there the tip is right.

**The guide: *Eight Lines*, a draft.** Michael said the reports look great, and the guide was made the same way as *Eight Fields*. The study plays the habits again, five more of them, 100 games of each on each level, and finishes the eight games from every season. What it found:

- The line that closed had $5,810 in the till one season before the slump. It never paid any of the loan back. Paying it back from the spring of 1893 is enough: 97 games in 100 are then still running, where 2 were.
- The rule for the loan is the same on every level: stay $2,000 under the bank's limit. At $1,000 under it on hard, 49 in 100 close.
- Money kept in the till is worse than money paid off the loan. Keeping $2,000 back costs $9,920 on normal.
- Building with tank engines is settled in the first year. Changing to Goods engines from 1891 hardly helps, because the loan is used up.
- An engine serviced when it is under 60 never broke down, in 300 games.

Two things in the study were wrong at first. One change to the first line altered three habits at once, and so looked worse than it was. And the slow player was said to stand about for a tenth of the time. That was the chance of a rest, and measured on the clock it is a third of the time, where the good player rests for an eighth. The table above now says so.

## 2026-12-30: Paddock makes its own code

The cartridge moved to type 3E for the memory, and ends with REPORT CODE and PLAY AGAIN, as Arcade does. Michael scanned the code and the report opened. The cartridge and *Eight Parks* went on the game's page, and Paddock joined the list on the front page here. A whole ten-year game, played on the cartridge by a program, gave the 174 letters `report.py` said it should.

## 2026-12-30: Long Haul's voyages

Michael asked for suggestions for *Long Haul*, and a voyage report was the last of seven; he said to do them all. The report shows the route and where the profit came from.

The cartridge had kept neither, so it now has a ledger in spare memory: a stop for every quadrant, with what was made there, and eleven accounts. Nothing in it is told what a thing cost. It looks at the credits, sees that they changed, and is told only what for.

A long voyage does not fit in one code. Quadrants that were only passed through are left out first, and then the stops that made least, and the page says how many are missing and draws those lines dashed. The accounts are always of the whole voyage. Of a hundred voyages that finished the story, 58 lost nothing but quadrants passed through, or nothing at all.

The names are not in the link. The page makes the galaxy again from its seed, by the same shift register the cartridge has. The captains that fly the simulated voyages are careful and never lost a ship, so two careless ones were written: one that fights every raider and never mends the hull, and one that forgets the fuel.

The page went live the same day, with the cartridge that makes the code.

## 2026-12-30: Roadside, the fourth of Keepers

The same steps: a page with simulated games first, for Michael to look at, before any change to the cartridge.

**What a link holds.** Every building there was: its kind, the season it went up, the season it came down if it did, the cars it served, how many were on a second stop, how many gave up waiting, and the seasons its hand was paid for. Then the billboards, the exit sign, the takings of each season, and the till, the loan and the town's name as each year ended. The sums for the whole game are exact, and the interest is what is left when all the rest is known. A full street over ten years is about 180 letters of the 184 there are, with nothing left out. A town that is built and pulled down over and over leaves more out, in three steps, and the page says so.

**The notes are kept apart.** In Airfield the players built through a door the notes did not watch, and in Junction a name in the notes was also a name in the players' referee. Here the notes are one object of their own, and the test holds the street the notes add up to against what stands on the game's own lots. The model has one new hook, for a car that gives up. Games played with it and without it are the same.

**The look.** A large-letter postcard, with the town's name in the letters and its own buildings along the bottom. A new font, Pacifico, does the script.

**The advice was tested before it was written.** A hundred games on each level, one habit changed at a time, by `tools/road_study.py`. The good player fills the street by the end of 1954 with all six kinds, hires from the third building and never borrows above $7,000. Its middle town was worth $108,540 on easy, $88,570 on normal and $63,830 on hard, with the till let hold any sum, and none closed. The differences:

| Changed | Easy | Normal | Hard |
| --- | --- | --- | --- |
| Five buildings | -$51,790 | -$39,160 | -$28,230 |
| Eight buildings | -$48,710 | -$39,440 | -$31,050 |
| Borrows no more than the $3,000 it began with | -$33,620 | -$61,390 | -$58,350 |
| Borrows up to $9,000 | +$8,030 | +$6,940 | closed in 78 of 100 |
| Keeps nothing in the till when it builds | closed in 52 of 100 | closed in 50 | closed in 99 |
| Hires from the fifth building | -$4,050 | -$14,180 | -$13,030 |
| Hires from the sixth | closed in 84 | closed in 99 | closed in 99 |
| No hand at the garage | -$39,570 | -$31,570 | -$20,880 |
| No diner | -$63,670 | -$62,840 | closed in 95 |
| No motel | -$23,100 | -$20,220 | -$23,750 |
| No garage | -$330 | +$1,510 | +$630 |
| No drive-in | -$6,120 | -$3,680 | -$4,140 |
| Like beside like | -$14,530 | -$13,290 | -$12,310 |
| Restocks only when it is empty | -$33,910 | -$31,920 | -$30,430 |
| Restocks at three left | -$630 | -$1,030 | -$250 |
| No exit sign | -$40,290 | -$38,820 | -$34,500 |
| The exit sign in spring 1957, not 1955 | -$680 | +$150 | +$200 |
| Three billboards | -$4,180 | -$4,010 | -$3,820 |
| Every hand let go in 1957 | -$54,510 | -$38,870 | -$27,040 |
| Sold at the end of 1956 | -$33,850 | -$17,860 | -$6,480 |
| Stands about for a third of the time | -$9,800 | -$9,250 | -$5,880 |

Four things in the manual do not hold as they are written:

- It says a hand at a quiet building costs more than he takes after the bypass. In a full street with the exit sign that loses money: at curios $22,780, $7,230 and $1,790, at the drive-in $15,260, $4,530 and $1,400. Only the garage on hard gained, $1,550. It is right for a town with no exit sign on normal and hard, where doing without hands at the curios, the garage and the drive-in gained $6,420 and $8,350, and for a town of five buildings at its motel and garage, by $1,250 to $1,980.
- It says to build in spring. Waiting for spring made no difference to a player who otherwise builds as soon as he can pay. Building only in summer lost $20,740, $17,900 and $11,250.
- It says to have some of every kind. The garage and the curios made no difference if gas stations stood there. The diners and the motels are the ones that count.
- It says the exit sign keeps about half the traffic that would be lost. By the rules it keeps about a third, which leaves the road about twice as busy as it would be.

**The guide: *Eight Towns*, a draft.** Michael said the samples are good, and the guide was made the same way as *Eight Lines*. The name was free: Lot & Block's town book is `towns.html`, and nothing else in the repos is called Eight Towns. The till is the cartridge's own here, so no town is worth more than $99,990, and on easy the good player's middle town reaches that. What it found:

- The town that closed in 1952 borrowed to the limit and spent its last dollar. Owing no more than $7,000 saves 2 games in 100. Keeping $1,500 back saves 2 as well. Doing both saves all of them, and doing both from the spring of 1951 saves 99.
- The town that stopped at five buildings had the money for more all along. Filling the street from the spring of 1955 still ends at $95,225 where it was $58,065.
- Letting every hand go in 1957 cannot be put right a year later. The hands come back in 1958 and the middle town is worth the same, for the town's name comes back by about 5 a season.
- A hand for every building from the start of 1952 is soon enough on easy. From 1955, 24 games in 100 stay open.
- Restocking at three left instead of none is worth $34,600 to the town that did not, and $3,500 if it only begins in 1957.

One change was dropped: buying the exit sign in 1959. The simulated keeper never does it, so it measured nothing. And the study's names for how long a keeper stands about are the chance of a rest worked out by hand. Measured on the clock they are lower, a tenth of the time for the good player where the page's study said a sixth, a sixth where it said a third, and a third where it said more than half, and the guide says the measured ones.

## 2026-12-30: Island, the fifth of Keepers

A page with simulated games first, for Michael to look at, before any change to the cartridge.

**What a link holds.** Every building there was: its kind, the season it went up, the season it came down if it did, the seasons a hand was paid for there, how often what it made spoiled and how often a storm broke it. Then the people, the food, the mood and the rate of tax season by season, who gathered how much, the storms, and the till and the debt as each year ended. The sums for the whole game are exact, and the interest is what is left when all the rest is known. Thirty squares do not all fit at that detail. A full island gives the food and the mood every second season, the people every year, and does not say where things spoiled. Some also lose where the storms struck. There are five steps of leaving out, and the last always fits. The page says what is missing.

**The notes** are one object of their own again. In 240 made-up games the game was the same with them and without. The test reads 104 games back, and 499 more were read once while the format was being made.

**The look.** An engraved chart with washes laid on by hand, in Libre Caslon. William Caslon cut the letters it is drawn after in the 1720s, the years of the game.

**The advice was tested before it was written.** Sixty games on each level, one habit changed at a time, by `tools/isle_study.py`. The good governor builds every kind, asks for the high tax at a mood of 80 with six weeks' food, and hires wherever he may. The middle islands were worth about $54,000 on easy, $45,000 on normal and $30,000 on hard. (These are the rules before the storms were mended. The newer figures are [below](#2026-12-30-islands-storms-mended-and-a-second-edition).) The differences (the fair, low and high tax for ever are from forty games):

| Changed | Easy | Normal | Hard |
| --- | --- | --- | --- |
| Fair tax for ever | -$21,650 | -$18,350 | -$17,920 |
| High tax for ever | sent home in all | sent home in all | sent home in all |
| High at a mood of 80, whatever is in the stores | +$1,070 | +$2,010 | +$2,110 |
| No clinic | -$390 | +$130 | +$1,550 |
| No sea walls | +$440 | +$1,060 | -$430 |
| Hands only more than two squares from the middle | +$6,030 | +$7,200 | +$8,280 |
| The same, a slow governor | +$3,880 | +$4,580 | +$6,650 |
| No hands, a quick governor | +$5,030 | +$4,760 | +$2,900 |
| No hands, a slow governor | -$8,180 | -$8,780 | -$8,770 |
| Builds food when the stores are under about 80 | +$740 | +$1,800 | +$1,550 |
| Builds food only when they are nearly out | -$3,660 | -$3,340 | -$5,950 |
| Builds food before anything else | -$15,380 | -$12,040 | -$8,830 |
| No boats | +$1,640 | -$4,690 | -$7,680 |
| No workshops | -$13,160 | -$12,200 | -$8,330 |
| Six workshops, not three | +$7,960 | +$4,940 | +$4,120 |
| Two more blocks of houses, and no others | -$17,120 | -$13,810 | -$10,690 |
| Eighteen buildings | -$11,730 | -$11,820 | -$9,230 |
| Twenty-four buildings | +$670 | -$880 | -$1,110 |
| Borrows all there is | recalled in 5 of 60 | recalled in 12 | recalled in 37 |
| Leaves broken houses broken | -$12,760 | -$14,380 | -$13,270 |
| Resigns at the end of 1725 | -$36,110 | -$30,380 | -$19,890 |

The simulated islands on the page use the two best of these: hands only far off, and food built early.

**Found on the way: the storms never reach the two lower rows.** The game takes one random number to say whether there is a cloud, and the next to say which row it crosses. The next is the first moved along by one bit, so it is not a fresh one. In 600 games no storm crossed row 4 or 5, and hardly any rain did. It is in the rules in `sims/`, which the cartridge is held to. So a sea wall in those rows never met a storm, and a boat there was safe: putting the boats there first was worth $3,800 to $6,750. The figures for walls and boats above rest on it.

## 2026-12-30: Island's storms mended, and a second edition

The storms cross all five rows now, in the rules and in the cartridge. Michael played it as a test cartridge first, and said that it plays well and that the reports look great. `games/05-island/docs/01-spec.md` in the keepers repo has the measurements. The storms' chances were turned down a little, from 4, 8, 24 and 16 of 256 to 4, 7, 20 and 14, so that there are about as many as there were.

**The first page here to hold two editions of a game's rules.** `edition-1.js` is as it was, and a link made with it still opens and still says what it said. `edition-2.js` has the new chances. The test reads one of the old links. The eight islands were played again on the new rules, and each still shows what it was chosen for.

**The study was run again**, the same habits on the same sixty seeds a level. The good governor's middle island is worth about $52,500 on easy, $45,000 on normal and $32,000 on hard:

| Changed | Easy | Normal | Hard |
| --- | --- | --- | --- |
| Fair tax for ever | -$19,080 | -$18,750 | -$16,360 |
| High at a mood of 80, whatever is in the stores | +$1,170 | +$1,580 | +$1,430 |
| No clinic | +$1,620 | +$430 | +$470 |
| No sea walls | +$470 | -$120 | -$2,900 |
| Boats in the two lower rows first | +$130 | -$2,200 | -$1,810 |
| Hands only more than two squares from the middle | +$6,890 | +$8,030 | +$8,490 |
| The same, a slow governor | +$5,240 | +$4,600 | +$7,470 |
| No hands, a quick governor | +$7,300 | +$4,860 | +$4,130 |
| No hands, a slow governor | -$7,680 | -$9,090 | -$7,110 |
| Builds food when the stores are under about 80 | +$780 | +$960 | +$3,440 |
| Builds food only when they are nearly out | -$1,300 | -$2,820 | -$2,480 |
| No boats | +$2,390 | -$5,690 | -$8,290 |
| No workshops | -$10,610 | -$10,280 | -$10,200 |
| Six workshops, not three | +$8,140 | +$6,330 | +$2,500 |
| Two more blocks of houses, and no others | -$16,650 | -$15,010 | -$16,070 |
| Eighteen buildings | -$9,840 | -$10,820 | -$10,130 |
| Leaves broken houses broken | -$11,210 | -$14,590 | -$19,050 |

What changed is what rested on the fault. The two lower rows are no safer for boats, and sea walls are worth their price on hard. The page's advice kept its shape, and seven of its figures were put right.

## 2026-12-30: Airfield makes its own code

The same move as Paddock's: type 3E, and REPORT CODE and PLAY AGAIN at the end. Michael scanned the code and the report opened. The cartridge and *Eight Fields* went on the game's page, and Airfield joined the list on the front page here.

## 2026-12-31: Junction makes its own code

Type 3E, and REPORT CODE and PLAY AGAIN at the end, as in the other Keepers games. Michael scanned the code and the report opened. The cartridge and *Eight Lines* went on the game's page, and Junction joined the list on the front page here.

## 2026-12-31: Roadside makes its own code

Type 3E, and REPORT CODE and PLAY AGAIN at the end. Michael scanned the code and the report opened. The cartridge and *Eight Towns* went on the game's page, and Roadside joined the list on the front page here.

## 2026-12-31: Points & Crossings' runs

Michael asked for a report at the end of a run: a simple one in the game, and a code to a fuller one here. The letter is T, for tracks.

A run is drawn as a strip of the places it went through, a lap to a row, in the cartridge's own skies, skylines and ground, half by day and half by night. A pin stands where each crash was, with what was run into. The code has room for the first four crashes and the last, and for the coins of the first ten places. The page says so when a run was longer than that.

The other pages show games played by a model of the rules. Here the player is a program that plays the cartridge itself in an emulator. It sees the screen a little late, makes slips and gets tired. The first one never got tired, and some of its runs had not ended after five minutes.

Michael scanned the cartridge's code and the report opened: "Yes, report looks good." The cartridge went on the game's page, and Points & Crossings joined the list on the front page here.

## 2026-12-31: Island's guide, a draft

**The guide: *Eight Islands*, a draft.** Made the same way as *Eight Towns*, from the eight islands on the samples page and the second edition of the rules. Nothing else in the repos is called Eight Islands. The cover is the report page's own chart, compass and all. What it found:

- The island where nothing was ever mended was lucky. It ended worth $24,730. Played again from the first season, the middle finish is worth $9,660, and 18 in 100 do not last the ten years. The guide says so at the top of its page.
- The one that borrowed to the limit is still served in 41 games of 100. Owing no more than $6,000 saves all of them. Keeping $300 back saves 66.
- The one that was sent home for its high tax could have been saved as late as the summer of 1721, one season before the end. The middle finish from there is worth $31,860.
- The one that resigned at the end of 1725 left with $20,910. Had he stayed, all of 200 finishes were served, and the middle one was worth $56,850.
- The good governor waits through the lean years, and should not. Going on building is worth $5,400 on easy, $6,100 on normal and $2,000 on hard, and on normal all of 100 games ended a FREE PORT, not 95.
- With five blocks of houses an island holds 72 people, and a FREE PORT needs 75. It takes a sixth.
- No hands at all costs a quick governor nothing on easy or normal, which is less than the page's study gave it. That study's governor hired hands everywhere, and those lose money. This one hires only for the far squares.
- Asking for the high tax by the mood alone loses no more islands than looking in the stores as well: 2 in 3,000 either way. The 2 or 3 in 100 lost in the first plan games were very slow players. Measured again, 19 of 1,500 very slow governors were sent home on the mood alone, and none who also looked in the stores. The guide says to keep about 80 food in, and to look in the stores as well only if you are very slow.

`chart` in `site/island/game.js` was open to the guide already. `decade` and `squares` are now too, and nothing else on the page changed.

## 2026-12-31: Island makes its own code, the last of Keepers

Type 3E, and REPORT CODE and PLAY AGAIN at the end. Michael scanned the code and the report opened, and he said yes to *Eight Islands*. The cartridge and the guide went on the game's page, and Island joined the list on the front page here. All six Keepers games now have a report, a guide and a code.

## 2026-12-31: a certificate for Pick & Mix

Michael asked for a report at the end of *Pick & Mix*, or perhaps a winner's certificate. The page is both: the certificate on top, ready to print, and how the party went below it. He said yes to starting with the page and made-up parties, so that the look could be judged before the cartridge is touched.

- **Everybody gets one.** The champion's certificate shows first. Second place, two points or fewer behind, is a *Certificate of nearly*. Last of four gets *The wooden spoon*.
- **The names.** Each player can type one. The four are kept in the one line the saved list has for a name, so the list needed no change, and it can count who has won most.
- **The paintings.** The same model and the same reference picture as the game's posters. Three of the four came right the first time. The allsort had Lolly standing on its head, and took three more tries.
- **Who won is not in the link.** Points and then golds settle it, and the cartridge plays on until they do, so the page works it out.
- **Left out for now:** how the lead changed from game to game. The cartridge has no memory free to remember it.

## 2026-12-31: "Open my report"

Someone playing in a browser had to find a phone and scan their own screen. Michael asked for a button, and whether it could tell when the game is over. It can: twice a second the page looks at the byte that says so. Keepers had it first, and he had it published. Then he asked for the same on the other games.

Each of those has its own way to its code: right at an ending, right at a tombstone, fire and then a line of a menu, left of the report card. So there is one button with a few lines of its own for each game (`button/games.py`), and a second, hidden console that walks that way by itself in a fraction of a second. The page reads the link from the message the cartridge has made for its QR code.

What went wrong on the way: Lot & Block's message was looked for at the wrong place in its memory, and its final screens took 25 seconds to walk through, so the hidden console now starts on the report card. Stake & Claim clears the mark for a finished game as its menu opens, so the menu's own page number is looked at.

## 2026-12-31: Wake Diver's dive log

Michael had called this one a keepsake. He then asked for a dive to be added each time you play, kept in the browser, with a way to save the log to a file and load it. So the page is a diver's log book, and a scanned dive goes into the log by itself. A friend's link or a sample is only looked at: the link a page copies has `?look` in it.

A link holds every turn of the dive. Most steps go on the way the last one went, and such a step is one bit, so the simulated dives take 38 to 107 letters where 184 fit. The page has the six ships and swims the dive again from the list, the way the cartridge played it. It draws only the squares that were swum, as the cartridge's own map does, so a log gives nothing away.

The simulated divers play by the Python model that the cartridge's own tests use. Two things the page's test found: a dive can end at the hatch with the last breath, which the game counts as lost, and my diver counted each strange doorway twice.

Michael liked the page and asked whether a dive that runs out of air is recorded as well, as a learning dive. It was, and now it also gets a few lines headed *For next time*: the last turn from which home was still in reach by the way you knew, what had you and how to deal with it, and how much air went by while you looked.

The cartridge writes its log a turn at a time. Dives in all six wrecks were swum in the test console beside the rules in Python, and the letters and every square of the codes agreed. The first build was twice the size of the released cartridge. Three days before, Michael had asked why it was so big and it had been cut to 64K, so the new parts were moved into blank space between the pictures, and it is 64K again.

Michael asked whether the example dives were worth a book, to read online and to download. *Eight Dives* follows each one and asks where it was won or lost. A program stops the dive every third push and swims on from there a hundred times.

Two first results were wrong, and both were caught before a word was printed. The creatures keep a fixed round, so a detour of nine squares seemed to be good advice when it only changed where the hunter was. Dives now start at any point of the rounds, and a detour to an empty tank was tried as well. And one dive looked lost at turn 26 because the diver trying it from there followed one plan. With several plans to try, it could still be saved until turn 43.

## 2027-01-01: Last Spur's ride journal

Michael asked for a ride journal like *Wake Diver*'s dive log, and a Wanted poster after the certificate in *Pick & Mix*. He asked whether the saved game held enough for a history. It held what had been done and not when, so the cartridge now notes the day of each thing. A game saved before that still opens, and its deeds are listed without a day.

The code carries 113 bytes, close to the most it can. The land is not among them. It grows from the seed on the cartridge, so the page grows it the same way, and the tests compare four seeds with the game's own model, square for square.

A ride is not finished when it is scanned, as a dive is. The shelf now lets a game say which of two scans is newer, and *Last Spur* uses it: a later scan of the same ride takes the place of the earlier one, and an old link opened again does not undo that.
