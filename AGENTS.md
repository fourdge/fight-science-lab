# AGENTS.md — Fight Science Lab Harness (v0.3 Golden-Path Architecture)

This file is the **single source of truth** for all AI coding agents (Google Antigravity, Claude Code CLI, and human contributors) working in `fight-science-lab` (`https://github.com/fourdge/fight-science-lab`).

> **MANDATORY ARCHITECTURAL SPECIFICATION:** Read **[docs/PROJECT_BLUEPRINT.md](./docs/PROJECT_BLUEPRINT.md)** and **[docs/reviews/claude_v02_review.md](./docs/reviews/claude_v02_review.md)** before modifying the engine, schemas, or Remotion compositions.

`GEMINI.md` and `CLAUDE.md` remain thin pointers to this file and `docs/PROJECT_BLUEPRINT.md`.

---

## 1. Golden-Path Template Architecture (`fighter_a` / `fighter_b` Symmetry)

Fight Science Lab is structured as a **reusable, matchup-agnostic sports documentary template** — zero fighter names hardcoded in `engine/` or `video/src/`:

| Path | Responsibility |
| --- | --- |
| `fighters/<slug>.yaml` | Symmetric, year-stamped fighter profiles (every measured field directly drives simulated punches, accuracy, defense, body-shot fatigue, reach barriers & shock impulse) |
| `sports/boxing/stance_matrix.yaml` | Slot-agnostic 4-Zone Style State Machine (`outer_range`, `entry_battle`, `mid_pocket`, `clinch_reset`), tactical modes, and shared physical/judging constants |
| `sports/boxing/league_average.yaml` | Reference opponent. Against it, every fighter must reproduce their own measured rates |
| `data/psychology/mechanisms.yaml` | 7 core behavioral-neuroscience & support constructs with verified Tier-1 DOIs |
| `data/camps/*.yaml` | Observable Tier-2 camp ecosystems + `optimal_alignment` vs. `historical_variance` scenario toggles |
| `matchups/<slug>/` | Matchup bundle: `matchup.yaml`, `parameters.yaml` (`<=7` shared SHELF `[p10, p50, p90]` levers), `backtests.yaml` (override-free!), `storyboard.yaml` (first pilot), `SCRIPT_3D.md` (every word of the film), `TREATMENT.md` (what each scene claims and what it rests on), `scenes3d/*.yaml` (the film's scenes: timing, narration, sounds, music, sources), `scenes3d/narration.yaml` (what the narrator was sent), `pronunciations.yaml` (names the free draft voice gets wrong), `validation.yaml` + `validation.lock` (frozen protocol) |
| `data/bouts/` | Observed round-by-round punch counts and official scorecards, one file per bout, a source on every row (format in `data/bouts/README.md`) |
| `data/punch_totals.yaml`, `data/linking_fights.yaml` | Published whole-fight punch counts with their sources. `engine/adjusted_rates.py` turns them into fighter rates adjusted for opponents (`make adjusted`) |
| `schemas/` | Auto-exported JSON Schemas derived from `engine/schemas.py` (`make validate`) |
| `engine/` | Python 3.12+ duplicate-key-safe loader, 3-tier validator, symmetric 4-zone simulator, asymmetric tornado, leave-one-out ablation, override-free backtest runner, PR delta tool, pilot narrator, free draft voice (`voice.py`), film story facts (`story.py`) & the page and YouTube text (`launch.py`) |
| `film3d/` | The film: fighters, cameras and moves in Blender, the drawing (`ink.py`), the sound mix (`mix.py`) and the join (`join.py`). Start with `film3d/README.md`. Clips, voice, sounds and music never go in Git |
| `tests/` | Pytest suite: strict schema/URL/YAML rules, synthetic-fixture placeholder audit, A/B symmetry, fighter-stat sensitivity, Majority Draw & composure sign regressions, and override-free backtests |
| `matchups/<slug>/launch/` | Web page and YouTube templates. `make launch` writes `site/` and `docs/launch/`: never edit those by hand, and never type a simulated number in a template. `firebase.json` serves `site/` at the address in `launch.yaml`; only `make publish-page` makes it public, and only when the owner says so |
| `artifacts/` | Generated `simulation.json` (Remotion input with 80% credible bands + punch/zone telemetry), `story.json` (per-fight facts for film scenes) and `report.md` |
| `video/` | Slot-driven Remotion TypeScript workspace (1920x1080 @ 30fps, dynamic YAML durations, Google Fonts, asymmetric butterfly tornado) |
| `.agents/skills/` | Skills for this project, one copy for every agent (`.claude/skills/` links to it). `story-crafter` turns rough drafts into stories, under the rules in section 2 |

---

## 2. Hard Integrity & Scientific Rules (Non-Negotiable)

1. **Zero hallucinated historical statistics or fabricated academic DOIs.** Every `status: "verified"` entry requires a valid `https://` URL/DOI. Unverified entries MUST be tagged `status: "placeholder_needs_citation"`.
2. **3-Tier Evidence Enforcement:** `tier_1_empirical` entries are **forbidden** from being labeled `modeled_prior` (enforced by Pydantic). Duplicate YAML keys are rejected by `UniqueKeySafeLoader`.
3. **Zero Inert Fighter Data & Zero Backtest Overrides:** Every empirical field in `fighters/*.yaml` must affect simulation output (enforced by `test_every_measured_fighter_yaml_stat_changes_simulation_output`). `backtests.yaml` forbids `parameter_overrides` — backtests must run ordinary fighter profiles through the exact same `<=7` shared levers. A fight the model gets wrong is declared with `known_miss`, never patched with an unsourced handicap.
4. **Strict A/B Symmetry & Real Boxing Rules:** Identical fighters must split ~50/50, swapping Slot A↔B must mirror outcomes, `1-0-2` on 3 judges is an official **Majority Draw** (requiring `>= (judges // 2) + 1` to win), and post-shock clinching must increase monotonically with composure.
5. **Full-Input Provenance Hash:** `config_hash` hashes all input layers (fighters, camps, stance matrix, shared levers, seed, camp mode).
6. **Lightweight Git & Split Licensing:** Binary media (`video/public/assets/*.png`, `video/public/audio/*.mp3`) and vendored skills (`video/.agents/`) are gitignored; media checksums live in `video/public/media-manifest.json`. Code is MIT (`LICENSE`), original data/scripts are CC-BY-4.0 (`DATA_LICENSE.md`), separate from Remotion's upstream license.
7. **Sourced Baselines:** A `verified` value under `empirical_baselines` must equal the value derived from `data/bouts/` (`make derive`). Until then the five punch rates and the knockdown rate must equal what `engine/adjusted_rates.py` fits to the counted fights (`make validate` checks). Never type a punch count, score or baseline from memory, and never add or drop a counted fight to move a result. BoxRec turned our automated reader away: its figures count only once the page has been read in a way `data/read_by_hand.yaml` allows and is marked there. Never work around a refusal. A search summary of the page does not count.
8. **Held-Out Bouts Are Not Tuning Data:** Do not change traits, levers, the stance matrix or the simulator in response to `make holdout` output. Changes to the protocol (`validation.yaml`, `validation.lock`, `engine/holdout.py`, `engine/observations.py`) go in their own PR with the reason stated; CI rejects PRs that mix them with model or data files, including `engine/adjusted_rates.py`, `engine/punch_totals.py` and `engine/stoppages.py`.
9. **Self-Consistent Baselines:** Measured rates already contain a fighter's usual fatigue, range and adaptation. A new mechanism must keep `test_every_fighter_reproduces_their_own_measured_rates` passing; never multiply an effect onto a measured rate outside the calibration. Simulated nights must also stray from those rates as far as real ones do (`test_simulated_nights_stray_as_far_as_real_ones`), and fights must end early as often as real ones, with and without a knockdown (`make stoppages`, `tests/test_stoppages.py`).
10. **Film Numbers Come From The Model:** Simulated numbers in `scenes3d/*.yaml` are `{names}` filled by `engine/story.py`, never typed. Every beat is labelled `illustrated`, `simulated`, `imagined`, `real_fight` or `real_study`. A real fight or study needs a source, and so does every move in an imagined fight.
11. **Pre-Commit Verification:** Always run `make ci` (ruff + eslint/tsc + validate + backtest + pytest + simulate) before committing. Official release renders run `make release-render-pilot` (blocked by `make validate-strict` until zero placeholders remain).
