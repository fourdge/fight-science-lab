# Fight Science Lab — Design System (`Codex & Machine`)

> One visual rule governs the entire project: **the surface tells you what kind of truth you are looking at.**
> Every token lives in [`video/src/theme.ts`](../video/src/theme.ts). This page documents the reasons behind them so any contributor can build Scene 11, update a chart, or maintain the web page without guessing.

---

## 1. The Idea: Codex & Machine

Fight Science Lab pairs two disciplines: how real boxers move and get hit in history, and what happens when a computer replays that matchup millions of times. Earlier drafts drew both worlds on the same flat dark slate, so a real round from 2004 looked identical to a simulated distribution.

**Codex & Machine** separates them physically. Real fights get a third surface, because a drawing of our imagined round four and a drawing of a real 2010 round are otherwise the same picture:

| Surface | Token (`theme.ts`) | Background | Used for (`beat.shows`) | Role |
| --- | --- | --- | --- | --- |
| **Cotton Rag Paper** | `theme.surfaces.paper` | `#F2ECE1` | `illustrated` | What we drew or imagined, including our own simulated fight, and the prose on the web page |
| **Newsprint, under a black band** | `theme.surfaces.record` | grey, dotted | `real_fight`, `real_study` | What really happened: past fights, punch counts, published studies |
| **Matte Carbon** | `theme.surfaces.carbon` | `#111315` | `simulated`, `imagined` | Machine computation: Monte Carlo odds, probability spreads, round-by-round telemetry, and CAD ring-plan insets. Also the two highlight clips in scene 10, which follow the odds but are not a result |

Helper in [`video/src/theme.ts`](../video/src/theme.ts): `surfaceFor(beat.shows)` returns `"carbon"` for `simulated` and `imagined`, and `"paper"` otherwise. Real beats are drawn on `paper` too. `FilmPlayer` then turns the paper grey and adds the band (`OnRecord` in `Overlays.tsx`), so no scene can forget it. Anything that must sit on the band, such as a clock, goes in `FilmPlayer`'s `above`.

On the web page (`matchups/pacquiao-mayweather/launch/page.html`), light mode defaults to warm cotton rag paper (`#F2ECE1`) while the two simulated SVG charts render inside matte carbon instrument plates (`.plate-machine`) stamped `SIMULATED`. Dark mode switches the full page to matte carbon (`#111315`) with elevated `#191C20` chart plates.

---

## 2. Colour & Contrast System

Both fighters use a **colour-blind-safe warm/cool pair** (tested under deuteranopia, protanopia, and tritanopia) rather than neon amber/cyan or red/green:

| Role | On Paper (`#F2ECE1`) | On Carbon (`#111315`) | Notes |
| --- | --- | --- | --- |
| **Fighter A (Slot A / Pacquiao)** | `#C84B1D` *(small prose text: `#A93B12`)* | `#E86B38` | Sanguine vermilion; also synced to `accent_color_hex` in `matchup.yaml` |
| **Fighter B (Slot B / Mayweather)** | `#1D5B79` *(small prose text: `#164C67`)* | `#5CA9CC` | Prussian slate; also synced to `accent_color_hex` in `matchup.yaml` |
| **Primary ink** | `#181614` | `#F0EBE1` | Warm charcoal / unbleached bone (>15:1 contrast) |
| **Secondary ink** | `#5A5349` *(page: `#544D44`)* | `#A49F96` *(page: `#B2ACA2`)* | Metadata, ticks, secondary labels (AA+) |
| **Hairlines & grid** | `rgba(24, 22, 20, 0.16)` | `rgba(240, 235, 225, 0.16)` | Subtle architectural drafting lines; never thick neon borders |
| **Real fight / study accent** | `#1F5D46` | `#2D7A5B` | Left-bar accent on `REAL FIGHT` / `REAL STUDY` badges |
| **Alert / shock marker** | `#B83B2A` | `#B83B2A` | Reserved strictly for clean-impact crosshairs and shock ticks |
| **Non-fighter uncertainty bar** | `#6E675D` | `#E6DFD1` | Warm bone cream used for non-fighter comparison bars, such as the first pilot's tornado chart, so uncertainty bars never mimic Fighter A |

**Colour rules:**
- Never encode meaning with colour alone. Pair colour with position, hatching, line style, or direct text labels.
- Maintain WCAG AA contrast (`>= 4.5:1` for normal text, `>= 3:1` for large text, borders, and graphics). On light paper, use `#A93B12` for small vermilion text labels while keeping `#C84B1D` for strokes, underlines, and chart fills.

---

## 3. Typography (Self-Hosted SIL OFL 1.1)

Three families divide narrative voice, analytical labelling, and machine telemetry cleanly:

| Role | Family | Weights | Usage |
| --- | --- | --- | --- |
| **Editorial display** | `Newsreader` | 400–700 + italic 400–500 | Scene headlines, title card, thesis statements, web `h1`/`h2`/`h3` |
| **Analytical sans** | `IBM Plex Sans` | 400–700 | Subtitles, chart annotations, fighter callouts, web body copy |
| **Tabular & stamps** | `IBM Plex Mono` | 400–700 | Honesty tags, folio numbers, round clocks, data tables, odds (`font-variant-numeric: tabular-nums`) |

