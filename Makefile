.PHONY: film3d join-film3d voice-setup help setup validate validate-strict backtest derive totals adjusted stoppages holdout ablation test simulate launch page-stills page-still preview-page publish-page narrate sync-assets lint typecheck studio render-pilot release-render-pilot ci

PYTHON := $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)
PYTEST := $(shell if [ -x .venv/bin/pytest ]; then echo .venv/bin/pytest; else echo pytest; fi)
RUFF := $(shell if [ -x .venv/bin/ruff ]; then echo .venv/bin/ruff; else echo ruff; fi)

help:
	@echo "Fight Science Lab — Symmetric Golden-Path Video-as-Code Pipeline (v0.3)"
	@echo "  make setup                Install Python (.venv via uv/pip) and Remotion (video/) dependencies"
	@echo "  make validate             Validate all 4 YAML layers against Pydantic v2 & 3-Tier Evidence rules"
	@echo "  make validate-strict      Production gate: fail if ANY placeholder_needs_citation remains"
	@echo "  make backtest             Run override-free 4-Bout Historical Backtest Suite"
	@echo "  make derive               Print fighter baselines computed from data/bouts/"
	@echo "  make totals               Compare fighter files with published whole-fight punch counts"
	@echo "  make adjusted             Print the fighter rates fitted to those counts, adjusted for opponents"
	@echo "  make stoppages            Compare early endings with real fights, with and without a knockdown"
	@echo "  make holdout              Score held-out bouts (release check, not for tuning)"
	@echo "  make ablation             Run leave-one-out ablation across the 7 shared levers"
	@echo "  make test                 Run full pytest suite (symmetry, schemas, physics, backtests)"
	@echo "  make simulate             Run 10,000-bout Monte Carlo + bands + sensitivity + ablation, then the film's story facts"
	@echo "  make launch               Write the web page (site/), its picture, and the YouTube text and captions (docs/launch/)"
	@echo "  make preview-page         Serve the web page on this computer, the way Firebase will (http://localhost:5010)"
	@echo "  make publish-page         Put site/ on the public web address. Refuses if the page is stale or uncommitted"
	@echo "  make narrate              Synthesize beat-synced pilot narration MP3 from matchup storyboard.yaml"
	@echo "  make voice-setup          Install a free voice for drafts, about 390 MB, once (the film's own narrator is not in this repo)"
	@echo "  make film3d               Film, mix and render a 3D scene, SCENE=<name in matchups/*/scenes3d/> (NARRATOR=david; needs Blender, see film3d/README.md)"
	@echo "  make join-film3d          Join the ten 3D scenes into video/out/film3d_full_david.mp4, with music, at one loudness"
	@echo "  make lint                 Run ruff (Python) + eslint & tsc (Remotion)"
	@echo "  make typecheck            Run strict TypeScript check (tsc --noEmit) in video/"
	@echo "  make studio               Launch Remotion Studio to preview PilotScenes1And2"
	@echo "  make render-pilot         Render draft PilotScenes1And2 to video/out/pilot_scenes_1_2.mp4"
	@echo "  make release-render-pilot Strict production render (blocked unless make validate-strict passes)"
	@echo "  make ci                   Run full local CI check (lint + validate + backtest + test + simulate)"

setup:
	@if command -v uv >/dev/null 2>&1; then \
		uv venv --python 3.12 && uv pip install -e ".[dev]"; \
	else \
		python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"; \
	fi
	@npm --prefix video ci
	@node video/scripts/sync-assets.mjs

validate:
	@$(PYTHON) -m engine.validate --export-schemas

validate-strict:
	@$(PYTHON) -m engine.validate --export-schemas --strict

backtest:
	@$(PYTHON) -m engine.backtest

derive:
	@$(PYTHON) -m engine.observations

totals:
	@$(PYTHON) -m engine.punch_totals

adjusted:
	@$(PYTHON) -m engine.adjusted_rates

stoppages:
	@$(PYTHON) -m engine.stoppages

holdout:
	@$(PYTHON) -m engine.holdout

ablation:
	@$(PYTHON) -m engine.ablation

test:
	@$(PYTEST)

simulate:
	@$(PYTHON) -m engine.simulate
	@$(PYTHON) -m engine.story
	@$(PYTHON) -m engine.launch
	@if [ -f video/scripts/sync-assets.mjs ]; then node video/scripts/sync-assets.mjs; fi

launch:
	@$(PYTHON) -m engine.launch
	@cd video && npx remotion still src/index.ts thumbnail ../site/preview.jpg --image-format=jpeg --jpeg-quality=88 --log=error
	@ffmpeg -v error -y -i site/preview.jpg -vf scale=1024:-2:flags=lanczos -c:v libsvtav1 -preset 2 -crf 36 -pix_fmt yuv420p -frames:v 1 site/preview.avif 2>/dev/null

# The three film frames on the page, cut from the filmed clips. Run it after re-filming one of these shots.
page-stills:
	@$(MAKE) --no-print-directory page-still NAME=eyes CLIP=no_time_to_think_your_turn AT=5.0
	@$(MAKE) --no-print-directory page-still NAME=corner CLIP=sixty_seconds_the_stool AT=5.0
	@$(MAKE) --no-print-directory page-still NAME=twice CLIP=two_endings_round_five AT=16.5

page-still:
	@ffmpeg -v error -y -ss $(AT) -i video/public/clips/$(CLIP).mp4 -vf scale=640:-2:flags=lanczos -c:v libsvtav1 -preset 2 -crf 40 -pix_fmt yuv420p -frames:v 1 site/film/$(NAME).avif 2>/dev/null

preview-page:
	@firebase emulators:start --only hosting --project demo-page

publish-page:
	@$(PYTEST) -q tests/test_launch.py
	@test -z "$$(git status --porcelain -- site firebase.json .firebaserc matchups)" || { echo "Commit the page first, so what is public is what is saved."; exit 1; }
	@firebase deploy --only hosting

narrate:
	@$(PYTHON) -m engine.narrate
	@if [ -f video/scripts/sync-assets.mjs ]; then node video/scripts/sync-assets.mjs; fi

sync-assets:
	@node video/scripts/sync-assets.mjs

lint:
	@$(RUFF) check engine tests film3d
	@npm --prefix video run lint

typecheck:
	@npm --prefix video run typecheck

studio: simulate
	@npm --prefix video run dev

SCENE ?= the_scare

voice-setup:
	@if command -v uv >/dev/null 2>&1; then uv pip install --python $(PYTHON) -e ".[voice]"; else $(PYTHON) -m pip install -e ".[voice]"; fi
	@$(PYTHON) -m engine.voice

NARRATOR ?= david
film3d:
	@$(PYTHON) film3d/film.py $(SCENE)
	@$(PYTHON) film3d/mix.py $(SCENE) --voice $(NARRATOR)
	@node video/scripts/sync-assets.mjs
	@npm --prefix video run render:scene -- film3d-$(subst _,-,$(SCENE)) out/film3d_$(SCENE)_$(NARRATOR).mp4 --props='{"showCaptions":true,"voice":"$(NARRATOR)"}'

join-film3d:
	@$(PYTHON) film3d/join.py --voice $(NARRATOR)

render-pilot: simulate
	@mkdir -p video/out
	@npm --prefix video run render:pilot

release-render-pilot: validate-strict test simulate
	@$(PYTHON) -m engine.holdout --strict
	@mkdir -p video/out
	@npm --prefix video run render:pilot

ci: lint validate backtest test simulate
