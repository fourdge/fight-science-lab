# Writing and Story Review

## Verdict

### Status of the four texts

- **Narration (`narration.yaml` + `the_scare.yaml`): CHANGE FIRST.** Long runs of choppy fragments, repeated self-answered questions, and unexplained numbers make it sound AI-written and leave viewers unsure what the failed test means.
- **Web page (`site/index.html`): CHANGE FIRST.** Most of the page reads clean and direct, but a cluster of stacked lists of three, one empty intro line, and one proverb-like line are easy free fixes.
- **YouTube text (`docs/launch/youtube.md`): CHANGE FIRST.** It is close, but two awkward sentences near the end and a quick clash between "leave that argument out" and "what if it was in his head" need tightening.
- **Top of `README.md`: READY.** It is plain, concrete, and explains the failed test clearly in two sentences. *(Small factual note: line 19 still calls `TREATMENT.md` an "18 minutes" walkthrough rather than 13 minutes.)*

### Would a stranger guess that an AI wrote this?

- **Narration:** yes
- **Web page (`site/index.html`):** maybe
- **YouTube text (`docs/launch/youtube.md`):** maybe
- **Top of `README.md`:** no

### The five changes that would help most, in order

1. **Rewrite the worst AI-sounding narration lines before locking David's voice.** Cut the slogan lines and clipped mic-drops (`Mayweather, just. Don't bet on it.`, `It was never about who was better...`, `He knows what he knew in round one. Nothing.`, `And then, this.`, `A man at ease...`) and break up the longest runs of 2-to-5-word fragments.
2. **Explain what "failed the test" means in one plain spoken line in Scene 10.** The web page and README explain this clearly ("forecast the rounds no better than leaving them out"). The film does not, so Scene 10 undercuts its own ending line fifty seconds later.
3. **Cut or untangle the crowding numbers.** Drop `keeps 82` in Scene 9 (it switches from "all 100 fights" to "100 fights he wins"), separate Round 3's `44` from the whole-fight `44` in Scene 4, stop flipping back and forth between Pacquiao's win rate and Mayweather's across Scenes 5 to 7, and mention draws once so `54` and `44` adding to `98` makes sense.
4. **Add two short story bridges.** Tell viewers in Scene 8 that Mayweather won Rounds 5 and 6 before jumping straight from Round 5 to Round 7. In Scene 2, hint that the blood-test drama is set aside for now rather than gone forever, so Scene 10's second answer feels planned instead of sudden.
5. **Clean up the free launch copy on the web page and YouTube.** Break up the five lists of three packed into eight lines in `#challenge-us`, cut the empty line under "Why each man could win, and why he could lose", and rewrite the stiff `"At the end comes our own opinion, marked as one"` line on YouTube.

### One thing that already works and must not be touched

**Scene 7 ("We Got It Wrong") and the matching honesty sections on the web page and README.** Showing that you built Mayweather's high-guard switch into the model, checked 240 frames of the Zab Judah fight, found it wasn't there, and pulled it back out is rare and disarming. Nothing feels more human than admitting a mistake with receipts.

---

## Step 1. The story, cold

*Written immediately after one straight read of `docs/launch/captions.srt`, without looking back or editing after later steps.*

- **The story in two sentences:** Manny Pacquiao and Floyd Mayweather met five years past their 2010 peak, so the filmmakers simulated their prime fight 40 million times and walked through one close fight round by round to show what decides it. With their best numbers Mayweather edges it because he learns to read Pacquiao's left hand, unless he starts too late or has a bad night, though the model failed a real-fight test and cannot settle who wins.
- **The three things I remember:**
  1. Checking Zab Judah on tape — freezing 240 frames to check Mayweather's guard, finding 28 early vs 30 late, and admitting "We were wrong to build it in."
  2. The shoulder-read test ("At his shoulders. They move first.") and splitting the same fight in two so Round 5 decides the winner depending on when Mayweather starts reading him.
  3. Admitting the model failed its four-fight test ("We picked all four winners. We still failed.") and then offering a second, flipped answer if the fight was in Mayweather's head.
