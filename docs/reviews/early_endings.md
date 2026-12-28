# Why the model ended too few fights early, and the fix

December 26, 2026. The model gave fewer early endings than bookmakers' prices did in all four past fights
([where the test marks come from](test_mark_sources.md)). This file says why, and what was changed.

> **Later the same day:** the held-out fights were also hidden from the settings behind each man's rates
> ([why](gemini_review_response.md)). The fit below was made again and the two settings did not move. The figures did, a little: Judah
> now ends early 28 times in 100, Cotto 51, Mosley 18, 2015 21. The headline is Mayweather 54, Pacquiao 44. The 2015 cards mark
> (79) is now met, just, at 79.8. The tables below are as first written, except the 43 fights, where each one hidden gives 29 in 100
> ending early instead of 28.

## The answer

1. **A knockdown too rarely ended the fight. Fixed.** In 23 real fights with a knockdown, 13 ended early: 57 in 100. The model
   gave 40.
2. **The bookmakers had not seen what came next. Not a fault.** Our knockdown rates also use fights from after the one being
   tested, when both headline men stopped fewer opponents.
3. **Part of the gap is probably the bookmakers', above all for Judah.** Mayweather ended 2 of his 12 fights from Judah to 2014
   early. The prices for the first of them said at least 62 in 100.

| Ends early, in 100 | Before | Now | Now, on earlier fights only | Bookmakers |
| --- | ---: | ---: | ---: | ---: |
| Judah 2006 | 21 | 26 | 33 | 62 to 65 |
| Cotto 2009 | 45 | 49 | 58 | 67 |
| Mosley 2010, without the forced hurt | 13 | 18 | 24 | 29 |
| 2015 | 17 | 21 | 21 | 28 |

## What was wrong

The simulator turned being hurt, worn down or knocked down into a stoppage with three numbers: 0.022, 0.24 and 0.15. They were
typed in with the first version, with no source and no label, and nothing compared them with real fights. For an average man,
going down added only 8 in 100 to the chance of being stopped in that round.

The 51 counted fights record how long each lasted and who went down. Eight are left out: three past fights we test on, the four
held-out bouts, and one technical decision. The 2015 fight is not among the 51.

| 43 fights | Really happened | 8-in-10 range | Before | Now |
| --- | ---: | ---: | ---: | ---: |
| Ended early | 33 | 25 to 42 | 25 | 28 |
| Had a knockdown | 53 | 44 to 63 | 50 | 52 |
| Ended early, if there was a knockdown | 57 | 43 to 69 | **40** | 50 |
| Ended early, if nobody went down | 5 | 3 to 17 | 11 | 5 |

Here each fight was forecast with itself hidden from the men's rates. That is the fair test, and it was not used to choose
anything. Too few endings after a knockdown and too many without one partly cancelled, so the old total looked better than its
parts.

| Possible cause | Verdict |
| --- | --- |
| Too few knockdowns | No. 50 against 53 |
| A knockdown too rarely ends the fight | **Yes**, just outside the range |
| Too few endings with nobody down | No. If anything too many: 11 against 5 |
| Only one knockdown per man per round | Not shown. Pacquiao put Hatton down three times in two rounds, which the model cannot do, but such fights are few |
| The bookmakers knew less than our rates do | **Yes**, for the three older fights |

## What was changed

- **Two settings now sit in `sports/boxing/stance_matrix.yaml` and are fitted to those 43 fights:** `stoppage_per_knockdown` 0.53
  (it was 0.15) and `stoppage_from_damage` 0.38 (it was 1). `make stoppages` compares the model with the real fights, and
  `python -m engine.stoppages --choose` fits again. A test fails if they drift apart.
- **The rule was written before the fit:** simulate each pairing on the two men's fitted rates, and match two shares, early endings
  with a knockdown and without one. The past fights, the prices and the film played no part.
- **Mosley's two price marks are judged on a run without the forced hurt.** Bookmakers could not price it. He wins 84.6 in 100
  there against a mark of 75. With the hurt he wins 73.2, which would have failed. Surviving round 2 and winning rounds 3 to 12
  are still judged with the hurt.
- **2015 has a second known miss.** Of Mayweather's wins, 78.5 in 100 go to the cards, and the mark is 79. A bout may now declare
  more than one missed mark.

**The film's winner does not change:** Mayweather 53, Pacquiao 45. Its fight ends early 18 times in 100, up from 14. Most spoken
numbers that changed moved by one or two. "About three more" for each round late is now "two or three more", which is true of
every step on the chart.

## A mistake, corrected

The first version of this file used 47 fights. Four of them are the held-out bouts, which our own rules reserve. The trial
settings it reported (0.60 and 0.30) had therefore seen their results. They were never in the model. The fit above was made
again without them, and a test now keeps them out. The held-out check has never been run against any of this.

## How sure

- **It rests on 23 fights with a knockdown and 20 without.** Only one of the 20 ended early.
- **The model still does not tell which fights end early.** On these 43 it does slightly worse than guessing 33 in 100 every
  time, before and after the fix.
- **"On earlier fights only" was added after the first results**, so it is weaker evidence. For Judah it rests on four fights, none
  of them Mayweather's. He gets an average man's rate.
- **The 43 fights are not a random sample.** They are our fighters' fights and their opponents'.
- 21 of the 51 knockdown counts rest on Wikipedia.
- How being hurt and being worn down compare inside `stoppage_from_damage` is still a guess.
- **So few fights leave both settings loose:** `stoppage_per_knockdown` could be 0.11 to 0.74, and `stoppage_from_damage` 0.22 to
  1.57, 8 times in 10. The film's two hundred re-runs now vary both.

## What varying them does to the film

Each re-run draws the two real shares, with and without a knockdown, as loosely as the ranges in the first table say. It then finds
the settings that give them. The rule was written before any film number was seen. Every other error in a re-run is the same as before. The re-runs have since been made
to vary the guards, stances and body-shot cost as well, so `TREATMENT.md` has the current counts.

| In 200 re-runs | Settings fixed | Settings varied |
| --- | ---: | ---: |
| Pacquiao's wins in 100, 8 re-runs in 10 | 26 to 65 | 27 to 65 |
| Pacquiao ahead | 89 | 91 |
| Most fights go to the judges | 200 | 197 |
| After the scare, he wins more on the cards than by stoppage | 186 | 171 |
| Pacquiao's lead shrinks between rounds three and eight | 161 | **158** |

- **The winner hardly depends on these settings.** Varied alone, they move Pacquiao's wins by less than one in 100.
- **One spoken line had to change.** Scene 8 said time "is on Mayweather's side. A little." That wording needs 160 of 200. It now
  says "may be". The line was already softened once, so the bar was not lowered to save it.
