# Official scorecards for the four held-out fights

Searched Dec 26, 2026. All four fights are now complete and saved.

**Update, later that day:** BoxRec pages the repo owner saved filled in the other three fights. Every round agrees with
what is below. Figures and checks: [boxrec_extract.md](boxrec_extract.md).

| Fight | What we have | Missing |
|---|---|---|
| Mayweather–De La Hoya, May 5, 2007 | The commission's own sheet, all 36 scores | Nothing |
| Pacquiao–Clottey, Mar 13, 2010 | All 36 scores, from BoxRec | Nothing |
| Mayweather–Hatton, Dec 8, 2007 | All 27 scores, from BoxRec | Nothing |
| Pacquiao–Margarito, Nov 13, 2010 | All 36 scores, from BoxRec | Nothing |

## The rule, written before searching

- Only the three official judges count, never a reporter's or a broadcaster's card.
- A card is complete or left out. We do not work out a missing round.
- It must be on a page we opened. A search engine's summary is only a lead. (Added after the search: a BoxRec page
  the repo owner reads by hand counts too. So does one read in the other ways listed under
  [How to finish](#how-to-finish).)
- Each judge's rounds must add up to the total printed on a different page.
- Nothing found here changes the model, and no held-out fight was simulated.

## Mayweather–De La Hoya: complete

Source: [photo of the Nevada commission's sheet](https://www.pound4pound.com/Photos/Other/2007/DeLaHoyaMayweatherScorecard1000.jpg),
on [Pound4Pound's fight-night page](https://www.pound4pound.com/FightReport/2007/TheWorldAwaits.htm).
M is a 10-9 round for Mayweather, D is 10-9 for De La Hoya.

| Judge | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | Mayweather–De La Hoya |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jerry Roth | M | D | D | D | M | M | D | M | D | M | M | M | 115–113 |
| Chuck Giampa | M | D | M | D | M | M | D | M | M | M | M | D | 116–112 |
| Tom Kaczmarek | M | D | D | D | M | M | D | D | M | D | M | D | 113–115 |

Checks:

- Every column adds up to the running totals written on the sheet.
- The finals match [the Philippine Star](https://www.philstar.com/sports/2007/05/08/397540/no-clear-winner).
- [Boxing News](https://boxingnewsonline.net/news/on-this-day-floyd-mayweather-retired-after-an-unfulfilling-win-against-oscar-de-la-hoya/)
  names the seven rounds all three judges agreed on, and says only Roth gave Mayweather the 12th. Both match.
  (It misprints Kaczmarek's total as 115-114.)

Two flaws in the sheet:

- **The photo's left edge is cut off.** It hides half of Roth's round scores for De La Hoya. We read those 12
  from the running totals beside them, which are whole.
- **The corner colours are swapped.** This caused a stir that night. The commission found the scores were
  under the right names, and the totals agree.

## Pacquiao–Clottey: every round described

[The Philippine Star](https://www.philstar.com/headlines/2010/03/15/557830/pacman-pummels-foe) says Duane Ford gave
Pacquiao all 12 rounds. Levi Martinez and Nelson Vazquez gave Clottey the third and Pacquiao the rest. That fits
the totals in [The National](https://www.thenationalnews.com/sport/pacquiao-wins-by-unanimous-decision-1.518418):
120-108, 119-109, 119-109. We did not save it then, because no page we had opened printed the round scores themselves.
BoxRec's page, read later, prints all 36, and they match.

## Mayweather–Hatton: one round short

The fight was stopped in round 10, so nine rounds were scored.

- The cards read 89-81, 89-81 and 88-82. Hatton won one round on two of them and two on the third
  ([Pound4Pound](https://www.pound4pound.com/Year/2007/page3.html)).
- All three judges gave Hatton round 5, and the referee took a point from Hatton in round 6
  ([Boxing News](https://boxingnewsonline.net/news/behind-the-scenes-of-floyd-mayweather-vs-ricky-hatton/)).
- Missing: Hatton's second round on the 88-82 card. Search summaries of BoxRec say it was Paul Smith's card
  and round 3. BoxRec's page, read later, confirms both.

## Pacquiao–Margarito: one round short

- Juergen Langos had it 120-108, Oren Shellenberger 119-109 and Glen Rick Crocker 118-110
  ([GMA News](https://www.gmanetwork.com/news/sports/boxing/205934/pacquiao-batters-bigger-margarito-for-8th-title/story/)).
- Shellenberger and Crocker gave Margarito round 6, and Langos gave it to Pacquiao
  ([the Philippine Star](https://www.philstar.com/sports/2011/01/03/644482/manny-never-complains)).
- Missing: Margarito's second round on Crocker's card. A search summary of BoxRec says round 8. Its page, read later, confirms it.

## How to finish

BoxRec turned our automated reader away (error 403). On Dec 26, 2026 the repo owner decided that figures they read there by hand
may be used. The pages were listed in [read_by_hand.yaml](../../data/read_by_hand.yaml) before any was read.

Later that day, still before any was read, the owner also allowed Gemini one open attempt with its normal web reader, because
BoxRec's `robots.txt` welcomes slow bots on these pages. If the site refuses, nobody works around it: the owner saves the pages in
their own browser, and an AI may read the saved copies.

**Judges' cards.** Copy every round for all three judges, for both men, as printed.

- [Mayweather–Hatton 2007](https://boxrec.com/wiki/index.php/Floyd_Mayweather_Jr._vs._Ricky_Hatton)
- [Pacquiao–Clottey 2010](https://boxrec.com/wiki/index.php/Manny_Pacquiao_vs._Joshua_Clottey)
- [Pacquiao–Margarito 2010](https://boxrec.com/wiki/index.php/Manny_Pacquiao_vs._Antonio_Margarito)

**Punch totals.** Copy landed and thrown for total, jab and power punches, with the labels and percentages. Fight totals only,
not rounds.

| Fight | Whose record it fills |
|---|---|
| [Hatton–Urango 2007](https://boxrec.com/wiki/index.php/Juan_Urango_vs._Ricky_Hatton) | Hatton |
| [Hatton–Castillo 2007](https://boxrec.com/wiki/index.php/Ricky_Hatton_vs._Jose_Luis_Castillo) | Hatton |
| [Margarito–Cintron 2008](<https://boxrec.com/wiki/index.php/Kermit_Cintron_vs._Antonio_Margarito_(2nd_meeting)>) | Margarito |
| [Mosley–Margarito 2009](https://boxrec.com/wiki/index.php/Antonio_Margarito_vs._Shane_Mosley) | Margarito, Mosley |
| [Mosley–Mayorga 2008](https://boxrec.com/wiki/index.php/Shane_Mosley_vs._Ricardo_Mayorga) | Mosley |
| [Cotto–Jennings 2009](https://boxrec.com/wiki/index.php/Miguel_Angel_Cotto_vs._Michael_Jennings) | Cotto |
| [Judah–Spinks 2005](<https://boxrec.com/wiki/index.php/Cory_Spinks_vs._Zab_Judah_(2nd_meeting)>) | Judah |
| [Judah–Rivera 2005](https://boxrec.com/wiki/index.php/Zab_Judah_vs._Cosme_Rivera) | Judah |
| [Judah–Baldomir 2006](https://boxrec.com/wiki/index.php/Zab_Judah_vs._Carlos_Manuel_Baldomir) | Judah |

The held-out test needs only one more fight each for Hatton and Margarito. We take all nine, because reading only the ones that
help would be picking. If a page has no punch table, that is recorded too. Search summaries had already shown us unconfirmed
totals for five of the nine. No simulation has used them.

**Checks before anything is saved**

- Each judge's rounds must add up to the totals above. If BoxRec disagrees with anything above, save neither.
- Jabs plus power punches must equal the total, and the printed percentages must match.
- Two fights can be checked against counts already in print. [The AP](https://archives-new.honoluluadvertiser.com/article/2009/Jan/24/br/hawaii90124054.html)
  has Mosley landing 178 to Margarito's 108, 118 to 78 in power punches. Our file has Margarito landing 207 power punches
  to Cintron's 89.

**What it will change.** The three cards change no simulated number. The nine totals do: every man's rates are fitted together, so
the headline and the film may move. Both have to be worked out again, whichever way they go.

If BoxRec falls short, the other route for the cards is a records request to the Nevada Athletic Commission (Hatton) or the
Texas Department of Licensing and Regulation (both 2010 fights). Nevada's website now lists results from 2024 on only.
**The final test has now been run, once, and the model failed:** [every mark](final_test.md). Don't change the model to do better on these
four fights.
