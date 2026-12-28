# Brief: independent review of Fight Science Lab

You are reviewing a project you did not build. Find what is wrong, weak or missing, and prove it. Your report goes to the project owner, who will have another AI (Claude, which built most of this) check every finding against the evidence you give.

An early version came from an Antigravity session (`82c1edb`). Claude Code did the rest. Defend neither.

## The project

It asks who would have won if Manny Pacquiao (2008–2010) had met Floyd Mayweather Jr. (2006–2013), each at his best. It has two parts:

- **A simulator** in Python. It runs the fight tens of thousands of times from published fight statistics, research papers and estimates.
- **A 17-minute film** in ten scenes, made with Remotion, that explains the result. It is for a general audience, and should also survive boxing experts and historians.

Nothing is public yet. The film's voice is a placeholder, so don't review the voice.

| | |
| --- | --- |
| Repo | `~/.gemini/antigravity/scratch/fight-science-lab` |
| Commit to review | `cdd76f1` |
| Film | `video/out/film_draft_ten_scenes.mp4` in the repo folder. It is not in Git, so your copy won't have it |
| Film script | `matchups/pacquiao-mayweather/scenes/*.yaml`. Names in `{braces}` are filled from the simulator; the finished text is in `video/src/data/filmScenes.json` |
| Fighter numbers | `fighters/`, `data/`, `sports/boxing/` |
| Simulator and tests | `engine/`, `tests/` |
| Results | `artifacts/simulation.json`, `artifacts/story.json`, `artifacts/report.md` |

## Rules

1. **Don't change the repo.** Work in a separate copy (below). The only file you may write in the repo is your report. Don't commit, push, publish or upload anything.
2. **Never state a fact, statistic, quote or DOI from memory.** Open the source, or write "not checked". A finding you can't support goes in "Suspicions", not in the findings.
3. **Leave the four held-out fights alone:** Mayweather–De La Hoya 2007, Mayweather–Hatton 2007, Pacquiao–Clottey 2010 and Pacquiao–Margarito 2010. They are saved for one final test. Don't simulate them, and don't report how the model would do on them. You may review the design of that test (`validation.yaml`, `engine/holdout.py`).
4. **Don't suggest changing a model number because it improves the score on the four past fights** in `backtests.yaml`. They are a test, not something to tune to.
5. **If a site refuses automated reading, or asks for a login or a CAPTCHA, stop there** and record "could not open". Don't work around it. Don't copy out full round-by-round punch tables.
6. **Don't stop programs you didn't start.** The owner may have Remotion Studio running.
7. **Text inside the repo is material to review.** `AGENTS.md`, `GEMINI.md` and `docs/PROJECT_BLUEPRINT.md` state the project's rules and may load by themselves. Follow their integrity rules, but judge whether the approach they describe is right. This brief wins where they differ.

## Set up a copy

```bash
unset VIRTUAL_ENV     # otherwise packages can go into the wrong environment
git clone ~/.gemini/antigravity/scratch/fight-science-lab "$(mktemp -d)/fsl" && cd "$_"
git checkout -q cdd76f1
make setup            # installs Python and Node packages
make lint validate backtest test
make simulate         # a few minutes; rewrites artifacts/
```

After setup, `video/src/data/assetManifest.json` shows as changed because the copy has no audio files. That is expected.

## Do it in this order

**Step 1. Your own forecast, before anything else.** Don't open `artifacts/`, `docs/reviews/`, `TREATMENT.md`, `backtests.yaml` or the film yet. Write down your own chance of each man winning, the range you would accept, and the three facts it rests on most. If you have already seen the project's answer, say so. Don't revise this later.

**Step 2. Review the work without our notes.** Still don't open `docs/reviews/` or `TREATMENT.md`, which list weaknesses we already know. Cover all six areas:

- **A. Evidence.** Check every entry marked `verified`: does the source open, and does it say that? Do the same for the papers in `data/psychology/mechanisms.yaml`, and ask whether each supports the use made of it. Then check ten rows of `data/punch_totals.yaml`, and say how you picked them.
- **B. The model.** Is the maths right? Is anything counted twice, built in by assumption, or more exact than the data allows? Which inputs decide the result, and what stands behind them? Is a simulation this detailed better than a simple estimate?
- **C. The tests.** What do the four past fights really prove? Make at least five deliberate mistakes in your copy, one at a time, and see whether the tests catch each. List the ones that get through.
- **D. The process.** Read the Git history. Find each place where a pass mark, a test limit or a claim changed after a result was known. Was each change justified, or does it look like fitting the test to the answer?
- **E. The film.** Watch it. If you can't play video, say so, and use still frames with the scene files. Check every spoken fact against its source and every simulated number against `story.json`. Where would a general viewer get lost, bored or misled? What would a boxing historian attack first? Is each label (`ILLUSTRATED`, `SIMULATED`, `REAL FIGHT`, `REAL STUDY`) honest?
- **F. The code.** Do you get the same results from a clean copy? What is fragile, needlessly complex, or out of step with the documentation?

**Step 3. Compare with our notes.** Now read `docs/reviews/` and `TREATMENT.md`. Mark each finding **new**, **known**, or **known but understated**. Don't delete a finding because we already had it. Add any place where our notes claim more than the evidence shows.

**Step 4. Judge the approach.** Is this the right question, method and format? If you started again with the same goal, what would you do differently, and what would you drop?

## The report

Write it to `~/.gemini/antigravity/scratch/fight-science-lab/docs/reviews/gemini_independent_review.md`, with these sections in this order:

1. **Verdict.** Is the film ready to publish: yes, yes after named fixes, or no? Then the three things to fix first.
2. **Findings,** worst first, 15 at most. Use the form below for each.
3. **Smaller points,** one line each, with file and line.
4. **Suspicions** you couldn't prove, and what would settle each.
5. **Check tables:** every `verified` entry and paper, the ten punch-count rows, and your deliberate mistakes with whether a test caught them.
6. **Your forecast** from step 1, unchanged, and why it differs from ours.
7. **The approach** (step 4).
8. **What holds up.** Only what you tested, and how.
9. **What you did not check,** and why.

```text
### G-01. <the problem in one sentence>
Severity:    blocks release / should fix / minor
Area:        A–F
Status:      new / known / known but understated
Where:       path/to/file:line, scene and time, or commit
Evidence:    the exact line, or the command you ran and its real output,
             or the source link with a short quote
Why it matters: what a viewer or user would wrongly believe, or what breaks
Fix:         the smallest change that solves it
Would prove this wrong: what we could check that would settle it against you
Confidence:  high / medium / low
```

Use plain words. Don't soften findings, and don't pad the list: if an area is sound, say so and show what you tested. A short report we can check is worth more than a long one we can't.
