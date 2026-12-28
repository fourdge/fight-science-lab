"""The film may only say what the simulation says."""

from __future__ import annotations

import json
import re
from itertools import pairwise

import numpy as np
import pytest

from engine.adjusted_rates import adjusted_rates
from engine.loader import REPO_ROOT, load_repo_dataset
from engine.simulate import matchup_norms
from engine.stoppages import SETTINGS
from engine.story import (
    GUARD_NUMBERS,
    HANDS_HIGH,
    HANDS_LOW,
    LATE_ROUNDS,
    SCARE_ROUND,
    STORY_BOUTS,
    TWIN_BATCHES,
    TYPICAL_BAD_NIGHT,
    Drawn,
    _b_never_learns,
    _bad_night,
    _guard_all_night,
    _in_a_hundred,
    _in_his_head,
    _nudged,
    _ordinary_stance,
    _plans,
    _solve_later,
    _trace,
    scene_facts,
)


@pytest.fixture(scope="module")
def dataset():
    return load_repo_dataset(REPO_ROOT)


@pytest.fixture(scope="module")
def story():
    return json.loads((REPO_ROOT / "artifacts" / "story.json").read_text(encoding="utf-8"))


def test_simulated_lines_never_contain_a_typed_number(dataset, story) -> None:
    facts = scene_facts(story)
    for scene in dataset.film3d_scenes:
        for beat in scene.beats:
            for line in beat.lines:
                if beat.shows == "simulated" or "{" in line.text:
                    assert not re.search(r"\d", re.sub(r"\{\w+\}", "", line.text)), line.text
        filled = scene.with_facts(facts).beats
        assert "{" not in " ".join([ln.text for b in filled for ln in b.lines] + [b.note or "" for b in filled])
        if any("{" in ln.text for beat in scene.beats for ln in beat.lines):
            with pytest.raises(KeyError):
                scene.with_facts({})


def test_whole_fights_out_of_a_hundred_add_up() -> None:
    split = _in_a_hundred(
        {
            "a_win_pct": 71.6,
            "a_decision_pct": 52.3,
            "a_stoppage_pct": 19.3,
            "draw_pct": 6.5,
            "b_win_pct": 22.0,
        }
    )
    assert split["a_win"] + split["draw"] + split["b_win"] == 100
    assert split["a_win"] == split["a_decision"] + split["a_stoppage"] == 72


def test_being_late_is_the_same_fight_with_the_learning_held_back(dataset) -> None:
    """Same luck, one thing different: round one is untouched, and late by nothing changes nothing."""
    _, fights = _trace(dataset, num_bouts=3_000)
    late = _solve_later(dataset, num_bouts=3_000)
    for key in ("took", "landed", "scores", "hurt_b", "down_a"):
        assert np.array_equal(fights[key][0], late[key][0])
    assert not np.array_equal(fights["took"][1], late["took"][1])
    # He is behind by exactly LATE_ROUNDS: starting that late for ever is never learning at all.
    never = _trace(dataset, num_bouts=3_000, stuck_b=(2, 12))[1]
    until = LATE_ROUNDS + 1  # the first round in which he has anything to go on
    assert np.array_equal(late["took"][:until], never["took"][:until])
    assert not np.array_equal(late["took"][until], never["took"][until])
    same = _solve_later(dataset, 0, num_bouts=3_000)
    assert np.array_equal(fights["scores"], same["scores"])


def test_he_holds_the_mixed_guard_from_the_first_bell(dataset, story) -> None:
    """The film never says he changes guard, so the model must not let him."""
    _, fights = _trace(dataset, num_bouts=2_000)
    assert not fights["switched"].any()
    low, high = (_trace(_guard_all_night(dataset, m), num_bouts=2_000)[1] for m in (HANDS_LOW, HANDS_HIGH))
    assert (high["winner"] == -1).mean() > (fights["winner"] == -1).mean() > (low["winner"] == -1).mean()
    guard = story["guard"]
    assert guard["low_all_night_of_100"]["a_win"] > guard["low_all_night_of_100"]["b_win"]
    assert guard["high_all_night_of_100"]["b_win"] > story["reading"]["usual_of_100"]["b_win"]


