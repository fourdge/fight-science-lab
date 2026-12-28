# Where the fighter stats come from

December 26, 2026. Covers the 75 fields in `fighters/*.yaml` that were open when this search began.

| Result | Fields |
| --- | ---: |
| **Verified**: read on a page that allows automated reading | 18 |
| **Sourced, not verified**: the five punch rates and the knockdown rate, fitted to published fight totals | 42 |
| **Partly sourced**: both men's body-shot shares | 4 |
| **Not sourced**: the other three body-shot shares, late fade | 10 |
| **Not sourced**: Judah's weight | 1 |

> **Later the same day:** four held-out fights had been used to choose how strongly each man's rates are pulled toward average. They
> are now hidden from that choice ([why](gemini_review_response.md)), and every fitted rate was worked out again. The next table and
> the knockdown table show the new values. "What the new rates changed" and the body-shot section are as first written.

## What to do first

1. **Open one page by hand before release.** World Boxing News, "The Body Shot Report: Joe Frazier leads all-time
   CompuBox stats". Mayweather's 19.3% comes from it, and the model and film now use that number. The site refuses our
   reader, so we have only seen search extracts of it.
2. **Open a second page at the same time.** BoxingScene, "Manny Pacquiao vs. Adrien Broner - CompuBox Punch Stats". Look
   for "most since the first Bradley fight (53)". Pacquiao's 15% for 2015 leans on that line.

## What each open number is worth

Pacquiao's and Mayweather's wins in 100, from 20,000 fights each, changing one number at a time.
The files as they stand give **44 to 54**.

| Number | In the file | Tried | Pacquiao | Mayweather |
| --- | ---: | ---: | ---: | ---: |
| Mayweather body share | 0.193 | 0.15 | 46 | 52 |
| | | 0.232 | 42 | 56 |
| | | 0.28 (the old value) | 40 | 58 |
| Pacquiao body share | 0.24 | 0.15 | 41 | 57 |
| | | 0.251 | 44 | 54 |
| | | 0.439 | 49 | 49 |
| Mayweather knockdown rate | 0.44 | 0.23 | 46 | 52 |
| | | 0.83 | 40 | 58 |
| Pacquiao knockdown rate | 1.03 | 0.56 | 42 | 56 |
| | | 1.88 | 47 | 52 |
| Mayweather late fade | 0.98 | 0.85 to 1.05 | 44 | 54 |
| Pacquiao late fade | 0.90 | 0.80 to 1.10 | 43 to 44 | 54 to 55 |

Late fade barely matters. Body share matters most: Pacquiao's at its highest makes the fight level. Nothing here puts him clearly ahead. The knockdown
values tried are the ends of each man's likely range.

## Measurements (18 verified)

