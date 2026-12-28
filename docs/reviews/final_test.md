# The final test: the model failed

**Run once, on December 26, 2026, on the frozen model (`8186b7e`, engine 0.6.1).** It met three of its six pass marks and missed three. The
marks were fixed before any punch counts were collected, and nothing in the model has changed since the run. Full output:
[final_test.json](../../artifacts/final_test.json).

| Pass mark | Limit | Result | |
|---|---|---|---|
| Average error on who wins each round (a coin flip scores 0.50) | 0.40 or less | 0.314 | Met |
| The same, in the worst single fight | 0.60 or less | 0.680 | **Missed** |
| Typical error on punches thrown | 15% or less | 22.6% | **Missed** |
| Typical error on the share that land | 15% or less | 13.0% | Met |
| Real winner given at least 50 in 100 | 3 of 4 | 4 of 4 | Met |
| Our levers forecast rounds better than leaving them out | Must be lower | 0.314 with them, 0.312 without | **Missed** |

| Fight | Chance we gave the real winner | Round error | Rounds the judges gave the other man |
|---|---|---|---|
| Mayweather–De La Hoya 2007 | 89 in 100 | 0.680 | 2, 3, 4, 7 and 12 |
| Mayweather–Hatton 2007 | 87 in 100 | 0.203 | 5 |
| Pacquiao–Clottey 2010 | 83 in 100 | 0.170 | 3 |
| Pacquiao–Margarito 2010 | 80 in 100 | 0.175 | 6 |

## What each miss means

1. **The levers add nothing we can show.** These seven settings cover learning, overload, composure, risk, fatigue, the corner and the camp.
   With all of them off, the round forecasts are very slightly better. The gap is tiny, so this doesn't show they are wrong. It shows no
   sign that they help. **The film's main idea, that the fight turns on how long Mayweather takes to solve him, rests on one of them.** It
   is still what our model says. It is not something real fights have backed up, and scene 10 says so.
2. **It was too sure of itself against De La Hoya.** It gave Mayweather nearly nine in ten of every round. Most judges gave him seven of
   the twelve.
3. **It misjudged how busy fights would be.** De La Hoya was within 4%. The other three were out by 16% to 42%. Clottey was the worst:
   we also had Pacquiao landing about 40 in 100 against him, and he landed 20.

**All four winners is weaker than it sounds.** Anyone who picked Mayweather and Pacquiao every time would score the same.

## Limits of this test

- Four fights and 45 scored rounds is small.
- We had read the four fights' punch totals before the test was changed to accept them. The pass marks were already fixed.
- Whole-fight totals can't test body shots or late fade.
- It tests the main model only, not the "in his head" what-if.
- Pacquiao and Mayweather at their peaks never fought, so no test can say how accurate our odds for that fight are.

## What happens now

- **The model stays as it is.** Changing it to do better on these four fights would make the test worthless.
- These fights are now seen. A future model needs new ones, with marks fixed before anyone looks.
- `make release-render-pilot` and release tags stay blocked, because they need a pass.
