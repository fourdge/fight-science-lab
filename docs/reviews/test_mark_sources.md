# Where the test marks come from

December 26, 2026. The four past fights in `matchups/pacquiao-mayweather/backtests.yaml` are judged against marks such as
"no more than 16 stoppages in 100". None of the first marks came with a source. Nine of them now come from what bookmakers
charged before each fight, and were all changed together. The rest still have no source and are listed at the end.

## What the prices say about all four fights

**The model ended too few fights early, next to the bookmakers, in every one of the four.** It is also surer than they were
that the favourite wins, except in 2015.

| Ends early, in 100 | Bookmakers | The model | Our old mark | What happened |
| --- | ---: | ---: | --- | --- |
| Judah 2006 | 62 to 65, one incomplete source | 21 | none | Went the distance |
| Cotto 2009 | 67 | 45 | at least 16 | Stopped in round 12 |
| Mosley 2010 | 29 | 13, or 18 with the forced hurt | none | Went the distance |
| 2015 | 28 | 17 | at most 16 | Went the distance |

**These are the model's numbers from before the stoppage fix.** It now gives 26, 49, 18 and 21, still below the bookmakers in all
four: [why, and what was changed](early_endings.md). The model column is 20,000 fights each, with the fight itself left out of
the fit, as the check does.

- **Only Cotto's mark sees this.** Judah and Mosley have no mark for early endings, and 2015's only fails the model for ending
  too *many*. Cotto's old mark was so low that it always passed. At 67 it is missed, and declared as a known miss.
- **The results do not settle it.** One of the four ended early. The model expects one and the bookmakers two. What happened is
  about twice as likely under the model's numbers, which is weak evidence from four fights.
- **Bookmakers can be wrong together.** Knockout prices follow reputation, and Mayweather had stopped 24 of 35 men before Judah.

### What each mark became

Each result is the median across bookmakers, to the nearest whole percent, with no slack. The model column is the
3,000 fights the check runs.

| Fight | Mark | Was | Now | The model | Result |
| --- | --- | ---: | ---: | ---: | --- |
| Judah 2006 | Mayweather wins | 65 | 79 | 82.2 | Pass |
| | His wins on the cards, at least | 70 | 33 | 75.3 | Pass |
| Cotto 2009 | Pacquiao wins | 70 | 69 | 77.6 | Pass |
| | Ends early, at least | 16 | 67 | 49.5 | **Known miss** |
| Mosley 2010 | Mayweather wins | 72 | 75 | 84.6, without the forced hurt | Pass |
| | His wins on the cards, at least | 72 | 75 | 84.3, without the forced hurt | Pass |
| 2015 | Mayweather wins | 70 | 58 | 43.0 | **Known miss** |
| | His wins on the cards, at least | 80 | 79 | 78.5 | **Known miss**, since the stoppage fix |
| | Ends early, at most | 16 | 28 | 20.6 | Pass |

The rule for the three older fights was written down before the search, like the one for 2015.

- **Five marks got easier and four got harder.** The big drops are Judah's wins on the cards (70 to 33), 2015's winner (70 to
  58) and 2015's ceiling on early endings (16 to 28). The model passed the first and last before, and still misses the second.
- **While Cotto is a declared miss, its early endings have no floor.** So a test also asks that Cotto ends early more often than
  the other three, which is the order the bookmakers had.
- **Mosley's two marks are asked of a run without the forced hurt.** Bookmakers could not have priced it. With the hurt, Mayweather
  wins 73.2, which would miss the first. At first these marks were asked of the forced run. That changed in the same step as the
  stoppage fix, which pushed him below the mark.

## 2015: how often should it end early?

**Bookmakers said about 28 in 100, so that is now the limit. It was 16, and nothing we found supports that.** The model gives
20.6 at the 3,000 fights the check runs, and 21.0 at 20,000. Before the stoppage fix it gave 15.7 and 16.7.

