# Handoff to Antigravity: v0.3 audit and held-out validation (DRAFT)

> **A record, kept as it was written.** It describes the first film, 18 minutes long with flat drawings. That film's scene files
> (`scenes/`) and drawing code were removed on December 29, 2026, when the 3D film replaced it. For the film as it is now, read
> [TREATMENT.md](../../matchups/pacquiao-mayweather/TREATMENT.md) and [film3d/README.md](../../film3d/README.md).

**Repo state:** `main`. The P0-3 fix is `881dc15`; the film work (treatment, story export and first
scene) is the commit after it. Not pushed (no remote), so GitHub Actions has never run.

**Changed since the last draft:** P0-3 is fixed. The film has a new plan,
`matchups/pacquiao-mayweather/TREATMENT.md`. Do not build Scenes 3–7 of the old arc.

## The final test: FAIL (Dec 26, 2026)

**Run once on the frozen model, `8186b7e`. Three of six marks were met.** [Every mark, and what it means](final_test.md).

- **Do not change traits, levers, the stance matrix or the simulator because of it** (AGENTS.md, rule 8).
- The levers, learning included, forecast rounds no better than leaving them out. So never write that real fights back up the film's idea
  about solving him. It is what our model says.
- `final_test` in `launch.yaml` is set to `FAIL`, and the page and README say so. Scene 10 says it aloud, and its last line now begins "In our model".

## Two answers, and a late-round fix (Dec 26, 2026)

**The headline is now Pacquiao 44, Mayweather 54, draw 2** (43.7, 54.6, 1.8), on engine 0.6.1. The film and page also give a second
answer, marked as our opinion: with a typical bad night for Mayweather, it is Pacquiao 65, Mayweather 33.

| What changed | Where |
|---|---|
| The argument over blood tests is left out on purpose, and the film, page and README say so | scenes 2 and 10, `launch/`, `README.md` |
| The second answer: Mayweather at the middle of his worse half, using the night-to-night swings we already measured. The engine and the main odds don't know about it | `_in_his_head` in `engine/story.py`, [METHODOLOGY.md, section 7](../../METHODOLOGY.md) |
| Men are now tuned on nights that vary, not on an average night, so late rounds fade as measured, within 0.1% for every man. The late-pace check now allows 1% | `engine/simulate.py`, `stance_matrix.yaml`, `tests/test_simulation.py` |
| The rule that picks the film's fight also asks that all three judges have Pacquiao ahead after nine and that Mayweather just outlands him in round nine. The script says both. It is still fight 27,513,375, now the only one of 40 million that fits | `TWIN_RULE` in `engine/story.py` |
| The chart of blood-test days is gone | `DaysApart.tsx` removed, `InHisHead.tsx` added |

- **Wording rules, held by tests:** the second answer never appears without the first beside it and the words marking it as opinion. No
  "ducked", "scared", "coward" or "proves".
- The final test is for the main answer only.

## BoxRec figures (Dec 26, 2026)

**The headline was then Pacquiao 43, Mayweather 55, draw 2** (43.5, 54.8, 1.8). The owner saved the pages and an AI read the copies. Six
fights have new punch totals and three have full scorecards: [figures, checks and one line left out](boxrec_extract.md).

The final test has been run since (top of this file). The film follows the same fight as before.

## Launch files (Dec 26, 2026)

**Nothing is published yet.** The owner chose to go live after the BoxRec figures are in and the final test has run.

| What | Where |
|---|---|
| Scene 1 now gives four reasons, why each man could win and could lose, with no odds | `nine_rounds_gone.yaml`, `video/src/film/FourReasons.tsx` |
| The web page, and the YouTube title, description, chapters and captions. `make launch` writes them | `matchups/pacquiao-mayweather/launch/`, `engine/launch.py`, `site/`, `docs/launch/` |
| Scene 10 said Pacquiao's chances came out "anywhere from 24 to 63". That is the middle 8 in 10 of the re-runs; they reach from 12 to 82. The line now says so | `what_we_know.yaml` |

