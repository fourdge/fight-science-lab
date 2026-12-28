# Methodology — Fight Science Lab (v0.3 Symmetric Golden-Path Architecture)

For the full system specification, see [docs/PROJECT_BLUEPRINT.md](./docs/PROJECT_BLUEPRINT.md) and the independent v0.2 audit archive at [docs/reviews/claude_v02_review.md](./docs/reviews/claude_v02_review.md).

---

## 1. Orthogonal 4-Layer Model (Zero Double-Counting, Full A/B Symmetry)

Every input occupies a strict, non-overlapping mathematical layer and is evaluated through **symmetric `fighter_a` / `fighter_b` slot mechanics** (swapping Fighter A and Fighter B mirrors every output within Monte Carlo precision, and identical fighters split evenly):

1. **Official Empirical Stats (`fighters/<fighter_id>.yaml`):** Year-stamped normalized fighter profiles (`tier_1_empirical`). Every measured field (`height_cm`, `reach_cm`, `punches_thrown_per_round`, `total_connect_pct`, `power_connect_pct`, `opponent_connect_pct`, `late_round_output_retention_ratio`, `knockdown_rate_per_12_rounds`, `body_shot_share_of_landed`) plus the trait anchors enters the simulation; there are no inert stat columns.
2. **Fighting Style Chassis (`sports/boxing/stance_matrix.yaml`):** A slot-agnostic **4-Zone Stance & Range State Machine** (`outer_range`, `entry_battle`, `mid_pocket`, `clinch_reset`) parameterized by stance geometry (`orthodox` vs `southpaw`) and a `tactical_mode` per fighter. A fighter may hold a different mode against the opposite stance (`open_stance_mode`), or change mode mid-bout once perceptual download crosses a threshold (`open_stance_switch_mode`). No headline fighter changes mode: the Judah (2006) tape does not show Mayweather doing it ([review](./docs/reviews/judah_2006_guard_log.md)).
3. **Ideas From Psychology (`data/psychology/mechanisms.yaml`, `matchups/<slug>/parameters.yaml`):** The papers are real, but they support the ideas only: none of them measured what our formulas say, and the sizes are our guesses (`paper_supports: the_idea_only`). Seven constructs (`perceptual_adaptation`, `cognitive_overload`, `crisis_composure`, `risk_discipline_vs_killer_instinct`, `late_round_output_regulation`, `coach_athlete_synergy`, `human_support_and_friction`) capped at **7 shared ablation-tested SHELF levers** (`p10`, `p50`, `p90` within explicit `[domain_min, domain_max]` bounds). Cognitive overload acts only through the `entry_battle -> mid_pocket` transition. The other levers also act on accuracy, output, fatigue or damage directly.
4. **Peak Camp & Human Ecosystem (`data/camps/*.yaml`):** Observable structural facts (`tier_2_editorial_record`) powering the `camp_mode` toggle (`optimal_alignment` vs. `historical_variance`) to govern corner adaptation bandwidth, readiness ceiling, and camp execution dispersion (`sigma > 0` in both modes, wider in `historical_variance`).

---

## 2. 4-Zone Exchange, Punch Physics & Judging Mechanics

Each simulated round (`r = 1..12`) executes `10` sequential Markov spatial transitions across `N = 10,000` seeded bouts (`seed = 42`, Common Random Numbers):

- **Punch Volume & Accuracy:** A fighter's measured rates set the level; range, fatigue, adaptation and psychology move it up or down for this opponent (see section 5).
- **Early Chaos & Perceptual Download:** Hick's Law multi-angle feints (`log2(branches + 1)`) increase `entry_battle -> mid_pocket` breach probabilities, while Bayesian perceptual updating (`A_i(r) = 1 - exp(-lambda_i * corner_bandwidth_i * (r - 1))`) raises accuracy and boosts `outer_range` and `clinch_reset` control.
- **Crisis Composure & Multi-Round Carryover:** Clean flush shots trigger acute arousal shock (`Blascovich & Tomaka, 1996`; `Yerkes & Dodson, 1908`) with multi-round physical carryover (`shock_carryover`). Higher crisis composure strictly increases survival `clinch_reset` probability and accelerates recovery.
- **Body-Shot Fatigue & Central Governor:** Cumulative body punches absorbed from the opponent combine with metabolic exertion to throttle late-round output (`Noakes et al., 2005`).
- **3-Judge 10-Point-Must Scoring:** Three independent judges weight clean punching, effective aggression, and defense/ring control distinctly with realistic even-round and 10-8 knockdown criteria. Majority draws (`1-0-2`, one judge for a fighter and two even cards) are scored strictly as **Draws** under unified boxing rules.