- **Every number I remember:** 40 million; 2015, 5 years late, March 13 2010; 63 punches a round to 43; 18 in 100 land; 4 men stopped in 2 years before, 0 in 5 years after; 10,000+ boxers, 52 in 100 for southpaws; Zab Judah 2006 (round 2, round 5, 240 frames, 116 unreadable, 28 early, 30 late); Márquez 2004 (3 knockdowns round 1, 12 rounds); Pacquiao wins round 1: 49, round 2: 46, round 3: 44; never learns: 63 instead of 44; Round 4 left hand, 90 in 100 hears bell; Mosley 2010 round 2; without punch 43, with punch 52, hears bell 48 to 50; 60 seconds; Leonard 1981; hold 50, fight back 48, hands up 55; hands high from bell Pacquiao 36, hands low 53, counted way 44; body shots 21 normal vs 36 tonight, 3 fewer punches a round; Cotto 2009 round 12; round 9, 5 rounds to 4, needs all 3; 4 rounds late keeps 82 of 100 he wins; 2 or 3 more per round late; 2 rounds late level, 3 Pacquiao; best numbers Mayweather 54, Pacquiao 44; Maidana 2014 twice, 221 then 128; different night changes 44 in 100; 200 re-runs, 8 in 10 gives 25 to 64; 4 real fights held back; bad night Pacquiao 65, Mayweather 33. *(That is over thirty separate rates in twelve minutes, and three different things all land on the number `44`.)*
- **Each place I got lost, bored, or had to read again:**
  1. `0:48` — `"Each round late, Pacquiao wins two or three more in a hundred."` "Late" has not been explained yet, so a listener does not know what Mayweather is late to do.
  2. `3:55`–`4:07` — `"The third, 44. Now imagine a Mayweather who never learns. Pacquiao wins 63 fights in a hundred, not 44."` The first `44` is Round 3. The second `44` is the whole fight. Back-to-back, they collide.
  3. `4:56`–`7:35` — Too many conditional odds in a row (`43`, `52`, `48`, `50`, `50`, `48`, `55`, `36`, `53`, `44`), switching from Pacquiao's win rate to Mayweather's at `6:22` and back to Pacquiao's at `7:28`. Also `48 + 50 = 98` with no mention of draws.
  4. `7:47`–`7:58` — We were in Round 5, then suddenly `"Round seven goes to Pacquiao. So does round eight. Mayweather had drawn level."` Rounds 5 and 6 happen off-stage.
  5. `9:49`–`10:11` — `"Take a hundred he wins, make him four rounds late, and he keeps 82"` right before `"Two rounds late, it's level. Three, and it's Pacquiao."` Switching from "all 100 fights" to "100 fights he wins" makes the math feel contradictory on first listen.
  6. `11:35`–`11:50` — `"We picked all four winners. We still failed. Our ideas, solving him included, did no better than leaving them out."` Had to read this twice. What did it fail on, and if "solving him" did not help, why does the ending still hinge on it?
  7. `11:50`–`12:13` — After promising at `1:17` to leave the drama out, bringing it back as a flipped `65–33` answer right after the failed test feels abrupt.
- **What I think the answer is to "who wins?", and how sure the film is:** On paper, Mayweather wins slightly more often (`54` to `44`), unless he is slow to read Pacquiao or has a bad night because the fight is in his head (`65` to `33` Pacquiao). The film has almost zero confidence in either pick: it says anyone who claims to know is guessing and admits its own model failed its real-fight test.

---

## Step 2. The story, scene by scene

### Scene table