def test_the_scare_is_cause_and_effect(dataset, story) -> None:
    """scenes3d/the_scare.yaml: the same fights with and without one ordinary shot, never two kinds of fight."""
    scare, facts = story["scare"], story["facts"]
    hurt, spared, lasts = (scare[k] for k in ("if_hurt", "if_not", "if_he_lasts_of_100"))
    assert hurt["fights"] == spared["fights"]  # every fight that gets there, both times
    assert facts["a_win_hurt"] - facts["a_win_unhurt"] >= 5
    # "The extra wins are all stoppages. With the judges, he does no better than before."
    gain = hurt["a_win_pct"] - spared["a_win_pct"]
    assert hurt["a_stoppage_pct"] - spared["a_stoppage_pct"] >= 0.9 * gain
    assert hurt["a_decision_pct"] <= spared["a_decision_pct"] + 0.5
    # "So if Mayweather makes it to the bell, it's still a close fight."
    assert abs(lasts["a_win"] - lasts["b_win"]) <= 3
    # The mistake this replaced: fights where it happened to land were better nights to begin with.
    run = {"num_bouts": 20_000, "norms": matchup_norms(dataset, dataset.fighter_a, dataset.fighter_b)}
    _, fights = _trace(dataset, **run)
    r = SCARE_ROUND - 1
    landed, there = fights["hurt_b"][r], fights["active"][r]
    won = fights["winner"] == 1
    by_chance = 100 * (won[there & landed].mean() - won[there & ~landed].mean())
    assert by_chance > gain + 5
    held = story["how_sure"]["holds_in_pct_of_worlds"]
    assert held["hurting_b_in_round_four_helps_a"] >= 95 and held["most_of_that_is_stoppages"] >= 80


def test_every_judge_agrees_with_the_rounds_on_screen(story) -> None:
    """scenes3d/two_endings.yaml says who is ahead after nine and who wins. No card may say otherwise."""
    on_time, late = story["twins"]["on_time"], story["twins"]["late"]
    assert all(a > b for a, b in on_time["cards_after_nine"] + late["cards_after_nine"])
    assert all(a <= b for a, b in on_time["cards_a_b"]) and sum(a < b for a, b in on_time["cards_a_b"]) >= 2
    assert all(a >= b for a, b in late["cards_a_b"]) and sum(a > b for a, b in late["cards_a_b"]) >= 2
    # "So we simulated it 40 million times. This is one of them."
    assert story["twins"]["fights_searched"] == TWIN_BATCHES * STORY_BOUTS == 40_000_000
    assert story["facts"]["fights"] == "40 million"
    assert 1 <= on_time["fight_number"] <= story["twins"]["fights_searched"]


def test_two_endings_only_says_what_is_true_of_its_fight(story) -> None:
    """Every claim in scenes3d/two_endings.yaml that is words rather than a filled number."""
    on_time, late = story["twins"]["on_time"], story["twins"]["late"]
    won = [r["won_by"] for r in on_time["rounds"]]
    won_late = [r["won_by"] for r in late["rounds"]]
    assert on_time["fight_number"] == late["fight_number"]
    assert (won[:9].count("a"), won[:9].count("b")) == (5, 4)  # "To win, Mayweather needs all three."
    assert won[9:] == won_late[9:] == ["b"] * 3  # "Mayweather wins round ten, both times."
    assert (on_time["winner"], late["winner"]) == ("b", "a")
    assert on_time["rounds"][0] == late["rounds"][0]
    assert all(f["rounds"][SCARE_ROUND - 1]["b_hurt"] for f in (on_time, late))
    changed = [i + 1 for i in range(12) if won[i] != won_late[i]]
    assert changed == [5, 6]  # "Only these two rounds are different", and the scene looks at round five
    assert story["facts"]["rounds_changed"] == "two"
    assert not any(r[k] for f in (on_time, late) for r in f["rounds"] for k in ("a_down", "b_down"))
    # "He reads him no better than he did in round one."
    assert 5 - LATE_ROUNDS == 1
    assert late["rounds"][4]["a_landed"] > on_time["rounds"][4]["a_landed"]
    # "He works Pacquiao out both times."
    takes_over = [max(i for i in range(12) if w[i] != "b") + 2 for w in (won, won_late)]
    assert takes_over == [9, 9]


def test_how_long_pacquiao_needs(story) -> None:
    """scenes3d/two_endings.yaml: what each round of being late is worth, and when it flips."""
    solving, facts = story["solving"], story["facts"]
    curve = solving["by_rounds_late"]
    assert [s["rounds"] for s in curve] == list(range(len(curve)))
    assert curve[0]["b_win"] > curve[0]["a_win"]  # "On time, Mayweather is ahead."
    # "Two rounds late, it's level. Three, and it's Pacquiao."
    level, flips = solving["a_draws_level_at"], solving["a_is_favourite_from"]
    assert flips == level + 1 and abs(curve[level]["a_win"] - curve[level]["b_win"]) <= 1
    assert curve[flips]["a_win"] >= curve[flips]["b_win"] + 3
    assert facts["each_round_late"] == "two or three"
    assert {round(gain) for gain in solving["a_gains_each_round"]} == {2, 3}
    assert solving["his_wins_run_late_of_100"]["b_win"] == facts["wins_kept"] < 90