| Bookmaker | Price printed | Ends early, in 100 | Source |
| --- | --- | ---: | --- |
| Bovada, afternoon of the fight | Mayweather by KO 5-1, by decision 5-6. Pacquiao by KO 17-4, by decision 15-4. Draw 9-1 | **29** | [Sports Illustrated](https://www.si.com/boxing/2015/05/01/mayweather-pacquiao-fight-odds-betting-favorite) |
| William Hill, April 28 | +700, -125, +400, +370. Draw +950 | **27** | [Las Vegas Sun](https://lasvegassun.com/news/2015/apr/28/pacquiao-mayweather-boxing-odds-vegas/) |
| Bovada, April 27 | Goes the distance 1-3, does not 23-10 | 29 | [Sports Illustrated](https://www.si.com/boxing/2015/04/27/floyd-mayweather-manny-pacquiao-fight-betting-odds) |
| Pinnacle, morning of the fight | Under 11.5 rounds +258, over -293 | 27 | [theScore](https://www.thescore.com/news/755653) |
| Westgate SuperBook, same morning | Under 11.5 rounds +250, over -300 | 28 | [theScore](https://www.thescore.com/news/755653) |

**The rule was written before the search.** Take each bookmaker's last price before the fight on how it would end. Turn it
into a chance, and scale the chances to add up to 100, which takes out the bookmaker's margin. The limit is the median, with
no slack: 29.4 and 27.3 give **28**. "Under 11.5 rounds" is not quite the same bet, so it was used only as a check.

### How sure

- **Every price points the same way.** The lowest reading is 27.
- **28 may be a little high.** Bookmakers tend to charge more for unlikely results. Taking out their margin another common way
  gives 25 to 27.
- **The two men's own record is lower.** From May 2, 2010 to the fight, 2 of their 14 fights ended early: Ortiz in 2011 and
  Marquez in 2012. That is 14 in 100, but so few fights fit anything from 6 to 30. It does not single out 16.
- **It is a forecast, not a fact about the fight.** One fight that went twelve rounds cannot show what its chance of ending
  early was.
- The Sun does not say outright that the knockout and decision prices are William Hill's. The article quotes no other book.

### What a limit of 28 does

- **The check passes with room to spare**, where the old limit of 16 would now be missed. It also catches less: the model
  could give 7 more stoppages in 100 before it failed.
- **The fight stays a known miss.** That is about the winner and wins on the cards, not the stoppages.

### What the same prices say about the other 2015 marks

| 2015 | Our old mark | Bookmakers | The model |
| --- | ---: | ---: | ---: |
| Mayweather wins, in 100 | at least 70 | 57 to 59 | 44 |
| His wins that go to the cards, in 100 | at least 80 | 77 to 82 | 77 |
| Ends early, in 100 | at most 16 | 27 to 29 | 21 |
| Either man goes down, in 100 | no mark | 37 | 50 |

- **70 was too high as well.** The model still misses 58 by 15 points, so the known miss is real either way.
- **The model has more knockdowns and fewer stoppages than the bookmakers did.** That fits the earlier finding that it may
  floor both men a little too often. The knockdown price is Bovada's from April 21
  ([Boxing News 24](https://www.boxingnews24.com/2015/04/floyd-mayweather-vs-manny-pacquiao-odds-and-ends/)): yes 8-5, no 1-2.

## Cotto 2009: the best sourced of the three

Three bookmakers had a full set of prices in the last five days.

| Bookmaker | Pacquiao KO, cards. Cotto KO, cards. Draw | Pacquiao wins | Ends early | His wins on the cards |
| --- | --- | ---: | ---: | ---: |
| [Sports Interaction, Nov 10](https://www.gambling911.com/sports/manny-pacquiao-best-payouts-111009.html) | -120, +333. +300, +575. +2300 | 64 | 65 | 30 |
| [BetUS, Nov 11](https://www.gambling911.com/sports/pacquiao-vs-cotto-fight-odds-props-aplenty-111109.html) | -150, +325. +350, +750. +2800 | 69 | 68 | 28 |
| [betED, day of the fight](https://www.gambling911.com/sports/miguel-cotto-6000-payout-111409.html) | -155, +350. +400, +650. +2200 | 69 | 67 | 27 |

- Plain win prices join the winner's median, one per bookmaker: [BetCRIS](https://www.gambling911.com/sports/miguel-cotto-vs-manny-pacquiao-fight-odds-friday-night-111309.html)
  -310 and +260 (73), [Las Vegas](https://www.gmanetwork.com/news/sports/boxing/176919/odds-still-favor-pacquiao-cotto-gaining-ground/story/)
  -320 and +240 (72), [Sportsbook.com](https://www.gambling911.com/sports/pacquaio-cotto-fight-odds-report-carrie-stroup-110809.html) -260 and +200 (68).
- A separate bet agrees. The Las Vegas price on the fight not lasting ten full rounds, -210 against +160, comes to 64.
- Taking out the margin the other common way gives 71 early endings, not 67.

## Mosley 2010: good on the cards, thin on early endings

| Bookmaker | Printed | Mayweather wins | Ends early | His wins on the cards |
| --- | --- | ---: | ---: | ---: |
| [SBG Global, day of the fight](https://gambling911.com/sports/mayweather-vs-mosley-fight-predictions-050110.html) | Mayweather KO +400, cards -200. Mosley +550, +550. Draw +2250 | 71 | 29 | 77 |
| [Sports Interaction, April 29](https://www.gambling911.com/sports/floyd-mayweather-jr-vs-sugar-shane-mosley-prediction-042910.html) | Win -400 and +275. Mayweather KO +330, cards -189 | 75 | no full set | 74 |
| [BetUS, April 27](https://www.gambling911.com/sports/mayweather-mosley-fight-predictions-bookie-042710.html) | Win -450 and +250 | 74 | none | none |
| [Sportsbetting.com, April 27](https://gambling911.com/sports/mayweather-vs-mosley-fight-odds-042710.html) | Win -400 and +300 | 76 | see below | 75, from April 30 |

- **One set of prices contradicts itself.** [Sportsbetting.com, April 30](https://gambling911.com/sports/mayweather-vs-mosley-fight-odds-prop-bets-fight-outcome-043010.html)
  has Mosley winning by knockout at 2-1 and on the cards at 7-4, but winning either way at 3-1. Its margin is 68%, against
  about 20% elsewhere. We use its plain win price instead. That choice was made after seeing the prices. Keeping the set would
  give 73 on the winner instead of 75, 31 early endings instead of 29, and still 75 on the cards.
- **29 rests on one bookmaker.** Sportsbetting.com's price on under 11.5 rounds, +140 against -180, comes to 39. The other common
  way of removing the margin gives 25.
- **The test forces Mayweather to be hurt in round 2.** The prices know nothing of that, so they belong with a run without it.
  The model passes both ways.

## Judah 2006: one source, and it is incomplete

[Doc's Sports, March 30](https://www.docsports.com/boxing/mayweather-judah-preview.html), nine days before the fight, does not
name the bookmaker: Mayweather -465, Judah +370. Mayweather by KO -125, on the cards +273. Judah by KO +670, on the cards +883.
Goes the distance +165.

- **Mayweather wins 79 in 100.** The Las Vegas Sun later called Judah an underdog of
  [more than 4-1](https://lasvegassun.com/news/2008/jul/30/underdog-once-again/), which fits.
- **33 in 100 of his wins on the cards.** Our mark was at least 70, the opposite of what was expected at the time.
- **No mark for early endings, by our own rule.** The draw and the other side of the distance bet are missing. The prices still
  fence it in: at least 62, because +165 leaves the distance no more than 38, and no more than 65, even with no draws at all.
- A betting forum from that week seems to have British prices, but it does not allow automated reading, so it was not opened.

## Marks that still have no source

| Fight | Marks | What could settle them |
| --- | --- | --- |
| Judah 2006 | His share of rounds rises 14 points, and is above 62% in rounds 5 to 12 | Round-by-round scorecards |
| Mosley 2010 | After the forced hurt: stopped in round 2 at most 20 times in 100, at least 65% of rounds 3 to 12 | Fights where he was hurt, and scorecards |
| Judah 2006 | Win and cards marks rest on one unnamed bookmaker | A second one |
| Cotto 2009 | At least 22% of rounds 1 to 4 at mid-range | Tape review |
| 2015 | At most 22% of the fight at mid-range | Tape review |
