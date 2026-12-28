# The Unsolved Fight: what the film says, and what it rests on

Peak Pacquiao against peak Mayweather, told as one fight. Ten scenes, 12:51.

**The question:** how long does it take Mayweather to work Pacquiao out, and can Pacquiao hurt him first?

**The answer, in our model:** Mayweather has a slight edge if he starts reading Pacquiao on time. Every round he is late, Pacquiao wins two or three more fights in a hundred. Two rounds late, it is level. Three, and Pacquiao is ahead.

**Three limits to keep in mind:**

- **The model failed its final test.** It met three of six marks on four real fights we had set aside ([every mark](../../docs/reviews/final_test.md)). Real fights have not backed up the answer above.
- **None of the fighters' numbers is fully checked.** They come from published punch counts for whole fights. We don't have the counts round by round.
- **We left out the argument that stopped the fight in 2010, on purpose.** Both men turn up at their best, with their best teams, under the same rules. Scene 10 gives our opinion of that argument, marked as opinion, with a second answer beside the first.

This page is for anyone who wants to check us. [SCRIPT_3D.md](./SCRIPT_3D.md) has every word of the film, and [film3d/README.md](../../film3d/README.md) says how it was made. To tell us we're wrong, [log an issue](https://github.com/fourdge/fight-science-lab/issues/new?template=tell-us.yml).

---

## 1. The one fight we follow

After nine rounds Pacquiao leads, five rounds to four. Then we run the same fight again with the same luck, and change one thing: Mayweather starts learning four rounds late.

| Fight 27,513,375 | First run | Second run |
| --- | --- | --- |
| Rounds 1 to 4: Pacquiao, Mayweather, Pacquiao, Pacquiao. Mayweather is hurt in round 4 | Same winners | Same winners |
| **Round 5** | **Mayweather** | **Pacquiao** |
| **Round 6** | **Mayweather** | **Pacquiao** |
| Rounds 7 and 8, both Pacquiao | Same winners | Same winners |
| Rounds 9 to 12, all Mayweather | Same winners | Same winners |
| Result | Mayweather, majority decision (115–113, 115–113, 114–114) | Pacquiao, majority decision (115–113, 116–112, 114–114) |

**What "reads him" means in the model.** It is how much he has learned so far. In the second run, he reads Pacquiao in round five no better than he did in round one. A fight number always draws the same luck, whatever the settings, so every difference between the two runs comes from being late.

**We chose this fight because being late decides it, and the film says so.** A fixed rule picked it out of **40 million** simulated fights, and it is the only one that fits. In it, all three judges have Pacquiao ahead after nine (86–85, 86–85, 87–84), round four is the only time either man is hurt, and Mayweather only just outlands him in round nine. The rule is `twins.rule` in `artifacts/story.json`. How often being late decides a fight is a separate number, in scene 9.

**The odds have moved six times.**

| What changed | Mayweather | Pacquiao |
| --- | ---: | ---: |
| We took out a guard change we could not find on tape ([review](../../docs/reviews/judah_2006_guard_log.md)) | 54 | 44 |
| Mayweather's share of body shots got a source ([list](../../docs/reviews/fighter_stat_sources.md)) | 51 | 47 |
| Knockdown rates came from real fights instead of our guesses | 53 | 45 |
| Four test fights had leaked into the settings, so we took them out ([what the review found](../../docs/reviews/gemini_review_response.md)) | 54 | 44 |
| BoxRec's punch totals for six more fights went in ([figures](../../docs/reviews/boxrec_extract.md)) | 55 | 43 |
| Men are now tuned on nights that vary, so they fade late as much as they really did | 54 | 44 |

That is why scene 10 says "a slight edge, but we wouldn't bet on it". It would have been true every time. "A coin toss" and "the favourite" would each have been wrong at least once.

---

## 2. How to read the picture

**Five labels say what you are looking at.** One is on screen in every scene.

| Label | What it means |
| --- | --- |
| `ILLUSTRATED` | Drawn by us, to explain something |
| `SIMULATED` | The model's result. The movement is still our drawing |
| `IMAGINED` | The two highlight clips in scene 10. Real moves, in a fight that never happened |
| `REAL FIGHT` | It happened, and the source is on screen. The movement is drawn, not recorded |
| `REAL STUDY` | Published research, with its source on screen |

