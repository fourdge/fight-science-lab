# Fight Science Lab — Consolidated Project Blueprint

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│          UNIFIED ARCHITECTURE: ORTHOGONAL DATA TO STORYBOARD VIDEO           │
└──────────────────────────────────────────────────────────────────────────────┘

  [1. OFFICIAL STATS]     ──▶ Baselines (punch rates, accuracy, fatigue curves)
  [2. FIGHTING STYLE]     ──▶ 4-Zone State Machine Chassis (Outer/Entry/Pocket/Clinch)
  [3. SPORTS SCIENCE]     ──▶ Cross-Fighter Interaction Equations & Zone Transitions
  [4. PRESTIGE EDITORIALS]──▶ Peak Camp Toggles & Uncertainty Spreads (NO double-count)
                                       │
                                       ▼
             ┌──────────────────────────────────────────────────┐
             │  Python Monte Carlo Engine (10,000 Seeded Runs)  │
             │  • 5–7 independent levers + ablation checks      │
             │  • Validated against 4 historical backtest bouts │
             │  • Outputs Credible Bands + Tornado Sensitivity  │
             └─────────────────────────┬────────────────────────┘
                                       ▼
                         [artifacts/simulation.json]
                                       │
          ┌────────────────────────────┴────────────────────────────┐
          ▼                                                         ▼
 [Remotion Video-as-Code (video/)]                    [GitHub Actions Open-Science CI]
 • Noir editorial plates (Nano Banana 3)              • Schema + 3-Tier Evidence check
 • 2–4s micro-motion beats (Google Flow)              • Re-runs sim on every SHELF PR
 • Live SVG footwork, vectors & win curves            • Posts exact win-band delta
 • Narration (Gemini TTS) + Score (Lyria 4)
```

---

## 1. Project Mission & "Git-as-Truth" Philosophy

- **Repository:** `https://github.com/fourdge` (Open-Source Fight Science Lab)
- **Subject:** Peak Manny Pacquiao (**2008–2010**) vs. Peak Floyd Mayweather Jr. (**2006–2013**), normalized to **147 lbs**, with each athlete backed by the peak aligned version of their historical training camp and support team.
- **Format & Creative Direction:** A polished, short-form **data-science and sports-psychology storyboard documentary** (*Vox × ESPN Sport Science × Behavioral Neuroscience*) built as **Video-as-Code**. Rather than attempting uncanny-valley photorealistic AI video (which hallucinates contact physics and loses state over seconds), the video uses stylized noir/schematic storyboards paired with live simulation-driven telemetry overlays and analytical narration to freeze key moments and explain *why* the fight turns where it does.
- **Open-Source Truth Loop:** Every historical stat, camp record, style rule, scientific citation, and model prior lives in auditable YAML files. Public contributors—boxing analysts, sports psychologists, data scientists, and motion designers—challenge assumptions via GitHub Pull Requests. CI automatically validates citations, re-runs the 10,000-bout simulation, and reports the exact shift in outcome probability bands.

---

## 2. Core Methodology: The Orthogonal 4-Layer Model

To capture hard-to-quantify human factors without creating "parameter soup" or **double-counting** signals already present in fight statistics, every layer has a strict, non-overlapping mathematical role:

| Layer | Data Sources | Strict Role in the Engine | Explicitly Forbidden |
| --- | --- | --- | --- |
| **1. Official Empirical Stats** | CompuBox round-by-round splits, BoxRec records, physical dimensions (height, reach, 147 lb baselines) | Sets **baseline performance distributions** (output volume, accuracy, defensive rates, cardio decay) | Stacking editorial bonuses on top of already-baked-in peak output |
| **2. Fighting Style (The Chassis)** | Film-derived tactical mechanics encoded in `data/styles/stance_matrix.yaml` | Defines the **4-Zone Stance & Range State Machine** (`outer_range`, `entry_battle`, `mid_pocket`, `clinch_reset`) and open-stance geometry rules | Flattening style into linear Elo/OVR ratings or static single-mode caricatures |
| **3. Science-Backed Psychology** | Peer-reviewed sports psychology & behavioral neuroscience literature (verified DOIs) | Governs **cross-fighter interaction equations** and **state-transition probabilities** across rounds and crisis events | Adding flat, uncalibrated "+10% grit" buffs |
| **4. Prestige Editorials & Peak Camps** | *TIME*, *Sports Illustrated*, *ESPN*, *The Ring*, primary camp records in `data/camps/` | Supplies **observable structural facts**, **scenario switches** (`optimal_alignment` vs. `historical_variance`), and **uncertainty spreads** | Converting subjective magazine praise or hagiography into arbitrary math weights |

---

## 3. Fighting Style Architecture (4-Zone State Machine)

