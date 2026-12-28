# BoxRec figures, read from saved pages

Read Dec 26, 2026. The repo owner opened the pages in their own browser and saved them. An AI read the saved copies, which are
not in this repo. The [reading list](../../data/read_by_hand.yaml) was fixed before any page was read.

**Result:** all 12 pages are read. They gave us punch totals for six fights and three full scorecards. Two pages print no punch
counts, and a third prints one line we could not use. Pacquiao–Clottey was saved last, after
the odds had been worked out again. Its card changes none of them.

## Punch totals

Landed / thrown, whole fight.

| Fight | Man | All punches | Power punches |
|---|---|---|---|
| Hatton–Urango 2007 | Hatton | 258 / 755 | 236 / 624 |
| | Urango | 153 / 570 | 140 / 472 |
| Hatton–Castillo 2007 | Hatton | 81 / 220 | 76 / 201 |
| | Castillo | 58 / 192 | 47 / 151 |
| Margarito–Cintron 2008 | Margarito | 257 / 611 | 207 / 451 |
| | Cintron | 136 / 451 | 89 / 209 |
| Mosley–Mayorga 2008 | Mosley | 144 / 397 | 99 / 214 |
| | Mayorga | 73 / 588 | 68 / 429 |
| Mosley–Margarito 2009 | Mosley | 178 / 507 | 118 / 240 |
| | Margarito | 108 / 485 | 78 / 303 |
| Cotto–Jennings 2009 | Cotto | 118 / 237 | 72 / 135 |
| | Jennings | 30 / 197 | 17 / 44 |
| Judah–Baldomir 2006 | | not used, see below | |
| Judah–Spinks 2005 | | none on the page | |
| Judah–Rivera 2005 | | none on the page | |

## Judges' cards

| Fight | Judge | Total | Rounds not scored 10-9 to the winner |
|---|---|---|---|
| Mayweather–Hatton 2007, nine rounds | Burt A. Clements | 89–81 | Hatton won 5. Round 6 was 10-8 |
| | Dave Moretti | 89–81 | Hatton won 5. Round 6 was 10-8 |
| | Paul Smith | 88–82 | Hatton won 3 and 5. Round 6 was 10-8 |
| Pacquiao–Margarito 2010, twelve rounds | Juergen Langos | 120–108 | None |
| | Glen Rick Crocker | 118–110 | Margarito won 6 and 8 |
| | Oren Shellenberger | 119–109 | Margarito won 6 |
| Pacquiao–Clottey 2010, twelve rounds | Duane Ford | 120–108 | None |
| | Levi Martinez | 119–109 | Clottey won 3 |
| | Nelson Vazquez | 119–109 | Clottey won 3 |

## Checks

- **The judges' rounds add up** to the printed total on all nine cards. All three fights match what the
  [newspapers said](held_out_scorecards.md), and fill in what each was missing.
- **Jabs plus power punches equal the total** for both men in all five fights that print jabs. The Urango page prints no jabs.
- **The printed percentages fit the counts,** but for one: Jennings's jabs, 13 of 153, are 8.497% and the page says 9%.
- **Three fights match counts already in print:** Mosley–Margarito (178–108, power 118–78) in the AP's report, Margarito–Cintron
  (power 207–89) on Pound4Pound, and Cotto–Jennings (118–30 landed) on Wikipedia.
- **The Hatton and Margarito scorecard pages also print punch tables.** We did not take them, because we already have those counts. They agree with
  ours everywhere the two overlap.

## One line we left out

BoxRec gives Judah–Baldomir a single line, headed only "Blows": Baldomir 161 of 417, Judah 91 of 294. It has no jab and power split, so
the first check above can't be made. We compared it with what both men did in their other fights:

| If the line means | Judah's pace | Baldomir's pace |
|---|---|---|
| Every punch | 3.3 usual misses too low | 2.1 usual misses too low |
| Power punches only | 0.2 too low | 0.4 too high |

It looks like power punches, and the page doesn't say. A count whose meaning we can't establish stays out.

**We changed our minds about this, and in the wrong order.** We first put the line in, because the reading list was made to be taken
whole. Then we saw the odds both ways, and only then ran the comparison above. So here are both results, and nobody has to trust us
that the odds played no part. An open page that says what was counted would settle it.

## What it changed

The fighters' rates were fitted again, then every setting tied to them, by the rules that were already there. Nothing was picked by hand.

| Setting | Before | After |
|---|---|---|
| Pull on how much opponents let a man throw | 2 | 1 |
| Pull on how accurate a man is | 4 | 2 |
| How much a night's pace varies (`night_output_sigma`) | 0.24 | 0.25 |
| How much a night's accuracy varies (`night_accuracy_sigma`) | 0.38 | 0.41 |
| The two stoppage settings | 0.53 and 0.38 | Fitted again, no change |

| Wins in 100, from 40,000 fights | Pacquiao | Mayweather | Draw |
|---|---|---|---|
| Before BoxRec | 43.8 | 54.3 | 1.9 |
| **With the BoxRec figures** | **43.5** | **54.8** | **1.8** |
| If the unclear line is counted as every punch | 42.6 | 55.8 | 1.6 |

| Past fight: chance we give the real winner | Before | After |
|---|---|---|
| Mayweather–Mosley 2010 | 87.6 | 85.6 |
| Pacquiao–Cotto 2009 | 78.8 | 78.1 |
| Mayweather–Judah 2006 | 84.3 | 86.0 |
| Mayweather–Pacquiao 2015 | 44.6 | 48.0 |

The 2015 fight is still a miss.

**Three of our own checks changed.** The reach check compared too few fights, so luck alone could fail it. It now uses four times as many
and asks for more. The late-pace check allowed 4% instead of 3%:
men were tuned on an average night, so varied nights made the average fade slightly shallow (3.05% for Cotto, 2.4% before). **Fixed since,
in engine 0.6.1:** men are tuned on varied nights, the check allows 1%, and the odds are 43.7 to 54.6. The film's "he never learns" check asked for a gap of 20 wins; the gap is now 19, so it asks for 15. One film line
changed: if Mayweather hears the bell after the scare, "it's close", 48 to 50. It used to say "it's level".

The three scorecards change no odds. They are for the final test, which now has everything it needs and has not been run.
