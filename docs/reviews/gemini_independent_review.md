# Independent Review of Fight Science Lab (`cdd76f1`)

Reviewed commit: `cdd76f1` (`HEAD` of `main`)
Reviewer copy: isolated clone in a temporary directory; original repository untouched except for this report.
Film reviewed: `video/out/film_draft_ten_scenes.mp4` (17:05.6, 1920×1080, 30 fps), watched in full alongside `matchups/pacquiao-mayweather/scenes/*.yaml`, `video/src/data/filmScenes.json`, `video/src/compositions/Film*.tsx`, and `artifacts/story.json`.

---

## 1. Verdict

**No — the film is not ready to publish.**

The software craftsmanship, reproducibility, and willingness to publicly retract an unsupported claim (Scene 7) are unusually good. The inferential foundation underneath the film is not. Inside the simulator, the self-consistency normalizer (`matchup_norms`) breaks the physics of two levers, inflates Mayweather's knockout rate above Pacquiao's, and cancels out `simulation.json`'s own sensitivity analysis. Inside the film, the centerpiece Round 4 insight ("It doesn't finish Mayweather. It takes away rounds he needed") is an observational selection-bias artifact that states the exact opposite of the simulator's true causal effect, and Scene 9 visually animates the very Round 5 guard switch Scene 7 just retracted. On top of that, the four held-out bouts still leak into stoppage fitting and regularization, and 4 of 7 deliberate bugs passed every check in CI.

**Three things to fix first:**

1. **Fix `matchup_norms` and the causal Round 4 calculation (`G-01`, `G-02`).** Stop recalibrating away levers and inflating Mayweather's knockdowns (`norm_b.knockdown = 1.67` vs. `norm_a.knockdown = 0.78`), or strip the unused psychological machinery down to what the data actually identifies; and replace Scene 5's observational conditioning (`engine/story.py:414`) with the true causal shock intervention (`forced_shock_round_on_b=4`) — then rewrite Scene 5 to match what the model actually does.
2. **Plug all held-out bout leakage and unify the validation protocol (`G-03`).** Exclude `holdout_bouts` inside `engine/stoppages.py:98` (`_pairing`) and `engine/adjusted_rates.py:169` (`forecasts`), remove Clottey/Margarito from Peak Pacquiao's body-shot prior, and repair `engine/observations.py` so it includes `opponent_punches_thrown_per_round` and matches the opponent-adjusted rates `simulate.py` actually consumes.
3. **Fix the film's visual, scorecard, and honesty-label contradictions (`G-04`, `G-05`).** Remove the `HIGH_GUARD` vs. `SHELL` switch from Scene 9 Round 5 (`FilmTwoEndings.tsx:406`, `exchanges.ts:100`), fix the impossible 5-round scorecard swing on Judge 1 and zero-clinch Round 4 in Fight 29,888, change Scene 5 `the_hold` from `ILLUSTRATED` to `SIMULATED`, and add `"Movement is drawn"` to `REAL FIGHT` overlays.

---

## 2. Findings