| Scene | The question it opens | Does it answer it? | Does it hand over to the next scene? | Numbers spoken | What to cut or explain |
|---|---|---|---|---|---|
| 1. Nine Rounds Gone | Why is this fight dead even after nine rounds, and how could either man win? | Lays out both cases and holds the full answer for later. | Yes — rewinds from Round 9 ("we have to go back"). | 9 (9, 1, 40M, 63, 43, 18, 100, 2–3, 100) | Clarify or cut "Each round late" (`0:48`); the phrase makes no sense until Scene 4 or 9. |
| 2. Too Late | Why didn't the 2015 fight settle who wins? | Yes — five years past March 2010, after Pacquiao stopped knocking people out. | Yes — brings both men into the ring for Round 1. | 6 (2015, 5, Mar 13 2010, 2, 4, 5) | "Stopped" is boxing shorthand for non-watchers. Say the blood-test argument is set aside *for now* so Scene 10 doesn't feel like a reversal. |
| 3. The Mirror | Does being a southpaw win the fight for Pacquiao? | Yes — small edge (52 in 100 across 10,000 boxers). | Yes — "What matters more is how fast Mayweather reads him." | 7 (1, 2006, 2, 5, 10k, 52, 100) | Briefly show or say why a glove touching the canvas ("called a slip") matters to someone who doesn't watch boxing. Otherwise fine. |
| 4. No Time to Think | How does Mayweather read Pacquiao, and how much does learning change the odds? | Yes — shoulder-read test, Márquez 2004, and 63 vs 44 if he never learns. | Yes — "So how long has Pacquiao got?" leads straight into Round 4. | 12 (3, 2004, 3, 1, 12, 49, 100, 46, 44, 63, 100, 44) | Separate Round 3's `44` from the whole-fight `44`, or cut the three round numbers (`49`, `46`, `44`) and keep only `63` vs `44`. |
| 5. The Scare | What happens if Pacquiao lands his big left before Mayweather reads him? | Yes — Mayweather usually holds to survive, and the punch matters mainly for stoppages. | Yes — "Eight rounds left. Sixty seconds to fix it." | 12 (4, 90, 100, 2010, 2, 43, 100, 52, 48, 50, 8, 60) | Too many conditional win rates at `4:56`–`5:16` (`43`, `52`, `48`, `50`). Cut one pair, and mention draws once so `48 + 50` makes sense. |
| 6. Sixty Seconds | What should Mayweather's corner tell him in one minute? | Rules out holding (`50`) and fighting back (`48`), leaving option three. | Yes — "That leaves one" hands directly to Scene 7. | 8 (1, 1981, 1, 2, 3, 50, 100, 48) | Flips from Pacquiao's win rate (Scene 5) to Mayweather's (`50`, `48`) without warning. Cut `50` and `48` here; the line "the road to his chin stays open" says enough. |
| 7. We Got It Wrong | Did Mayweather really raise his hands against southpaws after four rounds? | Yes — checked 240 Judah frames, proved he didn't, removed it, and returned to reading the left. | Bumpy — ends in Round 5, then Scene 8 jumps to Round 7. | 12 (3, 55, 100, 4, 240, 116, 28, 100, 30, 36, 53, 44) | Flips back from Mayweather's win rate (`55`) to Pacquiao's (`36`, `53`, `44`). Leave `36` and `53` on screen only if possible, and bridge Rounds 5 and 6 at the end. |
| 8. The Bill | Can Pacquiao's body shots wear Mayweather down? | Yes — slows him by only three punches a round, which he can afford, unlike Cotto. | Yes — returns straight to the opening Round 9 frame. | 10 (7, 8, 2, 21, 36, 3, 2009, 12, 9, 1) | Add one short phrase at the start so viewers know Mayweather won Rounds 5 and 6 to draw level. Rest of the scene is fine. |
| 9. Two Endings | If Mayweather sweeps 10, 11, and 12, what flips the decision between the two fights? | Yes — starting to read him late flips Rounds 5 and 6, and each round late adds 2–3 wins in 100. | Yes — leads cleanly into "So who wins?" | 17 (5, 4, 3, 10, 11, 12, 2, 5, 4, 1, 100, 4, 82, 2–3, 100, 2, 3) | Cut `"Take a hundred he wins, make him four rounds late, and he keeps 82"` (`9:49`). It changes the denominator mid-argument. Clarify "started late" = started reading him late. |
| 10. What We Know | So who wins, and how much should we trust the answer? | Gives two answers (`54–44` and `65–33`) plus three layers of doubt and a failed test. | Final scene. | 19 (54, 100, 44, 2014, 221, 128, 44, 100, 200, 8, 10, 25, 64, 100, 4, 4, 65, 100, 33) | Explain in one spoken sentence what "failed" means. Re-anchor why the drama opinion comes back here. Don't let `44` mean both Pacquiao's wins and night-to-night flips without a clear beat between them. |