---

## 3. Override-Free Backtests, Credible Intervals & Ablation

- **Override-Free Historical & Scenario Backtest Gate (`matchups/<slug>/backtests.yaml`, `tests/test_backtests.py`):** Every benchmark bout uses ordinary year-stamped fighter files (`mosley_2010`, `cotto_2009`, `judah_2006`, `mayweather_2015`, `pacquiao_2015`) and the exact shared engine parameters—`parameter_overrides` are banned by schema. The forced Round 2 Mosley shock is explicitly labeled `test_type: "scenario_backtest"`.
- **SHELF Credible Intervals:** What the seven levers alone could change (not how sure we are of the headline; see section 6) is sampled via **stratified correlated Latin Hypercube Sampling** (`200` draws x `600` bouts, `rho = 0.25`) from a split-normal distribution where contributor `p10` and `p90` are exact 10th and 90th quantiles, reporting true **80% Credible Probability Bands (`P10 - P50 - P90`)**.
- **Sensitivity & Ablation:** `engine/sensitivity.py` reports asymmetric two-sided `P10` and `P90` shifts (`delta_p10_pp`, `delta_p90_pp`) for every lever, and `engine/ablation.py` verifies each of the 7 levers contributes non-trivial marginal explanatory power.

---

## 4. Observed Data & Pre-Registered Held-Out Test

- **Observations (`data/bouts/`):** Per-round punch counts, official judges' cards and results, each row with its own source. Tables are complete or absent. No round-by-round punch table can be had so far, so the held-out test also accepts published whole-fight totals (`data/punch_totals.yaml`).
- **Baselines:** Derived by `engine/observations.py` from every bout in the fighter's window. Tables replace the published totals of the same fights and go through the same adjustment for opponents (section 5), so both mean the same thing to the simulator. Men he fought may still rest on published totals. When a bout is being predicted, it is removed first from both fighters' rates and from the average man's. Headline fighters' windows include later bouts (leave-one-bout-out); held-out opponents' windows hold earlier bouts only. In the held-out test, a man without tables is judged on the totals of at least two window fights, and gets the average man's body-shot share and late fade.
- **Held-out bouts:** Four bouts outside the tuning backtests, listed in `matchups/<slug>/validation.yaml`. No shared setting may see their results or counts: tests change both and check that nothing moves. When an opponent is predicted, his later fights are hidden too. Their opponents get fixed, pre-set traits.
- **Scoring (`make holdout`):** Multi-class Brier score of each round's predicted winner against the judges' majority, median relative error of punches thrown and connect rate, whether the actual winner was given at least 50%, and whether the psychology levers beat a levers-off run. Pass marks are in `validation.yaml` and locked by `validation.lock`.
- **Result: `FAIL`.** Run once, on December 26, 2026, on engine 0.6.1. Three of six marks were met: [every mark, and what it means](./docs/reviews/final_test.md).
- **Gate:** `PENDING` until every held-out bout can be scored. Nothing is simulated before then. `make release-render-pilot` and release tags require `PASS`. It is deliberately not part of `make ci`.

**What this cannot show:** the headline bout never happened, so no held-out score measures how accurate its probability is. Four bouts won by the two headline fighters are a small and one-sided test. Their whole-fight totals had also been read before the test was changed to accept them, though the pass marks were already fixed. Totals cannot test body shots or late fade at all.

---

## 5. Self-Consistency: What A Measured Rate Means Here

A fighter's punch counts were recorded in real fights, so they already contain that fighter's usual range, pacing, fatigue and mid-fight learning. Applying those effects again on top of the averages counts them twice. Until engine 0.3.1 that is what happened: against an average opponent, simulated output came out 25-40% below the fighter's own input and the opponent's accuracy 40-60% above it.

- **Reference opponent (`sports/boxing/league_average.yaml`):** an ordinary fighter file standing for the average opposition. Its connect rate must equal its opponents' connect rate, because across a division every punch landed is a punch absorbed.
- **Calibration (`matchup_norms` in `engine/simulate.py`):** before a matchup is simulated, each fighter is run against the reference opponent and scaled until the engine gives back that fighter's own output, accuracy, defence, late-round fade and knockdown rate. Fighter A's accuracy against B is then A's rate times B's opponents' rate, divided by the league rate.
- **What the mechanisms do now:** they only move a fighter away from their measured rates, to the extent this opponent differs from the average one.
- **Levers:** calibration is repeated at every lever setting. A lever can change how a matchup bends the measured rates, not what the rates were.
- **So a lever can seem to work backwards.** Turn fatigue up, and a man's measured rates stay where they are, because they were counted in fights where he was already tiring. What grows is the difference between this opponent and his usual ones. The same goes for feints. To see what a trait does to a man, change the man and keep his calibration (`norms`), as the film's what-ifs do. To ask how wrong a setting might be, calibrate again, as the re-runs do.
- **Test:** `test_every_fighter_reproduces_their_own_measured_rates` checks all fighter files.