- **In Remotion (`video/src/theme.ts`):** Loaded via `@remotion/google-fonts` (`Newsreader`, `IBMPlexSans`, `IBMPlexMono`), bundled locally at render time.
- **On the web page (`site/fonts/`):** four Latin `.woff2` files and `fonts.css`. Newsreader and Plex Sans are variable fonts, so one file covers every weight. The page makes **zero external requests** before a visitor presses play, and a first visit stays under 300 KB (`tests/test_launch.py`): the free hosting plan switches the site off when it runs out of data.
- **In the film, nothing is set below 24 px** on the 1920-wide frame. Smaller text cannot be read on a phone (`tests/test_film_look.py`).

---

## 4. Figure Drawing & Spatial Grammar

The fighters are built and filmed in Blender by script, then drawn in pencil, ink and watercolour by our own code (`film3d/`). Labels, charts, sources and captions are laid over them in Remotion (`video/src/film/`), so every word and number stays sharp and comes from the data.

- **It has to look drawn by hand.** Ink outlines, pencil shading that follows the light, watercolour on shorts and gloves, and paper grain (`film3d/ink.py`). The men are redrawn 15 times a second while the camera moves at 30.
- **No AI-generated video.** Every punch, step and camera move is written in code, so a test can check that the right hand lands, that the southpaw stays a southpaw and that no glove goes through a head (`tests/test_film3d.py`).
- **Show the cause from above.** When the outside foot or an open lane explains why a punch lands, take the camera up to the lights and look down. Pencil labels are pinned to points in the shot (`SketchLabel.tsx`), so they move with it.
- **One light is one fight.** In a sky of rings, each ring is lit in the colour of the man who wins it, and the number of rings is the number we say aloud.
- **Boxing & likeness guardrails:**
  - Never depict recognizable portraits or likenesses of real people; figures are schematic anatomical studies identified by stance, corner colour, and label.
  - Hair is the one exception: `figure_hair_cm` in the matchup file gives slot A longer dark hair so the two men can be told apart from any side, in newsprint and by colour-blind viewers. Never a face, beard, tattoo or copied shorts. Every other opponent stays plain and grey.
  - Never call Pacquiao left-handed — he boxes from a **southpaw** stance (lead right foot/hand, rear left power hand).
  - Never put numbers or words inside raster artwork. Every number on screen must come from `story.json`, `simulation.json`, or `launch.yaml`.

---

## 5. Honesty Labels, Motion & Accessibility

- **Honesty stays first-class (`video/src/film/FilmPlayer.tsx`):** Every scene mounts `<FilmPlayer>` (with `codex={true}` by default), which renders:
  - `FolioFrame`: subtle perimeter registration frame + scene plate number.
  - `HonestyTag`: high-contrast left-bar stamp (`SIMULATED`, `ILLUSTRATED`, `IMAGINED`), or a solid block on the black band (`REAL FIGHT`, `REAL STUDY`). Never faded or shrunk.
  - Source lines, `"Fighter stats not yet verified"`, and the AI frame-count note wherever present in scene data.
  - `Subtitle`: surface-matched caption bar with generous padding and readable contrast.
- **An imagined fight is made of real moves.** Each move names the fight it came from as it lands (`film/MoveLabels.tsx`), and the scene file holds the page that says so. The words on screen are "Real moves, in a fight that never happened". No knockouts, and both men get the same time.
- **No invented instruments.** A pulse line or breathing trace looks like something we measured. We measured neither.
- **Architectural ledgers, not SaaS cards:** Avoid rounded dark bento tiles with glowing borders. Use sharp corners (`radiusSm: 2`, `radiusMd: 4`), hairline dividers, and typographic hierarchy (`ResultStrip.tsx`, `NineRounds.tsx`).
- **No harsh flashes:** When a punch lands, time stops. The screen does not flash. Never flash full white (`> 0.3` luminance jump) or strobe above 3 Hz.
- **Sound-off comprehension:** Any beat that leans on sound design must carry a clear visual cue on screen, such as the frozen punch in The Scare.
- **Web accessibility (`page.html`):** Skip-to-main-content link, semantic `<header>` / `<main>` / `<footer>` landmarks, `role="list"` on unstyled lists for Safari, `<caption class="visually-hidden">` inside data tables, `rem`-based fluid `clamp()` typography (`max <= 2.5 × min` for 200% zoom), phone-readable SVG chart labels (`>= 13.5px` rendered at 390px width), and `@media (forced-colors: active)` fallbacks.

---

## 6. Brand Identity & YouTube Assets

The **Fight Science Lab mark** (`video/src/film/BrandMark.tsx`) combines four strokes: a charcoal boxing-ring square (`#181614` / `#F0EBE1`), a sanguine vermilion southpaw diagonal entry vector (`#C84B1D` / `#E86B38`), a Prussian slate defensive pivot ring (`#1D5B79` / `#5CA9CC`), and a central fulcrum point.