- Two claims are barred by a test: that their peaks never overlapped (they did, 2008 to 2010) and that this settles anything.
- `final_test` in `launch.yaml` is set to `FAIL`. After the upload, set `video_id`.
- **The narrator is now Kokoro's "Heart"**, a free voice that may be published. Set it up once with `make voice-setup`. How it says names it
  gets wrong: `pronunciations.yaml`. macOS voices (`VOICE=say`) are for drafts only, because Apple's licence bars publishing them.

## Gemini's independent review, checked and answered (Dec 26, 2026)

**The headline was then Pacquiao 44, Mayweather 54, draw 2.** 11 of the 14 findings hold, 2 partly, and the main claim of 1 (G-01) is
wrong. Point by point, with every test bar that moved: [answer to the review](gemini_review_response.md).

| What changed | Where |
|---|---|
| **A claim below was wrong.** Held-out bouts were not kept out of the stoppage fit: their counts still fed the men's rates. They also helped choose the pull toward average. Both are closed, and tests change their numbers to prove it | `engine/adjusted_rates.py`, `engine/stoppages.py`, `tests/` |
| What the round-four punch costs is measured on the same fights with and without it (`hurt_b`). It is 43 to 53, by stoppages, not 43 to 64 by points | `engine/simulate.py`, `engine/story.py`, scenes 5 to 7 |
| The film follows a new fight, 27,513,375 of 40 million, where all three judges agree with the rounds on screen. **After any change to fighters, stances or settings, run `python -m engine.story --find-fight`** or the story stops | `artifacts/featured_fight.json` |
| The re-runs draw punch and knockdown rates from the fit itself, in mirrored pairs. Pacquiao's range is 24 to 63, and he is ahead in 76 of 200 | `plausible_rates`, `_nudged` |
| Declared misses have floors: `missed_marks` maps each mark to the worst value allowed | `engine/schemas.py`, `backtests.yaml` |
| Reversed reach and missing 10–8 rounds now fail the tests | `tests/test_simulation.py` |
| CI compares every exported file and draws one still from each film scene | `ci.yml`, `video/scripts/film-stills.mjs` |

- **Open, owner's call:** the simulator ignores how easily each man goes down. Using it gives 43 to 55 and cuts early endings from 20 in 100
  to 8.
- **The frozen baseline code was repaired in its own commit.** `derive_baselines` takes the dataset, covers all 8 rates and adjusts them
  for opponents. `without_bout` refits every rate, the average man's included, before a fight is predicted. Reasons are at the top of
  `validation.yaml`. The lock did not change.
- The film is 17:41, with the four reasons added to scene 1. `film_draft_ten_scenes.mp4` is still the 17:12 cut without them.

## A southpaw's edge now comes from a study (Dec 26, 2026)

**Turning southpaw is worth 1 to 2 wins in 100, not 5.** The headline is still 45 to 53. Why and how sure:
[how much a southpaw stance is worth](southpaw_edge.md).

| What changed | Where |
|---|---|
| Southpaws are open to a right hand too: 0.04 for every southpaw style, 0 before for two of them | `stance_matrix.yaml`, `tests/test_simulation.py` |
| Scene 3 shows the study, 52 in 100, under a new "REAL STUDY" label. The "head start" line is gone, and a test keeps it out of the film | `scenes/the_mirror.yaml`, `SouthpawRecords.tsx` |
| Scene 3 is 7 seconds longer, so the film is 17:06 | `TREATMENT.md` |

- **Still a guess:** how open Mayweather's own guard is to a southpaw. The film no longer puts a number on it in scene 3.

## The film's re-runs vary the guards, stances and body-shot cost (Dec 26, 2026)

