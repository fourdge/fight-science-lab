# Tape review: Mayweather's guard against Zab Judah, April 8, 2006

**Result: the tape does not show the guard change in our model. It does not prove there was none: 116 of the 240 frames could not be
read.** At the time, the model said Mayweather started southpaw
fights in a shoulder roll, with his front hand low, and brought up a high guard from about round five. Against
Judah he mixed high, middle and low hands all night, in much the same proportions.

| Share of frames with a high guard | Rounds 1–4 | Rounds 5–12 | Change (95% range) |
| --- | ---: | ---: | ---: |
| First coder | 28% | 30% | +2 points (-14 to +17) |
| Second coder | 42% | 35% | -7 points (-24 to +10) |

The marks were written down before any frame was coded. A rise of 25 points or more, with the high guard most
common late, would have supported the change. A rise under 10 points refutes it. Both coders are under 10. That rule did not allow for so many
unread frames.

The low front hand was not his main guard early either: 22% and 26% of frames in rounds 1–4, then 28% and 29%.

## How it was done

- **Footage:** [Top Rank's own upload](https://www.youtube.com/watch?v=Hivpd15aiQ4), whole fight, no commentary.
  Watched in a browser. No footage or images were saved. On-screen captions confirm who wears which trunks.
- **Frames:** 20 random moments from each round, 240 in all, coded in shuffled order with the round clock
  cropped out. The first coder's codes were saved before the rounds were revealed.
- **Codes:** H, both gloves at chin height or above. M, front glove at chest or shoulder height, or held out.
  L, front glove lower than that. X, cannot tell (holding, mid-punch, hidden). If only the front glove was
  visible, it decided the code.
- **Second coder:** 144 of the frames, reshuffled, without the first codes, the rounds or the theory. On the
  123 frames both could code they agreed on 86% (kappa 0.79). No frame was high to one and low to the other.

Frames per round, high / middle / low:

| Round | First coder | Second coder |
| ---: | ---: | ---: |
| 1 | 3 / 6 / 2 | 4 / 5 / 2 |
| 2 | 2 / 8 / 3 | 3 / 7 / 2 |
| 3 | 4 / 6 / 4 | 6 / 2 / 6 |
| 4 | 5 / 5 / 2 | 8 / 2 / 3 |
| 5 | 1 / 6 / 2 | 1 / 6 / 2 |
| 6 | 9 / 3 / 2 | 10 / 2 / 2 |
| 7 | 2 / 6 / 3 | 2 / 7 / 2 |
| 8 | 1 / 3 / 3 | 1 / 2 / 4 |
| 9 | 1 / 4 / 2 | 5 / 1 / 4 |
| 10 | 4 / 2 / 3 | 4 / 2 / 3 |
| 11 | 2 / 3 / 3 | 2 / 3 / 3 |
| 12 | 2 / 4 / 3 | 2 / 5 / 2 |

Round 6 is the only round where both coders found mostly high guards. It does not last. Every frame, with its time in the
video, is in [judah_2006_guard_log.csv](judah_2006_guard_log.csv). A blank second code means that frame was not
in the second set.

## What this does not settle

- **What was in the frames nobody could read.** The first coder could not read 116 of the 240: 30 of 80 in rounds 1 to 4, and 86 of 160
  in rounds 5 to 12. The second coder was given only 20 of those 116, and read 4. So 86% agreement is about frames that were
  already easy to read. If the hands were high more often in the unread late frames, this count would miss it.
- **What he does as Judah's left hand arrives.** We planned to check this and did not. Random stills catch too
  few of those moments. It needs someone to go through the video punch by punch. The theory could still survive there.
- **Other southpaws.** This is one fight. Corley (2004), Ortiz (2011), Guerrero (2013) and Pacquiao (2015) are
  unchecked.
- **Expert judgement.** Both coders were AI models of the same kind, not boxing historians. The first knew the
  theory. The second was not told it, but the browser tab showed the fight's name.

## What it means for the model

**Done since (engine 0.5.0):** the model now holds the mixed guard against southpaws from the first bell. The table
is the three test runs behind that decision, on engine 0.4.0.

| Mayweather's guard against Pacquiao | Pacquiao wins | Mayweather wins |
| --- | ---: | ---: |
| Changes at about round five (engine 0.4.0) | 42 | 56 |
| Low front hand all night | 55 | 43 |
| Mixed all night, half high and half low | 44 | 54 |

"Half and half" counts each middle frame as half high, which gives 52% and 55% for the two coders. Counting
the middle frames as low makes the fight about level. Counting them as high gives Mayweather about 58 to 40.

The Judah backtest does not need the guard change. With the front hand low all night the model still passes it.
With a mixed guard it still picks Mayweather (82%), but narrowly misses the mark for how much he improves after
round four: 13 points against a required 14. That mark has no source.

`sports/boxing/stance_matrix.yaml` calls the guard change "film-derived", from "Judah R5+". This review does not
support that note.