**Limits:** a man's punch rates are adjusted for who he fought, but the reference opponent's other numbers (`sports/boxing/league_average.yaml`) are placeholders. The simulator also ignores how easily a particular man goes down, which the knockdown fit does estimate. It gives each headline man about 0.32 knockdowns of the other per fight, and the fit alone gives 0.13. Using it would cut early endings by more than half, and they are already too few ([why](./docs/reviews/early_endings.md)).

---

## 6. How Much Of This Is The Simulator?

- **Mostly it is punch rates.** Multiply each man's adjusted rates by his opponent's, with no zones, no psychology and no stances, and you already get the same favourite here and in all four past fights. Across the 200 re-runs, that one ratio explains about three quarters of the change in who wins (measured by an [independent review](./docs/reviews/gemini_independent_review.md), G-07, on engine 0.6.0).
- **What the rest is for:** questions a ratio cannot be asked, such as what one hurting punch does, or what happens if Mayweather solves him later. Those answers come from our own assumptions. No real fight has yet shown that they beat the simple ratio. The held-out test compared the levers with a levers-off run, and [they did no better](./docs/reviews/final_test.md): 0.314 with them, 0.312 without, where lower is better.
- **How sure:** 200 re-runs draw punch and knockdown rates from what the counted fights leave open, stoppage settings from what real endings leave open, and everything else from stated guesses about our error. They come in mirrored pairs, so the draws do not lean one way by luck.
- **Cause, not coincidence:** what a hurting punch costs is measured by running the same fights with it and without it. Comparing fights where it happened to land with fights where it did not would be wrong, because it lands more often on one man's better nights.

---

## 7. Two Models: The Drama Left Out, And In His Head

The fight set for March 13, 2010 fell apart in an argument over blood tests. The project leaves that argument out on purpose, then gives an opinion about it separately.

| | Model 1: the drama left out | Model 2: in his head |
|---|---|---|
| What it is | The main answer. Every test, re-run and chart is about this one | An opinion, turned into a what-if |
| What it assumes | Both men at their peaks, uninjured, with their best teams (`optimal_alignment`), under the same rules | The same fight, but Mayweather has a typical bad night |
| Wins in 100, Pacquiao – Mayweather | 44 – 54 | 65 – 33 |

**The opinion.** We think this fight was in Mayweather's head, because a fighter who's happy with a fight doesn't keep finding problems with it. Nobody measured his state of mind, and nothing here is evidence of it. Mayweather said he had [offered a fair compromise](https://rapradar.com/2010/01/08/floyd-mayweather-on-fight-cancellation/), and Pacquiao's own trainer later said [the first failed fight was his side's fault](https://www.si.com/boxing/2015/04/28/floyd-mayweather-manny-pacquiao-negotations).

**How big a bad night is.** Real fights show how far a man's punch rate and accuracy stray from his usual on any one night (`night_output_sigma`, `night_accuracy_sigma`). A typical bad night is the middle of the worse half, 0.67 of that spread below his usual: 15% fewer punches, and 36 in 100 landing instead of 42. His own nights still vary around that. His defence, chin and speed of learning are untouched, although nerves could reach those too.

**What we knew when we chose it.** We tried several sizes and saw their results before settling on this one, so it is not a blind choice. The rule was fixed before the last punch counts came in, and the numbers above are what it gives now. The table shows what other sizes do:

| Who is off, and by how much | Pacquiao | Mayweather |
|---|---|---|
| Mayweather, 3% off in everything (throws and lands less, is hit more) | 50 | 48 |
| **Mayweather, a typical bad night** | **65** | **33** |
| Mayweather, a night worse than nine in ten | 80 | 19 |
| Pacquiao instead, a typical bad night | 24 | 75 |

A bad night costs either man about the same, so model 2 says as much about how even the fight is as about Mayweather. The held-out test judges model 1 only. Code: `_in_his_head` in `engine/story.py`.