def test_the_mirror_changes_only_the_way_he_stands(dataset, story) -> None:
    """The what-if behind scene 3. The film shows a real study in its place, and may not say "head start"."""
    turned = _ordinary_stance(dataset)
    assert turned.fighter_a.stance == dataset.fighter_b.stance != dataset.fighter_a.stance
    turned.fighter_a.stance = dataset.fighter_a.stance
    assert turned.fighter_a == dataset.fighter_a and turned.fighter_b == dataset.fighter_b
    mirror = story["mirror"]
    # It rests on how open each man is to the other. Make them equally open and it is gone.
    even = mirror["if_a_is_as_open_as_b"]
    assert even["a_win"] - even["if_ordinary"] <= 2
    spoken = " ".join(ln.text for s in dataset.film3d_scenes for b in s.beats for ln in b.lines)
    assert "head start" not in spoken
    # "What matters more is how fast Mayweather reads him."
    reading = story["reading"]
    usual = reading["usual_of_100"]["a_win"]
    stance = usual - mirror["fight_if_ordinary_of_100"]["a_win"]
    assert reading["b_never_learns_of_100"]["a_win"] - usual >= stance + 5


def test_scene_three_says_what_the_study_says(dataset) -> None:
    """scenes3d/the_mirror.yaml: Richardson and Gilman (2019), 52.4% of random pairs of 10,445 men."""
    scene = next(s for s in dataset.film3d_scenes if s.scene_id == "the_mirror")
    beat = next(b for b in scene.beats if b.shows == "real_study")
    said = " ".join(ln.text for ln in beat.lines)
    assert (scene.study.boxers, scene.study.southpaw_better_pct) == (10_445, 52.4)
    assert "more than ten thousand boxers" in said
    assert f"{round(scene.study.southpaw_better_pct)} times in a hundred" in said


def test_he_is_read_round_by_round(dataset, story) -> None:
    """scenes3d/no_time_to_think.yaml: the rounds slip away, and it is the learning that does it."""
    first, second, third = (r["a_win"] for r in story["reading"]["rounds_of_100"])
    assert first > second > third
    usual, unread = (story["reading"][k]["a_win"] for k in ("usual_of_100", "b_never_learns_of_100"))
    assert unread - usual >= 15  # the film gives both numbers, and never says how big the gap is
    run = {"num_bouts": 3_000, "norms": matchup_norms(dataset, dataset.fighter_a, dataset.fighter_b)}
    _, fights = _trace(dataset, **run)
    _, never = _trace(_b_never_learns(dataset), **run)
    assert np.array_equal(fights["took"][0], never["took"][0])  # nothing to learn from yet
    assert never["took"][2].mean() > fights["took"][2].mean()


def test_every_corner_plan_starts_from_the_same_fight(dataset, story) -> None:
    """scenes3d/sixty_seconds.yaml: only what he does next differs, and the third answer does best."""
    run = {"num_bouts": 3_000, "norms": matchup_norms(dataset, dataset.fighter_a, dataset.fighter_b)}
    fights = {name: _trace(world, **run)[1] for name, world in _plans(dataset).items()}
    for plan in ("hold", "fight_back"):
        for key in ("took", "landed", "hurt_b", "zones"):
            same, other = fights["hands_high"][key], fights[plan][key]
            assert np.array_equal(same[:SCARE_ROUND], other[:SCARE_ROUND])
        assert not np.array_equal(fights[plan]["took"], fights["hands_high"]["took"])
    plans = story["corner"]["plans"]
    assert plans["hold"]["clinch_pct"] > plans["hands_high"]["clinch_pct"] + 5
    assert plans["fight_back"]["close_range_pct"] > plans["hands_high"]["close_range_pct"] + 5
    for size in [{"b_win": {k: v["of_100"]["b_win"] for k, v in plans.items()}}] + story["corner"][
        "if_our_guess_is_off"
    ]:
        assert size["b_win"]["hands_high"] > max(size["b_win"]["hold"], size["b_win"]["fight_back"])