### Seven structural questions (for three viewers)

**1. What is the one thread through all ten scenes? If there are two, which should win?**
There are two threads: (A) the boxing race — can Pacquiao hurt or outscore Mayweather before Mayweather reads his left hand? — and (B) the honesty story — building a model, catching your own mistakes, and admitting what you don't know. Thread A should win and carry the whole spine, with Thread B serving as the reality check. Scene 7 blends them well because disproving the guard theory leads right back to reading the left hand. Scene 10 lets Thread B pile four disclaimers on top of Thread A until the failed test collides with the closing line.
- *Never watched boxing:* Follows Thread A easily and gets lost when Thread B takes over in Scene 10.
- *Casual fan:* Loves Thread A and the Judah video check, then feels deflated when the model calls itself a failure.
- *Expert:* Appreciates Thread B most of all, as long as it does not contradict Thread A's final claim without explaining the gap.

**2. Where does a viewer have to hold too much in mind at once?**
- `4:56`–`5:16` (*"Without that punch, he wins 43 fights in a hundred. Land it, and he wins 52... 48 to Pacquiao, 50 to Mayweather."*) — four conditional numbers in twenty seconds, followed immediately by flipping to Mayweather's win rate (`50`, `48`, `55`) at `6:22`–`6:49` and flipping back to Pacquiao's (`36`, `53`, `44`) at `7:28`.
- `3:55`–`4:08` (*"The third, 44. Now imagine a Mayweather who never learns. Pacquiao wins 63 fights in a hundred, not 44."*) — same number, two different meanings, zero transition.
- `9:49`–`10:11` (*"Take a hundred he wins, make him four rounds late, and he keeps 82... Two rounds late, it's level. Three, and it's Pacquiao."*) — denominator jumps from "100 fights Mayweather wins" back to "all 100 fights".
- `11:05`–`11:50` (*"44 times in a hundred, the result changed... 200 times... 25 and 64... We still failed."*) — night-to-night luck, input uncertainty, and out-of-sample test failure all hit inside 45 seconds.
- *Never watched boxing:* Drops off at `4:56` and stops tracking numbers altogether by `11:15`.
- *Casual fan:* Survives Scene 5 by focusing on the visuals, stumbles on `keeps 82` (`9:49`), and loses the thread in the `11:05`–`11:50` sprint.
- *Expert:* Tracks the math in Scenes 4–9 if concentrating, still notices the awkward Pacquiao/Mayweather perspective flips and the unexplained denominator shift at `9:49`.

