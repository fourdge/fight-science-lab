# Fight Science Lab — Peak Pacquiao vs. Peak Mayweather

**[Watch the film on YouTube](https://youtu.be/Z9IgD9EDLt8)** (13 minutes) or **[visit the website](https://toolate.fourdge.com/)**.

**They had a date: March 13, 2010. They fought five years later.** It fell apart in an argument over blood tests. We leave that argument out, on purpose. We rebuilt Manny Pacquiao (2008–2010) and Floyd Mayweather Jr. (2006–2013) from published punch counts and ran their peak matchup 40 million times.

There are two answers:

1. **With the drama left out.** Both men turn up at their best, with their best teams, under the same rules. Mayweather wins 54 fights in 100 and Pacquiao 44, and our numbers could be off by enough (Pacquiao 25 to 64 in 100, eight times in ten) that the model cannot call a favourite.
2. **If it was in his head. This is our opinion, not a finding.** We think this fight was in Mayweather's head. Nobody can measure that, so it is a what-if: give him a typical bad night, and Pacquiao wins 65 in 100 to his 33. [How we set it](./METHODOLOGY.md#7-two-models-the-drama-left-out-and-in-his-head).

**The model failed its final test.** We set four real fights aside, fixed six pass marks, and ran it once. It met three. It picked every winner, but it was too sure of itself in one fight and too far out on punches thrown, and its settings for learning, nerves and fatigue forecast the rounds no better than leaving them out. [Every mark, and what it means](./docs/reviews/final_test.md).

Every number, source, and miss is in this repository so anybody can check it or prove us wrong.

### Start here (no code required)

- **Suggest, challenge or correct:** [log an issue](https://github.com/fourdge/fight-science-lab/issues/new?template=tell-us.yml). A link to your source helps, but you can start without one. For a parameter, a citation or a fight record, [three more detailed forms](https://github.com/fourdge/fight-science-lab/issues/new/choose) ask for what we need.
- **Read the film & every source behind it:** [SCRIPT_3D.md](./matchups/pacquiao-mayweather/SCRIPT_3D.md) has every word of the 13-minute film. [TREATMENT.md](./matchups/pacquiao-mayweather/TREATMENT.md) goes through it scene by scene: what each claim rests on, how sure we are, and what we don't claim. [film3d/](./film3d/README.md) is how it was made.
- **See the method and its misses:** [METHODOLOGY.md](./METHODOLOGY.md) and the independent audit in [gemini_review_response.md](./docs/reviews/gemini_review_response.md).
- **See the visual design system:** [docs/DESIGN.md](./docs/DESIGN.md) ("Codex & Machine" — film, web page, thumbnail, and brand assets).

---

## Architecture (v0.3 Symmetric Golden-Path Template)

Every visual chart, probability band, and narration beat traces deterministically from version-controlled YAML (`fighters/`, `sports/boxing/`, `data/`, `matchups/pacquiao-mayweather/`) through a symmetric 4-Zone Style State Machine Monte Carlo simulator (`engine/`) into typed artifacts (`artifacts/simulation.json`, `artifacts/report.md`) and a slot-driven Remotion TypeScript video workspace (`video/`).

- **Zero inert fighter stats:** Every measured rate in `fighters/*.yaml` (`reach_cm`, punches thrown/round, total & power connect %, opponent connect %, body-shot share, late-round retention, knockdown rate) directly drives simulated punch telemetry, body-shot fatigue, and zone outcomes.
- **Self-consistent baselines:** Against a league-average opponent, the engine gives every fighter back their own measured rates, so mechanisms only add what is specific to a matchup (see [METHODOLOGY.md](./METHODOLOGY.md), section 5).
- **7 shared independent levers (`SHELF [p10, p50, p90]`):** Mapped 1-to-1 to 7 ideas from psychology and exercise science in `data/psychology/mechanisms.yaml`. The papers are real and gave us the ideas. None of them tests boxing or gives us an equation or a number. They act through 4-zone transitions, accuracy, survival reflexes, and fatigue throttling.
- **Override-free 4-Bout Historical Backtests:** Mosley (2010 R2 shock scenario), Cotto (2009, a declared miss: right winner, but too few early endings), Judah (2006, a declared miss: right winner, but he improves by less than the mark), and Mayweather–Pacquiao (2015, a declared miss: the model gets the winner wrong) run as ordinary `fighters/<slug>.yaml` profiles sharing the exact same 7 levers — zero `parameter_overrides`. A declared miss has a floor, and the test fails if the model gets worse than that.
- **80% Credible Probability Bands & Leave-One-Out Ablation:** Computed via correlated Latin Hypercube Sampling (`200` stratified split-normal draws) rather than a single falsely precise number. These bands cover the seven levers only. The film's own range (25 to 64 in 100 for Pacquiao) also lets the fighters' numbers be wrong, and is the one to quote.

---

## Quick Start

```bash
make setup           # Install Python 3.12 (.venv via uv/pip) + Remotion (video/) deps
make ci              # Run ruff + eslint/tsc + validate + 4 backtests + pytest + simulate
make derive          # Fighter baselines computed from data/bouts/
make adjusted        # Fighter rates fitted to published punch and knockdown counts, adjusted for opponents
make holdout         # Score held-out bouts (already run once: FAIL. Not for tuning)
make film3d          # Film, mix and render a scene, SCENE=<name in matchups/*/scenes3d/> (needs Blender: film3d/README.md)
make join-film3d     # Join the ten scenes into one film
make voice-setup     # Install a free voice for drafts, about 390 MB, once (then: make film3d NARRATOR=heart)
make launch          # Write the web page (site/) and the YouTube text and captions (docs/launch/)
make preview-page    # Serve that page on this computer the way Firebase will
python -m engine.story --find-fight   # Search 40 million fights for the one the film follows (about 3 minutes)
make studio          # Launch Remotion Studio interactively (PilotScenes1And2)
make render-pilot    # Render draft 1920x1080 @ 30fps MP4 to video/out/pilot_scenes_1_2.mp4
```

*Note on media assets:* High-resolution visual plates (`video/public/assets/`) and narration audio (`video/public/audio/`) are gitignored to keep Git lightweight (checksums tracked in `video/public/media-manifest.json`). Missing plates fall back automatically to custom SVG editorial schematics, and narration audio can be regenerated locally via `make narrate`. The film's clips, voice, sounds and music are not here either: [film3d/README.md](./film3d/README.md#what-you-need-that-is-not-in-this-repo) lists each one and where it comes from.

---

## Documentation & Licensing

- [docs/PROJECT_BLUEPRINT.md](./docs/PROJECT_BLUEPRINT.md) — Consolidated orthogonal 4-layer architecture
- [docs/reviews/claude_v02_review.md](./docs/reviews/claude_v02_review.md) — Preserved independent audit record guiding v0.3
- [METHODOLOGY.md](./METHODOLOGY.md) — Mathematical specification & backtest methodology
- [CONTRIBUTING.md](./CONTRIBUTING.md) — SHELF `[p10, p50, p90]` PR protocol & 3-Tier Evidence Standard
- [AGENTS.md](./AGENTS.md) — Multi-agent harness (`GEMINI.md` and `CLAUDE.md` point here)
- **Licenses:** Source code under [MIT](./LICENSE); original data, schemas & scripts under [CC-BY-4.0](./DATA_LICENSE.md) (see `DATA_LICENSE.md` for Remotion upstream license and third-party record notices).