**The stance "head start" is an assumption, not a finding.** It held in 200 of 200 re-runs only because our model gives Pacquiao no
opening of his own to a right hand. Make him as open as Mayweather and he wins 51 first rounds in 100 whichever way he stands. It
is out of scene 10. Scene 3 said it too, and has since been rewritten (above). The headline is still 45 to 53.

| What changed | Where |
|---|---|
| Every number of every guard and stance, how high the mixed guard is, and the cost of a body shot are off by their own factor: 0.5 to 1.5, 8 times in 10. No data stands behind that size | `_other_guesses` in `engine/story.py` |
| Pacquiao's chances now run from 24 to 69 in 100, not 27 to 65. He is ahead in 99 of 200 | `artifacts/story.json`, scene 10 |
| A new check makes him as open as Mayweather. A test keeps "head start" out of scene 10 | `mirror.if_a_is_as_open_as_b`, `tests/test_story.py` |
| Hands up after the scare is still the best answer in 192 of 200, not 200 | `TREATMENT.md` |

- **A re-run changes how big a guess is, never which way it points.** Learning never hurts a man in our model, and a high guard
  costs him nothing. Findings that rest on those are partly built in.

## Knockdowns now end fights as often as they really do (Dec 26, 2026)

**The headline is Pacquiao 45, Mayweather 53, draw 2, as before. The film's fight ends early 18 times in 100, up from 14.** Engine
0.6.0. Why, how and how sure: [why the model ended too few fights early](early_endings.md).

| What changed | Where |
|---|---|
| Two stoppage settings, fitted to 43 real fights, replace three typed-in numbers | `engine/stoppages.py`, `stance_matrix.yaml`, `engine/simulate.py` |
| The held-out bouts and the past fights are kept out of that fit, and a test checks it (**not fully true until the review above**) | `tests/test_stoppages.py` |
| Marks from prices are judged on a run with nothing forced. Only Mosley is affected: 84.6 against 75, and 73.2 with the hurt | `engine/backtest.py` |
| A bout may declare several missed marks. 2015 now misses two: the winner, and wins on the cards (78.5 against 79) | `engine/schemas.py`, `backtests.yaml` |
| "About three more" is "two or three more" in scene 9, and every number that moved | `scenes/`, `TREATMENT.md` |

- **The held-out bouts leaked into the first trial,** not into the model. The fit was redone without them. See the same file.
- **The model still cannot tell which fights end early.** It only gets the overall rate about right.
- **The film's 200 re-runs now vary both settings,** as far as 43 fights allow (`plausible` in `engine/stoppages.py`). Fights go to
  the judges in 197 of 200, not 200. Scene 8 now says time "may be" on Mayweather's side: that holds in 79% and needed 80%.

## Test marks taken from bookmakers' prices (Dec 26, 2026)

**Nine marks for the four past fights now come from prices printed before each fight. Cotto becomes a third known miss.** The
model and the film did not change.

| What changed | Where |
|---|---|
| Wins: Mosley 72 to 75, Cotto 70 to 69, Judah 65 to 79, 2015 70 to 58. On the cards: Mosley 72 to 75, Judah 70 to 33, 2015 80 to 79. Early endings: Cotto at least 16 to 67, 2015 at most 16 to 28 | `backtests.yaml` |
| A known miss may now be "too few early endings". It excuses that mark only | `engine/schemas.py`, `engine/backtest.py` |
| Cotto must still end early more often than the other three | `tests/test_backtests.py` |

- **The model ended too few fights early in all four past fights, next to the bookmakers.** Partly fixed since, see above.
- **Never tune to these four prices.** They are the test.
- **Weakest source: Judah.** One preview page that does not name its bookmaker.
- Sources, the rule and the marks that still have none: [where the test marks come from](test_mark_sources.md).

## Knockdown rates adjusted for opponents (Dec 26, 2026)

**The headline is now Pacquiao 44, Mayweather 54, draw 2.** The film uses 40,000 fights and says 45 and 53. The verdict is
"Mayweather, just. Don't bet on it." The simulator did not change.