def test_we_got_it_wrong_only_says_what_the_tape_and_the_fight_say(dataset, story) -> None:
    """scenes3d/we_got_it_wrong.yaml: the answer scene 6 held back, our count, and rounds four and five."""
    scene = next(s for s in dataset.film3d_scenes if s.scene_id == "we_got_it_wrong")
    plans, tape, guard = story["corner"]["plans"], story["tape"], story["guard"]
    best = plans["hands_high"]["of_100"]
    assert best["b_win"] == max(p["of_100"]["b_win"] for p in plans.values())  # "best of the three"
    assert best["b_win"] >= best["a_win"] + 5  # it puts him back in front
    assert all(abs(p["of_100"]["b_win"] - 50) <= 4 for k, p in plans.items() if k != "hands_high")
    assert scene.tape.expected_from_round == 5  # "Hands low for four rounds. Then up they go."
    assert tape["frames"] == 240 == sum(sum(r.values()) - r["round"] for r in tape["rounds"])
    for count in tape["high_of_100"].values():
        assert count["late"] - count["early"] < 10  # the mark for "wrong", set before the count
    mostly_high = [r["round"] for r in tape["rounds"] if r["high"] > r["middle"] + r["low"]]
    assert mostly_high == [6]  # one round looks like it, and then it is gone
    # The voice has to say how many could not be read, and by whom.
    said = " ".join(ln.text for b in scene.beats for ln in b.lines)
    assert "An AI read his hands. In {tape_unread} of them, it couldn't tell." in said
    assert story["facts"]["tape_unread"] == sum(r["unclear"] for r in tape["rounds"]) == 116
    wins = [guard["high_all_night_of_100"], story["reading"]["usual_of_100"], guard["low_all_night_of_100"]]
    assert [w["a_win"] > w["b_win"] for w in wins] == [False, False, True]  # "It matters."
    fourth, fifth = story["twins"]["on_time"]["rounds"][SCARE_ROUND - 1 : SCARE_ROUND + 1]
    assert (fourth["won_by"], fifth["won_by"]) == ("a", "b")


def test_the_bill_is_what_slows_him(story) -> None:
    """scenes3d/the_bill.yaml: body shots are what slow Mayweather, "but not by much"."""
    fade, bill = story["late_fade"], story["bill"]
    assert bill["b"]["body_shots_here"] > bill["b"]["body_shots_usual"]
    assert bill["b"]["late_drop_usual"] < bill["b"]["late_drop_here"] <= 3
    late_rounds = story["rounds"][8:]
    # "He can afford that": slower or not, he still wins more of the late rounds than he loses.
    assert all(r["b_wins_round_pct"] >= r["a_wins_round_pct"] + 5 for r in late_rounds)
    slowdown = fade["b"]["usual"] - fade["b"]["here"]
    explained = bill["b"]["late_pace_if_usual_body_shots"] - fade["b"]["here"]
    assert explained >= 0.6 * slowdown
    # "Not by much": even if a body shot costs half as much again, under five of his forty-odd punches a round.
    pace = bill["b"]["pace_here"][0]
    for guess in bill["if_our_guess_is_off"]:
        assert guess["b_late_pace"] < fade["b"]["usual"] and (1 - guess["b_late_pace"]) * pace < 5


def test_the_bill_only_says_what_is_true_of_its_fight(dataset, story) -> None:
    rounds = story["twins"]["on_time"]["rounds"]
    won = [r["won_by"] for r in rounds[:9]]
    lead = [won[:r].count("a") - won[:r].count("b") for r in range(1, 10)]
    assert won[6:] == ["a", "a", "b"]  # rounds seven, eight and nine
    assert won[4:6] == ["b", "b"] and lead[5] == 0  # "Mayweather had drawn level."
    assert lead[7] == 2  # "So Mayweather is two rounds behind again."
    assert lead[8] == 1  # "One round between them."
    ninth = {side: round(rounds[8][f"{side}_landed"]) for side in "ab"}
    assert 1 <= ninth["b"] - ninth["a"] <= 3  # it's close, and he lands more


def test_the_opening_only_says_what_is_true_of_its_fight(story) -> None:
    """scenes3d/nine_rounds_gone.yaml, and the four moments it plays backwards."""
    rounds = story["twins"]["on_time"]["rounds"]
    lead = sum({"a": 1, "even": 0, "b": -1}[r["won_by"]] for r in rounds[:9])
    assert abs(lead) == 1  # "One round between them."
    assert rounds[SCARE_ROUND - 1]["b_hurt"]


def test_the_four_reasons_hold_in_nearly_every_rerun(dataset, story) -> None:
    """scenes3d/nine_rounds_gone.yaml: "Pacquiao could win because..." Said flatly, so each must hold in 90%."""
    held = story["how_sure"]["holds_in_pct_of_worlds"]
    for reason in (
        "a_throws_more_than_b",
        "b_learning_costs_a_fights",
        "b_is_harder_to_hit_than_a",
        "b_solving_him_later_helps_a",
    ):
        assert held[reason] >= 90, (reason, held[reason])
    seen, facts = story["measured"], story["facts"]
    for slot, fighter in (("a", dataset.fighter_a), ("b", dataset.fighter_b)):
        rates = fighter.empirical_baselines
        assert seen[slot]["thrown_a_round"] == rates.punches_thrown_per_round.value
        assert seen[slot]["hit_pct"] == rates.opponent_connect_pct.value
    assert facts["a_pace"] - facts["b_pace"] >= 10  # a gap worth a card of its own
    assert facts["b_hit"] < facts["a_hit"]