Fighting style is the structural chassis of `engine/simulate.py`. Every exchange transitions across four spatial zones, and psychology/camp parameters steer the **transition probabilities** between zones:

1. **`outer_range` (Mayweather Edge):** 72" vs. 67" reach barrier, stabbing chest/body jab, tempo control, and lead-right threat.
2. **`entry_battle` (The Tactical War Zone):** Pacquiao's split-step feints and battle for outside lead-foot dominance vs. Mayweather's 1–2 inch micro-step pull-counters and check left hook.
3. **`mid_pocket` (Pacquiao Edge):** Rapid 4–6 punch bursts down the centerline, Roach-developed right hook punishing shoulder-roll leans, and 45-degree blind-spot pivot exits.
4. **`clinch_reset` (Mayweather Reset Button):** Stepping inside the punch arc to frame, tie up, neutralize multi-punch follow-ups, and reset ring positioning.

**Mandatory Style Rules:**

- **Open-Stance Defensive Adaptation:** Orthodox vs. Southpaw disrupts the standard Philly Shell (which leaves space for a straight left over a dropped lead shoulder). Against southpaws Mayweather holds a **mixed guard** (`mixed_guard_open_stance`) from the first bell, blended from the frame counts in `docs/reviews/judah_2006_guard_log.csv`. He does not change guard mid-fight: this rule used to require it and called it historically verified, but the Judah (2006) tape does not show it. Other southpaws are unchecked.
- **Two-Handed Southpaw Geometry:** Peak 2008–2010 Pacquiao must be modeled with his Roach-era right hook and disciplined lateral exit angles—not as a one-handed straight-line brawler.

---

## 4. Science-Backed Psychological & Support-System Constructs

The engine caps core independent simulation levers at **5 to 7 ablation-tested parameters** mapped directly to established scientific constructs and public-record proxies:

| Construct | Scientific Mechanism | Public-Record Proxy | Engine Role |
| --- | --- | --- | --- |
| **Ring IQ & "Downloading"** | Bayesian Perceptual Updating & Quiet Eye | Opponent connect % drop from Rounds 1–3 vs. Rounds 4–8 across peak bouts | Increases Mayweather's `entry_battle` counter rate and `clinch_reset` timing after Round 3 |
| **Multi-Angle Overload** | Hick's Law (reaction latency grows logarithmically with options) | Pacquiao's feint cadence, lead-foot wins, and 3+ punch cluster rate per minute | Boosts Pacquiao's `entry_battle` → `mid_pocket` breach probability, peaking in Rounds 1–3 |
| **Crisis Composure** | Yerkes-Dodson Arousal Curve & Challenge-vs-Threat Appraisal | Defensive efficiency & recovery latency in the 60s after absorbing a flush power shot | Governs autonomic stability vs. panic/retaliatory exposure following a clean knockdown or stun |
| **Scorecard Risk Discipline** | Prospect Theory & Loss Aversion | Output vs. defensive exposure when ahead or trailing in Rounds 9–12 | Shifts risk-taking vs. clock-management transitions in championship rounds |
| **Conditioning Throttle** | Central Governor Theory (neural output throttling) | Late-round volume/velocity retention vs. early-round baseline and body shots absorbed | Modulates late-round burst velocity and recovery across the 36-minute fight |
| **Coach–Athlete Synergy** | Jowett's 3+1Cs Model (Closeness, Commitment, Complementarity, Co-orientation) | Documented trainer tenure, corner audio alignment, and mid-fight tactical uptake | Controls **Corner Adaptation Bandwidth** during 60-second round breaks |
| **Human Support & Friction** | Social Support Stress-Buffering (Cohen & Wills; modern athlete burnout research) | Documented camp cohesion vs. entourage distraction and staff conflict | Controls **Pre-Fight Readiness Ceiling** and **Outcome Variance Width** |

---

## 5. Peak Training Camp & Human Ecosystem Profiles (`data/camps/`)

Elite performance is ecological, not isolated. Both fighters are modeled with a transparent scenario toggle: `camp_mode: "optimal_alignment"` (primary peak-vs-peak counterfactual) vs. `camp_mode: "historical_variance"` (capturing documented human friction).

- **Peak Pacquiao Camp Baseline (2008–2010):**
  - **Core Team:** Freddie Roach (head strategist/angle & right-hook development), Buboy Fernandez (assistant & emotional anchor), Alex Ariza (strength & conditioning), Miguel Diaz (cutman).
  - **Environment:** Split camp—high-altitude Baguio City conditioning base transitioning to Wild Card Gym (Los Angeles) for final ~3 weeks of elite stylistic sparring.
  - **Documented Human Friction (Variance Mode):** Large "royal court" entourage and documented staff clashes (profiled in *TIME* 2009 and contemporaneous camp reporting).

