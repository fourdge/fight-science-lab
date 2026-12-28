# Brief for Gemini: paint the reference sheets for the 3D film

You are painting reference art. A 3D artist (Claude, working in Blender) will build two boxers, a ring and an arena to match it, for a
12-minute documentary about a boxing match that never happened. Nothing you paint appears in the film as it is. It sets the look.

Match this picture exactly in style: `video/public/design/scare_impact_plate.jpg`. Open it first.

## Where to work

- Work only in your own folder, `~/.gemini/antigravity/scratch/fight-science-lab-design`, on a new branch `art/3d-reference`
  started from `main`.
- Save everything in `film3d/reference/`. Change nothing else.
- Commit there when you finish. Don't push, and don't merge.

## The style

- Graphite pencil on warm cream paper, about `#F2ECE1`. Loose construction lines stay visible. Darker ink on the outer edge.
- Skin is paper colour with pencil hatching for shadow. It has no colour wash.
- Only the shorts, gloves and wrist tape stripe carry watercolour. Brick red for one man, slate blue for the other.
- Real anatomy and real weight. White laced boxing boots.

## The two men

| | Red | Blue |
|---|---|---|
| Hair | Short, dark, a little longer on top, in loose pencil strokes | Bald |
| Stance | Southpaw: **right** foot and **right** hand in front, left hand back by the chin | Orthodox: **left** foot and **left** hand in front, right hand back by the chin |
| Build | Slightly shorter, thick legs, compact | Slightly taller, longer arms, lean |

**They are not portraits.** Heads are blank and faceless, as in the plate: a few planes and construction lines. No eyes, mouths, beards,
moustaches, tattoos, names, flags, logos or sponsor marks. Don't look up photos of any real boxer, and don't put a boxer's name in an
image prompt.

## What to paint

Each picture at least 2,000 pixels wide, on plain paper, with no words or numbers in it.

1. `red_turnaround.png`: the red man, standing upright, arms slightly away from his body. Front, side, back and three-quarter views in one
   row, all the same height, with the feet on one line.
2. `blue_turnaround.png`: the same for the blue man.
3. `red_hair.png`: his head only, in two rows. Top row: shorter hair. Bottom row: longer hair. Each from the front, side, back and above.
4. `red_guard.png` and `blue_guard.png`: each man in his fighting stance, from the side and from the front. Check the feet and hands
   against the table above before you save.
5. `materials.png`: close-ups of a glove, the shorts, a boot, a bare shoulder and a clenched forearm, to show how pencil, ink and
   watercolour sit on each.
6. `arena_wide.png`: the ring from high in the stands. Ropes, posts and canvas in pencil, and the crowd as soft shapes fading into paper.
7. `corner.png`: a stool in the ring corner with a bucket, towel and water bottle. No people.

## Check before you hand over

- Is red southpaw and blue orthodox in every picture? Image tools often flip this. Redo any that are wrong, and don't mirror the whole
  picture to fix one man.
- Does each hand have one thumb, on the correct side, and does each glove match its hand?
- Are the men the same height and build in every view?
- Would a stranger be unable to name either man from the picture alone?

Then write `film3d/reference/README.md`. List each file, the tool and model that made it, the full prompt, the date, and anything you
couldn't get right. An honest note about a flaw is more useful than a claim that it's perfect.