def test_the_opening_gives_reasons_and_never_odds(dataset) -> None:
    """The odds are scene 10's. Told at the start, they are all anyone would remember."""
    scene = next(s for s in dataset.film3d_scenes if s.scene_id == "nine_rounds_gone")
    named = set(re.findall(r"\{(\w+)\}", " ".join(ln.text for b in scene.beats for ln in b.lines)))
    assert named == {"fights", "a_pace", "b_pace", "b_hit", "each_round_late"}
    reasons = next(b for b in scene.beats if b.beat_id == "four_reasons")
    given = re.findall(r"could (win|lose)\b", " ".join(ln.text for ln in reasons.lines))
    assert given == ["win", "lose", "win", "lose"]  # the same for both men


def test_too_late_only_says_what_the_records_say(dataset) -> None:
    """scenes3d/too_late.yaml: real results, so the words must follow from the listed bouts."""
    scene = next(s for s in dataset.film3d_scenes if s.scene_id == "too_late")
    times, said = scene.timeline, " ".join(ln.text for b in scene.beats for ln in b.lines)
    before = [b for b in times.a.bouts if b.date < times.planned]
    after = [b for b in times.a.bouts if b.date >= times.planned]
    assert after[0].date == times.planned  # on that night, he fought someone else
    assert after[0].opponent != times.a.bouts[-1].opponent
    streak = before[-4:]
    assert "four men in a row" in said
    assert all((b.result, b.how) == ("win", "stoppage") for b in streak)
    assert (before[-5].result, before[-5].how) != ("win", "stoppage")
    two_years_earlier = f"{int(times.planned[:4]) - 2}{times.planned[4:]}"
    assert streak[0].date > two_years_earlier
    assert not any((b.result, b.how) == ("win", "stoppage") for b in after)  # "he stopped nobody"
    assert [b.how for b in after if b.result == "loss"].count("stoppage") == 1  # "once"
    assert all(b.result == "win" for b in times.b.bouts)  # "just kept winning"
    # The argument is named once, left out, and nobody is blamed. The one fact kept has a source.
    argued = [b for b in scene.beats if "blood test" in " ".join(ln.text for ln in b.lines)]
    assert [b.beat_id for b in argued] == ["the_first_date"]
    assert "We're leaving that argument out, on purpose, until the very end." in said
    assert "had never failed a test" in argued[0].note and argued[0].source.status == "verified"


def test_the_first_model_leaves_the_drama_out(dataset, story) -> None:
    """scenes3d/too_late.yaml: "At their best, with their best teams, under the same rules." """
    said = " ".join(ln.text for s in dataset.film3d_scenes for b in s.beats for ln in b.lines)
    assert "At their best, with their best teams, under the same rules." in said
    mode = dataset.parameters.simulation_config.camp_mode
    assert mode == "optimal_alignment"
    for man, camp in ((dataset.fighter_a, dataset.camp_a), (dataset.fighter_b, dataset.camp_b)):
        assert man.tactical_traits.injury_output_multiplier == 1.0
        assert man.era_start_year < 2015  # not the men who met in the end
        best = camp.camp_modes[mode]
        assert (best.readiness_ceiling_mult, best.corner_adaptation_bandwidth, best.outcome_variance_sigma) == (1, 1, 0)