- **Peak Mayweather Camp Baseline (2006–2013):**
  - **Core Team:** Roger Mayweather (Michigan defense / shoulder-roll mastery) and/or aligned Floyd Sr. + Roger defensive corner, Rafael Garcia (veteran hand-wrapping/cutman), Leonard Ellerbe (operations), DeJuan Blake (camp coordination), John Sinclair (recovery).
  - **Environment:** Closed-loop Mayweather Boxing Club (Las Vegas) with sustained year-round weight discipline and relentless pro-prospect sparring.
  - **Documented Human Friction (Variance Mode):** Father–uncle corner dynamics requiring Mayweather Jr. to enforce alignment during camp and fight week.

---

## 6. Evidence Governance, Backtesting & Contributor Protocol

1. **3-Tier Evidence Standard (Enforced by `engine/validate.py`):**
   - `tier_1_empirical`: Verified fight stats (CompuBox/BoxRec) and peer-reviewed psychology/neuroscience papers with verified DOIs.
   - `tier_2_editorial_record`: High-credibility journalism (*TIME*, *Sports Illustrated*, *ESPN*, *The Ring*, primary camp dispatches) recording **observable structural facts only**.
   - `tier_3_modeled_prior`: Explicit bounded priors translating qualitative mechanisms into math, always paired with `[low, median, high]` ranges.
   - **Zero Hallucination Gate:** Any unverified value must carry `status: "placeholder_needs_citation"`. CI flags all placeholders and blocks them from official release builds.

2. **Mandatory 4-Bout Historical Backtest Suite (`tests/test_backtests.py`):**
   Before trusting peak-vs-peak outputs, the engine must reasonably reproduce round-by-round telemetry shapes and outcomes for four real historical bouts:
   - **Mayweather vs. Mosley (2010):** Validates Round 2 crisis-composure recovery and Round 3+ lock-in.
   - **Pacquiao vs. Cotto (2009):** Validates peak 147 lb pace, multi-angle overload, and Roach-era two-handed pressure. A **known miss** on one mark: the model picks him, but ends 51 fights in 100 early where bookmakers expected 67.
   - **Mayweather vs. Judah (2006):** Validates fast-southpaw early-round open-stance disruption followed by Mayweather walking him down. A **known miss** on one mark: the model picks him, but his share of rounds rises 10 points after round four and the unsourced mark is 14.
   - **Mayweather vs. Pacquiao (2015):** A **known miss**, shown and not hidden. The model leans to Pacquiao, because nothing before the fight predicts how few punches he threw in it. It has no injury handicap, because the only evidence for the size of one is the fight itself.

   A known miss carries a floor. If the model gets worse at that mark, the test fails.

3. **Credible Intervals & Sensitivity Transparency:**
   - Never present a single falsely precise number (e.g., "58.7%"). Publish **Credible Probability Bands** across 10,000 runs, split by **KO/TKO vs. Decision pathways**, accompanied by a **Tornado Sensitivity Chart** exposing which assumption moves the needle most.

4. **SHELF-Style Open-Source PR Protocol:**
   - Contributors proposing weight or parameter updates via `.github/ISSUE_TEMPLATE/` and Pull Requests must provide a **plausible `[low, median, high]` distribution** plus Tier 1/2 evidence—preventing opinionated single-number tug-of-wars.

---

## 7. Film Structure & Visual System

> **Superseded arc.** The film is now ten scenes, 12:51 long, drawn in 3D, and follows one fight. Read [SCRIPT_3D.md](../matchups/pacquiao-mayweather/SCRIPT_3D.md) for its words, [TREATMENT.md](../matchups/pacquiao-mayweather/TREATMENT.md) for what each claim rests on, [film3d/README.md](../film3d/README.md) for how it is made and [DESIGN.md](./DESIGN.md) for how it looks. The seven-scene table and the design notes below describe the first 85-second pilot and are kept for reference.

**MVP v0.1 Vertical Slice:** 60–90 second fully rendered pilot covering **Scenes 1 and 2**, proving the full YAML → Python → JSON → Remotion → CI loop before producing Scenes 3–7.

| Scene | Title | Core Visual & Analytical Focus |
| --- | --- | --- |
| **1 (MVP)** | **The Peak-Window Paradox** | Aligning 2008–2010 Pacquiao and 2006–2013 Mayweather at 147 lbs; why 2015 is not the peak baseline |
| **2 (MVP)** | **The Cognitive & Geometric Trap** | Overhead 2D footwork schematic: open-stance lead-foot war, Hick's Law attack-cones vs. Philly Shell |
| **3** | **The Invisible Corner** | Contrasting Roach/Baguio/Wild Card vs. Roger–Floyd Sr./Vegas support ecosystems and stress-buffering |
| **4** | **The Rounds 1–3 Danger Window** | Pacquiao's peak entry-breach probability before Mayweather completes perceptual timing lock |
| **5** | **The Crisis Test** | Freeze-frame autonomic arousal gauge and 60-second recovery dynamics after a clean flush left hand |
| **6** | **The Download & Crucible (R4–12)** | Bayesian perceptual lock, Central Governor cardio throttle, clinch resets, and Prospect Theory scorecard control |
| **7** | **The 10,000-Fight Verdict** | Credible win-probability bands, KO vs. Decision branches, and the Tornado Sensitivity Map showing how either man wins |

