"""The web page and YouTube text say only what the project can back up."""

from __future__ import annotations

import json
import re
from itertools import pairwise

import pytest
import yaml

from engine.launch import FINAL_TEST, WORDS, build, captions, chapters
from engine.loader import REPO_ROOT, load_repo_dataset

SOURCE = REPO_ROOT / "matchups" / "pacquiao-mayweather" / "launch"
DATES = {"1", "100", "13", "2006", "2008", "2010", "2013", "2015"}
FACTS = json.loads((REPO_ROOT / "artifacts" / "story.json").read_text(encoding="utf-8"))["facts"]


@pytest.fixture(scope="module")
def dataset():
    return load_repo_dataset()


@pytest.fixture(scope="module")
def built():
    return build()


def words(text: str) -> str:
    """What a reader sees: no code, styles, drawings, tags or web addresses."""
    text = re.sub(r"<(style|script|svg)\b.*?</\1>", " ", text, flags=re.DOTALL)
    return " ".join(re.sub(r"<[^>]+>|https?://\S+", " ", text).split())


def test_the_committed_files_are_the_ones_we_would_write_now(built):
    for name, text in built.items():
        assert (REPO_ROOT / name).read_text(encoding="utf-8") == text, f"{name} is stale: run make launch"


@pytest.mark.parametrize("name", ["page.html", "youtube.md", "launch.yaml"])
def test_no_simulated_number_is_typed_by_hand(name):
    text = (SOURCE / name).read_text(encoding="utf-8")
    if name == "launch.yaml":
        settings = yaml.safe_load(text)
        text = f"{settings['title']} {settings['hook']}".replace("5 Years", "")  # 2010 to 2015
    if name == "youtube.md":
        text = text.split("## Settings")[0]
    text = words(re.sub(r"\$\{?\w+\}?", " ", text)).replace("CC BY 4.0", "")
    assert set(re.findall(r"\d+(?:\.\d+)?", text)) <= DATES


def test_nothing_was_left_unfilled(built):
    for name, text in built.items():
        assert not re.search(r"\$\{?[a-z_]+|\{[a-z_]+\}", text.split("<script>")[0]), name


def test_chapters_follow_the_film(dataset):
    lines = chapters(dataset.film3d_scenes).splitlines()
    assert lines[0].startswith("0:00 ")
    assert [line.split(" ", 1)[1] for line in lines] == [scene.title for scene in dataset.film3d_scenes]
    # YouTube wants at least three, in order, ten seconds or longer.
    assert len(lines) >= 3 and all(scene.duration_sec >= 10 for scene in dataset.film3d_scenes)
    at = [int(m) * 60 + int(s) for m, s in (line.split(" ")[0].split(":") for line in lines)]
    lengths = [scene.duration_sec for scene in dataset.film3d_scenes]
    assert at == [int(sum(lengths[:i])) for i in range(len(lengths))]
    assert "\n".join(lines) in build()["docs/launch/youtube.md"]  # the 3D film is the one we release


def test_captions_hold_every_line_once_and_never_overlap(dataset):
    scenes = [scene.with_facts(FACTS) for scene in dataset.film3d_scenes]
    blocks = [block.split("\n") for block in captions(scenes).strip().split("\n\n")]
    assert [b[2] for b in blocks] == [line.text for s in scenes for beat in s.beats for line in beat.lines]
    assert [int(b[0]) for b in blocks] == list(range(1, len(blocks) + 1))

    def seconds(stamp: str) -> float:
        h, m, s = stamp.replace(",", ".").split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)

    times = [tuple(map(seconds, b[1].split(" --> "))) for b in blocks]
    assert all(start < end for start, end in times)
    assert all(end <= following + 1e-6 for (_, end), (following, _) in pairwise(times))
    before_last = sum(scene.duration_sec for scene in scenes[:-1])
    assert before_last < times[-1][0] < times[-1][1] <= before_last + scenes[-1].duration_sec


def test_the_odds_never_appear_without_the_range(built):
    odds = f"wins {FACTS['b_win_fight']} fights in 100, and Pacquiao {FACTS['a_win_fight']}"
    reach = f"between {FACTS['a_win_low']} and {FACTS['a_win_high']} in 100, eight times in ten"
    page = words(built["site/index.html"])
    assert odds in page and reach in page[page.index(odds) :][:300]
    # The description is what people quote, so it carries no odds at all.
    description = built["docs/launch/youtube.md"].split("## Settings")[0]
    assert not re.search(r"\d+ (?:fights |times )?in (?:a hundred|100)", description)