def test_the_second_model_is_a_typical_bad_night_and_nothing_else(dataset, story) -> None:
    """Its size has to come from real nights, and running it must leave the main answer alone."""
    head, constants, man = story["in_his_head"], dataset.stance_matrix.constants, dataset.fighter_b
    # The middle of the worse half: a quarter of all nights are worse still.
    nights = np.random.default_rng(1).standard_normal(400_000)
    assert np.median(nights[nights < 0]) == pytest.approx(-TYPICAL_BAD_NIGHT, abs=0.01)
    # Worked out again from the measured spreads, the way the simulator spreads its own nights.
    lands = man.empirical_baselines.total_connect_pct.value / 100
    slip = _bad_night(man, TYPICAL_BAD_NIGHT, constants)
    assert slip["throws"] == pytest.approx(np.exp(-0.6745 * constants.night_output_sigma), abs=1e-4)
    assert slip["lands"] == pytest.approx(np.exp(-0.6745 * constants.night_accuracy_sigma * (1 - lands)), abs=1e-4)
    assert head["b_throws_less_pct"] == round(100 * (1 - slip["throws"]), 1)
    assert head["b_lands_of_100"]["here"] == pytest.approx(100 * lands * slip["lands"], abs=0.06)

    norms = matchup_norms(dataset, dataset.fighter_a, dataset.fighter_b)
    run = {"norms": norms, "num_bouts": 4_000}
    before = _trace(dataset, **run)[1]
    small = _in_his_head(dataset, **run)
    assert np.array_equal(before["scores"], _trace(dataset, **run)[1]["scores"])
    assert small["of_100"]["a_win"] > _in_a_hundred(
        {k: 100 * float((before["winner"] == w).mean()) for k, w in (("a_win_pct", 1), ("draw_pct", 0), ("b_win_pct", -1))}
        | {"a_decision_pct": 1.0, "a_stoppage_pct": 1.0}
    )["a_win"] + 10
    # The worse his night, the more Slot A wins. The same slip costs the other man about as much.
    usual = story["reading"]["usual_of_100"]
    wins = [usual, head["a_little_off_of_100"], head["of_100"], head["one_in_ten_of_100"]]
    assert all(x["a_win"] < y["a_win"] and x["b_win"] > y["b_win"] for x, y in pairwise(wins))
    assert head["if_it_was_a_instead_of_100"]["a_win"] < usual["a_win"] - 10


def test_the_second_model_is_always_marked_as_our_opinion(dataset) -> None:
    """scenes3d/what_we_know.yaml: never a finding, never alone, and never an insult.

    tests/test_film3d.py checks that his side of it stays on screen, and that the first answer is drawn beside it.
    """
    told = [
        (scene.scene_id, beat)
        for scene in dataset.film3d_scenes
        for beat in scene.beats
        if any("in_his_head" in ln.text for ln in beat.lines)
    ]
    assert [(scene, beat.beat_id) for scene, beat in told] == [("what_we_know", "suppose")]
    beats = next(s for s in dataset.film3d_scenes if s.scene_id == "what_we_know").beats
    suppose, opinion = told[0][1], beats[beats.index(told[0][1]) - 1]
    assert "What if" in suppose.note and "verified" in suppose.note
    assert "suppose it's true" in suppose.lines[0].text
    said = " ".join(ln.text for ln in opinion.lines)
    assert opinion.beat_id == "our_opinion" and "We think" in said and "Nobody can measure that" in said
    every = " ".join(ln.text for s in dataset.film3d_scenes for b in s.beats for ln in b.lines).lower()
    assert not re.search(r"\b(ducked|ducking|dodged|scared|afraid|coward\w*|proves|proven)\b", every)


def test_what_we_know_is_only_what_survived(story) -> None:
    """scenes3d/what_we_know.yaml, and what TREATMENT.md says about the re-runs."""
    usual, sure = story["reading"]["usual_of_100"], story["how_sure"]
    assert usual["a_win"] < usual["b_win"] <= 55  # "Mayweather has a slight edge"
    assert {"stoppages", "guards", "body_shots"} < set(sure["a_win_pct_p10_p50_p90_if_only"])
    assert story["facts"]["runs_a_ahead"] == sum(w["a_win_pct"] > w["b_win_pct"] for w in sure["each_world"])
    assert 0.25 <= story["facts"]["runs_a_ahead"] / sure["worlds"] < 0.50  # so nobody can call it
    low, _, high = sure["a_win_pct_p10_p50_p90"]
    assert low < 40 and high > 60  # "we wouldn't bet on it", "anyone who says they know is guessing"
    # The chart rounds these itself, halves upwards. The voice has to say the same two numbers.
    assert [story["facts"][k] for k in ("a_win_low", "a_win_high")] == [int(x + 0.5) for x in (low, high)]
    only = {k: v[2] - v[0] for k, v in sure["a_win_pct_p10_p50_p90_if_only"].items()}
    assert only["punch_stats"] == max(only.values()) >= 1.5 * sorted(only.values())[-2]  # they move it most
    assert (story["facts"]["a_fights"], story["facts"]["b_fights"]) == ("five", "ten")
    # The re-runs are drawn in mirrored pairs, so their middle is our own answer and not luck.
    assert abs(sure["a_win_pct_p10_p50_p90"][1] - usual["a_win"]) <= 4
    low = story["guard"]["low_all_night_of_100"]
    assert low["a_win"] >= low["b_win"] + 5  # with his hands low, Slot A is the favourite
    worlds, holds = sure["each_world"], sure["holds_in_pct_of_worlds"]
    assert len(worlds) == sure["worlds"] == story["facts"]["worlds"]
    for shown, claim in (
        ("goes_the_distance", "most_fights_go_the_distance"),
        ("late_helps_a", "b_solving_him_later_helps_a"),
    ):
        assert 100 * sum(w[shown] for w in worlds) / len(worlds) == holds[claim] >= 90


