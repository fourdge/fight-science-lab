# Independent Art, Brand & UX Design Review — Fight Science Lab

- **Reviewed commit:** `2d7e4fa` (worktree branch `design/gemini`, read-only audit of `video/out/film_draft_heart.mp4`, `video/src/`, `site/index.html`, `matchups/pacquiao-mayweather/launch/`, `docs/launch/youtube.md`, `README.md`, and `.github/ISSUE_TEMPLATE/`)
- **Status:** Steps 1–3 complete. Waiting for owner's direction choice before Step 4 build.
- **Preview artifacts (untracked, in `video/out/design/`):** 18 direction stills (5 subjects × 3 directions + 3 × 160px thumbnail tests) and 1 seven-second moving test (`d1_motion_test.mp4`).

---

## 1. Verdict

**Would I put my name on this today? No — not on the visual craft, though I would gladly put my name on the honesty and structure.**

The writing, scientific candor, and narrative architecture are unusually good. Moments like the Round 3 POV guessing game (`04:26–05:18`), the live 60-second corner clock (`07:23–08:25`), and the Judah tape confession (`09:30–10:15`) prove there is a real documentary filmmaker's instinct inside this project. Right now, however, the visual packaging actively fights that trust: within four seconds of pressing play, the film looks like a dark-mode Tailwind SaaS deck animating stick-figure puppets inside a Flash boxing arena. Viewers who care about boxing will judge its rigor by its thumbnail and opening thirty seconds before they ever reach the honest science.

### The three changes that matter most

1. **Give the project one unmistakable visual identity—and make the visual surface do the honesty work.** Replace the default Tailwind `#F59E0B` / `#06B6D4` + `Inter` dark-slate template with a single editorial voice shared by the film, the web page, the thumbnail, and the missing brand assets (mark, favicon, YouTube banner/avatar, title card). Separate **what is illustrated or historical** from **what is simulated** by changing the physical medium itself (paper vs. carbon machine), not just changing a tiny corner pill.
2. **Replace the tapered-capsule puppets, static bokeh room, comic starbursts, and slide-whistle rewind.** Upgrade the boxers to proper anatomical silhouettes with real light/ground contrast (so they survive 160px thumbnails and convey weight, stance, and torque), break the 17-minute visual monotony across real fights, analytical studies, and data plates, and replace the cartoon sine-sweep rewind SFX in `engine/scene_audio.py:85-87`.
3. **Fix the thumbnail, mobile page, and contributor ramp.** Name both fighters on the thumbnail so it reads cleanly at 160px wide, bring the web page's brand header and core finding cleanly above the fold on phone and desktop, enlarge mobile SVG chart text above 14px, add a data table for Chart 2, and stop dropping general boxing fans straight from `"Send it to us"` into unintroduced ML jargon (`SHELF [p10, p50, p90]`).

---

## 2. First impressions (Step 1, unchanged)

Recorded after watching `video/out/film_draft_heart.mp4` (17:41) straight through, inspecting `site/index.html` on phone (390×844) and desktop (1440×900) in light and dark modes, and viewing `site/preview.jpg` at 1280×720 and 160×90—before reading any code, `docs/reviews/`, `TREATMENT.md`, or `PROJECT_BLUEPRINT.md`.

### Watching the film (17:41, straight through)