def test_the_odds_add_up_to_every_fight(built):
    """54 and 44 leave some over, and a reader who adds them up should be told what they are."""
    left = 100 - FACTS["a_win_fight"] - FACTS["b_win_fight"]
    assert f"The other {WORDS[left]} are draws." in words(built["site/index.html"])


def test_the_second_answer_is_ours_and_never_alone(built):
    """If it was in his head: marked as opinion each time, with the first answer and the other side beside it."""
    page = words(built["site/index.html"])
    second = f"Pacquiao wins {FACTS['a_win_in_his_head']} in 100, and Mayweather {FACTS['b_win_in_his_head']}"
    section = built["site/index.html"].split('<section id="in-his-head">')[1].split("</section>")[0]
    told = words(section)
    assert second in told and page.count(second) == 1
    assert told.index("Our opinion, not a finding") < told.index("We think") < told.index(second)
    assert "Nobody can measure that" in told and "There is another side to it" in told
    assert f"The drama is left out {FACTS['a_win_fight']} {FACTS['b_win_fight']}" in told
    # At the top of the page both answers sit side by side, and only the second is an opinion.
    top = words(built["site/index.html"].split('<div class="ledger">')[1].split('<div id="film"')[0])
    first = f"Mayweather {FACTS['b_win_fight']} &middot; Pacquiao {FACTS['a_win_fight']}"
    other = f"Pacquiao {FACTS['a_win_in_his_head']} &middot; Mayweather {FACTS['b_win_in_his_head']}"
    assert top.index(first) < top.index(f"between {FACTS['a_win_low']} and {FACTS['a_win_high']}") < top.index(other)
    assert top.index(other) < top.index("Our opinion")
    assert "our own opinion, clearly labelled" in words(built["docs/launch/youtube.md"])


def test_the_description_is_as_honest_as_the_film(built):
    """It says the model failed right where it says the model picked every winner, and what an AI made."""
    ran = json.loads((REPO_ROOT / "artifacts" / "final_test.json").read_text(encoding="utf-8"))
    video = words(built["docs/launch/youtube.md"].split("## Description")[1].split("## Settings")[0])
    if "It picked every winner" in video:
        assert ran["metrics"]["winner_calls"] == len(ran["bouts"])
        assert "It picked every winner, and it still failed." in video and ran["status"] == "FAIL"
    assert "The voice and the sound effects are AI-made" in video and "In our model" in video


def test_the_drama_is_left_out_on_purpose_everywhere(built):
    """Said early in every text a stranger reads, and nobody is called a coward in any of them."""
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8").split("### Start here")[0]
    page = words(built["site/index.html"].split("<body>")[1])
    video = words(built["docs/launch/youtube.md"].split("## Description")[1])
    for text in (readme, page[:1200], video[:600]):
        assert "argument out, on purpose" in text and "best teams, under the same rules" in text
    for text in (readme, page, video):
        assert not re.search(r"\b(ducked|ducking|dodged|scared|afraid|coward\w*|proves|proven)\b", text.lower())


def test_the_numbers_typed_in_the_documents_are_current():
    """README.md and METHODOLOGY.md are written by hand, so nothing else would notice."""
    head = json.loads((REPO_ROOT / "artifacts" / "story.json").read_text(encoding="utf-8"))["in_his_head"]
    readme, method = ((REPO_ROOT / name).read_text(encoding="utf-8") for name in ("README.md", "METHODOLOGY.md"))
    assert f"Mayweather wins {FACTS['b_win_fight']} fights in 100 and Pacquiao {FACTS['a_win_fight']}" in readme
    assert readme.count(f"{FACTS['a_win_low']} to {FACTS['a_win_high']} in 100") == 2
    assert f"Pacquiao wins {FACTS['a_win_in_his_head']} in 100 to his {FACTS['b_win_in_his_head']}" in readme
    second = f"{FACTS['a_win_in_his_head']} – {FACTS['b_win_in_his_head']}"
    assert f"| {FACTS['a_win_fight']} – {FACTS['b_win_fight']} | {second} |" in method
    for row in ("a_little_off_of_100", "one_in_ten_of_100", "if_it_was_a_instead_of_100"):
        assert f"| {head[row]['a_win']} | {head[row]['b_win']} |" in method, row
    slip = head["b_lands_of_100"]
    assert f"{head['b_throws_less_pct']:.0f}% fewer punches, and {slip['here']:.0f} in 100 landing instead of {slip['usual']:.0f}" in method