**The model does not know about single punches or footwork.** It works out range, how many punches are thrown and landed, when a man is hurt or knocked down, and how each round is scored. When we draw a straight left, that is our picture of a man being hurt, and the label says so.

**Rules the film keeps:**

- No likenesses, fight footage or broadcast sound. The Pacquiao figure has hair so you can tell the two apart.
- We never make up words for a real person. You can hear the corners, but you can't make out what they say.
- No simulated number is typed into the film. Each one is filled in from the model's output.

---

## 3. The ten scenes

**Bold numbers** are the model's. "How sure" says how often a claim held when we ran the fight again 200 times with our numbers nudged. Section 4 explains how.

### 1. Nine Rounds Gone (0:00)

One round between them after nine, and nobody can say who wins. Then the camera goes up through the roof to a sky of simulated fights, and we give two reasons for each man: why he could win, and why he could lose.

- **What it rests on:** Pacquiao throws **63** punches a round to Mayweather's **43**. Only **18** of every hundred thrown at Mayweather land. Both are published counts, adjusted for the men they fought.
- **How sure:** each reason held in every re-run. The two about reading him hold partly because the model assumes he learns.
- **Is "nobody can tell you who wins" fair?** In our model, a Pacquiao one round up after nine wins **55** in a hundred and Mayweather **29**. The rest are draws. He is ahead, and it is still open.
- **Why there are no odds here:** a film that opens on 54–44 is remembered as 54–44. The reasons are what the rest of the film explains.

### 2. Too Late (1:00)

They did fight, on May 2, 2015. Mayweather won clearly: 118–110, 116–112, 116–112. The first date had been March 13, 2010. In the two years before that date, Pacquiao stopped four men in a row. In the five years after it he stopped nobody, and was knocked out once.

- **What it rests on:** real history only. Nothing here comes from the simulator until both men walk in at the end.
- **The shoulder injury** is on screen as his camp's claim, next to the commission chairman's doubt.
- **What we don't claim:**
  - That the 2010 fight was signed. ESPN called the date "tentatively scheduled".
  - Why Pacquiao stopped knocking men out. The scene shows the record and leaves it there.
  - Who was to blame. The argument is named once. One sourced fact stays on screen: Pacquiao denied using banned drugs, and had never failed a test.
- **Check before release:** a rematch was announced for September 19, 2026, then postponed on June 25, 2026. If it goes ahead, this scene has to change.

### 3. The Mirror (1:53)

Two boxers who stand opposite ways round want the same patch of floor. Get your front foot outside his, and your back hand usually has a clear shot. That works for both men, and we show both.

- **Real fight:** Zab Judah, April 8, 2006. A fast southpaw who kept up with Mayweather early. In round two Mayweather's glove touched the canvas and the referee called it a slip. From round five Mayweather took over: 116–112, 117–111, 119–109.
- **Real study:** two researchers compared **10,445** professional boxers. Pick one southpaw and one other boxer at random, and the southpaw has the better record **52** times in a hundred.
- **What the model says, and the film doesn't:** Pacquiao wins round one in **49** fights of a hundred, and would win **43** standing the usual way. That is a bigger edge than the study found, because we say Mayweather's guard is more open to a southpaw than most. Only our judgement supports that. Make the two men equally open and the gap is gone.
- **What we don't claim:**
  - That the study is about men like these two. Among the top 340 boxers, another study found no difference: southpaws won 87% of their fights and the others 88%.
  - That stance is worthless. Good southpaws may be matched with better men, which would pull the records together.
  - That feet are in the model. They are our drawing of why stance might matter.
  - That Pacquiao is left-handed. He boxes southpaw, and is reported to write and eat with his right hand.

### 4. No Time to Think (2:57)

You see the punch through Mayweather's eyes and guess which hand is coming. Then the film shows you what gives it away, and you guess again. You learn the way he does.

- **Real fight:** Juan Manuel Márquez, May 8, 2004. Down three times in round one, then a draw. On screen we also say that one judge admitted scoring round one wrongly. Scored correctly, Pacquiao wins.
- **What it does to the odds:** Pacquiao wins round one **49** times in a hundred, round two **46** and round three **44**. If Mayweather never learned, Pacquiao would win the fight **63** times, not **44**.
- **How sure:** learning cost Pacquiao fights in **100%** of re-runs, but our model never lets learning hurt a man. Without it, Pacquiao won between **43** and **78** in a hundred. The slide from round one to round three is less certain, at **88%**.
- **What we don't claim:** that the guessing game itself wins the rounds. Switching that part of the model off moves the odds by less than one fight in a hundred. Learning is what moves them.
- **The tell is our reading of the research.** The study behind it found that elite boxers look mostly at the head and trunk. It tested eleven boxers in virtual reality.