| What changed | Where |
|---|---|
| Knockdown rates are fitted like the punch rates: a man's power, and how easily his rival goes down. Pacquiao 1.15 to 0.89 (0.35 before in 2015), Mayweather 0.35 to 0.42 (0.12 in 2015), average man 0.60 to 0.45 | `engine/adjusted_rates.py`, `fighters/`, `league_average.yaml` |
| Every counted fight now says who went down, with a source: the 34 in a window, the 13 linking fights, and four more of Pacquiao's added for this. 45 knockdowns in 51 fights | `data/punch_totals.yaml`, `data/linking_fights.yaml` |
| Mosley 2010 meets its mark (75.9 against 72, since raised to 75), so its known miss is gone | `backtests.yaml` |
| The film's re-runs let a knockdown rate be 45% off, not 30%. That is what the fit's own ranges say | `engine/story.py` |
| Four lines in scenes 9 and 10, and every number that moved | `scenes/`, `TREATMENT.md` |

- **The method was fixed before the fit, and the four extra fights went in before any simulation.** Mosley passing is a
  result, not the reason.
- 2015's stoppage mark of 16% was a near thing at 15.7%. It is now 28%, see above.
- **21 of the 24 newest counts rest on Wikipedia.** Nothing here is `verified`.

## Two body-shot shares corrected (Dec 26, 2026)

Mayweather goes from 28% to 19.3%, and Pacquiao in 2015 from 20% to 15%. The first one moves the film. The second barely
moves anything.

**The headline then was Pacquiao 46, Mayweather 52, draw 2** (43, 55, 2 before). The film said 47 and 51, and called the
fight a coin toss. The engine did not change.

| What changed | Where |
|---|---|
| Body share 0.193 in both Mayweather files (was 0.28 and 0.24, no source) | `fighters/mayweather_*.yaml` |
| Body share 0.15 in the 2015 Pacquiao file (was 0.20, no source) | `fighters/pacquiao_2015.yaml` |
| The average fighter's body share follows: 0.24 to 0.21, the mean of the seven files | `sports/boxing/league_average.yaml` |
| Mosley 2010 became a declared known miss: 71.2, against a mark of 72. It is not one any more (above) | `backtests.yaml` |
| Scenes 7 to 10 rewritten, and the fight the film follows is now number 29,888 | `scenes/`, `TREATMENT.md` |

- **19.3% is still `placeholder_needs_citation`.** It is CompuBox's career figure for him, seen only in search extracts
  of two sites that refuse automated reading. **A person must open the page before release.**
- **15% is our estimate, not a published figure.** Bradley 2014 is 22 of 198. CompuBox's report on Broner (2019) caps
  Algieri at 46 of 229, so the window is 16% at most. See [the source list](fighter_stat_sources.md).
- **All three Mayweather backtests got slightly worse with 19.3%.** 15% gives back a little: 2015 is now 56 to 41. Both
  numbers were fixed before the runs. Keeping 28% because it scored better would be tuning.
- **Two of the four backtests are known misses today.** 2015 misses the winner mark, and Judah only the early-to-late
  rise. The gate is green because we declared them, not because the model passes.
- **Two test bars are looser, with the wording they guard.** "Time is on his side" became "a little" and needs 80% of
  re-runs instead of 90%. "He can afford that" now needs Mayweather to win at least 5 points more of rounds 9 to 12
  than Pacquiao.

## Engine 0.5.0: no guard change (Dec 26, 2026)

**The headline then was Pacquiao 43, Mayweather 55, draw 2.** The film said 44 and 54.
Two backtest checks failed after the change. The owner decided both (below).

The model had Mayweather swap a shoulder roll for a high guard at about round five. The Judah tape does not
show it ([review](judah_2006_guard_log.md)). Against southpaws he now holds one mixed guard from the first
bell, `mixed_guard_open_stance`, blended from the frame counts. Nothing else in the model changed.

