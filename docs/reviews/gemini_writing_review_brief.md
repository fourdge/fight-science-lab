# Brief for Gemini: does the writing sound like AI, and is the story easy to follow?

Claude wrote most of these words, so it is a poor judge of whether they sound like AI. You are the independent editor. The owner has two
worries:

1. **Some lines sound machine-written.** The one that raised it was "Mayweather, just. Don't bet on it." People don't talk like that.
2. **The story may be harder to follow than it should be.** If it holds together and is easy to take in, it should stop feeling like AI.

The film is a 13-minute documentary about the fight Manny Pacquiao and Floyd Mayweather never had at their peaks. The audience is
everyone: people who have never watched a round, casual fans, and experts who will argue with it.

## Rules

- **Change nothing.** Your only output is one new file, `docs/reviews/gemini_writing_review.md`. Don't commit, push or publish. The film is
  being re-made in this folder while you work, so don't run any builds either.
- **Read in the order below.** Your first impression is the most useful thing you can give us, and you only get it once.
- **Don't be polite, and don't pad.** If a line is fine, leave it out. If a whole scene is fine, say so in one line. A short, true report
  beats a long one.
- **Read other reviews, the method and the code only at the end, if at all.** They will explain things a viewer never gets told.

## Step 1. The story, cold

Read `docs/launch/captions.srt` once, from start to finish, at the speed it would be spoken. It is every word the narrator says. Then,
without looking back, write down:

- the story in two sentences
- the three things you remember
- every number you remember
- each place you got lost, bored or had to read again
- what you think the answer is to "who wins?", and how sure the film is about it

Keep these answers as they are, even if you later find you were wrong. Those mistakes tell us what a viewer would get wrong.

## Step 2. The story, scene by scene

Now read `matchups/pacquiao-mayweather/SCRIPT_3D.md`, which also says what is on screen. For each of the ten scenes, give one row:

| Scene | The question it opens | Does it answer it? | Does it hand over to the next scene? | Numbers spoken | What to cut or explain |
|---|---|---|---|---|---|

Then answer these:

- What is the one thread that runs through all ten scenes? If there are two, which should win?
- Where does a viewer have to hold too much in mind at once? Name the line.
- Which numbers could go without losing the point? Which one number should people walk away with?
- Which boxing or statistics words are never explained?
- Two answers are given: one with the drama left out, and one if it was in Mayweather's head. Is it clear why there are two?
- The film admits that its model failed a test. Is it clear what that means for everything the viewer has just been told?
- Does the ending answer the question the opening asks?

Answer each for three people: someone who has never watched boxing, a casual fan, and an expert.

## Step 3. The lines that sound like AI

Check four texts: the narration (`matchups/pacquiao-mayweather/scenes3d/narration.yaml`, plus the `text:` lines in `scenes3d/the_scare.yaml`),
the web page (`site/index.html`), the YouTube text (`docs/launch/youtube.md`), and the top of `README.md`, down to "Architecture".

Read the narration aloud, or as if you were. Judge the rhythm across a whole scene as well as line by line, because one short line is
punchy and nine in a row is a habit. Count these and give the totals for each text:

- clipped fragments used for effect, and the longest run of short sentences in a row
- "It isn't X. It's Y." and other set-up-and-reverse lines
- neat closing lines that sound wise and say little
- lists of three
- a question the narrator asks and then answers
- headings or phrases any AI writer would reach for first

Then list the lines worth changing, worst first, and no more than 25:

| # | Where | The line now | Why it sounds like AI | How a person who loves boxing would say it | Recorded? |
|---|---|---|---|---|---|

Plain is not the same as AI. A short, plain line that a commentator could have said should stay.

## What your rewrites must respect

- **Add no facts.** No new number, name, date, cause or quote. Leave `{names}` in curly brackets exactly as they are.
- **Keep the careful words.** "In our model", "we think", "imagined" and the failed test all stay. We never say the film settles the fight,
  that anyone was scared or ducked anyone, or that it proves what a man was thinking.
- **Recorded lines cost a new recording.** Everything in the narration is already recorded, and each line has to fit its shot. Keep a new
  line to about the same length as the old one, and suggest it only when the change is worth it. The page, the YouTube text and the README
  are free to change.
- **These are decided:** the title, the opening line ("They fought five years too late. So we sent them back."), leaving the drama out on
  purpose, giving two answers, admitting the failed test, and asking readers to log suggestions, challenges and corrections on GitHub. You
  can say one of them isn't working. Don't rewrite it.

## Step 4. The verdict

Put this at the top of your report:

- For each of the four texts, **READY** or **CHANGE FIRST**, with one sentence why.
- "Would a stranger guess that an AI wrote this?" for each text: yes, maybe or no.
- The five changes that would help most, across everything, in order.
- One thing that already works and must not be touched.

Write the report in plain English, in short sentences. If it sounds like AI, we'll notice.