def test_we_never_claim_what_our_own_work_contradicts(built):
    for name, text in built.items():
        plain = words(text).lower()
        for claim in (
            r"peaks? never (?:overlap|met|cross)",  # they did, from 2008 to 2010
            r"\bsettles? (?:it|the|this)\b",
            r"\bwould most likely\b|\bdefinitive\b|\bproves? (?:that|who)\b",
            r"\bthe first (?:to|time anyone|ever)\b",
        ):
            assert not re.search(claim, plain), (name, claim)


def test_the_words_still_match_the_results(dataset, built):
    """Sentences with no number in them, which would otherwise outlive the result they describe."""
    page = words(built["site/index.html"])
    story = json.loads((REPO_ROOT / "artifacts" / "story.json").read_text(encoding="utf-8"))
    if "Mayweather has a slight edge" in page:
        assert 0 < FACTS["b_win_fight"] - FACTS["a_win_fight"] <= 15 and FACTS["a_win_high"] > 50
    if "Our model leans to Pacquiao." in page:
        missed = [b for b in dataset.backtests.bouts if "winner" in b.missed_marks]
        assert [b.year for b in missed] == [2015]
        assert missed[0].expectations.expected_winner == "fighter_b"
    assert ("in round four" in page) == (story["scare"]["round"] == 4)
    late = {r["rounds"]: r["a_win"] - r["b_win"] for r in story["solving"]["by_rounds_late"]}
    assert late[0] < 0 < late[max(late)]


def test_the_page_tracks_nobody(built):
    page = built["site/index.html"]
    before_play = page.split("<script>")[0]
    assert not re.search(r"<(?:script|iframe|link rel=\"(?:stylesheet|preconnect))[^>]*https?:", before_play)
    assert not re.search(r"(?:src|url\()\s*=?\s*[\"']?https?:", before_play)
    assert re.findall(r"https://[^/\"']+", page.split("<script>")[1]) == ["https://www.youtube-nocookie.com"]


def test_the_final_test_is_reported_pass_or_fail(built):
    result = yaml.safe_load((SOURCE / "launch.yaml").read_text(encoding="utf-8"))["final_test"]
    assert FINAL_TEST[result] in words(built["site/index.html"])
    assert len(set(FINAL_TEST.values())) == 3


def test_the_final_test_result_is_the_one_we_got(built):
    """artifacts/final_test.json is the saved output of the one run. Every text has to agree with it."""
    ran = json.loads((REPO_ROOT / "artifacts" / "final_test.json").read_text(encoding="utf-8"))
    launch = yaml.safe_load((SOURCE / "launch.yaml").read_text(encoding="utf-8"))
    assert launch["final_test"] == ran["status"] == "FAIL"
    assert (len(ran["failures"]), ran["metrics"]["winner_calls"], len(ran["bouts"])) == (3, 4, 4)
    page, readme, report = words(built["site/index.html"]), *(
        (REPO_ROOT / name).read_text(encoding="utf-8") for name in ("README.md", "docs/reviews/final_test.md")
    )
    assert "met three of its six marks" in page and "no better than leaving them out" in page
    assert "**The model failed its final test.**" in readme and "It met three." in readme
    seen = ran["metrics"]
    for value in (seen["mean_round_brier"], seen["levers_off_round_brier"], seen["worst_bout_round_brier"]):
        assert f"{value:.3f}" in report
    for value in (seen["median_thrown_rel_error"], seen["median_connect_rel_error"]):
        assert f"{100 * value:.1f}%" in report
    for bout in ran["bouts"]:
        assert f"| {100 * bout['actual_result_prob']:.0f} in 100 | {bout['round_brier']:.3f} |" in report


