# The 3D film

Fighters built and filmed in Blender by script, then drawn in pencil, ink and watercolour by our own code.

```text
scenes3d/<scene>.yaml ─┐
fighters/*.yaml ───────┼─► film.py ─► shoot.py (Blender) ─► develop.py + ink.py ─► clips ─┐
matchup.yaml (hair) ───┘               camera and moves      the drawing                  ├─► Remotion ─► the scene
sounds.yaml, voice/, ───► mix.py ─► stereo sound ─────────────────────────────────────────┘   labels, chart, captions
music.yaml
```

## Make a scene

```bash
make film3d SCENE=the_scare                  # everything, with the film's narrator, David
make film3d SCENE=the_scare NARRATOR=heart   # a free draft voice, made on this computer
.venv/bin/python film3d/film.py the_scare --shot the_hold --sheet 12 --size 0.5 --out /tmp   # a quick look
```

Allow about a second a frame on a 14-core Mac: a 70-second scene takes around half an hour. **Render one scene at a
time.** Each render needs about 15 GB of memory, so three at once run slower than one after another.

Check the words before a long render. A small, coarse clip has the right timing and takes about a minute a shot:

```bash
.venv/bin/python film3d/film.py two_endings --shot decision --size 0.4 --step 6 --out /tmp
```

Change a pose or a camera, then film only what you changed. Each clip keeps a note of what every frame showed
(`prints.py`), and a frame is filmed again only if someone moved in the picture by more than about half a pixel:

```bash
.venv/bin/python film3d/film.py the_scare --redo --look   # how many frames would change
.venv/bin/python film3d/film.py the_scare --redo          # film those, and put them into the clips
```

The thumbnail's picture is a still of the frozen punch from its own angle (`cover` in `shots/the_scare.py`). This makes it
again, and `make launch` puts it in the thumbnail:

```bash
.venv/bin/python film3d/film.py the_scare --shot the_punch --cover
```

Join all ten into one film. This takes about a minute: the pictures are copied, and only the sound is made again.

```bash
make join-film3d
```

Loudness is set once for the whole film here. A scene's own sound file is set by itself, so the narrator is quieter in
a scene with a loud fight in it. Judge the balance between scenes in the joined film.

## Add music

`music` in a scene file says which piece plays, from when until when, and how far into the piece to begin.

```yaml
music:
  - {at: 36.0, until: 96.0, track: "omega", start: 136.7, level: 0.38, grows_from: 0.6}
```

- **Fit it to the picture.** Choose `start` so the piece changes where the story does. In Two Endings it falls away just
  before the last line. In both imagined fights its last hit is the final bell.
- **Both imagined fights get the same stretch at the same level.** Neither man gets the better tune.
- **Credit it.** Add the piece to `music.yaml`, then run `make launch` to put its credit in the YouTube description.

## Record the narrator

Every line is in `scenes3d/narration.yaml`, word for word from the approved script. `{names}` are filled in from our results.

```bash
.venv/bin/python film3d/narrate.py check             # does it still match the script?
.venv/bin/python film3d/narrate.py ask too_late      # the text to send for one scene
.venv/bin/python film3d/narrate.py cut too_late      # cut film3d/voice/too_late_david.mp3 into lines
```

Didn't like how a line was read, or changed the words? Record it again, with the lines beside it, as a new file, and add
that file's name to the end of `again` in `narrator.yaml`. The newest reading of a line is the one you hear. Don't ask
for a whisper: it disappears under the crowd.

If a result changes, the number David says changes too. `check` fails until the script is updated, and `mix.py` stops at
any line that was never recorded.

## What you need that is not in this repo

| What | Where it goes |
|---|---|
| Blender 5.2 LTS, and Blender Studio's CC0 human base body | `../film3d-tools/`, or set `FILM3D_TOOLS` |
| The sound effects. `sounds.yaml` lists how each was made. Their terms don't allow sharing them on their own | `film3d/sounds/` |
| The music. `music.yaml` has the address of each piece, and `mix.py` checks it is the same recording | `film3d/music/` |
| David's recordings. `narrator.yaml` says how they were made | `film3d/voice/` |

## The pieces a shot is made from