def test_the_film_owns_up_to_the_final_test(dataset, story) -> None:
    """The figures on screen are the ones the one run gave. tests/test_film3d.py checks the words said over them."""
    ran = json.loads((REPO_ROOT / "artifacts" / "final_test.json").read_text(encoding="utf-8"))
    test, scene = story["final_test"], next(s for s in dataset.film3d_scenes if s.scene_id == "what_we_know")
    order = [b.beat_id for b in scene.beats]
    assert order.index("the_judges") + 1 == order.index("final_test") < order.index("our_opinion")
    assert test["status"] == ran["status"] == "FAIL"
    assert ran["metrics"]["winner_calls"] == len(test["fights"]) == 4
    assert [f["gave_of_100"] for f in test["fights"]] == [int(100 * b["actual_result_prob"] + 0.5) for b in ran["bouts"]]
    assert list(test["met"].values()).count(False) == len(ran["failures"]) == 3
    # Every setting was off at once. Nobody tested reading him alone, so the voice says "ideas" and means all of them.
    assert "And our ideas, including how fast he reads him," in scene.beats[order.index("final_test")].lines[3].text
    # So the film's last word on it is about our model, and says what real fights have not shown.
    last = [ln.text for ln in scene.beats[order.index("how_long")].lines]
    assert last[0].startswith("In our model, ") and last[1].startswith("Real fights haven't backed that up")


def test_another_night_matters_more_than_luck(dataset, story) -> None:
    """scenes3d/what_we_know.yaml: one real rematch, then the same fights on another night."""
    nights, scene = story["nights"], next(s for s in dataset.film3d_scenes if s.scene_id == "what_we_know")
    rematch, said = nights["rematch"], " ".join(ln.text for b in scene.beats for ln in b.lines)
    first, second = rematch["nights"]
    assert (rematch["man"], rematch["other"]) == ("maidana", "mayweather")
    assert (first["date"][:7], second["date"][:7]) == ("2014-05", "2014-09")
    assert "Marcos Maidana fought Mayweather twice in 2014. He landed {rematch_first} punches." in said
    # The same opponent both times, and neither is a fight we are tested on.
    held_out = {b.bout_id for b in dataset.validation.holdout_bouts}
    assert not {first["bout_id"], second["bout_id"]} & held_out
    # Not picked for its size: in every rematch we have, somebody's count moved by a fifth or more.
    pairs: dict = {}
    for b in sorted((b for b in dataset.counted_fights.values() if b.punches), key=lambda b: b.date):
        pairs.setdefault(frozenset(b.boxers), []).append(b)
    rematches = [p for p in pairs.values() if len(p) > 1]
    assert len(rematches) == 2
    for one, two in rematches:
        assert any(abs(two.punches[m].landed / one.punches[m].landed - 1) >= 0.2 for m in one.boxers)
    changed, by_luck = (
        nights[k] for k in ("result_changes_of_100", "result_changes_if_only_ring_luck_of_100")
    )
    assert changed >= by_luck + 10
    # The what-if swaps the night and nothing else: first-round luck in the ring is untouched.
    seed = dataset.parameters.simulation_config.seed
    _, fights = _trace(dataset, num_bouts=2_000)
    _, same = _trace(dataset, num_bouts=2_000, night_seed=(seed, 1))
    _, other = _trace(dataset, num_bouts=2_000, night_seed=(seed, 2))
    assert np.array_equal(fights["scores"], same["scores"])
    assert np.array_equal(fights["zones"][0], other["zones"][0])
    assert not np.array_equal(fights["thrown"][0], other["thrown"][0])


def test_exported_story_belongs_to_the_current_inputs(dataset, story) -> None:
    sim, _ = _trace(dataset)
    assert story["metadata"]["config_hash"] == sim["metadata"]["config_hash"]


