# Fight Science Lab — Simulation Report (`pacquiao-mayweather`)

**Matchup:** Peak Pacquiao (2008-2010) (Slot A) vs. Peak Mayweather (2006-2013) (Slot B)  
**Engine:** `v0.6.1` (`symmetric_4_zone_state_machine`) | **Camp Mode:** `optimal_alignment` | **Bouts:** `10,000` | **Seed:** `42` | **Hash:** `0af16e74addd`

> **Epistemic Status:** `122` fields remain tagged `placeholder_needs_citation`. `make validate-strict` blocks official production renders until verified citations are supplied.

## 1. 80% SHELF Credible Probability Bands (`P10 – P50 – P90`)

*Sampling:* `correlated_lhs_split_normal (draws=200, bouts/draw=600, rho=0.25)`

| Outcome | Point Median (`seed=42`) | 80% Credible Band (`P10 – P90`) | Method Breakdown |
| --- | ---: | ---: | --- |
| **Peak Mayweather (2006-2013)** | **55.6%** | `51.0% – 57.8%` | Dec 45.9% · KO/TKO 9.8% |
| **Peak Pacquiao (2008-2010)** | **42.7%** | `40.6% – 46.9%` | Dec 34.2% · KO/TKO 8.6% |
| **Official Draw** (incl. Majority Draws: 0.5%) | **1.7%** | `1.2% – 2.5%` | — |

**These bands are not how sure we are.** They ask only what happens if the seven shared levers are stronger or weaker. They leave out how wrong each fighter's own numbers could be, which matters far more: see `how_sure` in `artifacts/story.json`, which is the range the film gives.

The film's percentages come from a longer run of the same model and settings (`artifacts/story.json`), so they can differ from this table by about a point.

- **Average 12-round scorecard:** MAYWEATHER `114.58` — PACQUIAO `113.10` | **MAYWEATHER:** one guard from first bell to last
- **Simulated punch telemetry / round:** PACQUIAO `12.7/54.0` (body `3.1`) vs. MAYWEATHER `14.0/38.0` (body `2.7`)
- **Camp Mode Toggle (`optimal_alignment` → `historical_variance`):** PACQUIAO `42.7%` → `42.1%` | MAYWEATHER `55.6%` → `56.1%`

## 2. 4-Zone Spatial Occupancy & Phase Win Share

| Spatial Zone | Overall Occupancy |
| --- | ---: |
| `outer_range` | 32.7% |
| `entry_battle` | 34.2% |
| `mid_pocket` | 19.7% |
| `clinch_reset` | 13.5% |

| Fight Phase | PACQUIAO Round Share | MAYWEATHER Round Share | Even Round Share |
| --- | ---: | ---: | ---: |
| **Early (R1–R4)** | 45.2% | 53.0% | 1.8% |
| **Middle (R5–R8)** | 41.7% | 56.5% | 1.7% |
| **Late (R9–R12)** | 42.5% | 55.8% | 1.7% |

## 3. Override-Free 4-Bout Historical Backtest Gate

| Bout | Type | Slot A Win % | Slot B Win % | Stoppage % | Gate |
| --- | --- | ---: | ---: | ---: | --- |
| Floyd Mayweather Jr. vs. Shane Mosley (2010 — R2 Shock Scenario) | `scenario_backtest` | 23.4% | 75.5% | 22.6% | **PASS** |
| Manny Pacquiao vs. Miguel Cotto (2009) | `historical_backtest` | 79.6% | 19.7% | 49.6% | **KNOWN MISS** |
| Floyd Mayweather Jr. vs. Zab Judah (2006) | `historical_backtest` | 11.9% | 87.1% | 25.7% | **KNOWN MISS** |
| Floyd Mayweather Jr. vs. Manny Pacquiao (2015 Actual Bout) | `historical_backtest` | 49.8% | 47.8% | 20.5% | **KNOWN MISS** |