### G-01. Self-consistency recalibration (`matchup_norms`) flips two levers backwards, makes Mayweather stop Pacquiao more often than Pacquiao stops Mayweather, and cancels out `simulation.json` uncertainty
Severity:    blocks release
Area:        B
Status:      new (internal notes dismissed `0.30 > 0.29` knockdowns in `docs/reviews/fighter_stat_sources.md:155-160` and noted Pacquiao slows less than usual in `TREATMENT.md:309`, without identifying `matchup_norms` as the cause or seeing the inverted lever signs)
Where:       `engine/simulate.py:254-388`, `engine/simulate.py:617-623`, `engine/simulate.py:704,786-787`, `artifacts/simulation.json`, `artifacts/story.json`
Evidence:    Running `run_monte_carlo` on `cdd76f1` (10,000 bouts, `seed=42`) with default recalibrated `matchup_norms` vs. fixed baseline norms:
             - `hick_overload_breach_gain` (`0.0 -> 0.90`): Pacquiao win prob moves **DOWN** `45.01% -> 43.07%` with recalibration (contradicting `data/psychology/mechanisms.yaml`, where Hick's Law favors the pressure fighter), vs. **UP** `42.61% -> 45.63%` with fixed norms.
             - `central_governor_fatigue_gain` (`0.0 -> 0.70`): Pacquiao win prob moves **UP** `37.39% -> 50.37%` (+13.0 pp) with recalibration, vs. **DOWN** `50.82% -> 38.56%` (-12.3 pp) with fixed norms — a 25 pp sign reversal. Because `norm_a.volume[11] = 0.4122` (2.43× inflation against an average opponent), Pacquiao fades half as much against Mayweather as usual (`0.95` vs. `0.90` in `story.json` `late_fade`; `a_slows_more_than_usual = 6.0%`).
             - Knockdown inflation: `norm_b.knockdown = 1.6722` vs. `norm_a.knockdown = 0.7815` (a 2.14× relative boost for Mayweather). Even though Peak Pacquiao's input `knockdown_rate_per_12_rounds` is `0.89` vs. Peak Mayweather's `0.42`, Peak Mayweather scores MORE knockdowns (`0.293` vs. `0.291`) and a **25% higher KO/TKO rate (`10.03%` vs. `8.02%`)** in `artifacts/simulation.json`.
             - Recalibrating on every parameter change cancels out `simulation.json`'s own sensitivity, ablation, and credible bands: `simulation.json` prints an 80% Pacquiao band of `41.5%–48.7%` (7.2 pp wide), and 6 of 7 levers move Pacquiao by ≤1.16 pp (`adaptation_learning_slope` ablation is `+3.21 pp`), whereas `story.json` freezes `norms` for `_b_never_learns` (+20 pp!) and reports a `24.0%–68.2%` band (44.2 pp wide). Changing Peak Pacquiao's `perceptual_download_skill` from `0.50` to `0.95` (faster than Mayweather's `0.90`) moves the headline by only `+0.17 pp` (`43.96% -> 44.13%`).
Why it matters: The simulator's core mechanics work backwards under its own calibration step, it produces a historically implausible Mayweather-KO-advantage hidden from the film, and `artifacts/simulation.json` / `artifacts/report.md` report a falsely narrow uncertainty band and muted lever effects that contradict `artifacts/story.json`.
Fix:         Remove per-run `matchup_norms` recalibration of levers and knockdown scaling; calibrate fighter baselines cleanly once against a neutral reference without letting a multiplicative hack rescale knockdowns by 2.14× or cancel out lever perturbations, and enforce directional monotonicity tests under the same calibration path used in production.
Would prove this wrong: Showing that `hick_overload_breach_gain` and `central_governor_fatigue_gain` move win probability in their documented physical directions without freezing `norms`, and that Peak Pacquiao (`0.89` KD/12) has a higher simulated KO/TKO rate than Peak Mayweather (`0.42` KD/12).
Confidence:  high

### G-02. Scene 5 ("The Scare") mistakes observational selection bias for a causal effect and states the exact opposite of what the simulator actually does
Severity:    blocks release
Area:        B, E
Status:      new (`TREATMENT.md:191-193` calls Scene 5 `"The safest scene in the film"`)
Where:       `engine/story.py:414-436`, `matchups/pacquiao-mayweather/scenes/the_scare.yaml:58-68`, `video/out/film_draft_ten_scenes.mp4` (`06:22–06:42`)
Evidence:    In `engine/story.py:414-436`, `_scare()` does NOT simulate landing a Round 4 punch. It splits the 38,205 simulated bouts reaching Round 4 observationally into `hurt = there & fights["hurt_b"][3]` (`n = 2,875`) vs. `unhurt = there & ~fights["hurt_b"][3]` (`n = 35,330`), and counts `rounds_b = (fights["took"][3:] < 0).sum(axis=0)` (which also includes Round 4 itself — 9 rounds, not the "Eight rounds left" spoken in `the_bell`).
             Running the exact same 40,000-bout `seed=42` trace in the clean clone proves severe selection bias from night-to-night random form:
             - **Before Round 4 even happens (Rounds 1–3):** in the observational `hurt` subset, Mayweather was ALREADY losing (`1.18` rounds won in R1–3 vs. `1.54` in `unhurt`, `-0.36` rounds pre-scare).
             - **Observational (`story.json` / Scene 5):** Pacquiao goes `43.3% -> 64.3%` (`+21.0 pp`), stoppages `5.8% -> 18.4%` (`+12.6 pp`), decisions `37.5% -> 46.0%` (`+8.5 pp`), Mayweather R5–12 distance rounds `4.35 -> 3.06` (`-1.29` rounds; `4.91 -> 3.34` including R4).
             - **True causal intervention (`forced_shock_round_on_b=4` on all 38,205 bouts reaching Round 4):** Pacquiao goes `44.9% -> 56.8%` (`+11.9 pp`), stoppages `6.8% -> 18.3%` (`+11.5 pp`), **decisions `38.2% -> 38.5%` (`+0.3 pp`)**, and Mayweather R5–12 distance rounds `4.26 -> 3.83` (`-0.43` rounds).
Why it matters: Scene 5's entire thesis — `"Land that punch, and he wins 64. Only 18 are stoppages. The rest go to the judges. It doesn't finish Mayweather. It takes away rounds he needed"` — is false. Causally in this simulator, **97% of Pacquiao's win-rate jump (`+11.5` of `+11.9 pp`) IS finishing Mayweather by stoppage**, while Pacquiao's decision win rate barely moves (`+0.3 pp`).
Fix:         Compute `_scare()` causally by comparing paired runs with and without `forced_shock_round_on_b=4` (same seed, same night draws), slice `rounds_b` on `r+1:` for remaining rounds (R5–12), and rewrite Scene 5's conclusion to match the causal output.
Would prove this wrong: Showing that `forced_shock_round_on_b=4` on the 38,205 bouts reaching Round 4 increases Pacquiao's decision win share by ~8.5 pp and cuts Mayweather's R5–12 rounds by ~1.3 rounds rather than `+0.3 pp` and `-0.43` rounds.
Confidence:  high

### G-03. The four held-out bouts still leak into stoppage fitting, rate-fit regularization, night-to-night variance, fighter baselines, and Scene 10, refuting the claim that a test keeps them out
Severity:    blocks release
Area:        B, C
Status:      known but understated (`docs/reviews/claude_v03_handoff.md:180` notes `make holdout` protocol is stale, but `docs/reviews/early_endings.md:72-76` and `claude_v03_handoff.md:45` explicitly claim `"The held-out bouts and the past fights are kept out of that fit, and a test checks it"` — which is false)
Where:       `engine/stoppages.py:98`, `tests/test_stoppages.py:25-30`, `engine/adjusted_rates.py:169-177`, `engine/observations.py:19-27`, `fighters/pacquiao_peak_2008_2010.yaml:77`
Evidence:    Four separate held-out leakage paths exist in `cdd76f1` (tested without ever simulating the 4 held-out bouts):
             1. **`engine/stoppages.py:98` (`_pairing`)**: excludes `backtests.bouts` only, forgetting `validation.holdout_bouts`. `tests/test_stoppages.py:25-30` (`test_changing_a_held_out_result_changes_nothing`) only perturbs `rounds_fought` and only checks `real()`, never `simulated()` or `choose()`. Perturbing `knockdowns_scored` and `punches.landed` on the 4 held-out bouts left `real()` identical (`True`), moved `stoppages.simulated()` across the 43 non-held-out fights (`early: 0.332 -> 0.414`, `knockdown: 0.545 -> 0.652`, `early_if_knockdown: 0.567 -> 0.600`, `early_if_none: 0.050 -> 0.067`), and changed `stoppages.choose()` from `{'stoppage_per_knockdown': 0.53, 'stoppage_from_damage': 0.38}` to `{'stoppage_per_knockdown': 0.51, 'stoppage_from_damage': 0.27}` (a 29% swing in `stoppage_from_damage`).
             2. **`engine/adjusted_rates.py:169-177` (`forecasts`, feeding `choose` and `typical_miss` / `night_*_sigma`)**: drops `held_out` from the *output* list `out`, NOT from the *training* list `known = [r for r in data if {r.man, r.rival} != pair]`. Perturbing the 4 held-out bouts moved `typical_miss(ACCURACY)` from `0.3790` to `0.4213` and `typical_miss(KNOCKDOWNS)` from `0.8801` to `0.8973`.
             3. **`fighters/pacquiao_peak_2008_2010.yaml:77`**: `body_shot_share_of_landed: 0.24` is derived exclusively from Clottey 2010 (108/246) and Margarito 2010 (73/474) (`docs/reviews/fighter_stat_sources.md:202-206`), both of which are held-out bouts.
             4. **`engine/observations.py:19-27`**: `TOLERANCE` and `derive_baselines()` omit `opponent_punches_thrown_per_round` (only 7 of 8 baselines) and compute raw unadjusted averages, whereas `simulate.py` consumes opponent-adjusted rates — so the frozen held-out protocol cannot even isolate all 8 fighter baselines or match the engine's input convention.
Why it matters: The pre-registered held-out evaluation is already contaminated before it has ever been run, and the codebase carries a false passing test (`test_changing_a_held_out_result_changes_nothing`) giving false confidence that leakage was closed.
Fix:         Exclude `validation.holdout_bouts` in `engine/stoppages.py:98` (`_pairing`) and `engine/adjusted_rates.py:169` (`known`), upgrade `test_stoppages.py` to perturb punches/knockdowns and assert `simulated()` and `typical_miss()` are invariant, and in a dedicated protocol commit add `opponent_punches_thrown_per_round` and opponent-adjustment support to `observations.py`/`holdout.py`.
Would prove this wrong: Running the perturbation script on `engine/stoppages.py` and `engine/adjusted_rates.py` and observing identical `simulated()`, `choose()`, and `typical_miss()` outputs.
Confidence:  high

### G-04. Scene 9 ("Two Endings") visually depicts the deleted guard switch in Round 5 and displays scorecards that contradict its own narration
Severity:    blocks release
Area:        E
Status:      new (`TREATMENT.md:27,346` asserts `"The guard no longer matters here"` and prints `117–111, 115–115, 115–113` vs. `116–112 × 3` without noticing either contradiction)
Where:       `video/src/compositions/FilmTwoEndings.tsx:277,394-410`, `video/src/film/exchanges.ts:97-112`, `artifacts/story.json` (`twins`), `video/out/film_draft_ten_scenes.mp4` (`12:52`, `13:34`)
Evidence:    Three direct contradictions between the film's visuals/numbers and its narration around Fight 29,888:
             1. **Deleted guard switch still animated (`13:34`):** `FilmTwoEndings.tsx:406` passes `BLOCKS_IT` (`exchanges.ts:97-105`, which puts Mayweather in `HIGH_GUARD` — both gloves raised in front of his face) for the left (`on_time`) half and `WALKS_ONTO_IT` (`SHELL` — front glove down at his waist) for the right (`late`) half. Visually inspecting the rendered 1080p frame at `13:34` confirms Mayweather uses a high guard on the left and a low Philly Shell on the right — directly contradicting Scene 7 (`we_got_it_wrong`), which just told the viewer he did NOT change guard! Meanwhile, in `story.json`, Round 5 differs by only 2.3 landed punches (`12.0` vs. `14.3`, `b_hurt: false`), yet the right side plays a red flash and knockout-style impact burst (`"The same left hand finds his chin"`).
             2. **Contradictory scorecards (`12:52`):** Scene 9 (`nine_gone`, `12:01`) states `"Pacquiao leads, five rounds to four. To win, Mayweather needs all three."` Then `decision` (`12:52`) displays `117–111, 115–113, 115–115 (Majority decision)` for Mayweather on the left vs. `116–112, 116–112, 116–112 (Unanimous decision)` for Pacquiao on the right, followed by `"Only these two [rounds 5 and 6] are different."` With zero knockdowns, a judge who finished `117–111` (9–3) had Mayweather ahead `6–3` after nine (never needing all three), and flipping from `111–117` to `116–112` is a **5-round swing** on Judge 1 (caused by `rounds[r].won_by` tracking only the majority judge while individual judges flipped 5 rounds due to margin shifts in R2, R4, R5, R6, R7).
             3. **Zero clinching in "He holds" (`story.json` `twins.on_time` Round 4):** Scene 5 (`the_hold`) describes Fight 29,888's Round 4 scare with `"He doesn't swing back. He holds."` In `story.json`, Round 4 of Fight 29,888 has `clinch_share: 0.0` (`pocket_share: 0.0`) and Mayweather outlanded Pacquiao `15.0` to `13.2`.
Why it matters: Any attentive viewer or boxing expert immediately sees Mayweather raising a high guard in Scene 9 right after Scene 7 proved he didn't, and catches scorecards (`117–111` flipping to `112–116`) that are arithmetically impossible under a two-round swing.
Fix:         Animate Round 5 with identical mixed-guard posture on both halves (differing by slip/parry timing rather than `HIGH_GUARD` vs. `SHELL`), pick a twin bout where individual judge cards are consistent with the narrated round counts (and `clinch_share > 0` in Round 4), or explain judge-vs-majority variance explicitly.
Would prove this wrong: Opening the 1080p frame at `13:34` and finding matching guards on both sides, or demonstrating how flipping 2 rounds with 0 knockdowns can change a judge's card from `111–117` to `116–112`.
Confidence:  high

### G-05. Scene 5 mislabels a simulated statistic as `ILLUSTRATED` (hiding the unverified-stats warning), and all seven `REAL FIGHT` beats animate invented choreography without saying movement is drawn
Severity:    blocks release
Area:        E
Status:      new
Where:       `matchups/pacquiao-mayweather/scenes/the_scare.yaml:33-42`, `video/src/film/Overlays.tsx:6-18`, `video/out/film_draft_ten_scenes.mp4` (`06:08–06:12`, plus all 7 `real_fight` beats)
Evidence:    - `the_scare.yaml:33-42` (`the_hold`) sets `shows: "illustrated"`, rendering the grey `ILLUSTRATED` tag (`"Movement is drawn, not recorded"`) while displaying huge text **`90 times in 100 simulated scares, he survives the round`** (`06:08–06:12`) and speaking `"{survives} times in a hundred, he hears the bell."` Because it is not tagged `SIMULATED`, the mandatory `"Fighter stats not yet verified"` disclaimer disappears right when a simulated model output is shown.
             - In `video/src/film/Overlays.tsx`, the green `REAL FIGHT` tag reads only `"Drawn from <source>"` (no `"Movement is drawn, not recorded"` notice), even though all 7 `REAL FIGHT` beats (2015, Judah 2006, Márquez 2004, Mosley 2010, Leonard–Hearns 1981, Judah tape 2006, Cotto 2009/2012) play animated cartoon fighters executing invented punches and knockdowns. In Scene 7 `the_count` (`09:03`), the narrator says `"Zab Judah again, 2006. This time, on tape. We froze it 240 times"` under a green `REAL FIGHT` badge while showing cartoon silhouettes rather than real stills.
Why it matters: The film's credibility rests heavily on its visual honesty system (`ILLUSTRATED` / `SIMULATED` / `REAL FIGHT` / `REAL STUDY`). Mislabeling a simulated number hides the unverified-data warning, and `"Drawn from ..."` is ambiguous English (viewers read "derived from", not "illustrated by cartoonists").
Fix:         Change `the_hold` in `the_scare.yaml:36` to `shows: "simulated"` (or split the simulated survival stat into `the_cost`), and change `REAL FIGHT` subtitle wording to `"Facts from <source>; figures illustrated"` (especially on `the_count`, where freeze-frames are category diagrams, not actual stills).
Would prove this wrong: Showing that `90 times in 100 simulated scares` in `the_hold` comes from real fights rather than `story.json` (`scare.survives_round_pct = 89.7`), or that the green `REAL FIGHT` beats display actual footage/stills.
Confidence:  high

### G-06. Four of seven deliberate bugs — inverted reach, deleted 10-8 knockdown scoring, a 290 lb Pacquiao, and Pacquiao learning faster than Mayweather — pass linting, validation, all backtests, and all 82 unit tests
Severity:    blocks release
Area:        C
Status:      new
Where:       `engine/simulate.py:469,951`, `fighters/pacquiao_peak_2008_2010.yaml:31,115`, `tests/`
Evidence:    We introduced 7 deliberate single-change bugs one at a time in the isolated clone and ran `ruff check engine tests`, `python -m engine.validate`, `python -m engine.backtest`, and `pytest -q` (skipping only `test_exported_story_belongs_to_the_current_inputs` on YAML edits):
             - **M3 (`engine/simulate.py:469`):** inverted `reach_adv_a` sign so shorter arms dominate outer range -> **ESCAPED ALL CHECKS** (moves headline `+0.92 pp`).
             - **M4 (`engine/simulate.py:951`):** deleted `- kd_on_a[:, None]` / `- kd_on_b[:, None]` so knockdowns award ZERO 10-8 deductions on judges' cards -> **ESCAPED ALL CHECKS**.
             - **M6 (`fighters/pacquiao_peak_2008_2010.yaml:31`):** changed Pacquiao's `matchup_weight_lb` from `147.0` to `290.0` -> **ESCAPED ALL CHECKS** (field is inert).
             - **M7 (`fighters/pacquiao_peak_2008_2010.yaml:115`):** set Pacquiao's `perceptual_download_skill` to `0.95` (faster than Mayweather's `0.90`, reversing the film's thesis) -> **ESCAPED ALL CHECKS** (and moved headline only `+0.17 pp` due to `matchup_norms`).
             - **M5 (`fighters/pacquiao_peak_2008_2010.yaml`):** fabricated `status: "verified"`, `value: 90.0` for `opponent_punches_thrown_per_round` -> **PASSED `engine.validate`** (caught only by Cotto backtest because `90.0` is extreme; a plausible fabricated value passes validation unchecked because `observations.py:19-27` omits it).
             Meanwhile, 3 of the 4 historical backtests (`cotto_2009`, `judah_2006`, `2015`) are currently excused via `known_miss`, leaving only the Mosley scenario passing outright.
Why it matters: The test suite gives strong guarantees for schema formatting and symmetry, but fails to detect basic boxing-rule deletions (10-8 rounds), inverted physical geometry (reach), inert fields, or inverted fighter traits.
Fix:         Add unit tests directly asserting (a) 10-8 knockdown scoring impact on cards, (b) longer reach increases outer-range advantage, (c) `matchup_weight_lb` is either used or removed from fighter inputs, and (d) `observations.py` covers all 8 empirical baselines.
Would prove this wrong: Re-applying M3, M4, M6, or M7 on `cdd76f1` and seeing `make lint validate backtest test` fail on a test other than the static story hash check.
Confidence:  high

### G-07. A four-line algebraic formula reproduces the simulator's winner on all four backtests and the headline, and explains 75% of the 200-world variance — the 1,600-line state machine adds mostly decorative complexity
Severity:    should fix
Area:        B
Status:      new
Where:       `engine/simulate.py` (1,627 lines), `artifacts/story.json` (`how_sure.worlds`)
Evidence:    Computing expected punches landed per round with a 4-line product of opponent-adjusted rates (`thrown_a * opp_thrown_b / L_thrown * conn_a * opp_conn_b / L_conn`, zero zones, zero psychology, zero stances):
             - Picks the **exact same winner** as the full simulator on all 4 backtests (including the exact 2015 miss: Pacquiao `12.6` vs. Mayweather `11.1`) AND on the headline matchup (`11.5` vs. `13.5` landed/rd, closely matching the full simulator's `12.7` vs. `13.7`).
             - Across all 200 varied worlds in `artifacts/story.json` (`how_sure.worlds`), `log(landed_A / landed_B)` from that 4-line ratio alone has correlation `r = 0.866` (**`R² = 75.1%`**) with the simulator's win probability.
             - Meanwhile, the three simulated judges are nearly collinear (`r = 0.959–0.967`), yielding 91% unanimous decisions among completed bouts (`72.4% / 79.9%` in `simulation.json`), and 5 of the 7 psychological levers have ≤1.2 pp OAT impact in `simulation.json`.
Why it matters: Viewers and contributors assume a 4-zone tactical state machine with 7 neuroscience mechanisms is driving the result, when three-quarters of the variance is a simple ratio of fight-level CompuBox averages and the remaining dynamics are largely unvalidated guesses (as `TREATMENT.md:389` partly admits for punch stats).
Fix:         Either simplify the model honestly to an opponent-adjusted round-scoring & stoppage model with explicit, minimal tactical terms (guard exposure + learning curve), OR collect round-by-round punch/zone evidence that actually distinguishes the 4-zone state machine from a 4-line rate ratio.
Would prove this wrong: Showing an out-of-sample test (on real bouts, not synthetic self-runs) where the 4-zone state machine significantly beats the 4-line rate ratio on winner or round-margin prediction.
Confidence:  high

### G-08. Nine `verified` academic papers in `mechanisms.yaml` do not support the boxing equations built on them, and Scene 3's southpaw calibration equates incompatible statistical estimands
Severity:    should fix
Area:        A, B, E
Status:      known but understated (`docs/reviews/southpaw_edge.md:16-18` notes 52.4% is not a win rate, yet still maps cross-population career records to single-bout equal-skill win probability; `mechanisms.yaml`'s 9 papers are unexamined in `docs/reviews/`)
Where:       `data/psychology/mechanisms.yaml:17-205`, `sports/boxing/stance_matrix.yaml:124`, `tests/test_simulation.py:242`, `matchups/pacquiao-mayweather/scenes/the_mirror.yaml:65-75`, `no_time_to_think.yaml:28-43`
Evidence:    - All 9 DOIs in `data/psychology/mechanisms.yaml` resolve on Crossref to real papers, and 0 of 7 `public_record_proxy` entries are verified. None provide empirical support for the boxing formulas attached to them: Vickers (1996) studied static basketball free throws, not reactive boxing reads; Yerkes & Dodson (1908) studied electric shocks in dancing mice and Blascovich & Tomaka (1996) studied social-evaluative stress, not acute concussive head trauma; Kahneman & Tversky (1979) studied monetary gambles, whereas `simulate.py:611-614` gives fighters telepathic access to exact live judges' scorecards; Hick (1952) studied equiprobable light-reaction tasks, and its lever currently runs *backwards* in `simulate.py` (`G-01`); Jowett (2017) and Cohen & Wills (1985) are conceptual/general-population reviews with zero quantitative mapping to corner adaptation bandwidth or bout variance.
             - In `sports/boxing/stance_matrix.yaml:124` and `docs/reviews/southpaw_edge.md:16-30`, Richardson & Gilman (2019) (`PMC6817864`, 10,445 active male boxers) reports a `52.4%` Mann-Whitney probability of superiority on *career* BoxRec score/win percentage across all skill tiers (`d = 0.085`). Multiplying `0.085` by an assumed between-boxer career-record SD (`12–23 pp`) estimates a *cross-population career-average gap*, not a *single-bout equal-skill win-probability edge* (and ignores Sorokowski et al. 2014's null `87%` vs. `88%` among the top 340 boxers). Furthermore, despite calibrating average southpaws to `+1.8 pp`, the model still gives Pacquiao `+7 pp` (`38% -> 45%` in `story.json` `mirror.fight_if_ordinary_of_100`) because Mayweather's `mixed_guard_open_stance` carries an unsourced `0.16` exposure vs. Pacquiao's `0.04`.
             - In Scene 4 (`no_time_to_think.yaml`), Limballe et al. (2024) is cited on screen with no YAML `source:` block or DOI, and its VR boxing finding ("head and trunk" gaze fixation) is narrated specifically as `"shoulders"`.
Why it matters: Stamping `tier_1_empirical` / `status: "verified"` on classic psychology papers implies peer-reviewed scientific backing for arbitrary boxing equations, and citing Richardson & Gilman (2019) as justification for `open_stance_straight_exposure: 0.04` overstates what a cross-sectional career-record statistic can identify.
Fix:         Downgrade `mechanisms.yaml` links from implied model justification to conceptual inspiration (clearly separating "DOI exists" from "supports this equation"), document `open_stance_straight_exposure: 0.04` as a judgmental order-of-magnitude prior rather than a derived constant from Richardson & Gilman (2019), and add a proper `source:` entry for Limballe et al. (2024) with accurate wording ("head and upper body/shoulders").
Would prove this wrong: Locating quantitative parameterizations in those 9 papers that derive the equations in `engine/simulate.py`, or deriving a single-bout equal-skill win margin from Richardson & Gilman's career Mann-Whitney U without assuming between-fighter career SD equals within-matchup bout probability.
Confidence:  high

### G-09. Scene 10's 200-world uncertainty band suffers from finite-sample drift, generates physically impossible punch rates, ignores ridge-fit covariance, and mislabels statistical error as CompuBox counting error
Severity:    should fix
Area:        B, E
Status:      known but understated (`TREATMENT.md:394` notes the 10% spread is assumed and `claude_v03_handoff.md:178` notes unmodeled night-to-night correlation, but misses finite-sample drift, `power < total` violations, posterior SE mismatch, and the counting-error misattribution)
Where:       `engine/story.py:610-725`, `artifacts/story.json` (`how_sure`), `matchups/pacquiao-mayweather/scenes/what_we_know.yaml:55-68`
Evidence:    Auditing all 200 worlds in `artifacts/story.json` (`how_sure.worlds`) and the ridge posterior in `engine/adjusted_rates.py`:
             - **Finite-sample draw drift:** Across the 200 random worlds, the sampled mean `log(landed_A / landed_B)` drifted from `-0.1610` (base) to `-0.1332`, shifting Pacquiao's median win rate from `45.0%` up to `48.5%` and inflating `a_wins_more_than_b_pct` to `48.5%` (97/200 worlds), which directly backs Scene 10's line `"Nearly half the time, he was ahead"`.
             - **Impossible punch-rate draws:** Perturbing all 14 punch metrics independently with 10% log-normal noise produced `power_connect_pct < total_connect_pct` in **24 of 400** fighter-world draws (impossible for these fighters unless jabs connect far higher than power shots, which neither man does).
             - **Mismatched SEs & ignored covariance:** Actual ridge posterior SEs on output in `engine/adjusted_rates.py` are `6.0%–6.8%` (smaller than the assumed `10%`), while accuracy SEs span `6.4%–11.0%`, and ridge offense/defense estimates are negatively correlated — not independent.
             - **Misattribution in narration (`what_we_know.yaml:63`):** `"If the punch counts are off, it moves a lot. And we haven't counted those ourselves."` Even if CompuBox counted every single punch with 0% measurement error, a 5-to-10-fight sample still has ~6–11% statistical estimation uncertainty over a fighter's true underlying rate.
Why it matters: The film tells viewers the 24–68% spread comes mostly from untrusted third-party punch counting, when even perfect counts leave massive finite-sample uncertainty, and 200 uncentered draws bias the headline fraction of worlds where Pacquiao leads.
Fix:         Sample fighter rate uncertainty directly from the multivariate ridge posterior covariance matrix (using stratified/antithetic or larger draw counts ≥1,000 so finite-sample drift vanishes), enforce `power_connect_pct >= total_connect_pct` (or sample jab and power separately), and reword Scene 10 to say uncertainty reflects *how few fights we have* as well as unverified counts.
Would prove this wrong: Showing that the 200 draws in `story.json` have zero mean drift relative to the base rates, zero `power_connect_pct < total_connect_pct` rows, and that zero counting error collapses the 24–68% band.
Confidence:  high

### G-10. Scene 10 ("Two Nights") uses two starkly different opponents — both held-out bouts — to illustrate within-fighter night-to-night variance
Severity:    should fix
Area:        A, E
Status:      known but understated (`TREATMENT.md:356` notes silent on-screen fine print and `claude_v03_handoff.md:164` notes both are held-out bouts)
Where:       `matchups/pacquiao-mayweather/scenes/what_we_know.yaml:29-41`, `video/src/film/Nights.tsx`, `video/out/film_draft_ten_scenes.mp4` (`14:43–15:00`)
Evidence:    Scene 10 (`two_nights`) narrates: `"Because no fighter has the same night twice. Pacquiao fought twice in 2010. In March, 20 of every hundred punches landed. In November, 44."` Those two bouts are Joshua Clottey (high peek-a-boo shell, threw only 399 punches while shelling up) and Antonio Margarito (slow, face-first brawler who took 474 punches). The visual only adds quiet, unvoiced bottom text (`"Two different opponents, so some of this is them"`). Both Clottey and Margarito are also held-out bouts (`validation.yaml`). In addition, `what_we_know.yaml:40` puts only the March 17, 2010 Philstar article (published 8 months before Margarito) in `citation_ref`, hiding November's Philstar URL in a `#` YAML comment.
Why it matters: Boxing experts will immediately attack this as textbook opponent-confounding: Clottey (20%) vs. Margarito (44%) illustrates *opponent defense*, not a fighter randomly having an "off night". Using two held-out bouts as the film's visual proof of night-to-night variance also undercuts the held-out separation.
Fix:         Illustrate night-to-night variance with a **rematch pair** of the *same* two fighters (e.g., Mayweather–Maidana I vs. II, or Pacquiao–Bradley I vs. II, or Pacquiao–Márquez) where the opponent is held constant, and put every cited URL in structured schema fields instead of `#` comments.
Would prove this wrong: Showing that opponent defensive styles contributed negligibly to the 20% vs. 44% gap between Clottey and Margarito.
Confidence:  high

### G-11. Scene 7 ("We Got It Wrong") omits the Judah tape audit's biggest caveats from narration, and Coder 2's validation sample was gated by Coder 1's unreadable-frame filter
Severity:    should fix
Area:        A, E
Status:      known but understated (`docs/reviews/judah_2006_guard_log.md` and `TREATMENT.md:273` document 116 `X` frames, AI coders, and 42%/35%, but omit all three from narration and miss the Coder 2 sampling bias in the CSV)
Where:       `docs/reviews/judah_2006_guard_log.csv`, `docs/reviews/judah_2006_guard_log.md`, `matchups/pacquiao-mayweather/scenes/we_got_it_wrong.yaml:45-62`, `video/out/film_draft_ten_scenes.mp4` (`09:03–09:34`)
Evidence:    Auditing all 240 rows of `docs/reviews/judah_2006_guard_log.csv`:
             - **Nearly half the frames were discarded:** Coder 1 marked **116 of 240 frames (48.3%)** as `X` ("cannot tell"), rising from **37.5% (30/80)** in Rounds 1–4 to **53.8% (86/160)** in Rounds 5–12.
             - **Coder 2 was NOT an independent sample of the 240 frames:** Coder 2 was sent **124/124 (100%)** of Coder 1's non-`X` frames, but only **20/116 (17.2%)** of Coder 1's `X` frames. On those 20 `X` frames, Coder 2 still classified 4 (20%) as `H` or `L` — including **3 `H` frames in Round 9** (`9,25:33.93`, `9,26:37.29`, `9,27:20.95`)! Because 96 late/early `X` frames were withheld from Coder 2, Coder 2's `42% -> 35%` late-round figure is gated by Coder 1's `X` filter.
             - **Unspoken caveats:** Narration (`we_got_it_wrong.yaml:45-62`) states `"We froze it 240 times, at random... Hands high early: 28 in a hundred. Late: 30"` without ever speaking aloud that 116 frames were unreadable, that both coders were AI models (shown only briefly in muted small text), or that the unprimed second AI coder scored 42% early vs. 35% late.
Why it matters: Presenting `28% -> 30%` as an authoritative refutation of boxing consensus without voicing that AI models couldn't read half the late-round frames (and never checked punch-arrival instants or other southpaws) invites immediate pushback from boxing analysts.
Fix:         Voice the key caveats in one plain sentence ("Nearly half the frames were too blurred or tangled to tell, and AI counted them, not boxing trainers — so this is one fight's check, not proof for every southpaw"), and if re-checking with a second coder, send a blind random sample across ALL 240 frames including `X`.
Would prove this wrong: Showing in `judah_2006_guard_log.csv` that Coder 2 saw an unbiased sample of Coder 1's 116 `X` frames, or hearing those caveats spoken in `filmScenes.json`.
Confidence:  high

### G-12. Backtest checks and story thresholds were loosened repeatedly after failures, weakening regression guards and leaving three of four historical backtests excused as `known_miss`
Severity:    should fix
Area:        C, D
Status:      known but understated (individual commits and `docs/reviews/test_mark_sources.md` document each shift candidly, but the cumulative weakening of the safety net is understated)
Where:       Git commits `0172373`, `7a1310f`, `647314c`, `b0d3d8e`, `632f06c`, `63aaea5`; `matchups/pacquiao-mayweather/backtests.yaml`; `tests/test_backtests.py`; `tests/test_story.py:249`
Evidence:    Tracing the Git history of pass marks, test bounds, and wording gates:
             - **`0172373` (justified honesty):** removed the unsourced `0.80` 2015 injury handicap -> 2015 failed -> added `known_miss` for 2015 winner.
             - **`7a1310f` (mixed — weakened regression check):** removing the guard switch broke Judah's unsourced `+14` early-to-late mark (`+13.0` -> `known_miss`), loosened `TWIN_RULE` because 0 fights matched, and weakened `tests/test_backtests.py` lever coupling from `abs(high - low) > 0.03` to `high["phase_splits"] != low["phase_splits"]` (any microscopic non-zero change passes), replacing the 3-point check with `stuck_b` on Mayweather alone.
             - **`b0d3d8e` (mostly justified):** replaced unsourced marks with bookmaker-implied probabilities (making 5 marks easier and 4 harder; raising Cotto's stoppage floor `16% -> 67%` created a 3rd `known_miss`).
             - **`632f06c` (looks like fitting test structure to avoid failure):** fitting `stoppages` dropped forced-shock Mosley to `73.2% < 75%` AND dropped 2015 `wins_on_the_cards` to `78.5% < 79%`. In that same commit, Mosley's winner/cards marks were moved off the forced-shock run onto an unforced run (justified in principle since bookmakers didn't price Round 2, yet timed right when forced Mosley failed!), and `missed_mark` was generalized to `missed_marks: list` so 2015 could excuse two failures at once.
             - **`647314c` & `63aaea5` (wording-and-bar softening):** when Scene 8's shrinking-lead claim dropped `90.5% -> 80.5% -> 79%` (now `77.5%`), the script softened `"is"` -> `"a little"` -> `"may be"` and `tests/test_story.py:249` dropped the assertion bar `90 -> 80 -> 67`.
Why it matters: The CI badge stays green even though **3 of 4 historical backtests (`cotto_2009`, `judah_2006`, `2015`) fail their declared marks**, and only Mosley passes without an excuse. That turns a model falsification gate into a change-detector that accepts almost any degradation on already-excused bouts.
Fix:         Cap `known_miss` entries strictly, fail CI if a `known_miss` degrades further (store explicit regression floors on missed marks, not just absence of improvement), and restore quantitative sensitivity assertions in `tests/test_backtests.py` once `matchup_norms` is fixed.
Would prove this wrong: Showing that `make backtest` fails if 2015 Mayweather win probability drops from `43.0%` to `25.0%` or Cotto stoppages drop from `49.5%` to `30.0%` (currently only Cotto's relative rank among the 4 bouts is tested).
Confidence:  high

### G-13. `verified` source governance has schema holes, unvalidated `#`-comment URLs, and contradictory site policies across the repo
Severity:    should fix
Area:        A, F
Status:      known but understated (`docs/reviews/claude_v03_handoff.md:255-256` notes URL-format-only verification and the Hick badge, but misses hidden `#`-comment URLs on three `verified` film beats and the contradictory `espn.` / `yahoo.com` / Wikipedia rules)
Where:       `matchups/pacquiao-mayweather/scenes/what_we_know.yaml:36-40`, `too_late.yaml:24-28,84`, `the_bill.yaml:53-55,115`, `storyboard.yaml:142`, `tests/test_punch_totals.py:13`, `data/linking_fights.yaml`
Evidence:    - Three `verified` film beats hide required supporting URLs in unvalidated `#` YAML comments while their schema-checked `citation_ref` does NOT contain all claims on screen:
               1. `what_we_know.yaml:40` (`two_nights`): cites March 17, 2010 Philstar article only (no Margarito); Nov 2010 Philstar URL is in `#` comment.
               2. `too_late.yaml:28` (`they_met`): cites CBS Sacramento AP article (which does not mention Pacquiao's shoulder claim or NSAC chairman Aguilar's doubt); Fox News AMP URL is only in `#` comment at line 84.
               3. `the_bill.yaml:55` (`it_wore_him_down`): cites 2009 Jamaica Gleaner only (no 2012 Mayweather–Cotto fight); Fox News 2012 URL is only in `#` comment at line 115.
             - `matchups/pacquiao-mayweather/storyboard.yaml:142` (`s02_b01_hicks_law_intro`, `status: "verified"`) sets `citation_ref: "Hick (1952), DOI 10.1080/17470215208416600"` (not an `https://` URL, violating `AGENTS.md` Rule 1 because `EvidenceBadgeSpec` doesn't enforce URL format).
             - `tests/test_punch_totals.py:13` bans `espn.` and `yahoo.com` in `OFF_LIMITS` as sites refusing automated reading, yet `scenes/*.yaml` cites both as `verified` (and all 8 ESPN/Yahoo URLs opened cleanly with HTTP 200 in our audit). Meanwhile `data/linking_fights.yaml` cites Wikipedia for 15 of 17 bouts despite `data/punch_totals.yaml` rejecting Wikipedia via `only_weak`.
Why it matters: Contributors and auditors running `make validate` see green `verified` tags on beats whose actual URLs do not substantiate the spoken/on-screen claims, and face arbitrary, contradictory rules about which domains are allowed.
Fix:         Support `citation_refs: list[HttpUrl]` on film beats so every source is schema-validated (ban URLs in `#` comments), enforce `https://` on `EvidenceBadgeSpec` when `verified`, and reconcile `OFF_LIMITS` / Wikipedia policies into one shared validator config.
Would prove this wrong: Opening the single `citation_ref` URL on `what_we_know.yaml:40`, `too_late.yaml:28`, and `the_bill.yaml:55` and finding the Margarito 44% stat, the NSAC shoulder quote, and the 2012 Mayweather–Cotto quote on those exact pages.
Confidence:  high

### G-14. CI never tests or renders the 10-scene film, `Makefile` mutates `package-lock.json`, `simulation.json` and `story.json` disagree on the headline, and core docs describe an obsolete 7-scene pilot
Severity:    should fix
Area:        F
Status:      new (`claude_v03_handoff.md:257` notes only `assetManifest.json` on `npm ci`, missing the CI gaps, `Makefile` lockfile bug, headline split, and documentation divergence)
Where:       `.github/workflows/ci.yml:125-163`, `Makefile:40`, `artifacts/simulation.json`, `artifacts/story.json`, `docs/PROJECT_BLUEPRINT.md`, `README.md`, `METHODOLOGY.md`
Evidence:    - `.github/workflows/ci.yml:133-156` (video job) runs `python -m engine.simulate --quiet` (NOT `engine.story`), never checks `git diff` on `video/src/data/{simulation,story,filmScenes,storyboard}.json`, and only smoke-renders legacy `PilotScenes1And2` (none of the 10 new film scenes).
             - `Makefile:40` runs `npm --prefix video install` instead of `npm ci`, mutating `video/package-lock.json` (`+ "hasInstallScript": true`) during `make setup` in a clean clone.
             - `artifacts/simulation.json` (10,000 bouts, hash `46b91a9e2be3`, also printed in `artifacts/report.md`) gives **Mayweather 53.94%, Pacquiao 43.96%**, while `artifacts/story.json` (40,000 bouts, hash `8fe30c596a39`, spoken in the film) gives **Mayweather 53.1%, Pacquiao 45.0%** — a ~1 pp discrepancy and two different config hashes from the exact same commit.
             - `docs/PROJECT_BLUEPRINT.md`, `README.md`, `METHODOLOGY.md`, and `matchups/pacquiao-mayweather/storyboard.yaml` still describe the abandoned 7-scene neuroscience-and-camps pilot (`PilotScenes1And2`, Hick's Law, camps in Scene 3), which is completely out of sync with `TREATMENT.md` and the 17-minute 10-scene film.
Why it matters: A broken film scene or stale `video/src/data/story.json` / `filmScenes.json` would pass GitHub Actions undetected, contributors reading `README.md` or `PROJECT_BLUEPRINT.md` get an obsolete architecture, and readers comparing `report.md` against the film see conflicting headline numbers.
Fix:         Use one unified bout count/run and one `config_hash` across `simulation.json` and `story.json`; change `Makefile:40` to `npm --prefix video ci`; update CI to run `engine.story`, verify `video/src/data/*.json` freshness, and smoke-render at least one still from the 10-scene film; archive or update `PROJECT_BLUEPRINT.md`, `README.md`, `METHODOLOGY.md`, and `PilotScenes1And2`.
Would prove this wrong: Finding `engine.story`, `video/src/data/filmScenes.json` diff checks, or any `film-*` Remotion composition inside `.github/workflows/ci.yml`.
Confidence:  high

---

## 3. Smaller points

- `fighters/pacquiao_peak_2008_2010.yaml:31` (and all 6 other fighter files): `biometrics.matchup_weight_lb` is never read anywhere in `engine/simulate.py` despite `AGENTS.md` and `engine/schemas.py:77` promising zero inert fields.
- `engine/simulate.py:130,360` (`data/model/parameters.yaml`): `corner_synergy_adaptation_gain` only multiplies `adaptation_learning_slope`, so there are 6 independent levers rather than 7 (known in `docs/reviews/claude_v03_handoff.md:253`).
- `engine/simulate.py:390-412`: `config_hash` omits lever P10/P90 bounds, correlation, draw counts, rounds, and judge count (known in `docs/reviews/claude_v03_handoff.md:254`).
- `engine/simulate.py:611-614`: Prospect Theory shifts (`trailing_a`, `leading_a`) give fighters exact knowledge of the median judges' live scorecards after every round, which boxers do not have in Nevada bouts.
- `matchups/pacquiao-mayweather/scenes/the_scare.yaml:64`: `"In a hundred fights, he usually wins 43"` means fights where Mayweather is *not* hurt in Round 4 (`if_not_of_100: 43`), jarring next to `"Pacquiao wins 45"` spoken 90 seconds earlier in Scene 4 (`no_time_to_think.yaml:80`) with no explanation of the 2-point gap.
- `matchups/pacquiao-mayweather/scenes/the_bill.yaml:24-36` & `artifacts/story.json` (`bill.a`): Scene 8 highlights Mayweather taking 36 body shots vs. 23 usual without noting that in the same model Pacquiao takes *fewer* body shots than usual (`31` vs. `33`) and fades half as much (`3` vs. `7` punches/round).
- `matchups/pacquiao-mayweather/scenes/what_we_know.yaml:103` & `video/src/compositions/FilmWhatWeKnow.tsx`: end card asks `"If you can prove us wrong, please do"` with no repo URL or contact link shown (known in `TREATMENT.md:382`).
- `matchups/pacquiao-mayweather/scenes/the_bill.yaml:111` & `TREATMENT.md:455`: Cotto 2009 stoppage scorecards still cite Wikipedia rather than a primary commission or AP source (known in `TREATMENT.md:455`).
- `fighters/mayweather_2015.yaml:12`: assumes `open_stance_mode: "high_guard_shell"` all night with zero tape check (known in `TREATMENT.md:416`).
- `fighters/mayweather_peak_2006_2013.yaml:77` & `fighters/pacquiao_2015.yaml:77`: body-shot shares (`0.193` and `0.15`) depend on unopened search extracts (`World Boxing News`, `BoxingScene`) and blogs (known in `docs/reviews/fighter_stat_sources.md:14-18`).
- `matchups/pacquiao-mayweather/backtests.yaml`: Juan Manuel Márquez is absent from the backtest suite despite Scene 4 using Pacquiao–Márquez I as the primary proof that Pacquiao can be read (known in `TREATMENT.md:419`).
- `video/src/data/assetManifest.json`: `make setup` / `npm ci` without local audio files dirties this tracked file on every clean clone (known in brief and `claude_v03_handoff.md:257`).

---

## 4. Suspicions

- **Does Mayweather raise his hands specifically at the instant a southpaw's straight left arrives, even if random stills show a mixed guard?** Random stills catch mostly non-punching moments (acknowledged in `judah_2006_guard_log.md:54`), and we did not watch Top Rank's YouTube video frame by frame. *What would settle it:* event-based coding of every straight left thrown in Judah (2006), Corley (2004), Ortiz (2011), Guerrero (2013), and Pacquiao (2015) by independent human coders.
- **Do the full pages of `World Boxing News` (Mayweather 19.3% career body-shot share) and `BoxingScene` (Pacquiao Broner/Bradley body-shot comparison) say what the search extracts claim, and over what exact fight set?** Both sites refuse automated reading and were not opened (Rule 5). *What would settle it:* a human opening both URLs in a browser and recording the exact tables and date scopes.
- **Could the 2015 backtest failure (`Mayweather 43%` vs. actual clear win / `58%` market price) stem from a real style-interaction suppression of Pacquiao's volume (`35.8` thrown/rd actual vs. `54.7` predicted) rather than solely age or shoulder injury?** We did not fit an opponent-pressure-suppression interaction across Mayweather's non-held-out career bouts. *What would settle it:* testing whether an opponent-style volume-suppression term trained on Mayweather's pre-2015 pressure opponents improves out-of-sample volume prediction on 2015 without tuning to 2015.
- **Do the 24 remaining rows of `data/punch_totals.yaml` and 17 rows of `data/linking_fights.yaml` we did not inspect contain transcription errors or Wikipedia knockdown conflicts?** `docs/reviews/fighter_stat_sources.md:174` already flagged a 1-vs-2 knockdown conflict between Wikipedia pages on Judah–Spinks II, and 21 of the 24 newest knockdown entries rely on Wikipedia. *What would settle it:* opening every remaining cited URL and replacing Wikipedia knockdown entries with contemporaneous AP/commission reports.
- **Would round-by-round CompuBox data actually justify a 4-zone tactical state machine over a simpler round-level model?** Because `data/bouts/` is empty, we could not test out-of-sample round-by-round Brier scores. *What would settle it:* licensing or coding round-by-round punch tables for 15–20 non-held-out bouts and comparing out-of-sample round Brier scores of the state machine against a simple opponent-adjusted round model.

---

## 5. Check tables

### 5A. Every `verified` entry (39 YAML entries) and cited papers

All 39 `status: "verified"` (or `citation_status: "verified"`) entries across every YAML file in `cdd76f1`, plus Limballe et al. (2024) cited on screen in Scene 4:

| # | File:Line | Entry / Claim | Source URL / DOI | Opened? | Matches & supports use? |
| --- | --- | --- | --- | --- | --- |
| 1 | `data/psychology/mechanisms.yaml:17` | Perceptual Adaptation (Bayesian updating) | `https://doi.org/10.1038/nature02169` (Körding & Wolpert 2004, *Nature*) | Yes (Crossref 200) | DOI real; cursor-pointing study does **not** support boxing learning equation |
| 2 | `data/psychology/mechanisms.yaml:22` | Perceptual Adaptation (Quiet Eye) | `https://doi.org/10.1037/0096-1523.22.2.342` (Vickers 1996, *JEP:HPP*) | Yes (Crossref 200) | DOI real; static basketball free-throws do **not** support reactive boxing reads |
| 3 | `data/psychology/mechanisms.yaml:52` | Cognitive Overload (Hick's Law) | `https://doi.org/10.1080/17470215208416600` (Hick 1952, *QJEP*) | Yes (Crossref 200) | DOI real; equiprobable light-reaction task does **not** support `simulate.py` equation (which also runs backwards, `G-01`) |
| 4 | `data/psychology/mechanisms.yaml:82` | Crisis Composure (Challenge vs. Threat) | `https://doi.org/10.1016/S0065-2601(08)60235-X` (Blascovich & Tomaka 1996) | Yes (Crossref 200) | DOI real; social-evaluative stress model does **not** model concussive head trauma |
| 5 | `data/psychology/mechanisms.yaml:87` | Crisis Composure (Arousal curve) | `https://doi.org/10.1002/cne.920180503` (Yerkes & Dodson 1908) | Yes (Crossref 200) | DOI real; electric shocks in dancing mice do **not** calibrate boxing clinch recovery |
| 6 | `data/psychology/mechanisms.yaml:116` | Scorecard Risk Discipline (Prospect Theory) | `https://doi.org/10.2307/1914185` (Kahneman & Tversky 1979, *Econometrica*) | Yes (Crossref 200) | DOI real; monetary gambles do **not** justify telepathic live-scorecard shifts (`simulate.py:611`) |
| 7 | `data/psychology/mechanisms.yaml:148` | Late-Round Regulation (Central Governor) | `https://doi.org/10.1136/bjsm.2003.010330` (Noakes et al. 2005, *BJSM*) | Yes (Crossref 200) | DOI real; theoretical endurance pacing review does **not** support fatigue equation (which also runs backwards, `G-01`) |
| 8 | `data/psychology/mechanisms.yaml:176` | Coach–Athlete Synergy (3+1Cs) | `https://doi.org/10.1016/j.copsyc.2017.05.006` (Jowett 2017) | Yes (Crossref 200) | DOI real; conceptual review gives zero quantitative corner-bandwidth mapping |
| 9 | `data/psychology/mechanisms.yaml:205` | Support & Friction (Stress-Buffering) | `https://doi.org/10.1037/0033-2909.98.2.310` (Cohen & Wills 1985, *Psych Bull*) | Yes (Crossref 200) | DOI real; general-population review gives zero quantitative bout-variance mapping |
| 10 | `fighters/cotto_2009.yaml:18` | Cotto height `170.0 cm` | `si.com/boxing/2008/07/24/antonio-margarito` | Yes (200) | Matches (`5-foot-7`) |
| 11 | `fighters/cotto_2009.yaml:25` | Cotto reach `170.0 cm` | `si.com/boxing/2008/07/24/antonio-margarito` | Yes (200) | Matches (`67 in`) |
| 12 | `fighters/cotto_2009.yaml:32` | Cotto weight `145.0 lb` | `gmanetwork.com/.../176987/...` | Yes (200) | Matches (`145 lb` weigh-in; field inert in sim) |
| 13 | `fighters/judah_2006.yaml:18` | Judah height `171.0 cm` | `wbaboxing.com/wba-boxer-profile?id=2528` | Yes (200) | Matches (`171 cm`) |
| 14 | `fighters/judah_2006.yaml:25` | Judah reach `183.0 cm` | `wbaboxing.com/wba-boxer-profile?id=2528` | Yes (200) | Matches (`183 cm`) |
| 15 | `fighters/mayweather_2015.yaml:18` | Mayweather 2015 height `173.0 cm` | `cbsnews.com/philadelphia/.../tale-of-the-tape...` | Yes (200) | Matches (`5'8"`) |
| 16 | `fighters/mayweather_2015.yaml:25` | Mayweather 2015 reach `183.0 cm` | `cbsnews.com/philadelphia/.../tale-of-the-tape...` | Yes (200) | Matches (`72 in`) |
| 17 | `fighters/mayweather_2015.yaml:32` | Mayweather 2015 weight `146.0 lb` | `foxsports.com/.../hit-mark-at-weigh-in...` | Yes (200) | Matches (`146 lb`; field inert in sim) |
| 18 | `fighters/mayweather_peak_2006_2013.yaml:19` | Mayweather peak height `173.0 cm` | `inquirer.com/.../20100501_...Mosley.html` | Yes (200) | Matches (`5-8`) |
| 19 | `fighters/mayweather_peak_2006_2013.yaml:26` | Mayweather peak reach `183.0 cm` | `inquirer.com/.../20100501_...Mosley.html` | Yes (200) | Matches (`72 in`) |
| 20 | `fighters/mosley_2010.yaml:18` | Mosley height `175.0 cm` | `inquirer.com/.../20100501_...Mosley.html` | Yes (200) | Matches (`5-9`) |
| 21 | `fighters/mosley_2010.yaml:25` | Mosley reach `188.0 cm` | `inquirer.com/.../20100501_...Mosley.html` | Yes (200) | Matches (`74 in`) |
| 22 | `fighters/mosley_2010.yaml:32` | Mosley weight `147.0 lb` | `inquirer.com/.../20100501_...Mosley.html` | Yes (200) | Matches (`147 lb`; field inert in sim) |
| 23 | `fighters/pacquiao_2015.yaml:18` | Pacquiao 2015 height `169.0 cm` | `boxinginsider.com/.../the-big-fight-by-the-numbers/` | Yes (200) | Matches (`5'6.5"`) |
| 24 | `fighters/pacquiao_2015.yaml:25` | Pacquiao 2015 reach `170.0 cm` | `boxinginsider.com/.../the-big-fight-by-the-numbers/` | Yes (200) | Matches (`67 in`) |
| 25 | `fighters/pacquiao_2015.yaml:32` | Pacquiao 2015 weight `145.0 lb` | `foxsports.com/.../hit-mark-at-weigh-in...` | Yes (200) | Matches (`145 lb`; field inert in sim) |
| 26 | `fighters/pacquiao_peak_2008_2010.yaml:18` | Pacquiao peak height `169.0 cm` | `philstar.com/sports/2010/07/31/598065/...` | Yes (200) | Matches (`5-6 1/2`) |
| 27 | `fighters/pacquiao_peak_2008_2010.yaml:25` | Pacquiao peak reach `170.0 cm` | `philstar.com/sports/2010/07/31/598065/...` | Yes (200) | Matches (`67 in`, 6 in less than Margarito's 73) |
| 28 | `scenes/no_time_to_think.yaml:71` | Márquez 2004: 3 KDs, draw, quote | `espn.ph/boxing/story/_/id/8655048/...` | Yes (200) | Matches quotes & fight facts (cards/judge error on second ESPN link in comment/TREATMENT) |
| 29 | `scenes/sixty_seconds.yaml:37` | Leonard–Hearns 1981: cards, Dundee quote, R13–14 | `espn.com/boxing/story/_/id/29218877` | Yes (200) | Matches |
| 30 | `scenes/the_bill.yaml:55` | Cotto 2009 TKO12 **+ Mayweather–Cotto 2012** | `mobile.jamaica-gleaner.com/20091116/sports/sports8.php` | Yes (200) | **Partial:** covers 2009 only; 2012 Fox News URL hidden in `#` comment (`the_bill.yaml:115`) (`G-13`) |
| 31 | `scenes/the_mirror.yaml:56` | Judah 2006: pace, slip, R5 turn, cards | `sports.yahoo.com/day-2006-floyd-mayweather-zab-050000001.html` | Yes (200) | Matches pace/slip/R5 turn (cards from Dawn link); contradicts `OFF_LIMITS` banning `yahoo.com` (`G-13`) |
| 32 | `scenes/the_mirror.yaml:73` | Southpaw study (`10,445` boxers, `52.4%`) | `https://doi.org/10.1038/s41598-019-51975-3` | Nature 503; verified via Crossref + Europe PMC `PMC6817864` | Paper facts match (`10,445` male boxers, `52.4%` Mann-Whitney); **model calibration misapplies it (`G-08`)** |
| 33 | `scenes/the_scare.yaml:55` | Mosley 2010: R2 hurt, held on, pattern change, cards | `africa.espn.com/boxing/story/_/id/29105881/...` | Yes (200) | Matches; contradicts `OFF_LIMITS` banning `espn.` (`G-13`) |
| 34 | `scenes/too_late.yaml:28` | 2015 bout: cards **+ shoulder claim & NSAC doubt** | `cbsnews.com/sacramento/news/mayweather-wins-bout-with-pacquiao...` | Yes (200) | **Partial:** covers 2015 result/cards only; shoulder/NSAC Fox News URL hidden in `#` comment (`too_late.yaml:84`) (`G-13`) |
| 35 | `scenes/too_late.yaml:46` | 2010 blood-testing dispute (March 13, 30 vs 0, 10 days) | `espn.com/sports/boxing/news/story?id=4803490` | Yes (200) | Covers March 13 / Arum / 24 days; Mayweather 14-day & Pacquiao 30-day URLs in comments/TREATMENT (all opened HTTP 200) |
| 36 | `scenes/too_late.yaml:63` | 2008–2015 fight records (both men) | `espn.in/boxing/story/_/id/45619360/...` | Yes (200) | Covers Pacquiao only; Mayweather ESPN bio URL (`africa.espn.com/.../48045642`) opened HTTP 200 |
| 37 | `scenes/we_got_it_wrong.yaml:62` | Judah 2006 guard count (`240` frames, `28% -> 30%`) | `youtube.com/watch?v=Hivpd15aiQ4` | Title only (200); video frames not re-coded | CSV math matches `28%`/`30%`, but omits 48.3% `X` frames, AI coders, Coder 2 gating (`G-11`) |
| 38 | `scenes/what_we_know.yaml:40` | 2010 punch counts: **March 20% + Nov 44%** | `philstar.com/sports/2010/03/17/558394/...` | Yes (200) | **Partial:** March 2010 URL only; Nov 2010 Margarito URL hidden in `#` comment (`what_we_know.yaml:39`), and both are held-out bouts (`G-10`, `G-13`) |
| 39 | `matchups/pacquiao-mayweather/storyboard.yaml:142` | Hick's Law pilot badge | `"Hick (1952), DOI 10.1080/17470215208416600"` | Not a URL | Violates `AGENTS.md` Rule 1 (`https://` required for `verified`) (`G-13`) |
| *Extra* | `scenes/no_time_to_think.yaml` (on-screen only, no YAML `source`) | Limballe et al. (2024), gaze fixation | `https://doi.org/10.3389/fspor.2024.1430719` (in `TREATMENT.md:451`) | Verified via web search | Real VR boxing study (11 boxers, head & trunk); unlinked in YAML and narrated as `"shoulders"` (`G-08`) |

### 5B. Ten checked rows of `data/punch_totals.yaml`

**Selection method (stratified before opening sources):** 3 non-2015 backtests (`mayweather_vs_judah_2006`, `pacquiao_vs_cotto_2009`, `mayweather_vs_mosley_2010`), 2 film-spoken 2010 bouts (`pacquiao_vs_clottey_2010`, `pacquiao_vs_margarito_2010`), 2 short stoppages (`pacquiao_vs_hatton_2009`, `mayweather_vs_ortiz_2011`), 2 2015-window bouts (`pacquiao_vs_algieri_2014`, `mayweather_vs_maidana_1_2014`), and 1 non-English opponent-window bout (`de_la_hoya_vs_sturm_2004`).

| # | `bout_id` | Rounds | Recorded Punches (Thrown / Landed; Power) & KDs | Sources Checked (HTTP) | Result |
| --- | --- | ---: | --- | --- | --- |
| 1 | `mayweather_vs_judah_2006` | 12 | Mayweather 404/188 (145 pwr), Judah 444/82 (59 pwr); KDs 0–0 | Big Fight Weekend (200), Sherdog (200) | **Matches** cited pages |
| 2 | `pacquiao_vs_cotto_2009` | 11.306 | Pacquiao 780/336 (560/276 pwr), Cotto 597/172 (300/93 pwr); KDs 2–0 | Fox Sports (200), Philstar (200), GMA News (200) | **Matches** cited pages |
| 3 | `mayweather_vs_mosley_2010` | 12 | Mayweather 477/208 (267/123 pwr), Mosley 452/92 (169/46 pwr); KDs 0–0 | AllTheBestFights ×2 (200), Irish Boxing (200), SI (200) | **Matches** cited pages |
| 4 | `pacquiao_vs_clottey_2010` | 12 | Pacquiao 1231/246 (682/232 pwr), Clottey 399/108 (237/82 pwr); KDs 0–0 | Philstar ×2 (200), SI (200), PhilBoxing (200) | **Matches** cited pages (note: held-out bout) |
| 5 | `pacquiao_vs_margarito_2010` | 12 | Pacquiao 1069/474 (713/411 pwr), Margarito 817/229 (312/135 pwr); KDs 0–0 | PhilBoxing (200), CBS ×2 (200), Fox Sports (200) | **Matches** cited pages (note: held-out bout) |
| 6 | `pacquiao_vs_hatton_2009` | 1.994 | Pacquiao 127/73 (105/65 pwr), Hatton 78/18 (56/16 pwr); KDs 3–0 | ATBF (200), Fox (200), GMA (200), SI (200), Philstar (200) | **Matches** cited pages |
| 7 | `mayweather_vs_ortiz_2011` | 3.994 | Mayweather 208/73 (61 pwr), Ortiz 148/26 (26 pwr); KDs 1–0 | Boxing Insider (200), GMA (200), SI (200), NetNewsLedger (200) | **Matches** cited pages |
| 8 | `pacquiao_vs_algieri_2014` | 12 | Pacquiao 669/229 (410/187 pwr), Algieri 469/108 (212/80 pwr); KDs 6–0 | ATBF (200), GMA (200), Fox Sports (200) | **Matches** cited pages |
| 9 | `mayweather_vs_maidana_1_2014` | 12 | Mayweather 426/230 (274/178 pwr), Maidana 858/221 (540/185 pwr); KDs 0–0 | BoxingNews24 (200), CBS Philly (200), Philstar (200) | **Matches** cited pages |
| 10 | `de_la_hoya_vs_sturm_2004` | 12 | De La Hoya 792/188, Sturm 541/234; KDs 0–0 | Vice Germany (200), Wikipedia (200, KD from cards) | **Matches** cited pages (KD source is Wikipedia) |

### 5C. Seven deliberate mistakes (mutation tests)

Each mutation was applied alone to the clean copy, tested against `ruff check engine tests`, `python -m engine.validate`, `python -m engine.backtest`, and `pytest -q` (skipping only `test_exported_story_belongs_to_the_current_inputs` on YAML edits so real functional tests could be evaluated), then reverted via `git checkout`.

| ID | Deliberate Mistake | `ruff` | `validate` | `backtest` | `pytest` | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| **M1** | Reversed Prospect Theory (`engine/simulate.py:611`: leader pushes risk, trailer locks down) | Pass | Pass | **Fail** (2015 `wins_on_the_cards`) | **Fail** (`test_adjusted_rates`, `test_backtests`) | Caught |
| **M2** | Swapped body-shot fatigue (`engine/simulate.py:967-972`: body punches tire thrower, not receiver) | Pass | Pass | **Fail** (Judah 2006) | **Fail** (`test_adjusted_rates`, `test_backtests`) | Caught |
| **M3** | Inverted reach advantage sign (`engine/simulate.py:469`: shorter reach dominates outer range) | Pass | Pass | Pass | Pass | **ESCAPED** |
| **M4** | Deleted 10-8 knockdown point deductions on judges' cards (`engine/simulate.py:951`) | Pass | Pass | Pass | Pass | **ESCAPED** |
| **M5** | Fabricated `status: "verified"`, `value: 90.0` on Peak Pacquiao `opponent_punches_thrown_per_round` | Pass | **Pass** | **Fail** (Cotto 2009) | **Fail** (`test_backtests`) | Caught by Cotto backtest only (**escaped `validate`**) |
| **M6** | Changed Peak Pacquiao `matchup_weight_lb` from `147.0` to `290.0` | Pass | Pass | Pass | Pass | **ESCAPED** |
| **M7** | Set Peak Pacquiao `perceptual_download_skill: 0.95` (faster than Mayweather's `0.90`) | Pass | Pass | Pass | Pass | **ESCAPED** |

---

## 6. Your forecast

Recorded verbatim before cloning `cdd76f1` or opening `artifacts/`, `docs/reviews/`, `TREATMENT.md`, `backtests.yaml`, or the film (saved in `scratch/step1_forecast.md`):

- **Prior disclosure:** From earlier conversation context on an earlier milestone (`82c1edb`), I previously saw that older version's output (~48.7% Mayweather, ~44.9% Pacquiao, ~6.4% Draw). I had **not** seen any output, artifacts, backtest results, treatment, reviews, or film from commit `cdd76f1`.
- **Point forecast:** **Mayweather 56%, Pacquiao 40%, Draw 4%.**
- **Acceptable range:** **Mayweather 45%–70%, Pacquiao 26%–50%, Draw 2%–8%.**
- **Three core considerations:**
  1. *Frame, reach, and distance control at 147 lbs:* Mayweather's physical length and welterweight frame give him an inherent advantage in controlling outer range, breaking rhythm, and resetting exchanges when pressured, whereas Pacquiao climbed from lighter divisions to peak at 147 lbs.
  2. *Open-stance tension across 12 rounds (early overload vs. mid-fight adjustment):* A fast, high-volume southpaw with multi-angle entries and feints poses the toughest early stylistic problem for a shoulder-roll/defensive specialist, giving peak Pacquiao a real chance to take early rounds or land a fight-changing clean shot; across 12 rounds, however, Mayweather's defensive efficiency and tendency to adjust guard and timing favor him to control more total rounds under 10-point-must scoring.
  3. *Asymmetry of winning pathways:* Mayweather's primary win condition (a disciplined 12-round decision built on cleaner counters and defensive denial) is structurally more repeatable than Pacquiao's win conditions (sustaining enough clean pressure/volume over 7+ rounds despite reach and defensive adjustments, or scoring knockdowns/a stoppage during his peak-speed window).

**Why it differs from theirs (`53.1% / 45.0% / 1.9%` in `story.json`, `53.9% / 44.0% / 2.1%` in `simulation.json`):**
The headline numbers are close (only 3–5 points apart, both inside my acceptable range), **but they get there for very different reasons:**
1. **Pathways are upside down:** My forecast expects Pacquiao to hold the clearer KO/knockdown threat and Mayweather to hold the clearer decision edge. Their simulator actually gives **Mayweather a higher KO/TKO rate (`10.03%`) than Pacquiao (`8.02%`)** because `matchup_norms` inflates Mayweather's knockdown multiplier by 2.14× (`G-01`).
2. **Stance edge vs. learning:** Their model gives Pacquiao a `+7 pp` stance edge (`38% -> 45%`) driven by an unsourced `0.16` open-stance penalty on Mayweather's mixed guard, offset by an unsourced learning curve.
3. **Draw rate:** Their three judges are almost collinear (`r = 0.96–0.97`), depressing split/majority draws to `1.9%–2.1%` vs. my `4%`.

---

## 7. The approach

- **Is it the right question?** Yes — *"How long does it take Mayweather to solve Pacquiao, and can Pacquiao hurt him first?"* is a sharp, falsifiable framing of boxing's most argued counterfactual, far better than a sterile "who is better?" debate.
- **Is it the right format?** The pivot from a jargon-heavy 60–90s Vox/neuroscience pilot (`PilotScenes1And2`) to a plain-spoken, story-driven 17-minute ten-scene documentary (`TREATMENT.md`) was the single best creative decision in the project. The four-step scene rhythm (*See -> Understand -> Prove -> Weigh*), the real-time 60-second corner clock, the interactive shoulder-tell guessing game, and the courage to spend Scene 7 saying *"we were wrong"* are genuinely strong filmmaking.
- **Is it the right method?** **No — not in its current hybrid form.** The project tries to satisfy two incompatible goals at once:
  1. An **empirically grounded statistical forecast** built from 51 whole-fight CompuBox totals (which only identify fight-level punch volume, accuracy, and knockdowns — hence a 4-line rate ratio matches the 1,627-line simulator).
  2. A **mechanistic 4-zone, 7-psychology-lever tactical simulator** whose spatial transitions, learning speed, guard exposures, and crisis dynamics cannot be identified from whole-fight totals, forcing `matchup_norms` to bend the math back onto the fight totals (breaking lever signs and knockdown ratios in the process).

**If starting again with the same goal:**
- **Keep:** Opponent-adjusted ridge modeling of fight totals (strictly excluding held-out bouts), the 10-scene plain-English Remotion film architecture, programmatic `{placeholder}` injection from `story.json`, explicit on-screen honesty badges, and the willingness to test and publish disproved beliefs (like Scene 7).
- **Do differently:**
  1. **Match model complexity to data resolution.** With whole-fight totals only, build a transparent hierarchical round-by-round statistical model (volume, connect rate, knockdown hazard, stoppage hazard) plus at most **two** explicit, openly labeled "what-if" tactical parameters: *learning delay* (rounds until opponent connect rate drops) and *guard exposure*. Don't pretend Hick's Law, Yerkes–Dodson, Prospect Theory, Central Governor, and Camp Cohesion are empirically estimated.
  2. **Never use post-hoc `matchup_norms` recalibration.** Parameterize fighter baselines directly so every input has a transparent, monotonic physical effect and a single unified uncertainty engine (multivariate posterior sampling over ≥1,000 worlds) feeds both `simulation.json` and `story.json`.
  3. **Use causal interventions (`forced_shock`, `stuck_b`) everywhere the script makes a causal claim**, never observational slicing across random-night draws.
  4. **Gather real human-coded tape data before filming claims about guard/tactics.** Code 200+ punch-arrival moments across Mayweather's 4–5 southpaw fights (Judah, Corley, Ortiz, Guerrero, Pacquiao 2015) with human coders, instead of AI coding random stills of one fight.
- **Drop completely:** `data/camps/`, 5 of the 7 `data/psychology/mechanisms.yaml` levers (keep only documented boxing-specific perception/adaptation literature like Limballe et al. 2024), the dead v0.2/v0.3 `PilotScenes1And2` composition + `storyboard.yaml`, and the obsolete 7-scene `docs/PROJECT_BLUEPRINT.md` text that contradicts the actual 10-scene film.

---

## 8. What holds up

Only what was directly tested in this review:

- **Clean-copy reproducibility:** From a fresh `git clone` at `cdd76f1`, `make setup && make lint validate backtest test && make simulate` exited `0` (`82 passed` in `pytest`), producing **zero Git diff** across `artifacts/simulation.json`, `artifacts/story.json`, `artifacts/report.md`, `schemas/*.json`, and `video/src/data/{simulation,story,filmScenes,storyboard}.json`.
- **Source transcription accuracy on checked biometrics and punch totals:** All 18 `verified` fighter biometric fields opened cleanly (HTTP 200) and matched their cited press tables. All 10 stratified `data/punch_totals.yaml` bouts opened cleanly and matched their cited CompuBox/press figures. All 10 cited academic DOIs resolved on Crossref to the exact papers named.
- **Template symmetry and basic scoring fixes:** Verified by passing tests (`tests/test_simulation.py`) and code inspection — identical fighters split evenly, swapping slots `a` and `b` mirrors outputs, and majority draws (`1-0-2` on 3 judges) are scored as draws rather than wins.
- **Backtest leave-one-out rate refitting:** Verified via `engine/backtest.py` inspection and M5 (changing Peak Pacquiao's baseline affected Cotto 2009 cleanly while each backtest excludes itself from `adjusted_rates`).
- **Two physical-logic mutation traps:** `M1` (reversed Prospect Theory) and `M2` (swapped body-shot fatigue) were both caught by `make backtest` and `pytest`.
- **Film pipeline integrity and editorial balance:** Every `{placeholder}` in `matchups/pacquiao-mayweather/scenes/*.yaml` resolved cleanly into `video/src/data/filmScenes.json` matching `artifacts/story.json` (except the `simulation.json` vs. `story.json` 1 pp split noted in `G-14`). Scene 2 gives balanced, sourced accounts of both sides of the 2010 blood-testing dispute and the 2015 shoulder claim; Scene 4 proactively discloses the round-one judging error in Pacquiao–Márquez I; and Scene 7's candid retraction of the guard-change assumption is exemplary open-science storytelling.

---

## 9. What you did not check, and why

- **The four held-out bouts (`mayweather_vs_de_la_hoya_2007`, `mayweather_vs_hatton_2007`, `pacquiao_vs_clottey_2010`, `pacquiao_vs_margarito_2010`):** Never simulated, and `make holdout` was never run, per Rule 3. Only the protocol code (`engine/holdout.py`, `engine/observations.py`) and leakage into training fits (`engine/stoppages.py`, `engine/adjusted_rates.py`) were tested.
- **Placeholder voice audio:** Excluded per the brief.
- **The other 24 rows of `data/punch_totals.yaml`, all 17 rows of `data/linking_fights.yaml`, and the bookmaker URLs in `docs/reviews/test_mark_sources.md`:** Beyond the brief's 10-row sample of `punch_totals.yaml`.
- **Blocked or 503 external pages:** `https://www.nature.com/articles/s41598-019-51975-3` returned HTTP 503 on direct fetch (verified via Crossref + Europe PMC open-access full text `PMC6817864` instead); `World Boxing News` and `BoxingScene` were not accessed or bypassed, per Rule 5.
- **Visual re-coding of the Mayweather–Judah YouTube video (`Hivpd15aiQ4`):** Confirmed the URL resolves (HTTP 200 title) and audited all 240 rows of `docs/reviews/judah_2006_guard_log.csv`, but did not visually re-score the 240 video timestamps from YouTube.
- **Re-rendering `film_draft_ten_scenes.mp4` from scratch via Remotion:** Reviewed the provided 17:06 rendered MP4 directly alongside the Remotion TSX source and JSON exports rather than spending ~15 minutes re-encoding MP4 video locally.
- **Live GitHub Actions execution:** No remote repository is configured; `.github/workflows/ci.yml` was audited statically.