| Fighter | Height | Reach | Weight | Source |
| --- | --- | --- | --- | --- |
| Mayweather, peak | 173 cm (5-8) | 183 cm (72 in) | model setting | [Inquirer, 2010](https://www.inquirer.com/philly/sports/boxing/20100501_Philadelphia_trainer_Richardson_shaped_boxer_Mosley.html) |
| Pacquiao, peak | **169 cm** (5-6 1/2), was 166 | 170 cm (67 in) | model setting | [Philippine Star, 2010](https://www.philstar.com/sports/2010/07/31/598065/manny-wary-margarito) |
| Judah 2006 | 171 cm | 183 cm | **open** | [WBA profile](https://www.wbaboxing.com/wba-boxer-profile?id=2528) |
| Cotto 2009 | 170 cm (5-7) | 170 cm (67 in) | 145 lb | [Sports Illustrated](https://www.si.com/boxing/2008/07/24/antonio-margarito), [GMA News](https://www.gmanetwork.com/news/sports/content/176987/pacquiao-at-his-heaviest-ever-cotto-lightest-in-two-years/story/) |
| Mosley 2010 | 175 cm (5-9) | 188 cm (74 in) | 147 lb | [Inquirer, 2010](https://www.inquirer.com/philly/sports/boxing/20100501_Philadelphia_trainer_Richardson_shaped_boxer_Mosley.html) |
| Mayweather 2015 | 173 cm (5-8) | 183 cm (72 in) | **146 lb**, was 147 | [CBS](https://www.cbsnews.com/philadelphia/news/tale-of-the-tape-mayweather-vs-pacquiao/), [Fox Sports](https://www.foxsports.com/stories/boxing/floyd-mayweather-manny-pacquiao-hit-mark-at-weigh-in-for-historic-fight) |
| Pacquiao 2015 | **169 cm** (5-6 1/2), was 166 | 170 cm (67 in) | **145 lb**, was 147 | [Boxing Insider](https://www.boxinginsider.com/columns/floyd-mayweather-vs-manny-pacquiao-the-big-fight-by-the-numbers/), [Fox Sports](https://www.foxsports.com/stories/boxing/floyd-mayweather-manny-pacquiao-hit-mark-at-weigh-in-for-historic-fight) |

- These are press tables, not Nevada commission sheets. We did not find a sheet.
- **Pacquiao's height is disputed.** Reports from his peak and the 2015 fight say 5-6 1/2. The CBS table says 5-6, and
  later profiles say 5-5 1/2 (166 cm). The headline is the same either way.
- Judah weighed 145 1/2, according to pages that refuse us. The simulator does not use weight.

## The four held-out opponents

Added later the same day: `de_la_hoya_2007`, `hatton_2007`, `clottey_2010` and `margarito_2010`. They exist only for the
final test. They are not in the film, and none of their held-out fights has been simulated.

| Fighter | Height | Reach | Weight | Source |
| --- | --- | --- | --- | --- |
| De La Hoya 2007 | 179 cm (5-10 1/2) | 185 cm (73 in) | 154 lb | [PhilBoxing, 2008](https://philboxing.com/story-18495); weight from [Nevada's score sheet](https://www.pound4pound.com/Photos/Other/2007/DeLaHoyaMayweatherScorecard1000.jpg) |
| Hatton 2007 | 170 cm (5-7) | 165 cm (65 in) | 145 lb | [Sky Sports, 2007](https://www.skysports.com/boxing/news/2954004/tale-of-the-tape) |
| Clottey 2010 | 173 cm (5-8) | 178 cm (70 in) | 147 lb | [Philippine Star, 2010](https://www.philstar.com/sports/2010/03/10/556269/clottey-durable-nelson-allotey), [GMA News](https://www.gmanetwork.com/news/sports/boxing/186031/pacquiao-clottey-bout-all-set-challenger-makes-weight-limit/story/) |
| Margarito 2010 | 180 cm (5-11) | 185 cm (73 in) | 150 lb | [Philippine Star, 2010](https://www.philstar.com/business/2010/11/08/627688/henry-sy-and-ayala), [CBS](https://www.cbsnews.com/news/manny-pacquiao-beats-antonio-margarito/) |

- **Stance:** all four are orthodox. The PhilBoxing and Philippine Star tables above say so for De La Hoya and Margarito,
  and Wikipedia does for [Hatton](https://en.wikipedia.org/wiki/Ricky_Hatton) and [Clottey](https://en.wikipedia.org/wiki/Joshua_Clottey).
- **De La Hoya's reach is disputed.** [The Las Vegas Sun](https://lasvegassun.com/news/2008/dec/02/historic-feat-provides-target-pacquiao/)
  printed 72 inches in 2008, and a search summary says the Review-Journal did in 2007. That site refuses our reader.
- **Style and traits** are the neutral values frozen in `validation.yaml`, the same for all four.
- **Body-shot share and late fade** are the average man's (0.21 and 0.86). We found no published count for their earlier
  fights. A test keeps all four the same until round-by-round counts replace them. In the held-out test the two headline
  fighters get these values as well, unless round-by-round counts turn up.
- **Punch and knockdown rates** are fitted like everyone else's. The files must match the full fit, so they include the held-out
  fight itself. The held-out test fits them again without it. This matters most for Clottey, who threw only 399 punches that night:

| Punches thrown a round | In the file | In the held-out test |
| --- | ---: | ---: |
| De La Hoya 2007 | 55.4 | 55.4 |
| Hatton 2007 | 52.4 | 55.7 |
| Clottey 2010 | 46.9 | 50.5 |
| Margarito 2010 | 63.7 | 60.0 |

- **Their later fights are hidden too.** The protocol always said earlier fights only, but until Dec 26, 2026 the held-out test
  also used De La Hoya's 2008 and Hatton's 2009 losses to Pacquiao. Hiding them moved neither man's punch rates by more than 1.7
  a round, and no share of punches landed by more than 0.7 points. No verdict existed yet.

## Knockdowns: rates adjusted for opponents, now in the files

The engine reads this number as knockdowns a man scores per 12 rounds **against an average opponent**. The published
averages are not that: all six of Pacquiao's 2014 knockdowns came against Algieri, who had been down twice in his fight
before. So each fight is now split the way the punch rates are: how hard a man hits, and how easily his rival goes down.

| Fighter | Before | Published, raw | **In the file** | 8-in-10 range |
| --- | ---: | ---: | ---: | --- |
| Pacquiao, peak | 1.15 | 1.32 | **1.03** | 0.56 to 1.88 |
| Mayweather, peak | 0.35 | 0.44 | **0.44** | 0.23 to 0.83 |
| Pacquiao 2015 | 0.35 | 3.00 | **0.93** | 0.50 to 1.75 |
| Mayweather 2015 | 0.12 | 0.00 | **0.40** | 0.19 to 0.83 |
| Judah 2006 | 0.65 | 1.35 | **0.58** | 0.30 to 1.13 |
| Cotto 2009 | 0.70 | 1.70 | **0.54** | 0.28 to 1.04 |
| Mosley 2010 | 0.85 | 1.12 | **0.45** | 0.23 to 0.88 |
| Average man | 0.60 | 0.50 | **0.45** | |

**How it was done.** The method was written down before the fit. The code is `engine/adjusted_rates.py`; `make adjusted`
prints the rates, and `make validate` fails if a file differs from them.

- **51 fights, 45 knockdowns.** That is every counted fight, plus four of Pacquiao's added for knockdowns only (below).
- **How strongly to pull the numbers toward average** was chosen by forecasting meetings of men the fit had never seen
  together, as for the punch rates. Held-out bouts were never forecast. Backtest scores were not looked at.
- **The rival matters more than the puncher.** Forecast error (lower is better) is 1.16 if everyone is average, 1.12 with
  only the puncher counted, and 0.88 with both.
- **One value for each man, not one per era.** Separate values for 2015 forecast no better. They would give Pacquiao
  0.96 and 0.91, and Mayweather 0.43 and 0.41, with the same headline.

### What the new rates changed

Chances in 100, from 20,000 fights (40,000 for the headline). Each test fight leaves its own
knockdowns out.

| Fight | Before | With adjusted rates | Result |
| --- | ---: | ---: | --- |
| **Headline: Mayweather, Pacquiao** | **51, 47** | **53, 45** | 8 points apart. The film now says "Mayweather, just. Don't bet on it." |
| Mayweather beats Mosley 2010 | 70.7 | 76.3 | Reaches its mark of 72. No longer a known miss |
| Mayweather beats Judah 2006 | 80.9 | 82.4 | Still a known miss, on how the rounds rise |
| Mayweather beats Pacquiao 2015 | 40.9 | 43.2 | Still a known miss. Stoppages rise from 5% to 17%, and the mark is 16% |
| Pacquiao beats Cotto 2009 | 77.0 | 76.9 | Passes |

- **All three Mayweather test fights get better.** That is not the reason to use the rates. The reason is that the old
  ones have no source.
- **The 2015 stoppage mark is a near thing.** At the standard 3,000 fights it stays under. At 20,000 it does not.
- **No single fight decides it.** Leaving out Algieri, Hatton or Marquez 2012, or pulling harder or softer, keeps
  Mayweather ahead by 6 to 9 points.
- **It is still not certain.** With Pacquiao at the top of his range, or Mayweather at the bottom of his, the gap is 4
  points. Changed one at a time, no value in either range puts Pacquiao ahead.
- **The film keeps its fight, 29,888.** Four lines changed in scenes 9 and 10. Mayweather is "ahead", not "just ahead".
  He has to be two rounds late, not one, before Pacquiao leads. "A coin toss" is gone, and "half the time" is "nearly half".
- **The film's "what if we're wrong?" test is wider.** It used to assume a knockdown rate could be 30% off. The ranges
  above say about 45%, so it now uses that. It barely changes the spread: 25 to 66 for Pacquiao either way.

### Does the engine floor them too often?

Perhaps a little. It has no measured number for how easily a man goes down, only a durability score we gave him.

| Per fight | Engine before | With adjusted rates | Real fights suggest |
| --- | ---: | ---: | --- |
| Pacquiao floors Mayweather | 0.38 | 0.29 | 0.15 (0.05 to 0.48) |
| Mayweather floors Pacquiao | 0.25 | 0.30 | 0.18 (0.07 to 0.45) |

Mayweather went down in none of his 12 fights from 2006 to 2014. Pacquiao went down twice in 14 from 2008 to 2014, both
against Marquez in 2012. The engine is on the high side for both men, but inside the range for both, so nothing here
forces a change.

### The knockdown counts

All 51 are in `data/punch_totals.yaml` and `data/linking_fights.yaml` with their sources. These 24 were the last added:

| Fight | Knockdowns | Source |
| --- | --- | --- |
| Pacquiao-De La Hoya 2008 | none | [Associated Press](https://archives-new.honoluluadvertiser.com/article/2008/Dec/06/br/hawaii81206066.html): in his worst round he "remained upright" |
| Hatton-Urango 2007 | none | [Boxing News](https://boxingnewsonline.net/features/on-this-day-ricky-hatton-edges-juan-urango-in-tougher-than-expected-las-vegas-showdown/), read from three cards of 119-109 |
| Margarito-Cintron 2008 | Margarito 1 | [Honolulu Advertiser](https://archives-new.honoluluadvertiser.com/article/2008/Apr/12/br/hawaii80412043.html) |
| Judah-Rivera 2005 | Judah 3 | [Wikipedia](https://en.wikipedia.org/wiki/Zab_Judah) |
| Judah-Spinks 2005 | Judah 1 | [Wikipedia](https://en.wikipedia.org/wiki/Cory_Spinks_vs._Zab_Judah_II). Judah's own page says 2, which would make him 0.62 |
| Hatton-Castillo 2007 | Hatton 1 | [Wikipedia](https://en.wikipedia.org/wiki/Ricky_Hatton) |
| De La Hoya-Sturm 2004 | none | [Wikipedia](https://en.wikipedia.org/wiki/Oscar_De_La_Hoya_vs._Felix_Sturm), from the cards |
| Pacquiao-Marquez 2008 | Pacquiao 1 | [Wikipedia](https://en.wikipedia.org/wiki/Juan_Manuel_M%C3%A1rquez_vs._Manny_Pacquiao_II) |
| Pacquiao-Mosley 2011 | Pacquiao 1 | [Wikipedia](https://en.wikipedia.org/wiki/Manny_Pacquiao_vs._Shane_Mosley). Mosley's was a push, and the referee apologised for calling it |
| Khan-Maidana 2010 | Khan 1 | [Wikipedia](https://en.wikipedia.org/wiki/Amir_Khan_vs._Marcos_Maidana) |
| Alvarez-Trout 2013 | Alvarez 1 | [Wikipedia](https://en.wikipedia.org/wiki/Canelo_%C3%81lvarez_vs._Austin_Trout) |
| Maidana-Broner 2013 | Maidana 2 | [Wikipedia](https://en.wikipedia.org/wiki/Adrien_Broner_vs._Marcos_Maidana) |
| Algieri-Provodnikov 2014 | Provodnikov 2 | [Wikipedia](https://en.wikipedia.org/wiki/Chris_Algieri) |
| Pacquiao-Bradley 2012, Trout-Cotto 2012, Bradley-Marquez 2013, Alvarez-Mosley 2012, Mosley-Mora 2010, Bradley-Chaves 2014, Maidana-Kotelnik 2009 | none | Wikipedia, from the cards |
| **Added:** Pacquiao-Diaz 2008 | Pacquiao 1 | [Wikipedia](https://en.wikipedia.org/wiki/Manny_Pacquiao_vs._David_D%C3%ADaz) |
| **Added:** Pacquiao-Marquez 2011 | none | [Wikipedia](https://en.wikipedia.org/wiki/Manny_Pacquiao_vs._Juan_Manuel_M%C3%A1rquez_III), from the cards |
| **Added:** Pacquiao-Marquez 2012 | Pacquiao 1, Marquez 2 | [Wikipedia](https://en.wikipedia.org/wiki/Manny_Pacquiao_vs._Juan_Manuel_M%C3%A1rquez_IV) |
| **Added:** Pacquiao-Rios 2013 | none | [Wikipedia](https://en.wikipedia.org/wiki/Manny_Pacquiao_vs._Brandon_R%C3%ADos), from the cards |

- **The four were added after the first fit and before any simulation.** Without them Pacquiao looked as if he never goes
  down, because the fight where Marquez knocked him out was missing. They lower his own rate from 1.07 to 0.89.
- **21 of these 24 rest on Wikipedia.** Its fight totals already feed the punch rates in the same way.
- **"From the cards":** twelve 10-9 rounds add up to 228 points. A knockdown normally makes a 10-8 round and brings the
  card below that. Four fights counted earlier rest on this too. Mayweather-Maidana II adds up to 227, and
  Maidana lost one point for a foul.
- **These rates can never be marked verified from this.** The frozen protocol accepts baselines only from complete
  round-by-round tables.

## Body-shot share

The odds in this section were worked out before the knockdown rates changed. Then, the files gave 47 to 51.

Body punches landed, divided by all punches landed.

### Pacquiao: three fights found

| Fight | Body | All landed | Share | Source |
| --- | ---: | ---: | ---: | --- |
| Clottey 2010 | 108 | 246 | 44% | [Sports Illustrated](https://www.si.com/more-sports/2010/03/14/five-things), which calls it a career high |
| Margarito 2010 | 73 | 474 | 15% | [Iron Fist Boxing](https://ironfistboxing.blogspot.com/2011/02/pacquiao-tears-apart-very-game.html), a blog, by subtraction |
| **Peak, these two** | **181** | **720** | **25%** | **The file says 24%** |
| Bradley 2014 | 22 | 198 | 11% | [Amok](https://amok.com/blog/pacquiao-bradley-2-pacbradley-heres-how-i-see-it-as-it-happens/), a live blog |
| **2015, this one** | **22** | **198** | **11%** | **The file says 20%** |

- **Peak: 24% can stay.** The two fights hold 53% of the punches he landed in that window. Nothing was found for De La
  Hoya, Hatton or Cotto. If those three looked like Margarito, his share would be 21%. The headline moves by about one
  win in 100 between 21% and 25%.
- **2015: 20% is too high.** See the next section.
- **Margarito is worked out, not printed.** The blog gives 401 landed to the head: 117 lefts, 136 rights and 148 down the
  middle, which add up. 474 minus 401 leaves 73. [A second blog](https://mlephil.wordpress.com/2010/11/18/pacquiao-tribute-ii-like-beautiful-music-an-accolade-to-a-people-collectively/)
  has the same 401 but calls them power punches. If so, some jabs also went to the head and the body count is below 73.
- **Bradley adds up.** The blog's head and body counts match the published totals for both men: 176 + 22 = 198, and
  98 + 43 = 141.
- **Not used:** [GMA News](https://www.gmanetwork.com/news/sports/boxing/177025/pacquiao-secures-a-very-merry-christmas-for-pinoys/story/)
  says more than 270 of his punches were "aimed at" Cotto's head. It does not say they landed, and the same paragraph
  misprints how many punches Cotto threw.
- These stay unverified. Two of the three fights rest on blogs, and the frozen protocol accepts only complete
  round-by-round tables.

### Pacquiao in 2015: 15%, now in his file

The window is two fights: Bradley and Algieri, both in 2014. No page we can read, and no search extract, prints a body
count for Algieri. CompuBox's report on a later fight still limits it.

| Fight | Body | All landed | Share | Source |
| --- | ---: | ---: | ---: | --- |
| Bradley, June 2012 | 53 | 253 | 21% | Search extract of [BoxingScene](https://www.boxingscene.com/manny-pacquiao-vs-adrien-broner-compubox-punch-stats--135565) |
| **Bradley, April 2014** | **22** | **198** | **11%** | [Amok](https://amok.com/blog/pacquiao-bradley-2-pacbradley-heres-how-i-see-it-as-it-happens/), a live blog |
| **Algieri, November 2014** | **46 at most** | **229** | **20% at most** | Worked out, below |
| The five fights from Mayweather 2015 to Matthysse 2018 | about 126 | 627 | 20.1% | Search extract of BoxingScene |
| Broner, January 2019 | 47 | 112 | 42% | [GMA News](https://www.gmanetwork.com/news/sports/boxing/682096/look-stats-show-just-how-much-pacquiao-dominated-broner/story/) for the 47 |

- **The cap.** CompuBox said his 47 body shots on Broner were the most since the first Bradley fight (53), ten fights
  earlier. Algieri is one of the nine in between, so he landed 46 or fewer there. The two fights together come to at
  most 68 of 427, or **16%**. The 20% that was in the file would need 63
  against Algieri.
- **The estimate: 15%.** Give Algieri the share from the fights around him (18.6%, from the first, second and fourth
  rows above). That is 43 of 229, and 65 of 427 for the window. If Algieri looked like Bradley 2014, it would be 11%.
- **How sure.** The 47 is on an open page. "Most since the first Bradley fight (53)" is only in search extracts of
  BoxingScene, which refuses our reader. The 22 rests on one blog. Without the blog the cap would be 22%, not 16%.

**What 15% changed.** The rule and the number were written down before the run. The average fighter was recalculated,
from 0.22 to 0.21. Chances in 100, from 20,000 fights (40,000 for the headline):

| Fight | Before | With 15% | Result |
| --- | ---: | ---: | --- |
| Headline: Mayweather, Pacquiao | 50.9, 47.2 | 51.1, 47.0 | Still 51 to 47, still a coin toss |
| Mayweather beats Pacquiao 2015 | 39.0 | 40.9 | Still a known miss |
| Mayweather beats Mosley 2010 | 70.4 | 70.7 | Still a known miss |
| Mayweather beats Judah 2006 | 80.6 | 80.9 | Still a known miss |
| Pacquiao beats Cotto 2009 | 77.0 | 77.0 | Passes |

The film keeps the same fight and the same script. Six spoken numbers moved by one or two, in scenes 6, 8 and 9. In
scene 10, Pacquiao is ahead in 98 of the 200 re-runs, not 100.

### Mayweather: 19.3%, now in both files

| | Share | Seen where |
| --- | ---: | --- |
| CompuBox, his career up to 2018 | 19.3% | Search extracts of World Boxing News and BoxingScene, which printed the same report |
| Mosley 2010 | 8% (17 of 208) | Search extract of BoxingScene. The 208 is confirmed on open pages |
| CompuBox average, all fighters | 23.2% | The same report |
| Our files before | 28% peak, 24% in 2015 | **No source** |

- **It measures the same thing as our files:** body shots landed as a share of all punches landed.
- **It is still not verified.** Four differently worded searches gave the same 19.3%, but both sites refuse our reader. No open
  page prints a body count for any of his 12 fights in our two windows.
- **It is a career figure.** It includes his lighter years and runs past 2013. Mosley is the only fight we have from
  inside the window, and it points lower, not higher.

**What it changed.** The rule was set before the run: 19.3% in both Mayweather files, and the average fighter
recalculated from 0.24 to 0.22. Chances in 100, from 20,000 fights each (40,000 for the
headline):

| Fight | Before | With 19.3% | Result |
| --- | ---: | ---: | --- |
| **Headline: Mayweather, Pacquiao** | **54, 44** | **51, 47** | A 4-point gap. The film needs 5 to call him the favourite, so it says "a coin toss" |
| Mayweather beats Mosley 2010 | 72.5 | 70.4 | **Falls below its mark of 72.** Now a known miss |
| Mayweather beats Judah 2006 | 82.5 | 80.6 | Known miss, as before |
| Mayweather beats Pacquiao 2015 | 40.9 | 39.0 | Known miss, slightly worse |
| Pacquiao beats Cotto 2009 | 76.7 | 77.0 | Passes |

- **All three Mayweather test fights get slightly worse.** That is no reason to keep 28%: choosing an unsourced number
  because it scores better is tuning. It does suggest 28% was covering for something else the model gets wrong about him.
- **The film changed too.** Scenes 7, 8, 9 and 10 were rewritten. The odds are closer, and the film follows a different
  fight.

**Body share on its own**, with nothing else changed:

Pacquiao's and Mayweather's wins in 100, from 20,000 fights each:

| | Mayweather 28% (before) | Mayweather 19.3% (file) |
| --- | ---: | ---: |
| Pacquiao 20% | 42 to 56 | 46 to 52 |
| **Pacquiao 24% (file)** | 43 to 55 | **47 to 51** |
| Pacquiao 25% | 44 to 54 | 47 to 51 |

### Judah, Cotto and Mosley: nothing

## Late fade

The file wants output in rounds 9-12 divided by rounds 1-4. No open page prints that. A
[CompuBox preview from 2011](https://www.philstar.com/other-sections/supplements/2011/05/08/683424/stats-favor-pinoy-if-bout-lasts-route)
and [another from 2010](https://www.foxsports.com/stories/boxing/by-the-numbers-pacquiao-vs-clottey) give enough subtotals for rough versions.
Punches thrown a round:

| Fight | Early | Late | Late / early |
| --- | ---: | ---: | ---: |
| Pacquiao-Cotto 2009 | 68.7 (rounds 1-3) | 69.1 (4 to the end) | 1.01 |
| Pacquiao-Clottey 2010 | 96.7 (1-7) | 110.8 (8-12) | 1.15 |
| Pacquiao-Margarito 2010 | 73.1 (1-3) | 65.0 (10-12) | 0.89 |
| Cotto-Clottey 2009 | 67 (1-6) | 53 to 54 (7-12) | 0.79 to 0.81 |

They suggest Pacquiao's 0.90 is a little low and Cotto's 0.82 is about right. Nothing was found for the other five.

## Searched and refused

BoxRec, CompuBox, BoxingScene, ESPN, World Boxing News, Tapology, Taipei Times, UPI, NJ.com, NESN, Detroit News,
ABC Australia, the Spokesman-Review and RTE all refuse automated reading. No figure here was copied from their pages. The
leads that came from search extracts of them are labelled. One of them, Mayweather's 19.3%, is now in use and marked as
needing a citation. Pacquiao's 53 against
Bradley in 2012, and the 20.1% that followed, feed our 15% estimate for 2015. Mayweather's 17 of 208 against Mosley and
Judah's weight are not used in any file.

Since then the repo owner has allowed BoxRec figures from [12 listed pages](held_out_scorecards.md#how-to-finish), read in the ways set out there.
None has been read yet.