| Check that failed | What happened | What we did |
|---|---|---|
| Judah, early-to-late rise (`engine/backtest.py`) | Right winner, 83.1% (82.5% now). But his rounds rose 13.0 points from rounds 1–4 to 5–12, against a mark of 14. They now rise 11.5 (11.2 over 20,000 fights). The mark has no source | Declared a known miss. It excuses that mark only (`missed_mark`), never the winner. Round-by-round scorecards should replace the mark |
| Backtests respond to the learning settings (`tests/test_backtests.py`) | The result moves 1.4 points, against a mark of 3. The setting changes both men's learning, so it cancels out | The check now switches off Mayweather's learning alone, same 3-point mark. Today Judah moves from 82 to 67 and Mosley from 76 to 60 |

- **`stuck_b` replaces `late_answer_b`** in `run_monte_carlo`. `(2, 4)` starts Slot B's learning four rounds late.
- **`FighterProfile.open_stance_mode`** is the guard a man holds against the other stance. `open_stance_switch_mode`
  still works, because the frozen protocol uses it, but no headline fighter has one.
- **`fighters/mayweather_2015.yaml` still assumes a high guard all night.** Nobody has checked it on tape.
- **Only two fights in 40,000 fit the rule for the film's one fight.** See `TREATMENT.md`, section 1.

## Engine 0.4.0: real punch counts, no handicap (Dec 26, 2026)

**The headline was Pacquiao 41, Mayweather 57, draw 2** (47, 44, 9 before that). Three past fights passed. The
model gets 2015 wrong (Pacquiao 57, Mayweather 40), and says so.

| Change | Where |
|---|---|
| Punch rates come from 38 counted fights, adjusted for who they were earned against. A new rate, `opponent_punches_thrown_per_round`, says how much each man lets others throw | `engine/adjusted_rates.py`, `make adjusted` |
| Each simulated night strays from a man's usual rates as far as real nights do. The size is measured (`night_*_sigma`), net of the luck already in the engine | `engine/simulate.py`, `stance_matrix.yaml` |
| The 2015 injury handicap (0.80, never sourced) is gone. 2015 is a `known_miss` | `backtests.yaml`, `engine/backtest.py` |

With the first two switched off, engine 0.4.0 gives the 0.3.1 results exactly.

- **How the fit was chosen:** only by forecasting first meetings of other fighters. 2015 and the held-out
  bouts were never targets. Adjusting for opponents cuts the typical miss by 15%. A test repeats the search.
- **Backtests never see their own fight.** Each one refits every rate with that bout left out.
- **Why 2015 misses:** Pacquiao threw 35.8 a round, against a forecast of 54.7. Given the real counts, the
  engine picks the right winner in all four backtests, so its scoring is not the problem.
- **`known_miss` is strict.** It excuses one named mark only, and the gate fails if the mark is ever met.
- **Steadier, not settled.** Pacquiao gets 42 to 50 across five reasonable settings, 45 without the
  Wikipedia fights, and 36 to 57 when a random third of the fights is dropped. Shifting three stats per
  fighter by 3% in opposite directions gives 32 or 52 (it used to give 19 or 82).
- **Mosley passed narrowly then:** 73.0 at the standard 3,000 fights and 72.5 at 20,000, against a mark of 72.
  It failed in three of the other four settings. It has since missed, and passed again (above).

**Two what-ifs were added to `run_monte_carlo` for the film.** Both are off by default, and the standard
results are identical without them. `night_seed` changes only how good a night each man has. The other,
now `stuck_b`, holds back Slot B's learning. Scene 9 uses it: each round late gives Pacquiao about 3 more
wins in 100, and at two rounds late he is ahead, just.

**Scene 10 shows two held-out bouts.** It quotes Pacquiao's published punch totals against Clottey and
Margarito (2010) to show how much one man's nights differ. Those totals are part of his published average,
as before. No setting was chosen by how well it forecasts them.