**Known miss, Manny Pacquiao vs. Miguel Cotto (2009):** The model picks Pacquiao but ends only 51 fights in 100 early. Three bookmakers' prices put it at 67. Part of the gap is hindsight: our knockdown rates include his later fights, when he stopped fewer men (docs/reviews/early_endings.md).

**Known miss, Floyd Mayweather Jr. vs. Zab Judah (2006):** The model picks Mayweather and has him improve as the fight goes on, but his share of rounds rises 10 points from rounds 1-4 to 5-12 and the mark is 14. That mark has no source. It stays, missed, until real round-by-round scorecards can replace it.

**Known miss, Floyd Mayweather Jr. vs. Manny Pacquiao (2015 Actual Bout):** Nothing before the fight predicts how little Pacquiao did in it: 35.8 punches a round, about a third below forecast. Given the real counts, the model does pick Mayweather. An injury handicap of 0.80 used to hide this. It had no source, so it is gone. Bookmakers gave Mayweather 58 in 100, and the model gives him 46.

## 4. Asymmetric OAT Tornado Sensitivity (7 Shared SHELF Levers: `P10 → P90`)

| Rank | Shared Lever | SHELF `[P10, P50, P90]` | PACQUIAO Δ at P10 | PACQUIAO Δ at P90 | Total Span |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | `central_governor_fatigue_gain` (Central Governor Fatigue & Body-Shot Throttle) | `[0.14, 0.28, 0.46]` | -2.84 pp | +2.51 pp | **5.35 pp** |
| 2 | `prospect_scorecard_risk_gain` (Prospect-Theory Scorecard Risk Asymmetry) | `[0.14, 0.34, 0.58]` | -0.62 pp | +0.51 pp | **1.13 pp** |
| 3 | `adaptation_learning_slope` (Perceptual Adaptation Slope (Downloading)) | `[0.18, 0.34, 0.52]` | +0.58 pp | -0.48 pp | **1.06 pp** |
| 4 | `crisis_composure_clinch_gain` (Crisis Composure Survival & Clinch Reflex Gain) | `[0.3, 0.62, 0.95]` | +0.26 pp | -0.75 pp | **1.01 pp** |
| 5 | `hick_overload_breach_gain` (Hick's Law Feint-Entropy Pocket Breach Gain) | `[0.18, 0.38, 0.62]` | +0.19 pp | -0.49 pp | **0.68 pp** |
| 6 | `corner_synergy_adaptation_gain` (Coach–Athlete Corner Adaptation Bandwidth (3+1Cs)) | `[0.78, 1.0, 1.22]` | +0.20 pp | -0.24 pp | **0.44 pp** |
| 7 | `camp_stress_buffer_gain` (Human Support Stress-Buffer Variance Damping) | `[0.75, 1.0, 1.3]` | -0.01 pp | -0.04 pp | **0.03 pp** |

## 5. Leave-One-Out Lever Ablation Report

| Lever Disabled (Neutral Value) | Slot A Win Δ | Mid-Pocket Δ | Stoppage Δ |
| --- | ---: | ---: | ---: |
| `adaptation_learning_slope` (`0.0`) | +3.00 pp | +9.22 pp | +1.41 pp |
| `central_governor_fatigue_gain` (`0.0`) | -5.70 pp | +1.85 pp | +0.26 pp |
| `hick_overload_breach_gain` (`0.0`) | +0.54 pp | -5.65 pp | -0.27 pp |
| `crisis_composure_clinch_gain` (`0.0`) | +0.76 pp | +0.45 pp | +3.48 pp |
| `corner_synergy_adaptation_gain` (`0.5`) | +0.70 pp | +2.70 pp | +0.28 pp |
| `prospect_scorecard_risk_gain` (`0.0`) | -1.12 pp | -0.72 pp | -0.74 pp |
| `camp_stress_buffer_gain` (`0.5`) | +0.12 pp | +0.01 pp | -0.04 pp |

---
*Generated deterministically by `python -m engine.simulate`. Do not edit manually — submit SHELF `[p10, p50, p90]` PRs and run `make simulate`.*