### 5. The Scare (4:11)

Pacquiao's straight left lands in round four. Mayweather's legs go, and he holds on instead of swinging back. He makes it to the bell **90** times in a hundred.

- **Real fight:** Shane Mosley, May 1, 2010, round two. Mayweather held on, changed his approach and won 119–109, 119–109, 118–110.
- **What it does to the odds:** the same fights, with that punch and without it. Pacquiao goes from **43** wins in a hundred to **52**. Stoppages go from **6** to **17**, and wins on the cards from **37** to **35**. If Mayweather hears the bell it is **50** to him and **48** to Pacquiao.
- **How sure:** this is our safest scene. The punch helped Pacquiao in **100%** of re-runs, and mostly through stoppages in **100%**.
- **We got this wrong once.** An early version compared fights where the punch landed with other fights where it didn't, and said 43 to 64. Pacquiao lands more on his good nights, so we were counting his good nights as the punch's doing. An outside review caught it.

### 6. Sixty Seconds (5:21)

The minute between rounds, in real time. You are in his corner, and you have three things you could tell him.

- **Real fight:** Sugar Ray Leonard, September 16, 1981. Behind Thomas Hearns on every card after twelve, he hurt him in the thirteenth and stopped him in the fourteenth.
- **What it does to the odds:** hold on all night and Mayweather wins **50** in a hundred. Fight back, and it is **48**. The third answer waits for scene 7.
- **What the answers mean in the model,** from round five on. "Hold" ties Pacquiao up **21%** of the time, against about **14%** for the other two. "Fight back" spends **24%** of the time at close range, against **12%** when he holds.
- **It is advice, not history.** On the Judah tape, Mayweather did not keep both hands up. We never say that he did.

### 7. We Got It Wrong (6:34)

Hands high is the best of the three answers: **55** in a hundred for Mayweather, **43** for Pacquiao. We were sure he had really done this against southpaws, and had built it into every fight we ran. Then we stopped the Judah tape 240 times and looked.

- **What we found:** his hands were high **28** times in a hundred early, and **30** late. The change we expected isn't there, so we took it out.
- **Why it matters:**

| Mayweather's hands | Pacquiao wins | Mayweather wins |
| --- | ---: | ---: |
| High from the first bell | **36** | **62** |
| As we counted them | **44** | **54** |
| Low from the first bell | **53** | **45** |

- **Two numbers that look alike:** 55 is his chance once he has been hurt in round four. 62 is his chance with his hands high from the first bell.
- **How sure:** hands high beat the other two answers in **91.5%** of re-runs. The sizes rest on how open we say his usual guard is. Halve that, and holding, fighting back and hands high give **56**, **54** and **57**. Make it half as big again, and they give **45**, **43** and **53**. In our model a high guard costs him nothing, and a coach may disagree.
- **What the count can't tell you:** it is one fight, read by AI, and in **116** of the 240 frames it couldn't tell. A second count, made without knowing our theory, found 42 early and 35 late. It looked again at only 20 of those 116. Every frame is in [the log](../../docs/reviews/judah_2006_guard_log.csv).
- **What we don't claim:** that he never changes his guard against any southpaw. We haven't checked Corley, Ortiz, Guerrero or Pacquiao in 2015, or what his hands do at the moment a left arrives.

### 8. The Bill (7:47)

Pacquiao wins rounds seven and eight, and it looks as if the body shots are paying off. Mostly, they aren't. Mayweather takes about **36** where he usually takes **21**, and by the end he throws about **three** fewer punches a round than he started with. On a normal night it is two.

- **Real fight:** Miguel Cotto, November 14, 2009. Pacquiao kept throwing until Cotto slowed down, and the referee stopped it in round twelve. On screen we add that Mayweather outlasted Cotto too, in 2012.
- **How sure:** he takes more body shots than usual in **100%** of re-runs, and slows more than usual in **83.5%**. What a body shot takes out of a man is our estimate. Halve it and he keeps **95%** of his early pace. Make it half as big again and he keeps **88%**.
- **What we don't claim:**
  - That Pacquiao tires more than usual. In the model he slows less than he normally does.
  - That the 2012 fight shows Mayweather can take Pacquiao's body shots. It shows only that he outlasted the man Pacquiao wore down.
  - That body shots stopped Cotto. The reports don't mention them. They say Pacquiao's pace wore him down.