Limits:

- **Weak sources.** The 13 fights in `data/linking_fights.yaml` rest mostly on Wikipedia, and all counts are
  fight totals. No punch rate is `verified`. Heights, reaches and weigh-ins now are, except Judah's weight. 122 fields are
  open: the 90 we had, plus 32 in the four held-out opponents' files. See [the source list](fighter_stat_sources.md).
- **Body shots and late fade are still placeholders.** So are knockdowns, but they now come from counted fights (above).
  Body share matters most. Mayweather's 19.3% is now in use (above). Pacquiao's 24% has support: 25% across two of his five peak fights. His 2015 figure is now 15% (above).
- **Judges' cards for the held-out fights.** All four are saved:
  see [the search](held_out_scorecards.md).
- **Round-by-round punch tables are not available to us.** CompuBox forbids redistribution. BoxingScene, Bad Left
  Hook, ESPN, Rappler and cleveland.com refuse automated reading. Do not use them. The held-out test therefore accepts
  whole-fight totals now.
- **BoxRec counts only when it is read in a way the owner allowed.** The 12 pages and the allowed ways are in
  `data/read_by_hand.yaml`: the owner reads them, Gemini asks once and stops if refused, or an AI reads copies the owner saved. All 12
  have been read. Do not work around a refusal, and do not fill anything from a search summary.
- **The two men's nights are drawn independently.** In 21 fights, one landing better went with the other
  landing worse (correlation -0.44). That is too few to model.

**Done since, in its own commit:** `make derive` and `make holdout` used raw averages, while the engine expects rates adjusted for
opponents. See the top section. Bout rows can now be added.

## Your tasks, in order