| File | What it gives you |
|---|---|
| `moves.py` | Stances, punches, dodges, sitting and standing. All orthodox: `southpaw()` turns one round |
| `exchange.py` | Two men trading. Each blow is written once, and can be played in any ring, at any speed, or backwards |
| `arena.py` | The ring, stools, crowd, lights and roof, and the sheet of glass in Two Endings |
| `sky.py` | Small rings by the hundred, each lit in the colour of the man who wins that fight. `Miniature` makes tiny men who can move |
| `scales.py` | Boxers by the thousand in rows, and a pair of scales to weigh a hundred of them |
| `team.py` | Two cornermen and a referee, with a bottle, a bag of ice and a towel. Their heads are blank too. `grips()` closes a hand round something, and `held_at()` says where that thing is |
| `blows.py` | Body shots, where on his skin they land, and how it shakes |
| `highlights.py` | What a highlight clip is made of: a clock that can slow down, flurries, pushes, and a check that every punch we hear lands |
| `imagined.py` | The two imagined fights in What We Know, 22 seconds each |
| `cards.py` | The frames we stopped a tape on, hung in the air as cards. They can be sorted, dealt out by round, and dropped |

Print on a page is ink number −1 (`printed()` in `shots/too_late.py`), so a thin line never picks up a fighter's colour. Marks that
stay on a man's skin are in `shots/the_bill.py` (`Marks`).

`shoot.py` has two kinds of camera path. `CameraPath` goes round something, and `Flight` goes from place to place. In `exchange.py`,
`lands()` puts a glove on a chin or a body, and `blocked()` puts it on the other man's glove.

One man can be in two rings at once: `a2` and `b2` are the same two men again, for when one picture shows two fights.

## Rules

- **Times come from the scene file.** A shot asks when a sound plays and lands the blow then. Never type a time twice.
- **An imagined fight is made of real moves.** Each one is listed under `moves` in the scene file with the fight it came from and a
  page that says so. The label on screen reads "Imagined". Nobody is knocked out, and both clips last 22 seconds.
- **No names or results in the code.** Men are `a`, `b` and `other`. Height, reach, stance and hair come from the project's files.
  An opponent with no file of his own has only a stance (`other_stance`), and is drawn the size of the man he faces.
- **The right hand lands.** Each shot says what it claims in `proof()`, and `tests/test_film3d.py` measures it: which hand, whose
  chin, whose foot is outside. Add to both when you add a shot.
- **His hands go back with him.** Hand positions are measured from the spot a man stands on. Knock him back without moving
  them and his arms stick straight out. Start from `CAUGHT`, `SHAKEN` or `REELING`, never from `STRUCK`, which is only for a frozen blow.
- **Nobody goes down the same way twice.** `ended` in `too_late.yaml` says how each real fight finished, and the page that says so.
- **Mayweather stays on the left.** Two shots in a row never swap the men round, unless the camera is seen to travel.
- **A count is counted.** Rings that stand for fights take their number from the results, and the words beside them count the rings.
- **Around a blow, every picture gets a drawing of its own.** The men are redrawn 15 times a second, which looks drawn
  by hand, but a fist is across in less time than that and seems to jump. `drawn_at` in `exchange.py` looks after it, and
  makes sure one of them is of the blow itself, even when it lands between two pictures. A shot that sets its own time has to
  use it too.
- **A punch has its own shoulder behind it.** A front-hand hook turns him one way and a back-hand punch the other, and a test
  measures it. Use `HOOK` after `WOUND`, and `BACK_HOOK` when they are too close for a straight arm.
- **A glove lands on a head, never in it.** Every blow is aimed at the front of the chin. A hook comes from the side, so give
  `lands` a `jaw` and it stops on the near side of the jaw. A test measures every punch that time stops on.
- **Never flatten a thin thing.** A rope squashed to less than a pixel is drawn as solid black, and it flickers.
- **Never flip a picture.** A mirrored southpaw is an orthodox man. Move a copy instead.
- **A thumb has a side.** Gloves are built round the hand inside them, and a test compares them with the bare hands of the body.
  In a guard the thumbs point up and back at his own face. At the end of a straight blow the palm is down. Change a glove or a
  fist and every shot with a man in it has to be filmed again.
- **Shorts hang.** `_hang` in `fighter.py` drops the cloth straight from the widest part of him to the hem. The skin under them is left out of
  the picture, so no pose pushes it through, but `check.py` still measures the whole body.
- **Hair means one man.** `figure_hair_cm` in the matchup file. Everyone else is bald, and other opponents are grey.
- **Corner voices are never understandable.** We don't put words in real trainers' mouths.
