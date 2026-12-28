# Independent Architecture & Science Review (Claude Code on `98df28d`)

Preserved verbatim as an open-science audit record guiding the v0.3 golden-path refactor.

- **Reviewed commit:** `98df28d` (`v0.2.0`)
- **Key P0 findings addressed in v0.3:**
  1. Fighter YAML stats were inert; refactored so every measured metric in `fighters/*.yaml` directly drives simulated punch rates, accuracy, defense, body-shot fatigue, reach barriers, and shock impulse.
  2. Backtests previously relied on `parameter_overrides`; refactored to zero-override fighter-vs-fighter validation sharing one set of 7 global engine levers, plus explicit `scenario_backtest` tagging for the forced Mosley Round 2 shock test.
  3. Release gate (`validate-strict`) conflicted with `test_schemas.py`; placeholder-audit tests now run against isolated synthetic `tmp_path` fixtures so `make validate-strict && make test` can pass simultaneously.
  4. Majority Draws (`1-0-2` on 3 judges) were scored as Majority Decisions; fixed to require strict majority (`>= (judges // 2) + 1`).
  5. Crisis composure clinch sign was inverted (`c * (1 - c)`); fixed to use acute shock indicator × composure.
  6. SHELF `[low, median, high]` bands now treat `low`/`high` mathematically as true `P10`/`P90` quantiles sampled with 200 Latin Hypercube draws and optional within-fighter correlation.
  7. Pilot captions, badges, reaction-time metrics, asymmetric butterfly tornado bars, dynamic YAML durations, fonts, and continuous motion fixed so every on-screen figure traces verbatim to `artifacts/simulation.json`.
  8. Refactored to a symmetric `fighter_a` / `fighter_b` golden-path template (`fighters/`, `sports/boxing/`, `matchups/pacquiao-mayweather/`), stripped binary media & vendored skills from Git history via `media-manifest.json`, split MIT + CC-BY-4.0 licenses, and hardened fork-safe CI with delta-from-main reporting.