**3. Which numbers could go without losing the point? Which one number should people walk away with?**
- *Cut from speech (keep on screen if needed):* `two or three` in Scene 1 (`0:48`), `49 / 46 / 44` round rates in Scene 4 (`3:55`), one of the two pairs (`43 / 52` or `48 / 50`) in Scene 5 (`4:56`–`5:16`), `50 / 48` in Scene 6 (`6:22`), `36 / 53` in Scene 7 (`7:28`), `keeps 82` in Scene 9 (`9:49`), and `200 times` in Scene 10 (`11:19`).
- *The one number to walk away with:* **54 to 44** (Mayweather's thin edge on paper — close enough to flip if he starts two or three rounds late).
- *Never watched boxing:* Only needs **54 to 44** ("barely Mayweather, basically a toss-up").
- *Casual fan:* Walks away with **54 to 44** on paper and **65 to 33** if it was in Mayweather's head.
- *Expert:* Needs **54 to 44** paired with the **25 to 64** spread so they know the model isn't pretending to be precise.

**4. Which boxing or statistics words are never explained?**
- *Boxing:* `stopped` (`1:24`, `5:45`, `8:29`), `slip` (`2:27` — why a glove touching canvas matters), `holds` (`4:39`), `hears the bell` (`4:42`), `on the cards` (`5:06`), `stoppages` (`5:04`).
- *Statistics:* `simulated` (`0:19`), why `54 + 44` (and `48 + 50`, `65 + 33`) leave 2 unaccounted fights (draws are never spoken), `a different night` vs `changed our numbers` (`11:05`–`11:19`), and `failed` / `did no better than leaving them out` (`11:42`–`11:49`).
- *Never watched boxing:* Trips on `stopped`, `slip`, `on the cards`, `hears the bell`, the missing 2 draws, and `failed`.
- *Casual fan:* Knows every boxing term; trips on the missing 2 draws and what `failed` means.
- *Expert:* Knows every boxing term and guesses the 2 draws; still needs one spoken phrase telling them *what* the holdout test scored (`round-by-round` vs `punch-rate baseline`).

**5. Two answers (drama left out vs in Mayweather's head): is it clear why there are two?**
Not cleanly in the film, though it is crystal clear on the web page and README. In Scene 2 (`1:17`), the film says `"We're leaving that argument out, on purpose."` In Scene 10 (`11:50`), it suddenly reverses course right after admitting the model failed.
- *Never watched boxing:* Confused by the U-turn — wonders why the film spent eleven minutes ignoring the blood-test fight only to flip the winner with it at the end.
- *Casual fan:* Understands the two camps right away ("on paper vs if Floyd was rattled"), though the handoff from "we failed" to "our opinion" feels jammed together.
- *Expert:* Appreciates labeling the second number as opinion, yet questions why "in his head" maps cleanly onto one "typical bad night" right after the model failed its test.

**6. The film admits its model failed a test. Is it clear what that means for everything just told?**
No. This is the single biggest story hole in the film. On the web page and README, two plain sentences make it clear: it picked all four winners, missed on confidence and punch counts, and its extra ideas (learning, nerves, fatigue) predicted rounds no better than a simpler version without them. In the film, David says `"We picked all four winners. We still failed. Our ideas, solving him included, did no better than leaving them out."` — with no spoken mention of rounds, margins, or a simpler baseline.
- *Never watched boxing:* Baffled. Four out of four sounds like a pass, and "failed" makes them wonder if the whole film was wrong.
- *Casual fan:* Feels the rug yanked out right before the finale — if "solving him" didn't help on real fights, why did we spend ten minutes on it?
- *Expert:* Spots the fine print on screen (`0.314` vs `0.312` round error) and respects the candour, but notices the narration glosses past the exact tension between `11:44` and `12:40`.

**7. Does the ending answer the question the opening asks?**
The opening asks who wins and why it is so close. The ending says *"It was never about who was better. In our model, it was about how long it takes to solve him."*
- *Never watched boxing:* Half-satisfied. It explains why the fight is close, but ducking "who wins" with two opposing answers and a failed test feels inconclusive.
- *Casual fan:* Mostly yes — shifting the debate from "who's better" to "how fast Floyd reads Manny" is a great barbershop takeaway, as long as the failed test doesn't sour it.
- *Expert:* No. Ending on *"how long it takes to solve him"* sits awkwardly beside admitting fifty seconds earlier that real fights haven't backed that idea up. The words *"In our model"* keep it technically true, not emotionally resolved.

---

## Step 3. The lines that sound like AI

### Rhythm check

The web page and README read in normal sentences. The **narration** does not. Across all ten scenes, it relies on a relentless staccato rhythm: 2-to-6-word fragments stacked ten to twenty deep, stitched together with `"So <question>?"` prompts and mirror-image reversals. One clipped line lands hard. Twenty in a row (`two_endings`, `This is where we came in.` through `Round five.`) and eighteen in a row (`no_time_to_think`, `This is what Mayweather sees.` through `Juan Manuel Márquez, 2004.`) turn the narrator into a machine hitting the same drumbeat every three seconds.

### Pattern counts across all four texts

| Pattern | Narration (`narration.yaml` + `the_scare.yaml`) | Web page (`site/index.html`) | YouTube (`docs/launch/youtube.md`) | Top of `README.md` |
|---|---|---|---|---|
| Clipped fragments used for effect | 66 *(52 excluding bare round/date stamps)* | 6 | 3 | 0 |
| Longest run of short sentences (<= 8 words) in a row | 20 (`two_endings`, all <= 6 words; 18 in `no_time_to_think`; 15 in `we_got_it_wrong`) | 3 (h1) | 5 (opening two lines) | 2 |
| "It isn't X. It's Y." & set-up-and-reverse lines | 15 *(4 literal "Not/Isn't/Never X, Y")* | 4 *(0 literal)* | 2 *(+ decided opener)* | 1 |
| Neat closing lines that sound wise and say little | 6 | 1 *(+ 1 empty intro line)* | 0 | 0 |
| Lists of three | 7 | 13 *(5 packed into `#challenge-us` alone)* | 3 | 5 |
| Questions the narrator asks and then answers | 11 *(7 starting with `So ...?`)* | 6 | 2 | 0 |
| Headings or phrases any AI writer reaches for first | 9 recurring tics (`So <Q>?`, `It was never about X`, `isn't the one they saw`, `And then, this.`, `Including us.`, `Mayweather, just.`, `A man at ease...`, `finds nobody there`, `the road to his chin`) | 4 (`Think we've got something wrong? Tell us.`, `Challenge us, correct us, or make it better`, empty intro under `Why each man could win`, `A man at ease...`) | 3 (`At the end comes our own opinion, marked as one`, `runs on one clock`, `Here is why, and how it all works:`) | 1 (`Start here (no code required)` — useful, just familiar) |

### Lines worth changing (worst first, 19 lines)

| # | Where | The line now | Why it sounds like AI | How a person who loves boxing would say it | Recorded? |
|---|---|---|---|---|---|
| 1 | Narration (`what_we_know`, `10:50`) | `Mayweather, just. Don't bet on it.` | Clipped British-ism paired with a cute two-beat slogan. People don't talk like this. | `A slight edge to Mayweather, nothing you'd bet on.` | Yes |
| 2 | Narration (`what_we_know`, `12:38`) | `It was never about who was better. In our model, it was about how long it takes to solve him.` | Textbook AI essay closer ("It was never about X. It was about Y."). Also rings hollow right after the failed test. | `In our model, the whole fight comes down to one thing: how long it takes Mayweather to read him.` | Yes |
| 3 | Narration (`too_late`, `1:37`) | `So the fight people argue about isn't the one they saw. It's the one they missed.` | Literal "It isn't X. It's Y." symmetry. Sounds crafted for a poster, not spoken aloud. | `Nobody argues about what happened in 2015. They argue about what would have happened five years earlier.` | Yes |
| 4 | Narration (`what_we_know`, `11:55`) & Web (`#in-his-head`) | `A man at ease with a fight doesn't keep finding problems with it.` | Wise-sounding proverb framing a personal opinion as a law of human nature. | `Fighters who feel comfortable with a matchup don't keep finding problems with it.` | Yes (narration) / No (web) |
| 5 | Narration (`two_endings`, `9:40`) | `He knows what he knew in round one. Nothing.` | Dramatic setup followed by a one-word drop. Classic video-essay theatrics. | `He's right back where he started in round one.` | Yes |
| 6 | Narration (`what_we_know`, `11:42`) | `We picked all {held_out} winners. We still failed. Our ideas, solving him included, did no better than leaving them out.` | Choppy shock reveal that hides what the test actually measured. | `We picked all {held_out} winners, and still failed. Our ideas, including reading him, forecast rounds no better than leaving them out.` | Yes |
| 7 | Narration (`two_endings`, `10:11`) | `Both times, he worked him out. Once, he did it too late.` | Balanced aphorism that winks at the title instead of talking straight. | `He reads Pacquiao both times. On the right, he just takes too long.` | Yes |
| 8 | Narration (`the_scare`, `4:16`) | `And then, this.` | Overused YouTube-essay suspense filler. | `Then Pacquiao catches him.` | Yes |
| 9 | Narration (`the_mirror`, `2:09` & `sixty_seconds`, `6:28`) | `Get your foot outside his, and your back hand usually has a clear road. Get there second, and the road is his.` / `Either way, the road to his chin stays open.` | Stiff literary metaphor ("clear road", "road to his chin") with mirror parallelism. Boxing people say "lane" or "wide open". | `Get your front foot outside his, and your back hand has a clean lane. Get there second, and he does.` / `Either way, his chin stays open to that left.` | Yes |
| 10 | Narration (`two_endings`, `9:30` & `9:36`) | `Pacquiao's left hand finds nobody there.` / `The same left hand finds his chin.` | Over-written, symmetrical prose ("finds nobody there"). Commentators say a punch misses or lands clean. | `Pacquiao's left misses clean.` / `The same left lands square on his chin.` | Yes |
| 11 | Narration (`the_bill`, `8:07`) | `They're meant to slow a man down. And they do. But only a little.` | Three micro-sentences doing a double pivot where one plain sentence belongs. | `Body shots are meant to slow a fighter down, and they do, just not by much.` | Yes |
| 12 | Narration (`we_got_it_wrong`, `7:39`) | `So what turns our fight around? Not his hands. He's just seen that left before.` | Yet another `"So <question>? Not X. Y."` beat — the fifth `"So ...?"` question in six minutes. | `His guard isn't what turns the fight around. He's just seen that left before.` | Yes |
| 13 | Narration (`what_we_know`, `11:25`) | `So anyone who says they know is guessing. Including us.` | Tacked-on two-word punchline fragment (`Including us.`), a heavy LLM cadence tic. | `Anyone who says they know who wins is guessing, and that includes us.` | Yes |
| 14 | Narration (`two_endings`, `9:49`) | `Take a hundred he wins, make him {late} rounds late, and he keeps {wins_kept}.` | Reads like a compressed table footnote and switches denominator mid-scene. | Cut this line if the edit allows; if keeping `{late}` and `{wins_kept}`, say: `Out of a hundred fights Mayweather wins on time, starting {late} rounds late still leaves him {wins_kept}.` | Yes |
| 15 | Narration (`nine_rounds_gone`, `0:45`) | `Why could he lose? He might be slow to read him. Each round late, Pacquiao wins {each_round_late} more in a hundred.` | Fourth identical Q&A prompt in twenty seconds, and "Each round late" hasn't been explained yet. | `And if Mayweather is slow to pick him up, every round he loses gives Pacquiao {each_round_late} more wins in a hundred.` | Yes |
| 16 | Narration (`no_time_to_think`, `3:51`) | `So watch Pacquiao's rounds. He wins the first {round_one} times in a hundred. The second, {round_two}. The third, {round_three}. Now imagine a Mayweather who never learns. Pacquiao wins {a_win_unread} fights in a hundred, not {a_win_fight}.` | Staccato fragments plus an accidental double-`44` collision between Round 3 and the whole fight. | `Pacquiao's round odds slide fast: {round_one} in round one, {round_two} in round two, {round_three} in round three. Take Mayweather's learning out, and Pacquiao wins {a_win_unread} fights in a hundred instead of {a_win_fight}.` | Yes |
| 17 | YouTube (`docs/launch/youtube.md`, line 21) | `At the end comes our own opinion, marked as one: what if the fight was in Mayweather's head? That gives a second answer, beside the first.` | Stilted inverted word order ("At the end comes...", "marked as one", "beside the first"). | `At the end we add our own opinion, clearly labelled: what if this fight was in Mayweather's head? That gives a second set of odds alongside the first.` | No |
| 18 | YouTube (`docs/launch/youtube.md`, line 19) | `In our model, it all runs on one clock: how many rounds Mayweather needs to read Pacquiao, and what Pacquiao can do before he does.` | Polished essay metaphor ("runs on one clock... before he does") that feels slightly stiff. | `In our model, the fight comes down to timing: how many rounds Mayweather needs to read Pacquiao, and what Pacquiao can land before he gets there.` | No |
| 19 | Web (`site/index.html`, `#challenge-us` & `Why each man could win`) | `Each man has two good reasons to win this fight, and two to lose it.` + five lists of three in `#challenge-us` (`Challenge us, correct us, or make it better` / `number, source and mistake` / `film, model or page` / `fight, figure or source`). | Empty summary line repeating the heading verbatim, plus five triplets stacked in eight lines. | Cut the empty intro line completely. Change the heading to `Tell us where we're wrong` and flatten the bullet text (keep Suggestions, Challenges, Corrections): `Anything that would make this better.` / `A number you don't buy, and what you'd put instead.` / `A fight or source we got wrong.` | No |
