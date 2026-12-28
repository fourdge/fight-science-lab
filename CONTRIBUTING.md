# Contributing to Fight Science Lab

Thank you for helping make **Fight Science Lab** a rigorous, falsifiable, peer-auditable documentary. Read [docs/PROJECT_BLUEPRINT.md](./docs/PROJECT_BLUEPRINT.md) and [AGENTS.md](./AGENTS.md) before opening a PR.

---

## Non-Negotiable Contribution Rules

1. **Zero hallucinated stats or fabricated DOIs.** Every `verified` entry must cite a primary `https://` URL or resolving `https://doi.org/...` link. Duplicate YAML keys and non-HTTPS provenance strings fail validation automatically.
2. **3-Tier Evidence Standard:**
   - `tier_1_empirical`: Verified fight telemetry (CompuBox/BoxRec/NSAC) and peer-reviewed psychology/neuroscience papers. Cannot be downgraded to `status: "modeled_prior"` to bypass `make validate-strict`.
   - `tier_2_editorial_record`: High-credibility journalism (*TIME*, *Sports Illustrated*, *ESPN*, *The Ring*) documenting **observable structural facts only** (never subjective praise turned into math bonuses).
   - `tier_3_modeled_prior`: Explicit SHELF `[p10, p50, p90]` bounded priors translating qualitative mechanisms into zone transitions (`<= 7` independent shared levers).
3. **SHELF-Style `[p10, p50, p90]` Parameter Protocol:** Do not submit single-number opinions. Every parameter challenge in `matchups/<slug>/parameters.yaml` must supply true 10th, 50th, and 90th percentile credible quantiles (`p10 <= p50 <= p90` inside `[domain_min, domain_max]`) plus Tier 1/2 evidence.
4. **Override-Free Historical Backtest Gate:** Any change to `fighters/*.yaml`, `sports/boxing/stance_matrix.yaml`, `matchups/<slug>/parameters.yaml`, or `engine/simulate.py` must pass all historical and scenario backtests (`matchups/<slug>/backtests.yaml`, `tests/test_backtests.py`) using the exact same shared engine constants and fighter profiles with **zero `parameter_overrides`**.

5. **Observed Data & Held-Out Bouts:** Measured baselines are computed from `data/bouts/` (see [data/bouts/README.md](./data/bouts/README.md)). The bouts listed under `holdout_bouts` in `matchups/<slug>/validation.yaml` test the model and must never be used to tune it. Its pass marks are frozen by `validation.lock`; propose changes in a separate PR.

---

## Local Pre-PR Checklist

```bash
make ci            # lint (ruff + eslint + tsc), validate, backtest, test, simulate
make derive        # Baselines computed from data/bouts/
make ablation      # Inspect marginal impact of each of the 7 shared levers
```

When your PR modifies `fighters/`, `sports/`, `data/`, `matchups/`, or `engine/`, GitHub Actions CI automatically runs linting, schema & evidence validation, all backtests, pytest invariants, a headless Remotion still smoke check, and a fork-safe comparison (`engine/pr_diff.py`) showing the exact shift from `main` in `$GITHUB_STEP_SUMMARY`. Official release renders (`make release-render-pilot` or Git tags `v*`) enforce `make validate-strict` and `python -m engine.holdout --strict`, blocking any unverified `placeholder_needs_citation` values and any model that has not passed its held-out bouts.

See [LICENSE](./LICENSE) (MIT for code) and [DATA_LICENSE.md](./DATA_LICENSE.md) (CC-BY-4.0 for data/scripts + upstream Remotion/CompuBox/TTS notices).