def test_the_re_runs_vary_every_guess_about_guards(dataset) -> None:
    """Each by about half, and Slot B's usual guard stays a mix of the same two guards."""
    stops = {name: getattr(dataset.stance_matrix.constants, name) for name in SETTINGS}
    drawn = Drawn(stops, adjusted_rates(dataset))
    worlds = [_nudged(dataset, i, drawn, only="guards") for i in range(200)]
    ours = dataset.stance_matrix.mode_map()
    for mode_id in (HANDS_LOW, HANDS_HIGH, dataset.fighter_a.default_tactical_mode):
        for name in GUARD_NUMBERS:
            if number := getattr(ours[mode_id], name):
                sizes = [getattr(w.stance_matrix.mode_map()[mode_id], name) / number for w in worlds]
                low, middle, high = np.percentile(sizes, [10, 50, 90])
                assert (low, middle, high) == pytest.approx((0.5, 1.0, 1.5), abs=0.2), (mode_id, name)
    usual = dataset.fighter_b.mode_against(dataset.fighter_a.stance)
    for world in worlds:
        modes = world.stance_matrix.mode_map()
        for name in GUARD_NUMBERS:
            ends = sorted(getattr(modes[m], name) for m in (HANDS_LOW, HANDS_HIGH))
            assert ends[0] - 1e-9 <= getattr(modes[usual], name) <= ends[1] + 1e-9
        assert world.fighter_a == dataset.fighter_a and world.fighter_b == dataset.fighter_b
        assert world.stance_matrix.constants == dataset.stance_matrix.constants


def test_the_write_up_quotes_the_results_we_have_now(story) -> None:
    """TREATMENT.md is written by hand, and once kept figures from two engines back. These are the ones that move."""
    page = (REPO_ROOT / "matchups/pacquiao-mayweather/TREATMENT.md").read_text(encoding="utf-8")
    f, sure, bill = story["facts"], story["how_sure"], story["bill"]["b"]

    def row(name: str, values: list, bold: bool = True) -> str:
        return " | ".join([f"| {name}", *(f"**{v}**" if bold else str(v) for v in values)]) + " |"

    late = story["solving"]["by_rounds_late"]
    guards = [("High from the first bell", story["guard"]["high_all_night_of_100"])]
    guards += [("As we counted them", story["reading"]["usual_of_100"])]
    guards += [("Low from the first bell", story["guard"]["low_all_night_of_100"])]
    kinds = {
        "Only the punch statistics": "punch_stats",
        "Only what each guard and stance is worth": "guards",
        "Only the knockdown rates": "knockdowns",
        "Only our seven settings": "theories",
        "Only the traits we scored": "traits",
        "Only what a body shot costs": "body_shots",
        "Only the two stoppage settings": "stoppages",
    }
    spread = sure["a_win_pct_p10_p50_p90_if_only"]
    held = {
        "Most fights go to the judges": "most_fights_go_the_distance",
        "Once he is hurt, hands high beats holding or fighting back": "hands_high_beats_holding_or_fighting_back",
        "Pacquiao wins round three less often than round one": "a_wins_round_three_less_than_round_one",
        "Pacquiao's lead shrinks between rounds three and eight": "a_lead_shrinks_from_round_three_to_eight",
        "Mayweather slows more than usual": "b_slows_more_than_usual",
        "Pacquiao does better early than late": "a_does_better_early_than_late",
        "Mayweather wins most late rounds": "b_wins_most_late_rounds",
        "Pacquiao slows more than usual": "a_slows_more_than_usual",
    }
    expected = [
        row("Pacquiao wins, out of 100", [x["a_win"] for x in late]),
        row("Mayweather wins", [x["b_win"] for x in late]),
        *(row(name, [g["a_win"], g["b_win"]]) for name, g in guards),
        *(f"| {name} | {int(spread[k][0] + 0.5)} to {int(spread[k][2] + 0.5)} |" for name, k in kinds.items()),
        *(f"| {name} | {sure['holds_in_pct_of_worlds'][k]:g}% |" for name, k in held.items()),
        f"| Mayweather wins more often than Pacquiao | {100 - sure['a_wins_more_than_b_pct']:g}% |",
        f"Mayweather wins **{f['b_win_fight']}** in a hundred and Pacquiao **{f['a_win_fight']}**",
        f"between **{f['a_win_low']}** and **{f['a_win_high']}** in a hundred",
        f"Pacquiao wins **{f['a_win_in_his_head']}** in a hundred and Mayweather **{f['b_win_in_his_head']}**",
        f"throws **{f['a_pace']}** punches a round to Mayweather's **{f['b_pace']}**",
        f"goes from **{f['a_win_unhurt']}** wins in a hundred to **{f['a_win_hurt']}**",
        f"about **{bill['body_shots_here']}** where he usually takes **{bill['body_shots_usual']}**",
        f"He still wins **{f['wins_kept']}**",
        f"changed **{f['other_night']}** times in a hundred",
        f"engine {story['metadata']['engine_version']}, settings `{story['metadata']['config_hash']}`",
    ]
    assert [words for words in expected if words not in page] == []