def test_youtube_limits(built):
    text = built["docs/launch/youtube.md"]
    title = text.split("## Title\n\n")[1].split("\n")[0]
    description = text.split("## Description\n\n")[1].split("\n## Settings")[0]
    assert len(title) <= 100 and len(description) <= 5000
    assert not re.search(r"[<>]", title + description)  # YouTube rejects these


def test_the_film_and_the_page_give_the_same_address(dataset, built):
    settings = yaml.safe_load((SOURCE / "launch.yaml").read_text(encoding="utf-8"))
    shown = {scene.page_address for scene in dataset.film3d_scenes if scene.page_address}
    assert shown == {settings["page_url"].removeprefix("https://").rstrip("/")}
    assert f'<link rel="canonical" href="{settings["page_url"]}">' in built["site/index.html"]
    assert settings["page_url"] in built["docs/launch/youtube.md"]


def test_the_readme_links_to_the_film_and_the_page_we_have_now():
    settings = yaml.safe_load((SOURCE / "launch.yaml").read_text(encoding="utf-8"))
    top = (REPO_ROOT / "README.md").read_text(encoding="utf-8").split("### Start here")[0]
    assert f"https://youtu.be/{settings['video_id']})" in top
    assert f"({settings['page_url']})" in top


def test_nothing_public_carries_a_personal_detail(built):
    """The project is published as Fourdge: no home folder, and no personal email address."""
    assert json.loads((REPO_ROOT / "firebase.json").read_text(encoding="utf-8"))["hosting"]["public"] == "site"
    for path in (REPO_ROOT / "site").rglob("*"):
        if path.is_file():
            raw = path.read_bytes().lower()
            assert b"/users/" not in raw and b"gmail.com" not in raw, path.name
    for name, text in built.items():
        assert not re.search(r"/users/|[\w.+-]+@(?:gmail|icloud|outlook|hotmail)\.", text.lower()), name


def test_a_visit_to_the_page_stays_light(built):
    """The free hosting plan switches the site off when it runs out of data for the day or month."""
    page, site = built["site/index.html"], REPO_ROOT / "site"
    fonts = (site / "fonts" / "fonts.css").read_text(encoding="utf-8")
    loaded = [site / "fonts" / name for name in re.findall(r"url\('([^']+)'\)", fonts)]
    loaded += [site / name for name in re.findall(r'<(?:img|script)[^>]+src="([^"]+)"', page)]
    loaded += [site / name for name in re.findall(r'<link rel="(?:stylesheet|icon)"[^>]+href="([^"]+)"', page)]
    assert {p.name for p in loaded} >= {"preview.avif", "eyes.avif", "corner.avif", "twice.avif", "newsreader.woff2", "fonts.css"}
    assert {p.name for p in (site / "fonts").glob("*.woff2")} == {p.name for p in loaded if p.suffix == ".woff2"}
    assert len(page.encode()) + sum(p.stat().st_size for p in loaded) < 300_000


def test_what_an_ai_made_is_owned_up_to(built):
    """The cover is a still from our own 3D figures. If it ever goes back to the AI-made plate, both texts have to say so again."""
    cover = (REPO_ROOT / "video/src/compositions/Thumbnail.tsx").read_text(encoding="utf-8")
    for name in ("site/index.html", "docs/launch/youtube.md"):
        assert re.search(r"voice and (?:the )?sound effects are AI-made", words(built[name])), name
        assert ("made with an AI image tool" in words(built[name])) == ("scare_impact_plate" in cover), name


def test_every_reader_is_asked_to_correct_us(built):
    """A suggestion, a challenge or a correction, through a form that needs no code and really exists."""
    form = REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "tell-us.yml"
    fields = {part.get("id"): part for part in yaml.safe_load(form.read_text(encoding="utf-8"))["body"]}
    assert not fields["source"]["validations"]["required"]
    for name, times in (("site/index.html", 2), ("docs/launch/youtube.md", 1)):
        text = words(built[name]).lower()
        assert built[name].count(f"/issues/new?template={form.name}") == times, name
        assert all(word in text for word in ("suggestion", "challenge", "correction", "github")), name


def test_the_page_credits_the_music(built):
    credits = re.findall(r"^'.+ by .+", built["docs/launch/youtube.md"], flags=re.MULTILINE)
    assert credits and all(line in built["site/index.html"] for line in credits)
