# How much is a southpaw stance worth?

**About 1 to 2 more wins in 100. Our model gave 5, so it has been corrected.** The odds of the headline fight did not move (Mayweather
53, Pacquiao 45 at the time, 54 and 44 since the rates were fitted again). Scene 3 no longer says his stance is a "head start". It shows the study instead.

## What the studies found

| Study | Who | Result |
| --- | --- | --- |
| [Richardson & Gilman (2019)](https://doi.org/10.1038/s41598-019-51975-3) | 10,445 active male professionals, five fights or more | A random southpaw has the better win record than a random other boxer **52.4** times in 100 (p = 0.0007). Southpaws are 17% of them |
| [Sorokowski and others (2014)](https://doi.org/10.2478/anre-2014-0025) | The top 20 in each of 17 divisions, 340 men | **No difference:** southpaws won 87% of their fights, the others 88%. Both did slightly worse against southpaws: 85% against 89% |

Both were read in full. Both use BoxRec records and BoxRec stances.

**52.4 is not a win rate.** It compares two career records. It means a southpaw's record is better by 0.085 of the usual spread
between boxers. The paper does not print that spread. It is 12 points among the top 340, and a flat spread over the records they
kept (above 20%) would be 23. So the edge is about **1 to 2 wins in 100**.

## What was wrong in our model

A southpaw's back hand has a clear road to an orthodox man, and the reverse is just as true. Our model had only the first half: it
gave two of the three southpaw styles no opening of their own. Turning an average man southpaw against another average man:

| A southpaw's own opening | Extra wins in 100 |
| --- | ---: |
| 0.00, as it was | 5.1 |
| 0.02 | 3.4 |
| **0.04, now** | **1.8** |
| 0.05 | 0.9 |
| 0.06, the same as an average orthodox man's | 0.1 |

The rule was written before running either headline fighter or any past fight: one number for every southpaw style, to two decimals,
that gives an average man 1 to 2 more wins. The aging 2015 Pacquiao already had 0.04. A test in `tests/test_simulation.py`
checks it.

## What moved

| | Before | Now |
| --- | ---: | ---: |
| Headline fight, Pacquiao to Mayweather | 45 to 53 | 45 to 53 |
| First rounds Pacquiao would win standing the usual way, in 100 (51 as he is) | 41 | 44 |
| Re-runs where his stance helps him in round one, of 200 | 200 | 185 |
| Past fights: Cotto, Judah (Pacquiao's wins, Mayweather's wins) | 77.6, 82.2 | 77.3, 82.1 |

**The fight does not move because a man's punch counts already contain his stance.** The model takes them as he is, against an
average orthodox man. The opening changes only what we say would happen if he stood differently.

## How sure

- **"1 to 2" is a judgement of size, not a measurement.** The study compares whole career records. It does not say how often a southpaw
  wins a given fight. We turned one into the other using a spread the paper does not print.
- **The edge could be bigger than the records show.** Good southpaws may be matched with better men, which would even records out. More
  southpaws among the top 50 than lower down (24% against 18%) points the same way.
- **The paper's data file would give the exact spread.** We used only what the paper prints.
- **How open Mayweather's own guard is to a southpaw is still our guess.** It is about twice an average man's, and it is why the
  model still gives Pacquiao 7 more first rounds in 100. The film no longer says so.
- A stance is not the same as a dominant hand. Both studies counted stances.