### 9. Two Endings (8:41)

We are back where the film began, with three rounds to go. The fight plays twice, either side of a sheet of glass. The last three rounds go to Mayweather both times, and different men win. So we go back to round five, where they split. On time, Mayweather makes the left hand miss. Late, it lands. Pacquiao lands **9** punches in that round in one run and **11** in the other, and that is enough to turn it.

- **How often being late decides it:** take a hundred fights that Mayweather wins and make him four rounds late. He still wins **82**. Pacquiao wins **15** and **3** are draws.
- **How long Pacquiao needs:**

| Rounds late | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacquiao wins, out of 100 | **44** | **46** | **49** | **51** | **53** | **55** | **57** |
| Mayweather wins | **54** | **52** | **49** | **47** | **45** | **43** | **41** |

- **How sure:** being late helped Pacquiao in **100%** of re-runs. The size is softer. Four rounds late cost Mayweather between **10** and **25** of every hundred wins, typically **17**. "Two rounds late" depends on where the odds start, so it is our model's number and not a fact about the men.

### 10. What We Know (10:17)

With our best numbers, Mayweather wins **54** in a hundred and Pacquiao **44**. The rest of the scene is why you shouldn't bet on it.

- **No man has the same night twice.** Marcos Maidana fought Mayweather twice in 2014. He landed **221** punches, then **128**. We gave every simulated fight a different night, and the result changed **44** times in a hundred. Change only the luck in the ring, and it is **21**.
- **Our numbers could be wrong.** We changed them all a little, 200 times. Eight times in ten, Pacquiao came out between **25** and **64** in a hundred. He was ahead in **81** of the 200.
- **What hardly moved:** most fights went to the judges in **187** of the 200.
- **The test we failed.** All four winners right, and three of six marks missed. Our seven settings, including how fast Mayweather learns, forecast the rounds no better than leaving them out. We switched all seven off together, so nobody has tested the learning by itself. Picking four winners is weak evidence too: anyone who backed these two men every time would have matched it.
- **Our opinion.** "We think this one was in Mayweather's head. Nobody can measure that." If it is true, and it gives him a typical bad night, Pacquiao wins **65** in a hundred and Mayweather **33**. His side of it stays on screen: he said he had offered a fair compromise. The size of a bad night comes from how far real men stray from fight to fight ([METHODOLOGY.md, section 7](../../METHODOLOGY.md)). Give the same bad night to Pacquiao instead, and it is **24** to **75**.
- **The two highlight clips are entertainment, not evidence.** Every move is one the man really made, with the fight named on screen and a source in [the script](./SCRIPT_3D.md#where-each-move-comes-from). Both clips last 22 seconds, and nobody is knocked out.

**Which numbers make it so hard to call.** We changed one kind at a time:

| What might be wrong | Pacquiao's wins in 100 |
| --- | ---: |
| Everything at once | 25 to 64 |
| Only the punch statistics | 26 to 58 |
| Only what each guard and stance is worth | 35 to 50 |
| Only the knockdown rates | 39 to 46 |
| Only our seven settings | 40 to 45 |
| Only the traits we scored | 40 to 44 |
| Only what a body shot costs | 40 to 43 |
| Only the two stoppage settings | 41 to 43 |

The punch statistics matter most, and more fights would settle them. We have five fights for Pacquiao and ten for Mayweather. What each guard and stance is worth comes next, and that is our judgement.

---

## 4. How sure we are of each claim

We ran the fight again in 200 versions. Punch and knockdown rates are drawn from what 51 real fights allow, and the two stoppage settings from what 43 of them allow. What each guard and stance is worth, and what a body shot costs, are guesses with no data behind them, so eight times in ten each falls between half our number and one and a half times it. The other sizes are our assumptions, listed under `how_sure` in `artifacts/story.json`.

| Claim | Held in | How to use it |
| --- | ---: | --- |
| Hurting Mayweather in round four helps Pacquiao | 100% | Safe, in our model |
| Most of that comes from stoppages | 100% | Safe, in our model |
| Mayweather's learning costs Pacquiao fights | 100% | Safe, in our model |
| Reading him later helps Pacquiao | 100% | Safe, in our model |
| Mayweather takes more body shots than usual | 100% | "Usually" |
| Most fights go to the judges | 93.5% | Safe, in our model |
| Pacquiao's stance helps him in round one | 93% | **Not as a finding.** The size is mostly our guess about Mayweather's guard. Use the study |
| Once he is hurt, hands high beats holding or fighting back | 91.5% | The direction only |
| Pacquiao wins round three less often than round one | 88% | "Usually" |
| Pacquiao's lead shrinks between rounds three and eight | 86.5% | "May", and only a little. Not in the film |
| Mayweather slows more than usual | 83.5% | "Usually", and not by much |
| Pacquiao does better early than late | 67% | **Never claim it** |
| Mayweather wins most late rounds | 66% | **Never claim it** |
| Mayweather is ahead after eight more often than Pacquiao | 64% | **Never claim it alone** |
| Mayweather wins more often than Pacquiao | 59.5% | Only as "a slight edge", with the spread beside it |
| Pacquiao wins round one more often than not | 45.5% | **Never claim it** |
| Pacquiao wins most early rounds | 40.5% | **Never claim it** |
| Pacquiao slows more than usual | 6% | **Never claim it** |
| Pacquiao's chance of winning | 25 to 64 in 100 | Only to show that we can't call it |
| Pacquiao wins 65 in 100 if Mayweather has a typical bad night | Not re-run | **Never as a finding.** It is our opinion, always with 54–44 beside it |

**What a re-run can't test.** It changes how big a guess is, never which way it points. In our model learning never hurts a man and a high guard costs him nothing, so findings that rest on those hold in most re-runs because we wrote them in. The re-runs also leave alone what happens at each range, how far a night can stray, and how the judges weigh a round.

---

## 5. What boxing experts will challenge

The most damaging come first.

1. **"How do you know how fast he learns?"** We don't. Past fights give some support for learning itself. Take his away, and our replay of the Mosley fight drops from **76** wins in a hundred to **63**, and the Judah fight from **88** to **77**. Bookmakers gave him 75 and 79, so without learning he falls short of both. The speed is our estimate, and scene 9's table rests on it. The final test did not back it up. *What would help:* scorecards or punch counts, round by round, for his fights.
2. **"And his guard?"** We counted it in one fight, and used what we found. What each guard is worth is still our estimate, and hands low all night makes Pacquiao the favourite. His 2015 file still assumes a high guard, unchecked. *What would help:* the same count for Corley, Ortiz, Guerrero and Pacquiao in 2015.
3. **"What about Márquez?"** He is the best real evidence of Pacquiao against a great counterpuncher: a draw in 2004, a split decision in 2008, a majority decision in 2011, then a knockout loss in 2012. The 2008 fight falls inside our peak years. Scene 4 covers the first one, and we still have no file for him. *What would help:* adding him to the past fights we test on.
4. **"Where do the numbers come from?"** Published punch counts for all fifteen of their peak fights, adjusted for the men they fought. None is verified round by round, 122 fields are still open, and scenes that use the model say "Fighter stats not yet verified". Mayweather's body-shot share is a CompuBox figure we have only seen quoted in search results. The knockdown rates rest on 51 fights, 21 of them checked only on Wikipedia. *What would help:* round-by-round counts.
5. **"Your model gets 2015 wrong."** Yes. It gives Pacquiao 50 in a hundred and Mayweather 48. An injury handicap used to hide that. It had no source, so we removed it, and the project's report lists the miss.
6. **"Mosley only had one round."** Correct, and scene 5 agrees. Hurt Mayweather, let him hear the bell, and the fight is close, not won.
7. **"Southpaws don't win that much more."** Right, and scene 3 says so. Our model still gives Pacquiao more than the study would, and the film doesn't claim it. *What would help:* a count, on tape, of how often a southpaw's left lands on Mayweather.
8. **"Mayweather never faded. Look at Cotto in 2012."** We agree. He throws about three fewer punches a round by the end, and scene 8 says he can afford that.
9. **"The outside foot is a cliché."** Some coaches say inside position works too. The film says "usually", and shows both men using it.
10. **"You're excusing 2015."** Scene 2 opens with the result and all three cards. It never says Pacquiao would have won in 2010.
11. **"You're calling Mayweather scared", or "you've got the 2010 talks wrong".** We leave the argument out and say so. Scene 10 gives our opinion, calls it that, says nobody can measure it, and keeps his side on screen. The answer we test is the one without it. The web page adds that Pacquiao's own trainer blamed their side for the first failed talks.

---

## 6. Sources

"Read" means we opened the page and checked it. Sources for the moves in the highlight clips are in [the script](./SCRIPT_3D.md#where-each-move-comes-from), and sources for the fighters' numbers are in [fighter_stat_sources.md](../../docs/reviews/fighter_stat_sources.md).

**In the film**

| Scene | For | Source | State |
| --- | --- | --- | --- |
| 2 | 2015: result and scorecards | [AP, in CBS News](https://www.cbsnews.com/sacramento/news/mayweather-wins-bout-with-pacquiao-in-unanimous-decision/) | Read |
| 2 | 2015: the shoulder claim and the commission's doubt | [AP, in Fox News](https://foxnews.com/sports/floyd-mayweather-jr-defeats-manny-pacquiao-by-unanimous-decision-remains-unbeaten.amp) | Read |
| 2 | 2010: the date "tentatively scheduled", the argument over testing, Pacquiao's denial | [ESPN](https://www.espn.com/sports/boxing/news/story?id=4803490) | Read |
| 2 | Both fight records, 2008 to 2015 | ESPN: [Pacquiao](https://www.espn.in/boxing/story/_/id/45619360/manny-pacquiao-biography-record-fights-more), [Mayweather](https://africa.espn.com/boxing/story/_/id/48045642/floyd-mayweather-jr-biography-record-fights-more) | Read. Wikipedia agrees on every fight |
| 2 | How each of the four stoppages looked | [Honolulu Advertiser](https://archives-new.honoluluadvertiser.com/article/2008/Jun/28/br/hawaii80628051.html), [Taipei Times](https://www.taipeitimes.com/News/sport/archives/2008/12/08/2003430617), [ESPN](https://africa.espn.com/sports/boxing/news/story?id=4129461), [AP, in The Gleaner](https://mobile.jamaica-gleaner.com/20091116/sports/sports8.php) | Read |
| 3 | Judah: pace in rounds 1 and 2, the slip, the turn in round 5 | [PA Media](https://sports.yahoo.com/day-2006-floyd-mayweather-zab-050000001.html) | Read |
| 3 | Judah: scorecards | [AFP, in Dawn](https://www.dawn.com/news/187154) | Read |
| 3 | Southpaws have slightly better records | [Richardson and Gilman (2019)](https://doi.org/10.1038/s41598-019-51975-3), 10,445 active male boxers | Read in full, [on PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC6817864/) |
| 4 | Elite boxers look mostly at the head and trunk | [Limballe et al. (2024)](https://doi.org/10.3389/fspor.2024.1430719), 11 boxers in virtual reality | Read |
| 4 | Márquez 2004: three knockdowns, how he came back | [ESPN, both fighters' words](https://www.espn.ph/boxing/story/_/id/8655048/manny-pacquiao-juan-manuel-marquez-i) | Read |
| 4 | Márquez 2004: how he went down each time | [The Philippine Star](https://www.philstar.com/headlines/2004/05/10/249458/injured-pacquiao-bloody-draw) | Read. Accounts differ on the first |
| 4 | Márquez 2004: scorecards and the judge's error | [ESPN](https://www.espn.com/blog/boxing/post/_/id/1638/pacquiao-marquez-i-behind-the-numbers) | Read |
| 5 | Mosley: round 2, holding on, the scorecards | [ESPN](https://africa.espn.com/boxing/story/_/id/29105881/shane-mosley-day-almost-kod-floyd-mayweather), Mosley's own account | Read |
| 6 | Leonard and Hearns: scorecards after twelve, the trainer's words, rounds 13 and 14 | [ESPN](https://www.espn.com/boxing/story/_/id/29218877) | Read. Other accounts word the trainer slightly differently |
| 7 | Mayweather's guard against a southpaw | [Top Rank's upload of the Judah fight](https://www.youtube.com/watch?v=Hivpd15aiQ4), [counted by us](../../docs/reviews/judah_2006_guard_log.md) | Watched and counted by AI. Other southpaws **missing** |
| 8 | Cotto 2009: slowing down, the stoppage | [AP, in The Gleaner](https://mobile.jamaica-gleaner.com/20091116/sports/sports8.php) | Read |
| 8 | Cotto 2009: scorecards when it was stopped | [Wikipedia](https://en.wikipedia.org/wiki/Manny_Pacquiao_vs._Miguel_Cotto) | Read, but it gives no citation. [ESPN and AP](https://www.boxinginsider.com/headlines/pacquiao-defeats-miguel-cotto-with-a-tko-in-12/) agree on rounds won, not on exact scores. **Needs a primary source** |
| 8 | Cotto 2012: Mayweather "seemed to wear him down in the final rounds" | [AP, in Fox News](https://www.foxnews.com/sports/mayweather-wins-unanimously-over-cotto.print) | Read |
| 10 | Maidana's punches against Mayweather in 2014, twice | [CBS Philadelphia](https://www.cbsnews.com/philadelphia/news/floyd-mayweather-jr-wins-tough-fight/) for May, [Fox Sports](https://www.foxsports.com/stories/boxing/mayweather-overcomes-apparent-bite-to-get-win-over-maidana) for September | Read |
| 10 | Mayweather's "fair compromise" | [His statement, on Rap Radar](https://rapradar.com/2010/01/08/floyd-mayweather-on-fight-cancellation/) | Read |

**Not in the film**

| For | Source | State |
| --- | --- | --- |
| At the top, stance makes no difference to how often a man wins | [Sorokowski, Sabiniewicz and Wacewicz (2014)](https://doi.org/10.2478/anre-2014-0025), top 340 | Read in full |
| Judah says the slip should have been a knockdown, and that Mayweather adjusted in round 3 | [The Fight City](https://www.thefightcity.com/?p=14021) | Read |
| Pacquiao writes and eats with his right hand | [Rappler](https://www.rappler.com/sports/boxing/91494-pacquiao-watch-manny-all-left/) | Found, not opened |
| 2010: the fight is off | [Al Jazeera](https://www.aljazeera.com/sports/2010/1/7/pacquiao-mayweather-bout-called-off), [Irish Times](https://www.irishtimes.com/news/pacquiao-mayweather-bout-is-off-1.1244400), [Yahoo](https://sports.yahoo.com/news/mayweather-pacquiao-superfight-off-044300790--box.html) | Read |
| 2010: each man's words | [Pacquiao's statement, on ESPN](https://www.espn.com/blog/dan-rafael/post/_/id/238/in-own-words-pacquiao-blood-testing). Mayweather in [TIME](https://time.com/archive/6910595/will-bad-blood-scuttle-the-pacquiao-mayweather-fight/) and [Sports Illustrated](https://www.si.com/boxing/2010/05/02/pacquiao-mayweather) | Read |
| 2010: whose fault the first failure was | [Pacquiao's trainer, in Sports Illustrated](https://www.si.com/boxing/2015/04/28/floyd-mayweather-manny-pacquiao-negotations) | Read. On the web page. He doesn't name the talks he meant |
| Cotto 2009: punch counts by round | [CompuBox, in BoxingScene](https://www.boxingscene.com/articles/compubox-post-fight-analysis-bring-on-floyd-mayweather) | Found, would not open |
| Márquez: the later three fights | [ESPN](https://africa.espn.com/boxing/story/_/id/8728501/juan-manuel-marquez-knocks-manny-pacquiao-fitting-end) | Found, not opened |
| The rematch: announced, then postponed | [Wikipedia](https://en.wikipedia.org/wiki/Floyd_Mayweather_Jr._vs._Manny_Pacquiao_II) | Read. **Check again before release** |

---

## 7. What we left out, and why

| Left out | Why |
| --- | --- |
| The model's technical charts, its settings by name, and a citation for every paper | They are in [METHODOLOGY.md](../../METHODOLOGY.md) and `artifacts/report.md`, for people who want to check the working |
| A scene about reaction time and choice | The effect is too small to carry one. The guessing game survives in scene 4, where it leads to learning, the biggest effect in the film |
| The two training camps | Also too small. They survive as sixty seconds on a stool |
| How close to the fight each man would allow a blood test | It was fair to both, and it was the drama this film is meant to leave out |
| "Pacquiao's stance gives him a head start" | It held in every re-run only because our model gave him no opening of his own. The study supports far less |
| "Pacquiao's best rounds come early" | It holds in only 67% of re-runs |

What the 18-minute version had and this one doesn't is listed at the end of [the script](./SCRIPT_3D.md#what-the-short-version-leaves-out).

*Figures are from engine 0.6.1, settings `30f4b9a43d88`, 40,000 fights. After any change to the inputs, run `make simulate` and check every bold number here.*