1. **Record the roster check.** All 34 bout ids in `matchups/pacquiao-mayweather/validation.yaml`
   have the right opponent and year (Wikipedia's fight records; BoxRec refuses automated reading).
   The file still says unconfirmed, because it may not change alongside data.
   - Roster correct: set its `status: "verified"` with a URL. The lock stays valid.
   - Roster wrong: change it in its own PR, state why, and refresh the lock
     (`python -m engine.observations --digest > matchups/pacquiao-mayweather/validation.lock`).
2. **Ask the repo owner about reuse rights** before committing CompuBox tables (see below).
3. **Check his guard on other southpaw tapes:** Corley (2004), Ortiz (2011), Guerrero (2013) and Pacquiao
   (2015), the same way as the Judah review. Also log what his hands do as the left arrives. It matters:
   hands low all night makes Pacquiao the favourite, 56 to 42. Report it even if it is wrong.
4. **Collect the sourced fields** (biometrics, camp records, mechanism proxies, and the
   divisional averages in `sports/boxing/league_average.yaml`, which now anchor every fighter).
5. **Fix the protocol first** (see above), then **collect bout rows** into `data/bouts/<bout_id>.yaml`. Format: `data/bouts/README.md`.
6. **Fill baselines from the rows:** `make derive`, copy the values, mark `verified`.
7. **Held-out opponents: done.** Their files are built ([sources](fighter_stat_sources.md#the-four-held-out-opponents)), and the
   held-out test now hides whatever they did after the bout being predicted. Hatton and Margarito still need punch totals
   from [one more earlier fight each](held_out_scorecards.md#how-to-finish). Adding totals moves every fitted rate, so run
   `python -m engine.story --find-fight` and render the film again afterwards.

## Status

| Work | Verdict |
|---|---|
| Collecting the 122 unverified fields | **GO** (baselines only through bout rows) |
| Film scenes | **All ten built** on engine 0.6.1, about 18 minutes. Scene 7 now shows the Judah count and says we were wrong about the guard change. Not final: re-record and render once the fighter numbers settle |

## Rules

- Never type a punch count, score, record or URL from memory. Open the source.
- A round table is complete or absent. If punch data does not exist, set
  `punch_data_unavailable` to what you searched.
- The four held-out bouts are never tuning data: Mayweather vs. De La Hoya (2007),
  Mayweather vs. Hatton (2007), Pacquiao vs. Clottey (2010), Pacquiao vs. Margarito (2010).
- Do not change traits, levers, the stance matrix or the simulator because of
  `make holdout` output.
- Protocol files (`validation.yaml`, `validation.lock`, `engine/holdout.py`,
  `engine/observations.py`) never change in the same PR as model or data files.

## How validation now works

```
data/bouts/*.yaml ──► derive baselines ──► fighters/*.yaml  ('verified' must match)
 (sourced rows)            │
                           └─ predicted bout removed ──► simulate ──► score vs. cards & punches
                                                                        │
                                  validation.yaml (frozen pass marks) ──┴─► PENDING / PASS / FAIL
```

| Pass mark (held-out bouts) | Limit |
|---|---|
| Mean round Brier score (coin flip = 0.50) | ≤ 0.40 |
| Worst single bout | ≤ 0.60 |
| Median error, punches thrown per round | ≤ 15% |
| Median error, connect rate | ≤ 15% |
| Actual winner given ≥ 50% | 3 of 4 |
| Psychology levers beat a levers-off run | required |

`PENDING` or `FAIL` blocks `make release-render-pilot` and release tags. It does not block `make ci`.

## Open model defects

- **P0-3, fixed in `881dc15`.** Against a league-average opponent, every fighter now reproduces
  their own output, accuracy, defence, late-round fade and knockdown rate. In the synthetic test
  where real bouts match the fighter files exactly, held-out errors fell from 33% and 26% to 5%
  and 4%, and the verdict from `FAIL` to `PASS`. Thresholds, levers and traits were not changed.
  The headline moved to Pacquiao 47.3, Mayweather 44.2, draw 8.5 (since replaced, see above).
- **P0-4, narrower: the 80% band covers lever uncertainty only.** Published 41–48% for Pacquiao; about
  25–65% when fighter stats and traits are also varied (assumed errors, not measured ones). It was 12–94%.
  Most of it is still punch statistics: varied alone, those give 24–66%, and the levers alone 41–45%.

Smaller open items:

- Corner synergy only multiplies the adaptation slope, so there are six independent levers.
- `config_hash` ignores lever P10/P90, correlation, draw counts, rounds and judges.
- `verified` checks only the URL's format, including on bout rows.
- The evidence-tier downgrade is now blocked for measured baselines only.
- The Hick's Law badge says "verified" over modeled values.
- A YAML-only PR fails the stale-artifact step before the delta report is written.
- `npm ci` without media empties the tracked `assetManifest.json`. Do not commit that.

## Limits of the held-out test

- **The punch totals were known first.** It was changed to accept whole-fight totals after we had read them. The pass marks
  were already fixed and did not move. Totals test nothing about body shots or late fade.
- A headline fighter won all four bouts, and only De La Hoya is expected to be close (general
  knowledge). Always favoring the headline fighter would pass the winner mark.
- The pass marks are judgment calls, fixed before any data.
- The headline fighters' baselines include rows from held-out bouts; each bout is removed only
  while it is being predicted.
- The CI guard runs on pull requests. A direct push to `main` bypasses it.
- The bout format handles decisions and stoppages up to 12 rounds, not disqualifications.
  Record a technical decision as `decision` with its `ending_round`.

## Needs the repo owner

- **BoxRec's terms.** We could not read them, because the site refuses our reader. Check them before the repo is public.
- **Reuse rights.** `DATA_LICENSE.md` requires checking rights before republishing complete
  third-party tables. Per-round CompuBox rows in a public repo are exactly that.
- **Availability: checked, and the answer is no.** The protocol now accepts whole-fight totals for volume and
  accuracy instead. Testing late-round fade and body shots would still need CompuBox's written permission
  for the round tables.
