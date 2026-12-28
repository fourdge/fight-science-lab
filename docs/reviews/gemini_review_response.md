# Answer to the independent review of `cdd76f1`

December 26, 2026. Answers [Gemini's report](gemini_independent_review.md). Every finding was checked by running the code or
opening the source, not taken on trust.

**The review was right that the film was not ready. Of 14 findings, 11 hold, 2 are partly right, and the main claim of 1 is wrong.**
Twelve are fixed in full or in part. The headline moves by one: Mayweather **54**, Pacquiao **44** (it was 53 and 45).

## Still open

1. **How easily each man goes down.** The simulator ignores it, and has each man flooring the other more than twice as often as
   the counts suggest. Correcting it would more than halve early endings, which are already too few. The owner decides (G-01).
2. **No real fight has shown that the simulator beats a simple formula.** That needs round-by-round punch counts (G-07).
3. **The 2015 fight is still a miss.** The model gives Mayweather 46 in 100, against bookmakers' 58 and our floor of 42. His wins on the
   cards now meet their mark, but only just: 79.8 against 79.

## Finding by finding

| | Finding | Verdict | What we did |
| --- | --- | --- | --- |
| G-01 | Calibration breaks two settings and inflates Mayweather's knockouts | **Main claim wrong**, symptom real | Explained. One open decision |
| G-02 | Scene 5 mistakes coincidence for cause | **Right, and the most important** | Recomputed, scene rewritten |
| G-03 | Held-out fights leaked into the settings | **Right** | Fixed for every shared setting, and in the frozen code |
| G-04 | Scene 9 draws the deleted guard change, and its scorecards clash | **Right, and worse than reported** | Redrawn. New featured fight |
| G-05 | Labels hide what is simulated or drawn | **Right**, though one label, not a release blocker | Fixed |
| G-06 | Deliberate bugs pass every test | **Right for two of four** | Two tests added |
| G-07 | A short formula picks the same winners | **Right** | Said plainly in the methodology. Not rebuilt |
| G-08 | The papers do not support the equations | **Right** | Marked as ideas only |
| G-09 | The 200 re-runs are drawn badly | **Right** | Redrawn from the fit itself |
| G-10 | "Two nights" compares two different opponents | **Right** | Replaced with a real rematch |
| G-11 | Scene 7 leaves out the tape count's weak points | **Right** | Now spoken |
| G-12 | Test bars were loosened after failures | **Right on the facts** | Declared misses now have floors |
| G-13 | Sources hidden in comments | **Right** | Sources are now checked fields |
| G-14 | CI does not cover the film | **Partly right** | Closed the real gaps |

## The ones that matter most

### G-02: what one punch is worth

The scene said a hurting punch takes Pacquiao from 43 wins to 64, mostly on points. That compared fights where the punch landed with
different fights where it did not. It lands more often on Pacquiao's better nights, so his good nights were counted as the punch's
work. Now the same 40,000 fights are run twice, without it and with it:

| Of 100 | Without | With | With, if Mayweather hears the bell |
| --- | ---: | ---: | ---: |
| Pacquiao wins | 43 | 53 | 49 |
| by stoppage | 7 | 17 | 9 |
| on the cards | 36 | 36 | 40 |

The old insight was backwards: the gain is stoppages, not points. That changed scenes 5, 6 and 7. The right advice in the corner now puts
Mayweather back in front (55), where the film used to say it was not enough.

One correction to the review. Its suggested fix, the existing forced hurt, is harder than an ordinary punch and earns extra from the
judges, so it would overstate the effect. We added an ordinary one.

### G-03: the held-out fights

Two leaks. The four fights were used to choose how strongly each man's rates are pulled toward average, and in the rates behind the
stoppage fit. The handoff said a test kept them out. It checked only the list of fights being matched, so that claim was wrong. Now
they are hidden from every shared setting, and tests change their results and check that nothing moves. They still count toward the
two men's own rates, as the protocol allows.

The frozen baseline code was repaired in its own commit, as our rules require. It now covers all eight rates and adjusts them for
opponents, so round-by-round tables and published totals mean the same thing. Doing that turned up one leak the review did not
list: the average man was fitted with the predicted fight's own counts. He is now fitted again without it. No tables exist yet, so
no number moved. One small trace remains: the average man's body-shot share is the mean of our seven files, and Pacquiao's share in
them comes from two held-out fights.

Hiding them moved the pull on accuracy and knockdowns, and with it every fitted rate. The verdict on the held-out fights is still
`PENDING`, and they have still never been simulated.

### G-04: the fight the film follows

- **The drawing.** Fixed. Both halves now show the same guard. On the left he moves his head.
- **The scorecards.** After nine rounds only one of the three judges had Pacquiao ahead, while the film showed him ahead by one. No fight in
  40,000 met a rule strict enough to fix that, so we searched 40 million. Two fit. In the chosen one all three judges have
  Pacquiao one or three points up after nine, and round four is the only time either man is hurt.

The rule was tightened once after a first pick, which also had Mayweather hurt in round three. The odds were not looked at.

### G-01: why calibration is not broken

- **What calibration does.** It gives each man his own measured rates back against an average opponent. A setting then says how *this*
  matchup differs, so turning fatigue up cannot lower rates that were counted while he was tiring. That is why a setting can look as if it
  works backwards. It is now explained in [the methodology](../../METHODOLOGY.md), section 5.
- **It does not inflate Mayweather's knockdowns.** With no simulator at all, the fitted counts already have the two men flooring each
  other equally often: 0.13 times in twelve rounds each, or 0.18 against 0.15 in Mayweather's favour on the reviewed version. Pacquiao
  hits harder, but Mayweather hardly ever goes down.
- **What is real.** The simulator gives about 0.32 each, because it leaves out how easily each man goes down. In a trial, adding it took
  the headline from 54–44 to 55–43. Early endings fell from 20 in 100 to 8. All four past fights then ended early even less often, next
  to bookmakers who already expected more, and Cotto fell through its floor.
- **The narrow bands in `report.md` are real too.** They cover the seven settings only. The report now says so and points to the wide range.

## The rest, briefly

- **G-05.** The survival number is labelled `SIMULATED`. Every real fight says "Movement is drawn, not recorded".
- **G-06.** Reversed reach and missing 10–8 rounds now fail the tests. We broke both on purpose to check. Fight weight is recorded but not
  used, and the schema says so. Pacquiao learning faster than Mayweather is an input someone chose, not a bug a test should catch.
- **G-08.** The paper on where boxers look now has its own source on screen. The southpaw size is described as our judgement.
- **G-09.** Pacquiao's range is now 24 to 63 in 100 (it was 24 to 68), and he is ahead in 76 of 200 re-runs, not 97. The film says "punch
  rates", not "punch counts".
- **G-10.** Marcos Maidana landed 221 on Mayweather in May 2014 and 128 in September. Neither fight is held out.
- **G-11.** The film now says "An AI did the counting. In 116 of them, it couldn't tell." The [tape review](judah_2006_guard_log.md) adds that
  the second coder saw only 20 of those 116.
- **G-12.** Floors: Cotto 48 early endings (now 51), Judah 8 points (now 10), 2015 42 wins (now 46). The numeric check on settings is back.
- **G-13.** Not changed: the list of refused sites in the tests covers punch counts only, and the film still cites ESPN and Yahoo news stories.
- **G-14.** CI already ran the film's numbers. It did not compare the exported files or draw any film scene, and now does both. The
  report and the film still use different run lengths, and the report explains the one-point difference.

## Bars we moved, so nobody has to find them

| Bar | Before | Now | Why |
| --- | --- | --- | --- |
| Adjusting for opponents must improve pace forecasts by | 10% | 8% | With held-out fights hidden it improves by 9.8% |
| "Only a little" slower from body shots | keeps over 90% of his pace | under five punches a round | It is 89% at the highest cost we allow, or about four punches |
| "After three rounds, it's close" | within 5 | line removed | It is 46 to 52 |
| "Nearly half the time, he was ahead" | 40% or more | line now gives the count, 76 of 200 | It is 38% |

**The case for adjusting for opponents is weaker than it looked.** The typical error falls 10% for pace and 16% for accuracy, but the adjusted
forecast is the closer one in only 22 of 41 forecasts for pace and 26 of 41 for accuracy.

## Not checked

The review's suspicions (its section 4) need a person or data we do not have: what Mayweather's hands do as a left arrives, two pages that
refuse our reader, and round-by-round counts. They are still open.