**Editorial Design System (`video/src/theme.ts`):**

- **Palette:** `#0B0D10` obsidian slate background, `#F4F1EA` bone editorial ink, `#F59E0B` kinetic amber (Pacquiao vectors), `#06B6D4` tactical cyan (Mayweather geometry), `#EF4444` alert crimson (crisis spikes).
- **Core Remotion Components:** `StoryboardFrame` (supports static plates + 2–4s micro-motion loops with subtle parallax), `StanceFootworkMap` (2D overhead range/foot-angle schematic), `CognitiveVectorOverlay`, `WinProbabilityCurve`, `TornadoSensitivityChart`, `EvidenceBadge`, and `DocumentaryCaptions`.

---

## 8. Tooling, Multi-Agent Workflow & Production Hygiene

- **Repo Structure:** `data/` (fighters, styles, psychology, camps, model parameters), `storyboard/scenes.yaml`, `engine/` (Pydantic schemas, validator, seeded Monte Carlo simulator, sensitivity & backtest runners), `artifacts/` (`simulation.json`, `report.md`), `video/` (Remotion TypeScript/React + official Remotion Agent Skills), `.github/workflows/ci.yml`.
- **Agent & Subscription Division of Labor:**
  - **Google AI Ultra (Antigravity + Deep Research + Media Suite):** Repo orchestration, primary-source Deep Research verification, stylized editorial keyframes (**Nano Banana 3**), selective 2–4s micro-motion loops (**Google Flow**), analytical documentary narration (**Gemini 3.8 Flash TTS**), and minimal tactile audio cues (**Lyria 4** — metronome, pulse, muffled arena, bell).
  - **Claude Code CLI (Ultra/Max):** Statistical engine architecture, 4-bout historical backtesting, ablation/sensitivity verification, Remotion React/SVG telemetry components, and adversarial science/PR code reviews.
- **Operational Rules:**
  - **Audio dictates timing:** Generate Gemini 3.8 Flash TTS narration tracks *before* finalizing scene durations in `storyboard/scenes.yaml` so charts and pauses sync naturally to speech cadence.
  - **Keep Git lightweight:** Commit code, YAML, and fallback SVG schematics to Git; store rendered MP4s, Nano Banana 3 raster plates, and Flow video loops in Git LFS or GitHub Releases.
  - **Clear Licensing & Transformative Hygiene:** License original code under MIT and data/scripts under CC-BY-4.0 (kept clearly distinct from Remotion's upstream license terms). Rely on stylized editorial illustration and original telemetry rather than ripped broadcast footage or photorealistic deepfakes.

---

## Background, Reasoning & Caveats

**Why this consolidation protects the project long-term**
As multiple AI agents (Antigravity and Claude Code) and future public contributors touch the repository, the biggest failure mode is architectural drift—someone adding uncalibrated "mental toughness" multipliers, hardcoding unverified stats from LLM memory, or tweaking weights to favor their favorite fighter. Anchoring the repository on a single blueprint with **orthogonal layer boundaries**, **four mandatory historical backtests**, and **SHELF-style uncertainty ranges** turns every future PR into a falsifiable scientific hypothesis rather than a fan debate.

**Key caveats to keep visible to contributors**

- **Explanatory weight is not always mathematical weight:** Human factors like cutman trust, hand-wrapping, or emotional grounding may shift overall Monte Carlo win probability by only ±1–2%, yet they remain essential to the documentary narrative because they explain *why* composure holds in late rounds. Keep mathematical weights conservative and empirically bounded while giving the human story full visual depth.
- **No simulation proves an unplayed counterfactual:** Always frame the final output as a *transparent sensitivity map*—demonstrating the exact statistical and stylistic conditions required for peak Pacquiao to overwhelm peak Mayweather, and the exact conditions required for peak Mayweather to solve peak Pacquiao.
- **Prevent slideshow fatigue during video assembly:** Even with great data, static frames lose viewer attention after 4 seconds. Ensure every storyboard panel has continuous subtle motion—drawing SVG vectors, shifting foot-position arcs, ticking probability curves, or 2–3 second Google Flow micro-motion loops synchronized to narration and sound design.
