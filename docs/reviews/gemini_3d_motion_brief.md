# Brief for Gemini: watch the 3D film, and review how it moves and sounds

Claude built this film but can only check still frames and measurements. It has never seen the film move or heard the music. You can do
both, so review only what needs watching and listening. The owner is watching it separately and will compare notes.

The film is a 12:51 documentary about the fight Manny Pacquiao and Floyd Mayweather never had at their peaks. It is drawn in pencil and
watercolour from 3D models, for boxing fans, experts and historians. It should be exciting to watch and never look careless.

## What to watch

All four files are in `video/out/review/`. The strip under the picture shows the film time. Use that time in every note, not the player's.

| File | What it is |
|---|---|
| `film_with_times.mp4` | The whole film, with sound |
| `punches_slow_1.mp4` | The punches in scenes 1 to 5, six times slower, silent |
| `punches_slow_2.mp4` | The punches in scenes 6 to 9, the same way |
| `punches_slow_3.mp4` | Both imagined fights in scene 10, and the punches just after the first, the same way |

You may be seeing only about one frame a second. **Judge punches from the slow files, not from the full film.** If you can choose a higher
frame rate, use it. Pauses and jumps in the slow files are where one moment ends and the next begins, so don't report those.

**Prove you watched.** Check words appear in the strip for a few seconds at a time: three in the full film and one in each slow file. One
more is spoken after the film ends. Start your report with all seven, and the file and time of each. If you can't find one, say so. If you
can't play the video or hear the sound, stop and tell the owner. Don't review from the code or the script.

## Rules

- **Change nothing.** Your only output is one new file, `docs/reviews/gemini_3d_motion_review.md`. Don't commit, push, publish or upload.
- **Watch before you read.** Don't open the scene files, the script or other reviews until your notes are written.
- **Report only what you saw or heard.** If you're unsure, say so. A short, honest list is better than a long one.
- **These stay as they are:** the numbers, the results, the honesty labels at the top of the screen, and the blank faces. The men are not
  portraits, on purpose. Red has hair and blue is bald, so viewers can tell them apart.

## What to look for

1. **David's lines, first.** He is the narrator, and re-recording costs half as much until December 31. List any line that is
   mispronounced, rushed, flat, or stressed on the wrong word. Quote the line and say what is wrong.
2. **Punches.** Do they look heavy? Does the man who is hit react at the right moment, and does the sound match? Look for gloves that stop
   short or pass through a body, sliding feet, bending limbs, and stiff or floating movement.
3. **Boxing.** Red is a southpaw: right foot and right hand in front, power in the left. Blue is orthodox: left foot and left hand in front.
   Report any moment that looks wrong to someone who boxes. In a rewind, movement runs backwards on purpose.
   In parts marked REAL FIGHT the colours are faded and the opponent is a plain grey man. One of them, Judah, is a southpaw too.
4. **Camera and cuts.** Where is it too fast, too slow, confusing or uncomfortable? Where did you lose track of who is who?
5. **Music and sound.** It plays at 0:14 to 1:00, 6:48 to 7:39, 9:17 to 10:17, 10:26 to 10:48 and 12:13 to the end. Does it suit each moment,
   start and stop cleanly, and stay under David? Is any crowd, breath or corner sound too loud, too thin or fake?
6. **Attention.** Where would a boxing fan reach for their phone? Which ten seconds would they send to a friend?
7. **Machine-made moments.** Where does it look or sound like AI or a template made it, and what exactly gives it away?

## Your report

1. The seven check words.
2. Lines for David to read again, or "none".
3. **At most 15 problems, worst first,** in this table:

| Film time | What I saw or heard | Why it matters to a viewer | Smallest fix | Fix before release? | How sure |
|---|---|---|---|---|---|

4. The five best moments, with times, so nobody breaks them while fixing something else.
5. One paragraph: is it ready to publish, and if not, what is the one thing to fix first?