- **Where I leaned in:**
  - `04:26–05:18` (Scene 4, POV guessing game through Mayweather's eyes + shoulder-drop tell + second guess). Putting the viewer in the ring with a 3-second countdown and then proving the shoulders move first is the single moment the film stops lecturing and makes you feel boxing.
  - `06:13–06:17` (Scene 5, straight left impact into sudden ringing silence). The sound design carries real drama where the drawing doesn't.
  - `07:23–08:25` (Scene 6, live 60-second corner clock counting down while the viewer chooses between three corner instructions over a heartbeat).
  - `09:30–10:15` (Scene 7, 240-frame Judah tape bar chart where Round 6 rises and collapses: "It isn't there. We were wrong to build it in"). Rare, disarming honesty.
  - `12:50–13:30` (Scene 9, split-screen identical rounds 10–12 producing opposite decisions, rewound to show only rounds 5 and 6 differed). Strong narrative structure.
- **Where I thought "a machine or code template made this":**
  - **00:04 (immediately):** The boxers look like stiff assembly-diagram mannequins — smooth dark-grey pills outlined in 1px teal/amber with oversized circle gloves and neon shorts. Zero anatomical weight, shoulder torque, head movement, light/shadow modelling, or grit. Punches telescope straight out and trigger a flat white comic starburst (`*`).
  - **00:36–01:02 (Scene 1, 2×2 card grid):** Looks like a dark-mode Tailwind SaaS feature comparison grid (`Why he could win` / `Why he could lose` inside four identical thin-bordered rounded cards) bolted awkwardly between the moody stool opening and the title card.
  - **01:08–01:15 (rewind sound):** Cartoon slide-whistle / sci-fi "woop-woop" sound clashes badly with the sober tone.
  - **01:16 (Title card `The Unsolved Fight`):** Plain serif centered on flat black with cyan/amber sans subhead — looks like a default keynote placeholder with zero identity.
  - **Every ringside and historical scene (`00:16`, `01:24`, `03:40`, `05:24`, `06:44`, `07:40`, `11:18`, `12:48`):** The exact same static room for 17 minutes — two flat triangular spotlight cones, floating grey bokeh bubbles, four straight horizontal grey ropes, and two figures glued to identical X coordinates. Real historical fights reuse the exact same puppets turned grey with a right-hand Wikipedia-style card sidebar.
  - **Dot-grid fatigue (`04:08`, `05:44`, `06:58`, `08:28`, `09:02`, `11:58`, `14:22`, `15:06`, `15:38`, `16:45`):** The same 10×10 cyan-and-amber dot grid + giant sans number on `#0B0D10` dark slate repeats roughly ten times. By Scene 10, five consecutive dot/block charts feel like an automated data-viz notebook export rather than cinema.
- **Where I got bored or lost:**
  - `01:40–02:36` (Scene 2 timeline/strips): Clear and fair, but visually dry — feels like an animated slide deck after the Scene 1 bento-card detour.
  - `10:40–12:30` (Scene 8 body shots -> Cotto -> 100 dots -> Round 9): Visually repetitive middle slump — bar chart, grey puppet sidebar, dot grid, ringside loop, all in the same dark slate void and metronomic sentence-pause-sentence cadence.
  - `15:05–17:00` (Scene 10): Intellectually strong ending slowed down by five consecutive abstract dot/square matrices in the same dark void before finally returning to the overhead footprints at `17:08`.

### Opening `site/index.html` (phone & desktop, light & dark)

- **First surprise:** Light mode looks noticeably more human and editorial than the film — warm cream paper, crisp serif display headline, calm scannable essay structure.
- **Immediate weaknesses:**
  - **Zero identity at the top:** No site name, no logo, no header, no byline — opens straight into an H1 in empty space.
  - **Page and film look like two unrelated brands:** The page uses warm editorial serif headings on cream paper (light mode), while the film is cold neon cyan/amber geometric sans on dark slate. On light mode, the pitch-black cartoon thumbnail sits like a glued-on dark widget box with a white `"The film is coming soon"` footer strip.
  - **Desktop above-the-fold crop (1440×900):** Left-aligned hero leaves massive empty right whitespace and pushes the bottom half of the video preview card (and its `"The film is coming soon"` strip) below the fold.
  - **Card-template tells & dry bottom half:** Charts live inside identical thin-bordered rounded cards; after the two charts, the bottom ~40% of the page is plain two-column text with zero visual anchors or illustrations.

### Viewing the thumbnail (1280×720 and 160×90)

- **At 1280×720:** Clean typography (`5 years / too late`), good contrast, uncluttered — but the stiff vector puppets read as a casual flash game or explainer template rather than serious boxing journalism. Neither fighter is named, and `"5 years too late / So we sent them back."` without context reads vaguely like time-travel sci-fi rather than Pacquiao vs. Mayweather.
- **At 160px wide (phone list):** `"5 years too late"` stays legible, but `"So we sent them back."` degrades into barely readable tiny white pixels, and the dark-grey puppets almost disappear into the black backdrop, leaving neon teal and orange shorts floating in darkness.

---

## 3. The tells (worst first)

1. **Default Tailwind v3 500-swatches + Inter + JetBrains Mono on dark obsidian slate** (`video/src/theme.ts:19-41`, `matchups/pacquiao-mayweather/matchup.yaml:28,33`). Exact Tailwind defaults (`#F59E0B` amber-500, `#06B6D4` cyan-500, `#EF4444` red-500, `#10B981` emerald-500) paired with developer-doc names (`"KINETIC AMBER // SOUTHPAW"`, `"TACTICAL CYAN // ORTHODOX"`). **What a person who cared would do:** Choose colors tied to boxing print history or fine-art pigment (e.g., sanguine vermilion vs. Prussian slate blue, or corner red vs. steel blue) and pair an authentic editorial serif with a distinct technical sans/mono that matches the web publication.
2. **Tangent-circle capsule puppets outlined in 2px neon** (`video/src/film/SideFighter.tsx:13-18, 45-133`, `video/src/film/rig.ts:128-142`; visible from `00:04` onward and on `site/preview.jpg`). Every limb is literally two circles joined by straight tangent lines (`taper()`) filled with low-contrast dark slate (`#1A212B` = 1.20:1, `#2C3543` = 1.57:1, `#3A4557` = 2.01:1 against `#0B0D10`). At 160px thumbnail width, the bodies vanish and leave floating shorts. **What a person who cared would do:** Draw grounded anatomical silhouettes (ribcage, deltoid mass, forearm taper, knee bend, boxing boots, real foot placement) that hold clear figure-ground contrast without glowing neon outlines.
3. **SaaS dark-mode bento cards inserted mid-film** (`video/src/film/FourReasons.tsx:64-67` at `00:36–01:02`; `video/src/film/ThreeAnswers.tsx:117-119` at `07:55`). Four identical `borderRadius: 18`, `3px`-bordered `#12161D` pricing-table cards interrupt the opening mood right before the title card. **What a person who cared would do:** Use typographic editorial rules, split-column ledger hairlines, or anatomical callouts instead of rounded app-dashboard boxes.
4. **Identical static arena stage + 110 CSS bokeh bubbles for 17 minutes** (`video/src/film/Stage.tsx:7-64`; visible across Scenes 1, 3, 4, 5, 6, 8, 9). Two flat polygon spotlight cones and 110 drifting grey `<circle>` dots sit behind every fight—including real historical bouts, where turning the same puppets monochrome (`oldFilm`) and slapping on a right-hand fact card looks like a generated slide template. **What a person who cared would do:** Visually separate historical archival bouts, live tactical exchanges, and simulated telemetry by changing framing, surface texture, and graphic language.
5. **14-ray comic starbursts & cartoon slide-whistle rewind** (`video/src/film/Burst.tsx:16-32` at `06:13`, `06:44`; `engine/scene_audio.py:85-87` at `01:08–01:15`, `03:04`, `04:54`, `06:18`, `09:31`, `13:26`). A 14-line comic-strip star explodes over a fighter's face on big shots while a pure upward sine chirp (`240*t + 520*t**2`) plays whenever the film rewinds. **What a person who cared would do:** Show impact through recoil, sweat/chalk scatter, or a precision drafting crosshair, and use restrained low-frequency tape reverse or mechanical shuttle ticks for rewinds.
6. **10×10 dot-matrix chart autopilot** (`video/src/film/ManyRuns.tsx`, repeated ~10 times: `04:08`, `05:44`, `06:58`, `08:28`, `09:02`, `11:58`, `14:22`, `15:06`, `15:38`, `16:45`). Five consecutive abstract dot/square grids on dark `#0B0D10` in Scene 10 turn the documentary's climax into a Jupyter notebook walkthrough. **What a person who cared would do:** Reserve the 100-fight dot grid for the single moment it earns its keep, and use varied visual idioms (paired causal bars, stacked distribution histograms, round-by-round timelines, twin-fight strips) elsewhere.
7. **Split-personality web page vs. film + zero brand furniture** (`site/index.html`, `matchups/pacquiao-mayweather/launch/page.html:16-38`, `video/src/compositions/FilmNineRoundsGone.tsx:152-160`). Light-mode web page is warm cream + Georgia serif (`#F7F4EC`); the film is cold obsidian + Inter; neither has a logo, masthead, favicon, or consistent typography. The title card at `01:16` is bare Georgia serif centered on `#000`. **What a person who cared would do:** Design one publication system where the web essay, YouTube thumbnail, title card, and film frames unmistakably belong to the same desk.
8. **LLM antithetical sentence tic** (`page.html:87` `"The result is the least interesting part. Here is what the fight is made of."`; `page.html:146` `"This doesn't end the argument. It shows what the argument is about."`; `docs/launch/youtube.md:15` `"This is not a video about who was better. It's about..."`; `what_we_know.yaml:89-90` `"It was never about who was better. It was about..."`). Repeating the exact "Not X. It's Y." rhetorical cadence across every surface is a classic AI-prose giveaway. **What a person who cared would do:** State the claim directly once, in concrete boxing words, and vary sentence rhythm.

---

## 4. Findings (worst first)

### D-01. Fighter figures read as assembly-diagram puppets and disappear into the dark background
- **Severity:** hurts trust
- **Area:** B (Film as art)
- **Where:** `video/src/film/SideFighter.tsx:13-18, 45-133`, `video/src/film/rig.ts:128-142`; throughout `film_draft_heart.mp4` (`00:04`, `06:13`, `06:44`) and `site/preview.jpg`
- **What you see:** Tapered pill segments (`taper()`) with 2px colored rim strokes and dark slate fills (`far: #1A212B` = 1.20:1, `body: #2C3543` = 1.57:1, `near: #3A4557` = 2.01:1 against `#0B0D10`). In `video/out/film_stills/the_scare.png` (`06:44`) and at 160px thumbnail scale, the bodies sink into the dark canvas leaving bright shorts and circle gloves floating alone. Punches extend like telescoping rods without torso rotation or weight shift.
- **Why it matters:** Boxing fans judge credibility instantly by whether the maker knows how a fighter stands, pivots, and throws a punch. Toy-like mannequins signal "auto-generated explainer" before a viewer hears a single statistical argument.
- **Fix:** Redesign `SideFighter.tsx` around anatomical silhouette geometry (distinct deltoid/ribcage/lat/calf profiles, laced boots, real stance twist, and high-contrast figure-ground shading against the chosen surface—light paper or rim-lit arena—so limbs read unmistakably at 160px).
- **Confidence:** high

### D-02. Film, web page, and YouTube have no shared visual identity and zero brand assets
- **Severity:** hurts beauty
- **Area:** A (Identity)
- **Where:** `video/src/theme.ts:19-42`, `matchups/pacquiao-mayweather/launch/page.html:16-38`, `video/src/compositions/FilmNineRoundsGone.tsx:152-160`, `site/index.html`
- **What you see:** No logo, no favicon (`hasFavicon: false`), no site masthead, no channel banner (`2560×1440`) or avatar (`800×800`), and a bare `01:16` title card (`The Unsolved Fight` centered on solid `#000`). Worse, `site/index.html` in light mode renders warm cream paper + Georgia serif while the embedded thumbnail and film use cold obsidian `#0B0D10` + `Inter` + default Tailwind `#F59E0B`/`#06B6D4`. Without the words "Fight Science Lab," no single frame identifies who made this.
- **Why it matters:** Viewers moving from YouTube to the GitHub Page feel like they landed on an unrelated personal blog. Without a cohesive mark, palette, and typographic voice, the work is forgettable in a crowded feed.
- **Fix:** Establish one unified design system in `video/src/theme.ts` and `docs/DESIGN.md` covering typography, fighter colors (`matchup.yaml` `accent_color_hex`), geometric mark, favicon, YouTube channel banner/avatar, title card, and web header.
- **Confidence:** high

### D-03. One static dark arena room and comic starbursts flatten all 17 minutes—including historical fights
- **Severity:** hurts beauty
- **Area:** B (Film as art)
- **Where:** `video/src/film/Stage.tsx:7-64`, `video/src/film/Burst.tsx:16-32`, `video/src/film/RealFightPanel.tsx`; `00:16–16:50` (`video/out/film_stills/the_scare.png`, `no_time_to_think.png`, `the_bill.png`)
- **What you see:** Every ringside and historical scene reuses the same dark void, two flat spotlight polygons, 110 floating grey bokeh circles, and identical grey horizontal ropes. Hard shots trigger a 14-ray white cartoon starburst over the fighter's jaw (`Burst.tsx:16-32`, `06:44`). Historical bouts (`REAL FIGHT`—Márquez 2004, Mosley 2010, Cotto 2009) reuse the exact same puppets turned monochrome next to a floating text sidebar.
  - **Best 3 frames today:** (1) `04:56–05:05` (Scene 4 three-panel shoulder-drop tell reveal—clear, tactile teaching), (2) `13:28` (Scene 9 `two_endings.png` dimmed 12-round twin strips with glowing R5–6 `≠`), (3) `02:00` (Scene 2 `DaysApart` 10-day blood-testing overlap strip).
  - **Weakest 3 frames today:** (1) `00:38–01:02` (Scene 1 `FourReasons` dark SaaS bento cards), (2) `06:44` (Scene 5 Mosley `the_scare.png` white comic starburst over grey puppet's face), (3) `01:16` (`The Unsolved Fight` bare serif title card on empty black).
- **Why it matters:** Seventeen minutes in one unchanged vector room breeds fatigue by minute 10 (`10:40–12:30` middle slump), and putting `REAL FIGHT` history in the same visual room as `SIMULATED` fights blurs the documentary's single most important boundary.
- **Fix:** Remove the 110 bokeh circles and 14-ray comic starburst; differentiate **real historical records**, **illustrated mechanics**, and **simulated math** via distinct surfaces, editorial framing, and multi-angle schematics.
- **Confidence:** high

### D-04. The rewind sound effect sounds like a cartoon slide-whistle *(requires `engine/scene_audio.py` change)*
- **Severity:** hurts trust
- **Area:** B (Film as art)
- **Where:** `engine/scene_audio.py:85-87`; heard in `film_draft_heart.mp4` at `01:08–01:15`, `03:04`, `04:54`, `06:18`, `09:31`, and `13:26`
- **What you see (hear):** `cue.sound == "rewind"` synthesizes an unfiltered upward sine chirp (`np.sin(2 * np.pi * (240 * t + 520 * t**2))`). Every time the documentary turns back the clock—including right before the opening title card and during the Scene 9 split-screen reveal—a cheerful cartoon "woop-woop" plays.
- **Why it matters:** The rest of the sound bed (punch thuds, ringing silence, heartbeat, corner bell) takes the subject seriously. Six cartoon slide-whistles puncture the sober tone right at the film's biggest dramatic pivots.
- **Fix:** **Request for owner / Claude (Rule 3 — `engine/` is outside this branch's write scope):** replace `cue.sound == "rewind"` in `engine/scene_audio.py:85-87` with band-passed reverse tape hiss (`300–1400 Hz` filtered noise swell) or restrained low mechanical shuttle clicks.
- **Confidence:** high

### D-05. Repetitive 10×10 dot grids and low-contrast tape bars create chart fatigue and obscure key proof
- **Severity:** hurts understanding
- **Area:** C (Film as teaching)
- **Where:** `video/src/film/ManyRuns.tsx`, `video/src/film/HandCount.tsx:16, 176`; `09:30–10:15` (`we_got_it_wrong.png`) and `15:05–17:00` (`what_we_know.png`)
- **What you see:** Roughly ten beats across the film display the same 10×10 cyan-and-amber dot grid on `#0B0D10`, peaking with five back-to-back abstract dot/block matrices in Scene 10. In Scene 7 (`HandCount.tsx:16`), Mayweather's guard heights use three close shades of cyan (`#22D3EE`, `#1187A3`, `#22566A`) alongside `Can't tell` empty squares drawn at `boneHairline` (`0.14` opacity), which nearly vanish against `#0B0D10`.
- **Why it matters:** When every analytical claim wears the exact same 10×10 dot grid, viewers stop registering what each chart uniquely proves—especially during Scene 10's climax. In Scene 7, barely visible `Can't tell` boxes weaken the visual punch of the film's boldest self-correction.
- **Fix:** Reserve the 10×10 grid for one signature beat, swap causal comparisons (`the_scare`, `what_we_know`) to paired horizontal bars or crisp stacked histograms, and give `HandCount.tsx` distinct luminance/hatch steps plus clearly bordered `Can't tell` slots (`>= 0.35` stroke opacity).
- **Confidence:** high

### D-06. Dark-mode SaaS bento cards interrupt the opening cold open and corner scene
- **Severity:** hurts beauty
- **Area:** B / C (Art & teaching)
- **Where:** `video/src/film/FourReasons.tsx:52-77` (`00:36–01:02`); `video/src/film/ThreeAnswers.tsx:117-119` (`07:55`)
- **What you see:** Immediately after the atmospheric stool opening, four identical `#12161D` rounded cards (`borderRadius: 18`, `border: 3px solid`) pop onto screen like a dark-mode SaaS pricing grid. The same 18px-radius thick-bordered card pattern returns in Scene 6's three corner choices.
- **Why it matters:** Viewers mentally code rounded glowing dark cards as "web app / pitch deck," breaking documentary immersion at the exact 36-second mark where YouTube retention is decided.
- **Fix:** Replace rounded bento cards with crisp full-bleed typographic ledger columns separated by 1px editorial hairlines and a 4px color-coded vertical bar, matching the publication's print grammar.
- **Confidence:** high

### D-07. The thumbnail names neither fighter and loses both subline and boxers at 160px wide
- **Severity:** hurts understanding
- **Area:** A / D (Identity & page/YouTube entry)
- **Where:** `video/src/compositions/Thumbnail.tsx:14-29`, `site/preview.jpg` (checked at `1280×720` and `160×90`)
- **What you see:** `"5 years / too late"` in bold sans, `"So we sent them back."` in smaller 64px white sans below it, and two dark-grey capsule puppets facing off on `#0B0D10`. Neither Pacquiao nor Mayweather is named on the image. At 160px wide (mobile YouTube feed), `"So we sent them back."` degrades into unreadable white noise and the boxers' torsos disappear into the black backdrop.
- **Why it matters:** On YouTube home and mobile feeds, viewers look at the thumbnail for half a second before reading the title. An unnamed dark card saying `"5 years too late / So we sent them back"` with floating shorts reads like a generic sci-fi explainer instead of boxing's most argued dream fight.
- **Fix:** Put a crisp `PACQUIAO vs MAYWEATHER` kicker above `5 years too late`, promote `"40 MILLION SIMULATIONS"` (or `"40M SIMULATIONS"`) to a high-contrast legible band, and use high-contrast anatomical figures that read unmistakably at 160px.
- **Confidence:** high

### D-08. Web page opens without a brand masthead, wastes desktop above-the-fold space, and clashes with its own video card
- **Severity:** hurts understanding
- **Area:** D (The page)
- **Where:** `site/index.html`, `matchups/pacquiao-mayweather/launch/page.html:32-38, 76-83` (checked at `390×844` and `1440×900`, light and dark)
- **What you see:** The page begins cold with an H1 (`"They fought five years too late..."`) floating in blank space—no publication name, logo, or navigation context. On desktop (`1440×900`), the narrow left-aligned hero leaves ~40% blank right margin and pushes the bottom half of the 16:9 video preview (including `"The film is coming soon"`) below the fold. In light mode (`#F7F4EC`), the pitch-black cartoon thumbnail looks pasted onto the page. After the two charts, the final 40% (`What we got wrong`, `How it works`, `The final test`, `Why we did it`) is unbroken plain text.
- **Why it matters:** A visitor has five seconds to understand who made this, what the verdict is, and why they should click play or trust the model. Right now the core finding (`54 vs 44`, `24–63 range`) sits far below the fold, and the visual disconnect between cream essay and black cartoon video card undercuts cohesion.
- **Fix:** Add a clean top masthead bar (`Fight Science Lab` mark + `@fourdge` + study tag), surface the headline numbers (`54–44` best estimate, `24–63` re-run range) directly beneath the matched-surface video card above the fold, and add subtle visual anchors (numbered methodology ledger / small rule callouts) to the lower half. *(All three existing external links—`METHODOLOGY.md`, `issues/new/choose`, repo root—and the Chart 1 `<details>` toggle work cleanly; the play button code at `page.html:191-202` stays inactive until `video_id` is populated.)*
- **Confidence:** high

### D-09. The contributor link drops general boxing fans straight into ML jargon and a stale README top block
- **Severity:** hurts trust
- **Area:** D (The page & contributor UX)
- **Where:** `matchups/pacquiao-mayweather/launch/page.html:179`, `README.md:12-21`, `.github/ISSUE_TEMPLATE/challenge-parameter.yml:1-25`, `.github/ISSUE_TEMPLATE/add-scientific-citation.yml:1-30`
- **What you see:** The web page invites everyday boxing fans warmly: `"Found a better number, or a fight we've misread? Send it to us."` Clicking `"Send it to us"` lands on GitHub's issue chooser where the first options read: `Challenge Shared Lever (SHELF P10/P50/P90 PR)`, `split-normal distribution clipped to [domain_min, domain_max]`, and `3-Tier Evidence Standard`. Clicking `"the code and data"` lands on `README.md`, whose second heading is `## Architecture (v0.3 Symmetric Golden-Path Template)` and whose Quick Start still promotes `PilotScenes1And2` (`README.md:39-40`).
- **Why it matters:** The film's closing line (`"If you can prove us wrong, please do."`) specifically invites boxing historians, trainers, and sharp fans—not just Bayesian modelers. Hitting an immediate wall of unintroduced statistics jargon turns invited challengers away at the door.
- **Fix:** Rewrite the opening of `README.md` (allowed under Rule 2) in plain English leading with "How to challenge a number or send a fight count" before the technical architecture, and **request for owner / Claude (Rule 3 — `.github/` is outside this branch's write scope):** add plain-English boxing labels to `.github/ISSUE_TEMPLATE/` (e.g., *"Dispute a fight stat or punch count"*, *"Challenge how the model works"*) while keeping the structured fields underneath.
- **Confidence:** high

### D-10. Repeated AI-prose cadence ("Not X. It's Y.") and ambiguous phrasing weaken otherwise sharp copy
- **Severity:** hurts beauty
- **Area:** E (The writing)
- **Where:** `matchups/pacquiao-mayweather/launch/page.html:87, 146`, `docs/launch/youtube.md:15`, `matchups/pacquiao-mayweather/scenes/what_we_know.yaml:89-90`, `Thumbnail.tsx:26`
- **What you see:** Four prominent touchpoints repeat the exact same antithetical two-beat AI cadence: `"The result is the least interesting part. Here is what the fight is made of."`, `"This doesn't end the argument. It shows what the argument is about."`, `"This is not a video about who was better. It's about..."`, and `"It was never about who was better. It was about..."`. Separately, `"So we sent them back. 40 million times."` on the thumbnail/YouTube title can read like a sci-fi gimmick unless paired immediately with `"40 million simulations"` or `"40 million simulated fights"`.
- **Why it matters:** Readers tuned to LLM essays spot the "Not X. It's Y." rhythm immediately, which subtly erodes the hand-crafted journalistic authority the project otherwise earns.
- **Fix:** Apply the concrete plain-English rewrites listed in Section 6 to `page.html`, `youtube.md`, and `Thumbnail.tsx` (keeping narration lines unchanged per Rule 4, with suggested future voice-pass upgrades in Section 6).
- **Confidence:** high

### D-11. Phone chart labels scale down to 10.7px and Chart 2 omits its accessible data table
- **Severity:** hurts understanding
- **Area:** F (Reach)
- **Where:** `matchups/pacquiao-mayweather/launch/page.html:49, 67, 124-145` (measured via headless Chromium on `390×844` viewport)
- **What you see:** On a 390px phone screen, the `<figure>` container leaves `294px` inner width for a `viewBox="0 0 400 200"` SVG (`scale = 0.735`). Because `svg text` is set to `14.5px` inside the SVG coordinate system, axis ticks and bar labels render on screen at **`10.7px`** (and on a `700px` tablet breakpoint, `page.html:67` drops `svg text` to `9.5px`, rendering around `13.5px`). Meanwhile, Chart 1 includes `<details><summary>See the numbers</summary><table>...` (`page.html:126-131`), but Chart 2 (`So who wins?`, `page.html:140-145`) has no table fallback at all.
- **Why it matters:** Small chart numbers strain older eyes and phone readers outdoors, and screen-reader or table-first users inspecting the headline `24–63` distribution cannot inspect the bin counts the way they can for Chart 1.
- **Fix:** Increase mobile SVG text size (or adjust the SVG `viewBox` width/height aspect for mobile) so rendered chart text never drops below `13.5–14px` on a 390px phone, and add a `<details><summary>See the numbers</summary>` summary table beneath Chart 2 (**request for owner / Claude if table generation lives in `engine/` launch builder**).
- **Confidence:** high

### D-12. Alert red, verified emerald, and Pacquiao amber collide for red-green color-blind viewers
- **Severity:** hurts understanding
- **Area:** F (Reach)
- **Where:** `video/src/theme.ts:28, 34, 36`; `video/out/film_stills/what_we_know.png` (`15:40–16:25`) and corner honesty badges (`Overlays.tsx`)
- **What you see:** Under deuteranopia and protanopia simulation (~8% of male viewers—a large share of boxing's audience), Pacquiao amber (`#F59E0B`) vs. Mayweather cyan (`#06B6D4`) separates cleanly, **but** `alertCrimson` (`#EF4444`) and `verifiedEmerald` (`#10B981`) collapse right into `#F59E0B`. In Scene 10 (`what_we_know.png`), the `"If only the punch rates are off"` crimson bar sits directly above the `"If his hands stay low"` amber bar—both turn into nearly identical ochre bars under deuteranopia. Similarly, `REAL FIGHT` (emerald) and `SIMULATED` (amber) pills lose color distinction.
- **Why it matters:** Red-green color-blind viewers cannot distinguish `"data uncertainty"` bars from `"Pacquiao"` bars by color alone, nor instantly differentiate `REAL FIGHT` from `SIMULATED` badges by hue.
- **Fix:** Pair fighters in a color-blind-safe warm/cool pair (e.g., burnt vermilion `#C84B1D` vs. Prussian slate `#1D5B79` / `#5CA9CC`), use neutral bone/cream or hatched fills for non-fighter uncertainty ranges (never red-next-to-amber), and distinguish `REAL FIGHT` vs. `SIMULATED` via surface material and explicit left-bar geometry rather than green-vs-amber pills.
- **Confidence:** high

### D-13. Full-screen white impact flashes hit 0.85 opacity and key audio moments lack sound-off cues
- **Severity:** hurts trust
- **Area:** F (Reach)
- **Where:** `video/src/compositions/FilmTheScare.tsx:61, 75` (`opacity: 0.85`), `video/src/film/ThroughHisEyes.tsx:59` (`opacity: 0.60`), `video/src/film/HandCount.tsx:107` (`opacity: 0.45`); `matchups/pacquiao-mayweather/scenes/the_bill.yaml:26` (`10:58`), `06:14`, `08:15`
- **What you see:** Three scenes flash a full-screen `#F4F1EA` bone-white `<AbsoluteFill>` over pitch-dark `#0B0D10`, peaking at `85%` opacity in `FilmTheScare.tsx:61` (`06:13`). Separately, viewers watching muted (common on mobile YouTube autoplay) hit `"And listen to him breathe."` (`10:58`), the sudden ringing silence after impact (`06:14`), and the 8-second heartbeat (`08:15`) with no visual sound cue or non-speech subtitle (`[heavy breathing]`, `[ears ringing]`, `[heartbeat]`).
- **Why it matters:** High-luminance full-screen dark-to-white flashes cause visual discomfort and photosensitivity risk; muted viewers miss three of the documentary's best atmospheric beats.
- **Fix:** Replace full-screen white flashes with localized impact accents (at most `0.18` peak opacity or a targeted visual ring/recoil), add subtle visual pulse indicators for the heartbeat and breathing beats, and **request for owner / Claude (Rule 3 — `captions.srt` / `scenes/` audio notes)** to include concise `[ears ringing]`, `[heartbeat]`, and `[heavy breathing]` cues in `docs/launch/captions.srt`.
- **Confidence:** high

### D-14. Minor web page accessibility and polish gaps (missing favicon and skip link)
- **Severity:** minor
- **Area:** F (Reach)
- **Where:** `matchups/pacquiao-mayweather/launch/page.html:1-75`, `site/index.html`
- **What you see:** Browser audit reports `hasFavicon: false` (browser tab shows default globe icon) and `hasSkip: false` (keyboard users tab directly into the page without a skip-to-main-content shortcut; once a header/nav is added in Step 4, a skip link becomes important).
- **Why it matters:** A missing favicon makes the site feel unfinished in browser tabs and bookmarks; a visually-hidden skip link ensures clean keyboard navigation once a masthead is introduced.
- **Fix:** Ship an inline SVG / local `site/favicon.svg` built from the new Fight Science Lab mark and add a visually-hidden `.skip-link` visible on `:focus-visible` ahead of `<main id="main">`.
- **Confidence:** high

---

## 5. The three directions, with pictures and recommendation

All three directions below are rendered on the **exact same five subjects** using real live numbers from `artifacts/story.json` (`44` vs `54`, `24–63` 80% range, `76` of `200` Pacquiao ahead, `26–59` punch-rate range, `54` hands-low) and zero text inside generated artwork.

---

### Direction 1 — "Codex & Machine" *(Owner's Leonardo × Post-Modern AI idea — RECOMMENDED)*

- **One-sentence idea:** A two-medium documentary where **warm cotton-rag anatomical paper** carries everything human, illustrated, or historical (`ILLUSTRATED`, `REAL FIGHT`) and **matte architectural carbon** carries every computer simulation (`SIMULATED`), borrowing Leonardo da Vinci's real observational discipline—simultaneous multi-angle views, structural lines, and open marginalia—with zero Renaissance clichés.
- **Why the two halves have a job:** The project's hardest honesty problem is keeping viewers from confusing *a real fight*, *a drawn illustration*, and *a computer model*. Giving each truth-state its own physical surface solves that at a glance: the instant the screen wipes from rag paper to matte carbon, you know you left the physical ring and entered the simulation. Meanwhile, Leonardo's verified working practice—studying living bodies from multiple simultaneous angles, using red chalk (*sanguine*) for living action alongside crisp dark-ink structural geometry, and writing open questions in the margin (verified via Metropolitan Museum of Art & V&A collection notes; `rct.uk` not accessed)—maps directly onto boxing analysis: a live overhead **Plan View CAD inset** beside the anatomical side view shows *why* stepping outside the lead foot opens the straight-left lane. Zero Vitruvian circles, zero brown parchment stains, zero mirror writing, zero circuit boards.
- **Type & colours (all clean SIL OFL 1.1 licences, self-hosted in `site/`):**
  - **Typography:** `Newsreader` (editorial display serif, SIL OFL 1.1), `IBM Plex Sans` (clean analytical UI & captions, SIL OFL 1.1), `IBM Plex Mono` (tabular numerals, timestamps, honesty stamps, SIL OFL 1.1).
  - **Paper surface (`ILLUSTRATED` / `REAL FIGHT` / Web Page):** Warm unbleached cotton rag `#F2ECE1`, iron-gall ink `#181614`, graphite soft `#5A5349`.
  - **Machine surface (`SIMULATED`):** Matte architectural carbon `#111315`, elevated slate `#191C20`, bone ink `#F0EBE1`, stone muted `#9D988E`.
  - **Fighter colours (color-blind-safe warm/cool pair):** Pacquiao = Burnt Sanguine Vermilion `#C84B1D` (paper) / `#E86B38` (carbon); Mayweather = Prussian Slate Blue `#1D5B79` (paper) / `#5CA9CC` (carbon). Non-fighter uncertainty bar = Warm Cream `#F0EBE1` (zero red/amber clash).
- **How the figures are drawn:** Animated exchanges run in **upgraded Remotion SVG ink-and-wash anatomy** (tapered deltoid/ribcage/calf contours, subtle graphite hatching, organic `feTurbulence` paper/ink displacement, no glowing neon outlines) paired with live animating overhead Plan View geometry—and on key landmark freeze-frames (e.g., Round 4 impact, Márquez knockdown), cutting crisply into high-craft wordless anatomical freeze plates with animated red-chalk drafting crosshairs drawn in code.
- **How things move:** Smooth biomechanical footwork and torso rotation on rag paper -> crisp 2-frame impact freeze with live-drawn red-chalk trajectory arc and simultaneous overhead Plan View foot step -> sharp vermilion drafting-rule wipe pulling Matte Carbon across the rag paper to reveal animating `SIMULATED` bars with understated mechanical relay clicks. **See the 7-second moving test:** [`video/out/design/d1_motion_test.mp4`](../../video/out/design/d1_motion_test.mp4).
- **Cost in work:** **Medium-high (4–6 focused sessions in Step 4).** Requires upgrading `SideFighter.tsx` to anatomical ink-and-wash contours on warm paper, building the dual-surface theme toggle (`paper` vs `carbon`) in `theme.ts`, adding the reusable Plan View CAD inset, generating ~5–8 curated wordless freeze/history plates (if desired, or keeping 100% pure code SVG ink anatomy), and updating `page.html` + identity assets.
- **What could go wrong:**
  1. If the live animated SVG boxers look too simple next to a richly cross-hatched AI freeze plate, the cut between motion and freeze can feel jarring (we caught and fixed a double-exposure ghosting version of this during our motion test; a crisp editorial shutter-cut works, or staying 100% upgraded code-drawn ink anatomy avoids any mismatch entirely).
  2. Light rag-paper scenes require disciplined lighting balance so cutting into dark carbon `SIMULATED` charts feels deliberate rather than jarring—keeping the rag paper warm matte (`#F2ECE1`, never stark `#FFFFFF`) and using the deliberate wipe transition prevents harsh flash fatigue.
- **Test against our own tells:** Eliminates Tailwind defaults, neon puppets, bokeh room, comic starbursts, SaaS bento cards, web/film brand split, and red/amber color-blind clashes simultaneously. No template looks like this on YouTube.

#### Direction 1 Pictures (`video/out/design/d1_*`)

| 1. `the_scare` (Illustrated + Plan View CAD) | 2. `no_time_to_think` (Márquez 2004, `REAL FIGHT`) |
| --- | --- |
| ![Direction 1 — The Scare](../../video/out/design/d1_01_scare.png) | ![Direction 1 — Márquez 2004](../../video/out/design/d1_02_marquez.png) |

| 3. `what_we_know` (200 Re-runs, `SIMULATED` Carbon) | 4. Web Page Top (Phone `390×844`) |
| --- | --- |
| ![Direction 1 — 200 Re-runs Chart](../../video/out/design/d1_03_chart.png) | ![Direction 1 — Phone Web Page](../../video/out/design/d1_04_page_phone.png) |

| 5a. Thumbnail (`1280×720`) | 5b. Thumbnail at Phone List Size (`160×90`) |
| --- | --- |
| ![Direction 1 — Thumbnail Full](../../video/out/design/d1_05_thumb.png) | ![Direction 1 — Thumbnail 160px](../../video/out/design/d1_05_thumb_160.png) |

> **7-second Moving Test (Direction 1):** [`video/out/design/d1_motion_test.mp4`](../../video/out/design/d1_motion_test.mp4) — demonstrates live ink-on-rag-paper boxers + animating dark-carbon Plan View CAD inset -> crisp Round 4 impact freeze with live-drawn vermilion sightline & clean leather-thump sound -> vertical drafting-rule wipe from rag paper (`ILLUSTRATED`) into Machine Carbon (`SIMULATED`) animating exact Round 4 causal data (`38,075` fights, `43 -> 53 in 100`, `+10 stoppages / +0 decisions`).

---

### Direction 2 — "Ringside Broadsheet" *(Best non-Leonardo alternative)*

- **One-sentence idea:** Classic 1970s fight-night cinema meets archival boxing broadsheet—moody chiaroscuro ring silhouettes under a single tungsten beam for fight moments, high-contrast black-and-vermilion newsprint halftone plates for real history, and bold condensed-headline sports-desk graphics for data.
- **Type & colours (all clean SIL OFL 1.1 licences):**
  - **Typography:** `Barlow Condensed` (ExtraBold/Bold fight-poster & broadsheet headlines, SIL OFL 1.1), `IBM Plex Sans` (body & captions, SIL OFL 1.1), `IBM Plex Mono` (scorecards & telemetry, SIL OFL 1.1).
  - **Fight & Data surface:** Arena charcoal `#0E0E10`, elevated graphite `#17171B`, chalk cream `#EFECE4`, muted warm grey `#9C968B`.
  - **Historical & Web surface:** Warm newsprint `#EFECE4`, black ink `#111113`.
  - **Fighter colours:** Pacquiao = Corner Vermilion `#DC4426`; Mayweather = Cobalt Blue `#2A82B8` (dark: `#4CA3D9`). Non-fighter punch-rate sensitivity bar = Warm Sand `#D9B262` (distinguishable in luminance & hue from both `#DC4426` and `#4CA3D9`).
- **How the figures are drawn:** High-contrast rim-lit ink silhouettes inside Remotion SVG (heavy black shadow cores with crisp warm tungsten top-right rim highlights and sweat/chalk particles, zero cartoon outlines) plus archival halftone woodcut plates for real historical bouts. *(Note: across three Nano Banana generation attempts on `d2_01_scare`, the image model repeatedly extended the right boxer's far right arm instead of his near left arm—reinforcing why all animated boxing mechanics in Step 4 must be drawn in rigged code, not AI raster stills.)*
- **How things move:** Slow atmospheric spotlight drift and hard editorial snap cuts between ringside silhouettes, archival newsprint pages (like flipping a 1970s fight program), and sharp condensed-type broadsheet data plates.
- **Cost in work:** **Medium (3–5 sessions in Step 4).** Closer to the current dark canvas on fight and data scenes, so less surface re-theming than Direction 1, while still requiring full anatomical figure upgrades, new typography, archival historical layout, and broadsheet web redesign.
- **What could go wrong:**
  1. Dark-background fight scenes (`ILLUSTRATED`) and dark-background data scenes (`SIMULATED`) share a near-black ground, so the visual wall between "illustrated" and "simulated" still leans more heavily on corner badges than Direction 1's unmistakable paper-vs-carbon flip.
  2. On a dark-mode YouTube feed, dark thumbnails blend in more easily than a warm cream-paper thumbnail—and at 160px (`d2_05_thumb_160.png`), the shadowed left boxer sits slightly dim compared to the bright right boxer.
- **Test against our own tells:** Immediately feels 100% authentic to boxing journalism (*The Ring*, *ESPN Films*, Criterion boxing docs), kills every SaaS/Tailwind tell, and has commanding poster energy—though it shares YouTube's crowded dark-thumbnail palette and doesn't separate `ILLUSTRATED` from `SIMULATED` as effortlessly as Direction 1.

#### Direction 2 Pictures (`video/out/design/d2_*`)

| 1. `the_scare` (Chiaroscuro Ringside) | 2. `no_time_to_think` (Márquez 2004, Newsprint Broadsheet) |
| --- | --- |
| ![Direction 2 — The Scare](../../video/out/design/d2_01_scare.png) | ![Direction 2 — Márquez 2004](../../video/out/design/d2_02_marquez.png) |

| 3. `what_we_know` (200 Re-runs, Broadsheet Data) | 4. Web Page Top (Phone `390×844`) |
| --- | --- |
| ![Direction 2 — 200 Re-runs Chart](../../video/out/design/d2_03_chart.png) | ![Direction 2 — Phone Web Page](../../video/out/design/d2_04_page_phone.png) |

| 5a. Thumbnail (`1280×720`) | 5b. Thumbnail at Phone List Size (`160×90`) |
| --- | --- |
| ![Direction 2 — Thumbnail Full](../../video/out/design/d2_05_thumb.png) | ![Direction 2 — Thumbnail 160px](../../video/out/design/d2_05_thumb_160.png) |

---

### Direction 3 — "Clean Studio Polish" *(Lightest touch)*

- **One-sentence idea:** Keep today's dark `#0B0D10` obsidian slate and pure-SVG Remotion rig, stripping out the worst machine tells (bokeh bubbles, comic starburst, SaaS bento cards, red/amber clash, tiny unnamed thumbnail) and lifting silhouette legibility and typography.
- **Type & colours (all clean SIL OFL 1.1 licences):**
  - **Typography:** `Newsreader` (matching the editorial serif headings already on `site/index.html`), `Inter` (existing body/UI), `IBM Plex Mono` (tabular stamps).
  - **Colours:** Existing obsidian `#0B0D10` / bone `#F4F1EA` with warmed amber `#E89217` and deepened teal `#269FB4` (reducing Tailwind neon vibration), lightened figure fills (`#485468` / `#384252` with clean shoulder rim highlights so figures read at 160px), and bone `#F4F1EA` for non-fighter sensitivity bars.
- **How the figures are drawn:** The existing `SideFighter.tsx` pure-SVG rig—widened, tapered, given higher-contrast matte fills and rim highlights, removing the 2px neon outlines and replacing `Burst.tsx`'s 14-ray comic starburst with a subtle concentric shockwave halo.
- **How things move:** Identical choreography and timing to today's film; slightly cleaner eased camera pushes and restrained impact cue.
- **Cost in work:** **Low (1–2 sessions in Step 4).** Nearly zero structural risk; every scene stays pure code with minimal diff.
- **What could go wrong:** Looking honestly at `d3_01_scare.png`, `d3_02_marquez.png`, and `d3_05_thumb_160.png`, the ceiling is obvious: even cleaned up, the figures still read as flat vector explainer puppets in a dark void. It fixes the worst defects without making anyone stop scrolling or remember a single frame.
- **Test against our own tells:** Fixes contrast, color-blind clash, bokeh, comic starburst, thumbnail naming, and page header—**fails** the "would you recognize a frame without its name on it?" test and still looks code-generated next to Directions 1 and 2.

#### Direction 3 Pictures (`video/out/design/d3_*`)

| 1. `the_scare` (Lightest Touch) | 2. `no_time_to_think` (Márquez 2004, Lightest Touch) |
| --- | --- |
| ![Direction 3 — The Scare](../../video/out/design/d3_01_scare.png) | ![Direction 3 — Márquez 2004](../../video/out/design/d3_02_marquez.png) |

| 3. `what_we_know` (200 Re-runs, Lightest Touch) | 4. Web Page Top (Phone `390×844`) |
| --- | --- |
| ![Direction 3 — 200 Re-runs Chart](../../video/out/design/d3_03_chart.png) | ![Direction 3 — Phone Web Page](../../video/out/design/d3_04_page_phone.png) |

| 5a. Thumbnail (`1280×720`) | 5b. Thumbnail at Phone List Size (`160×90`) |
| --- | --- |
| ![Direction 3 — Thumbnail Full](../../video/out/design/d3_05_thumb.png) | ![Direction 3 — Thumbnail 160px](../../video/out/design/d3_05_thumb_160.png) |

---

### My choice: **Direction 1 — "Codex & Machine"**

If I were launching `@fourdge` tomorrow, I would build **Direction 1 ("Codex & Machine")**, with one deliberate practical guardrail from our motion test:

- **Why Direction 1 wins:**
  1. **The Leonardo method actually earned its keep here.** I went in skeptical—most "da Vinci + AI" pitches devolve into brown parchment and glowing neural circuits. Stripped down to his real working habit (clean rag-paper anatomical observation + simultaneous overhead geometric view + open marginalia) and paired with stark Matte Carbon for computer simulation, the fusion solves Fight Science Lab's single hardest editorial problem: **every viewer can tell *illustrated human reality* apart from *simulated probability* in 100 milliseconds without even reading the corner badge.**
  2. **It unifies the entire brand.** Look at `d1_04_page_phone.png` and `d1_05_thumb_160.png`: for the first time, the web page, the YouTube thumbnail, the historical plates, and the film feel like one serious publication—and a warm rag-paper thumbnail with bold black/sanguine serif type will leap off YouTube's wall of dark thumbnails at 160px wide.
  3. **It is genuinely memorable.** People will recognize a Fight Science Lab frame instantly with the logo covered up.
- **Honest runner-up note on Direction 2 ("Ringside Broadsheet"):** Direction 2 is a close second and has undeniably punchy classic-boxing charisma. If you want pure dark-room fight-night drama from start to finish and prefer lower visual contrast between scenes, choose Direction 2 (we could even combine Direction 2's bold `Barlow Condensed` thumbnail/masthead punch with Direction 1's rag-paper historical plates).
- **Important build guardrail for Step 4 (Direction 1):** Do **not** rely on AI-generated raster images for animated boxing sequences—AI generators still struggle with exact orthodox-vs-southpaw arm geometry (proven directly in our Direction 2 tests). Build all moving exchanges in upgraded **pure-code anatomical ink-and-wash SVG** inside `SideFighter.tsx` + live Plan View CAD insets, reserving curated, biomechanically verified wordless anatomical plates only for selective static freeze-frame studies (like `the_scare` impact hold and historical `REAL FIGHT` plates) where a crisp editorial shutter-cut works cleanly—just as proven in `d1_motion_test.mp4`.

---

## 6. Better lines (before / after / why)

Per Rule 4, narration words and timing stay untouched in Step 4; narration lines below are suggestions for a future voice pass. Web page, YouTube, thumbnail, and README copy can be updated directly in Step 4 (every claim stays equally careful or more careful—never stronger).

| Where | Before | After | Why |
| --- | --- | --- | --- |
| Thumbnail (`Thumbnail.tsx:21-26`) | `5 years / too late` + `So we sent them back.` | `PACQUIAO vs MAYWEATHER` + `5 years too late` + `40 MILLION SIMULATIONS` | Names both fighters on the image and replaces sci-fi ambiguity with readable proof at 160px wide. |
| Web Page (`page.html:87`) | `The result is the least interesting part. Here is what the fight is made of.` | `The headline split is close. What matters is why either man wins—and how either man loses.` | Cuts the LLM "X is the least interesting part. Here is Y." cliché and leads straight into the two columns. |
| Web Page (`page.html:146`) | `This doesn't end the argument. It shows what the argument is about.` | `That spread is too wide to declare a winner—which is the point. The argument comes down to a handful of measurable questions.` | Eliminates the classic AI antithetical two-sentence pattern while stating the uncertainty even more plainly. |
| Web Page (`page.html:82`) | `The film is coming soon` | `Full 18-minute film · Coming soon (preview frames & open model below)` | Tells the visitor what they are looking at and invites them to scroll into the live charts immediately. |
| Web Page (`page.html:179`) | `Found a better number, or a fight we've misread? Send it to us.` | `Have a round-by-round punch count or a fight we misread? Open a note on GitHub—no coding needed.` | Prepares non-technical boxing fans for GitHub and lowers the intimidation cliff. |
| YouTube Title (`docs/launch/youtube.md:7`) | `They Fought 5 Years Too Late. So We Sent Them Back 40 Million Times \| Pacquiao vs Mayweather` | `Peak Pacquiao vs. Peak Mayweather: We Simulated the Fight They Missed 40 Million Times` | Puts the two famous names first (critical on mobile truncation around 55–65 chars) and clarifies "simulated." |
| YouTube Description (`docs/launch/youtube.md:15`) | `This is not a video about who was better. It's about how long it takes one great fighter to work out another, and what happens if he's late.` | `In our model, the fight turns on one clock: how many rounds Mayweather needs to read Pacquiao—and what Pacquiao can do before that happens.` | Replaces "This is not X. It's about Y." with concrete boxing stakes and keeps `"In our model"` careful. |
| `README.md` Opening (`README.md:12`) | `## Architecture (v0.3 Symmetric Golden-Path Template)` | `## Challenge a stat or check the model` *(followed by technical architecture below)* | Welcomes boxing historians and fans clicking `"the code and data"` before showing internal template jargon. |
| Narration suggestion (`what_we_know.yaml:89-90`, future pass only) | `"It was never about who was better. It was about how long it takes to solve him."` | `"On these numbers, the fight isn't settled by who was greater—it's settled by the clock on Mayweather's adjustments."` | Keeps the closing thesis intact without the familiar "It was never about X. It was about Y." formula. |
| Narration suggestion (`the_bill.yaml:26`, future pass only) | `"And listen to him breathe."` | Keep the line, and add `[heavy breathing]` caption + a subtle chest/waveform rise on screen. | Preserves a great dramatic line while making it work for muted mobile viewers. |

---

## 7. What already works (and must survive the redesign)

1. **The zero-external-request privacy wall on `site/index.html`:** Verified via headless Chromium network monitoring (`externalResources: []`)—the page makes zero third-party requests until a viewer explicitly presses play on the `youtube-nocookie.com` button (`page.html:191-203`). Must remain 100% self-hosted in Step 4 (including all `.woff2` fonts and graphics).
2. **Honesty as the hero, not legal fine print:** Every `SIMULATED`, `REAL FIGHT`, `REAL STUDY`, `ILLUSTRATED`, `"Fighter stats not yet verified"`, and AI frame-count note (`240 frames`) is front-and-center rather than hidden. Redesign their look; never reduce their size, contrast, or prominence.
3. **Scene 4's POV guessing game (`04:26–05:18`):** Putting the viewer in Mayweather's shoes with a 3-second countdown and then proving the shoulder drops before the glove moves is the emotional peak of the film. Keep the exact pacing and three-panel shoulder-drop reveal.
4. **Scene 6's live 60-second corner clock (`07:23–08:25`):** Real-time clock + heartbeat + corner dilemma works brilliantly. Keep the timing; only replace the SaaS rounded borders on the three choices.
5. **Scene 7's Judah tape admission (`09:30–10:15`):** Watching Round 6 rise and collapse (`"It isn't there. We were wrong to build it in"`) is rare documentary candor. Keep the exact arc; simply fix the bar contrast and `Can't tell` box visibility.
6. **Scene 9's split-screen twin-fight reveal (`12:50–13:30`, `two_endings.png`):** Showing two simulated fights with identical Rounds 10–12 producing opposite winners, then dimming 10 rounds so only Rounds 5 and 6 glow `≠`, is top-tier visual explanation.
7. **Scene 2's 10-day blood-testing overlap (`02:00`, `DaysApart`):** Clear, fair, zero-hype timeline that explains March 13, 2010 in seconds.
8. **Web page keyboard focus and mobile reflow basics:** Verified `0px` horizontal overflow (`390/390`), clean `3px solid` `:focus-visible` outlines (`page.html:32`), strong body-text contrast (`7.1:1`–`17:1`), and a working `<details>` data table on Chart 1.

---

## 8. Tools, fonts, and pictures used (with licences and exact prompts)

### Tools checked and used—and where AI beat vs. lost to code

| Tool | What we used it for | Verdict: where it beat code vs. where code won |
| --- | --- | --- |
| **Image Generator (Nano Banana 3)** via `image-generator` subagent | Concept art plates for Direction 1 (`d1_01_scare`, `d1_02_marquez`) and Direction 2 (`d2_01_scare`, `d2_02_marquez`) | **Beat code** on organic museum-grade graphite cross-hatching, woodcut halftone texture, drapery folds, and dramatic tungsten chiaroscuro for static freeze-frames. **Lost badly to code** on exact boxing biomechanics: generating an authentic southpaw straight left cross (near left arm extending across torso while far right arm stays tucked) required 3 iterations for Direction 1 (`southpaw_straight_left_cross_v3`) and still failed across 3 iterations on Direction 2 (`d2_scare_art_southpaw_v3`, where the model kept extending the far arm). **Conclusion:** All animated fight movement and all numbers/text MUST be code; AI plates belong only in hand-verified static concept/freeze studies with zero embedded text. |
| **Remotion bundled Chrome Headless Shell (`@remotion/renderer`) + Node CDP** | Viewing `site/index.html` at phone/desktop light/dark, running automated a11y/contrast/color-blind audits, rendering all 18 direction PNGs + 210 frames of `d1_motion_test.mp4` | **Beat manual mockup tools** by pulling exact live numbers directly from `artifacts/story.json`, testing real CSS/SVG rendering, and producing pixel-accurate 160px thumbnails and video frames. *(Note: `chrome-devtools` MCP server had no attached live browser instance, so we used Remotion's bundled headless browser via CDP directly.)* |
| **ffmpeg + Python (`numpy`/`wave`)** | Transcoding `film_draft_heart.mp4` for viewing, scaling 160px thumbnail tests, synthesizing clean non-slide-whistle test SFX for `d1_motion_test.mp4` | Essential for fast local verification and proving sound replacements before asking for `engine/scene_audio.py` edits. |
| **Web Search (`search_web`)** | Verified Leonardo da Vinci's real notebook practices (Metropolitan Museum of Art, V&A, University of Melbourne — `rct.uk` never accessed), verified SIL OFL 1.1 licences for all fonts, and checked YouTube Help asset dimensions for Step 4 (`Banner: 2560×1440`, safe center `1546×423`; `Profile picture: 800×800`; `Thumbnail: 1280×720` / 16:9). | Kept every historical, licensing, and platform spec grounded in primary documentation instead of memory. |

### Fonts used (all clean open licences; self-hosted locally)

| Font Family | Used In | Source | Licence |
| --- | --- | --- | --- |
| **Newsreader** (400, 500, 600, 700, normal & italic) | Direction 1, Direction 3 | Production Type via Google Fonts | **SIL Open Font License 1.1 (OFL)** — commercial/non-commercial self-hosting & embedding permitted |
| **IBM Plex Sans** (400, 500, 600, 700) | Direction 1, Direction 2 | IBM via Google Fonts | **SIL Open Font License 1.1 (OFL)** |
| **IBM Plex Mono** (400, 500, 600, 700) | Direction 1, Direction 2, Direction 3 | IBM via Google Fonts | **SIL Open Font License 1.1 (OFL)** |
| **Barlow Condensed** (600, 700, 800) | Direction 2 | Jeremy Tribby via Google Fonts | **SIL Open Font License 1.1 (OFL)** |
| **Inter** (400, 500, 600, 700, 800) | Direction 3 (existing repo baseline) | Rasmus Andersson via `@remotion/google-fonts` / Google Fonts | **SIL Open Font License 1.1 (OFL)** |

### Generated pictures used in Step 3 (zero embedded text/numbers; zero real likenesses; SynthID/AI markers intact)

All four images below were generated by **Google Antigravity `image-generator` (Nano Banana 3)** under Google AI / Antigravity generated-output terms (user-owned output for project use; no watermarks or hidden AI markers removed; all numbers and labels composited afterwards in HTML/SVG code from `artifacts/story.json`).

1. **Direction 1 — `the_scare` / Thumbnail Anatomical Plate** (`southpaw_straight_left_cross_v3_1798260797263.jpg`, used in `d1_01_scare.png`, `d1_04_page_phone.png`, `d1_05_thumb.png`, `d1_motion_test.mp4`):
   - **Exact prompt:**
     > Using the attached image strictly as a style, palette, and character reference, regenerate this anatomical boxing illustration with a COMPLETELY REDRAWN upper body and arm pose for the right boxer (do NOT copy his original arm positions) so that he executes an authentic SOUTHPAW STRAIGHT LEFT CROSS: The right boxer (burnt sanguine vermilion #C84B1D trunks and gloves) stands on the right facing left in southpaw stance—his right leg planted forward, his left leg planted behind him with the heel lifted and pivoting forward. His torso twists powerfully forward so his broad LEFT shoulder, upper back, and oblique muscles (the side closest to the camera) rotate forward toward the opponent. His NEAR LEFT ARM (closest to the camera, extending directly from his foreground left shoulder) drives straight and horizontally forward in the foreground across his chest and chin, landing his palm-down red left glove squarely into the left boxer's jaw/chin. His FAR RIGHT ARM (behind his torso, away from the camera) is bent tightly with the red right glove tucked high against his far right cheek in guard—there is NO extended arm coming from his far shoulder. The left boxer (orthodox stance, Prussian slate blue #1D5B79 trunks and gloves) gets caught clean on the jaw by the punch, his featureless head snapping backward and his rear leg buckling slightly. Preserve the exact same exquisite museum-grade graphite and charcoal anatomical linework, fine construction lines, featureless sculpted mannequin heads, clean warm unbleached cotton rag paper (#F2ECE1), subtle faint sanguine and graphite ghosted motion arcs tracing the punch path and head snap, and generous clean empty paper margins at the top-left and bottom. STRICTLY ZERO text, zero letters, zero numbers, zero signatures, zero facial features.

2. **Direction 1 — Márquez 2004 Historical Study Plate** (`d1_marquez_art_1798260221681.jpg`, used in `d1_02_marquez.png`):
   - **Exact prompt:**
     > A refined archival anatomical historical boxing study drawn on clean, uniform, warm unbleached cotton rag paper (#F2ECE1), inspired by Leonardo da Vinci's observational drawing discipline using crisp graphite pencil, dark sepia iron-gall ink hatching, and soft charcoal wash. Strict wide 16:9 composition: ALL figures, lines, and drawing elements sit strictly within the LEFT 55% of the frame, while the ENTIRE RIGHT 45% of the frame is completely empty, blank, uninterrupted warm cream cotton paper (#F2ECE1) with zero marks, zero smudges, and zero lines. In the left 55% of the frame: on the far left, an anonymous muscular male boxer has just been knocked down onto the canvas, resting on one gloved hand and one knee, head tilted down, pushing himself back up with coiled anatomical tension, rendered purely in monochrome charcoal wash, graphite, and sepia ink. Just to his right (still well inside the left 55% of the frame), an anonymous lean muscular southpaw boxer stands in a coiled boxing guard with right lead forward and left glove tucked near his chin, looking down at the downed fighter, accented only by minimal faint graphite construction lines and a subtle burnt sanguine vermilion (#C84B1D) wash on his boxing gloves and trunks. Very faint, sparse horizontal graphite perspective lines in the left background subtly suggest distant ring ropes fading cleanly before the right 45% blank space. Both figures are completely anonymous classical anatomical studies with shadowed, featureless heads resembling no real person. Clean museum paper surface: NO medieval parchment stains, NO blotches, NO Vitruvian circles, NO geometric frames. ABSOLUTELY NO TEXT, NO WORDS, NO LETTERS, NO NUMBERS, NO HANDWRITING, NO SIGNATURES, NO WATERMARKS anywhere in the image.

3. **Direction 2 — `the_scare` / Thumbnail Chiaroscuro Plate** (`d2_scare_art_southpaw_v3_1798260794589.jpg`, used in `d2_01_scare.png`, `d2_04_page_phone.png`, `d2_05_thumb.png`):
   - **Note on limitation:** Even after explicit anatomical prompting across 3 iterations, the image model extended the right boxer's far arm instead of his near left arm. Retained transparently in this direction mockup as real-world proof that Step 4 fight exchanges should be animated in code rather than AI plates.
   - **Exact prompt:**
     > Dramatic 1970s gritty screenprint and editorial ink-and-gouache chiaroscuro boxing illustration, 16:9 widescreen, full-body medium-wide view of two boxers inside a dark boxing ring. ATMOSPHERE, COLOR & TEXTURE: Pitch-dark warm arena charcoal backdrop (#0E0E10) fading into total darkness, with gritty vintage 1970s print grain, heavy ink crosshatching, and subtle warm paper texture. Illuminated solely by a single harsh, diagonal warm tungsten overhead spotlight beam slicing down from the top-right corner onto the fighters and the ring canvas. Dark receding horizontal ring ropes and a single shadowed corner turnbuckle post behind the center, faint chalk marks on the dark canvas floor. Left boxer wears cobalt blue (#2A82B8) satin trunks, cobalt blue boxing gloves with white wrist tape, and cobalt blue high-top boxing boots. Right boxer wears vermilion-red (#DC4426) satin trunks, vermilion-red boxing gloves with white wrist tape, and vermilion-red high-top boxing boots. EXACT ANATOMY & SOUTHPAW STRAIGHT LEFT CROSS POSE: Left boxer (cobalt blue) is staggered slightly backward on the left side of the ring, knees braced wide, cobalt gloves up in a tight guard, absorbing the punch on his jaw. Right boxer (vermilion-red) stands in an authentic SOUTHPAW stance on the right side facing left: his RIGHT foot is planted forward toward his opponent, and his rear LEFT foot is back with the heel lifted high off the canvas and pivoting forward. He throws a textbook SOUTHPAW STRAIGHT LEFT CROSS: twisting his torso and rotating his rear LEFT shoulder powerfully forward, he drives his NEAR arm—his LEFT arm, closest to the camera in the foreground—straight forward in full extension from his rear left shoulder across his body, landing his left vermilion-red glove squarely onto the left boxer's jaw. His extended left arm is clearly in front of his torso. His FAR arm—his lead RIGHT arm—remains bent defensively with his right vermilion-red glove tucked tight near his right cheek/chin, visible behind his extended left shoulder. ANONYMOUS SHADOWED SILHOUETTE HEADS: Both boxers' heads are completely anonymous, featureless, solid ink-black graphic silhouettes (#08080A)—zero visible eyes, zero nose detail, zero lips, zero recognizable faces. Define each head purely with deep black shadow and a crisp, razor-sharp warm tungsten rim-light highlight tracing the crown of the hair, brow ridge, and jawline edge. IMPACT & CLEANLINESS: At the point of glove-to-jaw impact, a subtle, realistic mist of fine sweat droplets and chalk dust catches the warm tungsten spotlight beam (NO cartoon starbursts or comic lines). STRICTLY ZERO text, ZERO numbers, ZERO logos, ZERO branding anywhere in the image.

4. **Direction 2 — Márquez 2004 Halftone Broadsheet Plate** (`d2_marquez_art_1798260216233.jpg`, used in `d2_02_marquez.png`):
   - **Exact prompt:**
     > 16:9 widescreen archival editorial screenprint and fine halftone newsprint illustration of a dramatic boxing knockdown, inspired by 1970s Criterion Collection documentary stills and classic broadsheet graphic art. The entire background is a clean, flat, uniform warm off-white cream newsprint paper (#EFECE4). All illustration elements are strictly confined to the LEFT 55% of the frame, while the RIGHT 45% of the frame is completely blank, empty, uninterrupted warm off-white cream paper (#EFECE4) with zero marks, lines, or shading. Inside the left half: bold high-contrast matte black ink woodcut and fine halftone dot drawing of an anonymous boxer dropped to the canvas on one glove and one knee, straining to push himself up under stark diagonal beams of overhead ring light. Nearby in the midground on the left, an anonymous southpaw boxing opponent stands coiled in a tense stance. The standing opponent's boxing gloves have a single restrained flat vermilion-red (#DC4426) spot-color ink accent; every other element in the illustration is strictly matte black ink, crisp halftone shading, and warm off-white cream paper. Minimal black ink ring ropes on the left edge taper and fade out cleanly before reaching the center of the frame. Both fighters are completely anonymous stark shadowed graphic silhouettes with obscured faces, resembling no real person. Absolutely no text, no letters, no words, no numbers, no headlines, no logos, and no signatures anywhere in the image.

*(Direction 3 stills and all charts, phone layouts, typography, Plan View CAD insets, and animated SVG boxers in `d1_motion_test.mp4` were rendered purely in code.)*

---

## 9. What I did not check, and why

1. **Live YouTube embed playback on `site/index.html`:** `data-video=""` is currently empty on commit `2d7e4fa` (nothing is uploaded yet), so I audited the click-to-embed script in `page.html:191-203` statically and verified zero third-party network requests before play, rather than clicking a live YouTube iframe.
2. **Real screen-reader traversal (VoiceOver / NVDA) and physical phone viewing in sunlight:** Accessibility checks were run via headless Chromium DOM, ARIA, contrast, focus-ring, and color-blindness filters—not spoken aloud in VoiceOver or inspected on a physical OLED phone outdoors.
3. **Full caption file (`docs/launch/captions.srt`) sync check across all 1,061 seconds:** I listened to the entire 17:41 audio track and checked key sound-off blind spots (`06:14`, `08:15`, `10:58`), not every timestamped line of `captions.srt`.
4. **`make holdout` and the simulation engine's statistical validity:** Explicitly off-limits per Rule 3 (`fighters/`, `data/`, `engine/`, `tests/`, `validation.lock`).
5. **Claude's concurrent data edits in the main repo folder:** Explicitly read-only per Rule 1; this review reflects commit `2d7e4fa`.
6. **Royal Collection Trust (`rct.uk`) imagery:** Explicitly left untouched per Rule 9.

---

## Requests needing owner / Claude approval outside this branch's file list (Rule 3)

If we proceed into Step 4, three small fixes touch files outside this branch's allowed design paths:
1. **`engine/scene_audio.py:85-87`:** Replace the sine-sweep `rewind` SFX (`240*t + 520*t**2`) with restrained reverse-tape hiss or low mechanical shuttle clicks (**D-04**).
2. **`.github/ISSUE_TEMPLATE/*.yml`:** Add plain-English boxing titles/descriptions ahead of the structured `SHELF` fields so `"Send it to us"` does not scare away non-technical boxing fans (**D-09**).
3. **Web Chart 2 data table & `docs/launch/captions.srt`:** Add a `<details>` table generator for Chart 2 in the launch build script (**D-11**) and add non-speech cues (`[ears ringing]`, `[heartbeat]`, `[heavy breathing]`) to `captions.srt` (**D-13**).

---

**Stopped after Step 3 as instructed.** Please choose **Direction 1 ("Codex & Machine")**, **Direction 2 ("Ringside Broadsheet")**, **Direction 3 ("Clean Studio Polish")**, or any hybrid adjustments before I begin Step 4 (starting with `the_scare` rendered with sound).