| Asset | Path | Spec | Notes |
| --- | --- | --- | --- |
| **Film Title / End Mark** | `video/src/film/BrandMark.tsx` | Vector SVG component | Used in Scene 1 opening card and Scene 10 closing card |
| **Site Favicon** | `site/favicon.svg` | `40×40` SVG on `#F2ECE1` | Referenced by `page.html` |
| **Horizontal Logo (Light / Dark)** | `site/brand/logo_light.svg`, `site/brand/logo_dark.svg` | `360×48` SVG | Mark + `IBM Plex Mono` wordmark |
| **YouTube Channel Banner** | `site/brand/youtube_banner_2560x1440.png` | `2560×1440` PNG | All essential logo & text stay strictly inside YouTube's `1546×423` center safe area |
| **YouTube Profile Picture** | `site/brand/youtube_avatar_800x800.png` | `800×800` PNG | Mark padded inside circular-crop safe area; no small text so it reads cleanly at 36px |
| **YouTube / Page Thumbnail** | `video/src/compositions/Thumbnail.tsx` → `site/preview.jpg` | `1280×720` JPEG, plus a lighter `site/preview.avif` for the page itself | The film's frozen punch, seen from its own angle (`video/public/design/cover_frozen_punch.jpg`, made by `film3d/film.py the_scare --shot the_punch --cover`) on warm rag paper, with the live fight count from `story.json`. Still readable at 160px wide |
| **Film Frames on the Page** | `site/film/*.avif` | `640×360` AVIF, about 10 KB each | Cut from the filmed clips by `make page-stills`. Run it again after re-filming one of those shots |

---

## 7. How to Build Scene 11

1. **Write the scene file first,** in `matchups/<slug>/scenes3d/`. It holds every time, word, sound and source, and the shot, the mix and the captions all read from it. Never type a simulated number: use a `{name}` from `engine/story.py`.
2. **Choose the surface from `beat.shows`, never by taste.** Wrap the scene in `<FilmPlayer scene={scene} ...>` and use `surfaceFor(beat.shows)` for anything you draw. Real fights turn to newsprint by themselves.
3. **Film it** with a shot list in `film3d/shots/`. Say what each shot claims in `proof()`, and add it to `tests/test_film3d.py`. [film3d/README.md](../film3d/README.md) has the steps, and a quick coarse version for checking the timing first.
4. **Lay the words and charts over it** in `video/src/compositions/Film3d<Scene>.tsx`, with colours from `theme.surfaces[surface]` and `theme.fighters`. Reuse what is in `video/src/film/`: `SketchLabel`, `Pinned`, `ResultStrip`, `NineRounds`, `HundredFights`, `RoundClock`, `Newspaper`.
5. **Watch it with the sound off.** The label and the source must never sit on top of the drawing, and each beat should still make sense.
6. **Check it:**
   ```bash
   make lint
   make test
   node video/scripts/film-stills.mjs
   ```
   Then look at the stills in `video/out/film_stills/`.

---

## 8. Assets & Licence Ledger

| Asset | Location | Source / Tool | Licence | Prompt / Provenance |
| --- | --- | --- | --- | --- |
| **Newsreader** (one variable Latin `.woff2` + Remotion package) | `site/fonts/newsreader.woff2`, `@remotion/google-fonts/Newsreader` | Production Type / Google Fonts | SIL Open Font License 1.1 | Official Latin subset |
| **IBM Plex Sans** (one variable Latin `.woff2` + Remotion package) | `site/fonts/ibm_plex_sans.woff2`, `@remotion/google-fonts/IBMPlexSans` | IBM / Google Fonts | SIL Open Font License 1.1 | Official Latin subset |
| **IBM Plex Mono** (2 `.woff2` Latin weights + Remotion package) | `site/fonts/ibm_plex_mono_*.woff2`, `@remotion/google-fonts/IBMPlexMono` | IBM / Google Fonts | SIL Open Font License 1.1 | Official Latin subset |
| **Cover Frame and Page Frames** | `video/public/design/cover_frozen_punch.jpg`, `site/film/*.avif` | Our own 3D film (`film3d/`): a still made for the cover, and frames of the film for the page | CC BY 4.0 with repo data/art | The Scare, No Time to Think, Sixty Seconds and Two Endings |
| **Thumbnail Impact Plate** (`scare_impact_plate.jpg`) | `video/public/design/scare_impact_plate.jpg` | Antigravity `image-generator` (Nano Banana) | Project-generated original (CC BY 4.0 with repo data/art). The film's look was modelled on it, but nothing shows it now: the cover is a frame of the film. If it comes back, the page and the YouTube text must say it was made with AI | Wordless anatomical ink-and-sanguine-chalk drafting study on `#F2ECE1` warm cotton rag paper depicting an anonymous southpaw boxer throwing a straight left cross over an anonymous orthodox opponent's dropped left shoulder; no likenesses, no text, no numbers, no logos |
| **Brand Mark, Favicon, YouTube Banner & Avatar** | `video/src/film/BrandMark.tsx`, `site/favicon.svg`, `site/brand/*` | Original code / SVG rendered with local fonts | MIT (code) / CC BY 4.0 (artwork) | Authored directly in repo; zero third-party stock |
