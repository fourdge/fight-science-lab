"""The 3D film: the right man, the right hand, the right words, and no sound file in Git."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

from engine.launch import build
from engine.loader import REPO_ROOT, load_repo_dataset
from engine.schemas import Film3dMusic

sys.path.insert(0, str(REPO_ROOT / "film3d"))
import film
import join
import mix
import narrate

DATA = load_repo_dataset()
SCENES = {s.scene_id: s for s in DATA.film3d_scenes}
SOUNDS = {
    s["id"]: s for s in yaml.safe_load((REPO_ROOT / "film3d/sounds.yaml").read_text())["sounds"]
}

MUSIC = {
    t["id"]: t for t in yaml.safe_load((REPO_ROOT / "film3d/music.yaml").read_text())["tracks"]
}


def test_hair_tells_the_two_men_apart_and_is_set_in_the_matchup():
    a, b = DATA.matchup.fighter_a, DATA.matchup.fighter_b
    assert a.figure_hair_cm and b.figure_hair_cm is None
    men = film.plan(DATA, SCENES["the_scare"])["men"]
    assert [bool(m["hair_m"]) for m in (men["a"], men["b"], men["other"])] == [True, False, False]


def test_the_men_are_the_size_their_files_say():
    men = film.plan(DATA, SCENES["the_scare"])["men"]
    for slot, who in (("a", DATA.fighter_a), ("b", DATA.fighter_b)):
        assert men[slot]["height_cm"] == who.biometrics.height_cm.value
        assert men[slot]["reach_cm"] == who.biometrics.reach_cm.value
        assert men[slot]["stance"] == who.stance


@pytest.mark.parametrize("scene_id", SCENES)
def test_every_sound_is_one_we_made_and_every_shot_exists(scene_id):
    scene = SCENES[scene_id]
    for cue in scene.sounds:
        assert cue.sound in SOUNDS, cue.sound
    source = (REPO_ROOT / f"film3d/shots/{scene_id}.py").read_text()
    for shot in scene.shots:
        assert f'"{shot}"' in source


def test_no_name_or_result_is_typed_into_the_3d_code():
    names = {f.full_name.split()[-1].lower() for f in DATA.all_fighters.values()}
    for path in [*(REPO_ROOT / "film3d").glob("*.py"), *(REPO_ROOT / "film3d/shots").glob("*.py")]:
        text = path.read_text().lower()
        found = {n for n in names if re.search(rf"\b{re.escape(n)}\b", text)}
        assert not found, f"{path.name} names {found}"


def test_numbers_in_the_words_come_from_the_model():
    for scene in SCENES.values():
        for beat in scene.beats:
            if beat.shows == "simulated":
                assert not re.search(r"\d", " ".join(ln.text for ln in beat.lines)), beat.beat_id


def test_the_narrator_says_what_the_approved_script_says():
    assert narrate.check() == []


def test_the_sound_files_stay_out_of_git():
    kept = subprocess.run(
        ["git", "ls-files", "film3d", "video/public/clips"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    assert not [f for f in kept if Path(f).suffix in {".mp3", ".wav", ".m4a", ".mp4"}]


def test_every_piece_of_music_is_listed_long_enough_and_credited():
    credits = build()["docs/launch/youtube.md"].split("## Settings")[0]
    for scene in SCENES.values():
        for cue in scene.music:
            piece = MUSIC[cue.track]
            assert cue.start + cue.until - cue.at <= piece["seconds"], cue.track
            assert piece["title"] in piece["credit"] and piece["by"] in piece["credit"]
            assert credits.count(piece["credit"]) == 1


def test_both_imagined_fights_get_the_same_music_and_it_ends_on_the_bell():
    scene = SCENES["what_we_know"]
    fights = [b for b in scene.beats if b.shows == "imagined"]
    cues = [next(m for m in scene.music if m.at == b.start_sec) for b in fights]
    same = [
        m.model_dump(exclude={"at", "until"}) | {"seconds": round(m.until - m.at, 3)} for m in cues
    ]
    assert len(same) == 2 and same[0] == same[1]
    last_bells = [
        max(c.at for c in scene.sounds if c.sound == "bell" and c.at < b.end_sec) for b in fights
    ]
    last_hit = 229.79  # seconds into the piece, measured from the recording
    for cue, bell in zip(cues, last_bells, strict=True):
        assert cue.at + last_hit - cue.start == pytest.approx(bell, abs=0.03)


def test_no_music_under_the_line_that_says_we_were_wrong():
    scene = SCENES["we_got_it_wrong"]
    lines = [ln for b in scene.beats for ln in b.lines]
    wrong = next(i for i, ln in enumerate(lines) if "We were wrong" in ln.text)
    assert not [
        m for m in scene.music if m.at < lines[wrong + 1].at - 0.5 and m.until > lines[wrong].at
    ]


def test_music_fades_climbs_and_keeps_its_level():
    tone = np.sin(np.arange(20 * mix.RATE) * 2 * np.pi * 220 / mix.RATE)[:, None] * np.ones((1, 2))
    even = Film3dMusic(at=0, until=10, track="x", start=2, level=0.5, fade_in=1, fade_out=2)
    heard = mix.scored(tone, even)

    def loud(seconds: float) -> float:
        middle = int(seconds * mix.RATE)
        return float(np.sqrt(np.mean(heard[middle - 2400 : middle + 2400] ** 2)))

    assert len(heard) == 10 * mix.RATE and np.abs(heard[[0, -1]]).max() < 1e-6
    assert loud(5) == pytest.approx(0.5 * mix.BED, rel=0.01)
    assert loud(0.5) == pytest.approx(loud(5) / 2, rel=0.05)
    heard = mix.scored(tone, even.model_copy(update={"grows_from": 0.4}))
    assert loud(5) == pytest.approx(0.7 * 0.5 * mix.BED, rel=0.01)
    with pytest.raises(SystemExit):
        mix.scored(tone[: 5 * mix.RATE], even)


def test_music_stays_down_between_two_sentences():
    spoken = [(1.0, 2.0, "One."), (3.0, 4.0, "Two."), (8.0, 9.0, "After a long pause.")]
    busy = np.zeros(10 * mix.RATE)
    for start, end, _ in spoken:
        busy[int(start * mix.RATE) : int(end * mix.RATE)] = 1
    down = mix.spread(mix.held(busy, spoken), 0.9)
    assert down.min() >= 0 and down.max() <= 1
    assert down[int(2.5 * mix.RATE)] > 0.99 and down[6 * mix.RATE] < 0.01


def test_a_sound_can_sit_in_one_ear_without_getting_louder():
    both = np.ones((10, 2))
    left, right, middle = (mix.placed(both, pan) for pan in (-1.0, 1.0, 0.0))
    assert np.allclose(left[:, 1], 0) and np.allclose(right[:, 0], 0)
    assert np.array_equal(middle, both)
    for moved in (left, right, mix.placed(both, 0.5)):
        assert np.isclose((moved**2).sum(), (both**2).sum(), rtol=0.16)


def test_each_side_of_the_glass_has_its_own_crowd():
    beat = next(b for b in SCENES["two_endings"].beats if b.beat_id == "decision")
    cheers = [
        c.pan
        for c in SCENES["two_endings"].sounds
        if c.sound == "crowd_roar" and beat.start_sec <= c.at < beat.end_sec
    ]
    assert cheers == [-1.0, 1.0]


def test_the_counts_in_the_ring_shots_are_the_ones_the_model_gave():
    solving = json.loads((REPO_ROOT / "artifacts/story.json").read_text())["solving"]
    assert film.plan(DATA, SCENES["two_endings"])["counts"] == {k: solving[k] for k in film.COUNTS}


@pytest.fixture(scope="module")
def measured(tmp_path_factory):
    """Every punch in every filmed scene, measured on the men themselves. The scenes are checked side by side."""
    if not film.BLENDER.exists():
        pytest.skip("needs Blender, which is not part of the repo")
    jobs = {}
    for scene_id, scene in SCENES.items():
        place = tmp_path_factory.mktemp(scene_id)
        plan_file, out = place / "plan.json", place / "answers.json"
        plan_file.write_text(json.dumps(film.plan(DATA, scene)))
        jobs[scene_id] = out, subprocess.Popen(
            [film.BLENDER, "-b", "--factory-startup", "--python-exit-code", "3", "-P", REPO_ROOT / "film3d/check.py",
             "--", plan_file, out],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )  # fmt: skip
    codes = {scene_id: job.wait(timeout=600) for scene_id, (_, job) in jobs.items()}
    assert not any(codes.values()), codes
    return {scene_id: json.loads(out.read_text()) for scene_id, (out, _) in jobs.items()}


def test_only_slot_a_has_hair(measured):
    for seen in measured.values():
        assert seen["hair"].pop("a") and not any(seen["hair"].values())


def test_a_punch_is_seen_on_its_way(measured):
    """The men are redrawn 15 times a second, and at that a fist is at his side in one drawing and on a chin in the next."""
    for scene in measured.values():
        # Two seconds of film, with blows at 1.013 and at 1.55, which is half way between two pictures.
        drawn = scene["drawn_at"]
        assert drawn == sorted(drawn), "time never runs backwards"
        assert {1.013, 1.55} <= set(drawn), "always exactly on a blow"
        assert len(set(drawn[24:50])) == 26, "a new drawing in every picture around them"
        assert len(set(drawn[:20])) <= 11, "and in every second one the rest of the time"


def test_the_gloves_are_on_the_right_way_round(measured):
    """The owner spotted this by eye: every man wore a right glove on his left hand, with the thumb a quarter turn out."""
    for scene in measured.values():
        seen = scene["gloves"]
        assert min(seen["palm_agrees"].values()) > 0.9
        assert min(seen["thumb_agrees"].values()) > 0.9
        thumbs = {k: dict(zip(("forward", "inwards", "up"), v, strict=True)) for k, v in seen["thumbs"].items()}  # fmt: skip
        assert max(seen["skin_through_cuff_mm"].values()) < 2, seen["skin_through_cuff_mm"]
        # At the end of a straight blow the palm is down, so the thumb points across at the other hand.
        assert thumbs["JAB.L"]["inwards"] > 0.8
        assert thumbs["STRAIGHT.R"]["inwards"] > 0.8
        # With his hands up, or round the other man, no thumb hangs down, sticks out sideways or points at the other man.
        for name, thumb in thumbs.items():
            if name not in ("JAB.L", "STRAIGHT.R", "HOOK.R"):
                assert thumb["up"] > -0.1 and thumb["inwards"] > -0.2 and thumb["forward"] < 0.5, (
                    name
                )


def test_no_arm_goes_through_his_own_body(measured):
    """The owner spotted this too: a folded arm put the elbow inside his chest, and a dark lump came out of the skin."""
    for scene in measured.values():
        for man, poses in scene["arms"].items():
            for name, arm in poses.items():
                assert arm["off_chest_cm"] > 0.5, (man, name, arm)
                assert arm["off_face_cm"] > 2.5, (man, name, arm)
                assert arm["bend"] > 33, (man, name, arm)


def test_every_punch_has_its_own_shoulder_behind_it(measured):
    """The front-hand hook once turned his body the other way, as if he were throwing the other hand."""
    for scene in measured.values():
        ahead = scene["shoulders"]
        assert min(ahead.values()) > 5, ahead


def test_the_scare_is_one_left_hand_on_the_chin(measured):
    seen = measured["the_scare"]
    punch, hold, real = seen["the_punch"], seen["the_hold"], seen["it_happened"]
    # A southpaw's left hand, on an orthodox man's chin, with his front foot outside the other's.
    assert punch["left_glove_to_chin_cm"] < 1 and punch["right_glove_to_chin_cm"] > 25
    assert punch["a_right_foot_ahead_cm"] > 25 and punch["b_left_foot_ahead_cm"] > 25
    assert punch["a_front_foot_outside_b_front_foot_cm"] > 4
    assert punch["left_glove_to_chin_again_cm"] < 1  # and again, seen from above
    # Hurt, he is not hit again: one is blocked, one goes over his head, and then he holds.
    assert hold["blocked_glove_to_chin_cm"] > 12 and hold["missed_glove_to_chin_cm"] > 20
    assert hold["held_chest_to_chest_cm"] < 45
    # The real one was an orthodox man's right hand.
    assert real["right_glove_to_chin_cm"] < 1 and real["other_left_foot_ahead_cm"] > 25


def test_the_four_fights_in_the_sky_show_the_four_reasons(measured):
    seen = measured["nine_rounds_gone"]["four_reasons"]
    a, b = seen["pace_thrown"]
    assert a > b > 0  # he throws more
    # He is read: the first left lands, the next two do not, and the third costs him.
    assert seen["read_first_left_to_chin_cm"] < 1
    assert min(seen["read_second_left_to_chin_cm"], seen["read_third_left_to_chin_cm"]) > 20
    assert seen["read_answer_right_to_chin_cm"] < 1
    assert seen["hard_to_hit_nearest_cm"] > 10  # nothing lands
    assert seen["slow_left_to_chin_cm"] < 1  # and the one he should have seen coming


def test_one_left_hand_misses_on_time_and_lands_late(measured):
    seen = measured["two_endings"]
    rounds, five, rings = seen["last_three"], seen["round_five"], seen["how_often"]
    assert max(rounds["b_glove_to_chin_cm"]) < 1 and rounds["a_glove_nearest_cm"] > 10
    assert rounds["b_gloves"] == ["R", "L", "R"]  # an orthodox man's right, left hook, right
    assert five["on_time_left_to_chin_cm"] > 20 and five["late_left_to_chin_cm"] < 1
    # The rings are counted, not drawn from memory: slot A's, drawn, slot B's.
    counts = film.plan(DATA, SCENES["two_endings"])["counts"]

    def of(row: dict) -> list[int]:
        return [row["a_win"], row["draw"], row["b_win"]]

    late = counts["by_rounds_late"]
    assert rings["kept"] == of(counts["his_wins_run_late_of_100"])
    assert rings["on_time"] == of(late[0])
    assert rings["level"] == of(late[counts["a_draws_level_at"]])
    assert rings["ahead"] == of(late[counts["a_is_favourite_from"]])


def test_both_front_feet_want_the_same_patch_and_the_first_one_there_gets_the_road(measured):
    seen = measured["the_mirror"]
    feet, real, study = seen["first_bell"], seen["met_before"], seen["southpaw_records"]
    # A southpaw's right foot is in front, an orthodox man's left, and they keep running into each other.
    assert feet["a_right_foot_ahead_cm"] > 25 and feet["b_left_foot_ahead_cm"] > 25
    assert len(feet["front_feet_when_they_meet_cm"]) == 4
    assert all(d < 30 for d in feet["front_feet_when_they_meet_cm"])
    # Whoever is outside lands his back hand: first the southpaw's left, then the other man's right.
    assert all(d < 15 for d in feet["first_to_the_patch_cm"])
    assert feet["a_outside_cm"] > 10 and feet["a_left_to_chin_cm"] < 1
    assert feet["a_outside_when_he_is_second_cm"] < -10 and feet["b_right_to_chin_cm"] < 1
    # The real one: a southpaw misses twice, and the glove that touches the canvas really does.
    assert real["other_right_foot_ahead_cm"] > 25 and real["nearest_of_his_two_cm"] > 15
    assert real["glove_off_the_canvas_cm"] < 8 and real["b_right_to_chin_cm"] < 1
    # Every boxer in the study is standing there, and the scales hold what it found.
    said = SCENES["the_mirror"].study
    assert study["stood_in_rows"] == [said.southpaws, said.boxers - said.southpaws]
    assert study["weighed"] == [
        round(said.southpaw_better_pct),
        100 - round(said.southpaw_better_pct),
    ]


def test_the_shoulders_give_the_punch_away_and_the_gloves_do_not(measured):
    seen = measured["no_time_to_think"]["his_eyes"]
    assert (
        seen["left_to_chin_cm"] < 1 and seen["right_to_chin_cm"] < 1 and seen["left_to_body_cm"] < 1
    )
    assert 90 < seen["body_shot_height_cm"] < 120
    assert seen["left_misses_by_cm"] > 15  # the last one, once he can read it
    assert seen["and_his_arm_by_cm"] > 9  # close up, so it can't go through his own left arm either
    assert seen["gloves_differ_cm"] < 1
    lower, dropped = seen["left_shoulder_lower_cm"], seen["shoulders_dropped_cm"]
    assert (
        lower["back"] > 6 and lower["front"] < -6 and abs(lower["body"]) < 3
    )  # his back hand is his left
    assert dropped["body"] > 2 * max(dropped["back"], dropped["front"])
    # "You had three seconds": the pose really is held for that long, and for two the second time.
    assert seen["held_for_sec"][0] >= 3 and seen["held_for_sec"][1] >= 2


def test_three_real_knockdowns_and_then_he_makes_the_left_miss(measured):
    seen = measured["no_time_to_think"]["it_was_done"]
    assert seen["other_left_foot_ahead_cm"] > 25  # he was orthodox
    assert len(seen["knockdown_left_to_chin_cm"]) == 3
    assert all(d < 1 for d in seen["knockdown_left_to_chin_cm"])
    assert all(h < 100 for h in seen["head_height_when_down_cm"])
    assert seen["left_misses_by_cm"] > 15 and seen["counter_to_chin_cm"] < 1


def test_the_hundred_rings_are_the_ones_the_model_gave(measured):
    reading = json.loads((REPO_ROOT / "artifacts/story.json").read_text())["reading"]
    first, second, third = reading["rounds_of_100"][:3]
    usual, unread = reading["usual_of_100"], reading["b_never_learns_of_100"]
    seen = measured["no_time_to_think"]["the_clock"]
    assert seen["counted"] == [
        [c["a_win"], c["draw"], c["b_win"]] for c in (first, second, third, usual, unread, usual)
    ]
    assert seen["target_is_his"]  # we fly into a ring he wins, and the next scene is his punch


def test_a_minute_on_the_stool_is_a_real_minute_and_leaves_the_viewer_time_to_choose():
    scene = SCENES["sixty_seconds"]
    first, second = [c.at for c in scene.sounds if c.sound == "bell"]
    assert second - first == 60
    # The last thing said before the second bell is two words, and then nobody speaks.
    asked = max(
        (ln for beat in scene.beats for ln in beat.lines if ln.at < second), key=lambda ln: ln.at
    )
    assert len(asked.text.split()) <= 3 and second - asked.at >= 12


def test_the_two_wrong_answers_get_him_hit_and_the_third_does_not(measured):
    seen = measured["sixty_seconds"]
    stool, real, answers = seen["the_stool"], seen["one_minute"], seen["two_doors"]
    assert stool["from_deg"] - stool["to_deg"] > 120  # a third of the way round him, without a cut
    assert stool["water_to_mouth_cm"] < 3  # in the trainer's hand, and at his lips
    assert stool["legs_apart_cm"] > 12  # he kneels beside his leg, not in it
    # 1981: an orthodox man's right hand, then a left, on another orthodox man.
    assert real["right_to_chin_cm"] < 1 and real["last_left_to_chin_cm"] < 1
    assert real["left_foot_ahead_cm"] > 25 and real["other_left_foot_ahead_cm"] > 25
    assert answers == seen["your_call"]  # the same three pairs of men
    assert answers["one_left_to_chin_cm"] < 1 and answers["two_left_to_chin_cm"] < 1
    assert answers["three_nearest_to_chin_cm"] > 12


def test_hands_up_stops_the_left_and_seeing_it_coming_makes_it_miss(measured):
    seen = measured["we_got_it_wrong"]
    blocked, theory, five = seen["answer_three"], seen["we_were_sure"], seen["we_took_it_out"]
    assert blocked == seen["best_answer"]  # one frozen moment, on paper and then in black
    assert blocked["left_to_his_glove_cm"] < 10 and blocked["left_to_chin_cm"] > 20
    assert blocked["outside_his_foot_cm"] > 4  # it is the punch from The Scare
    assert theory["low_glove_under_chin_cm"] > 30 and theory["high_glove_under_chin_cm"] < 0
    # The last left misses though his front hand is still low: it was never the guard.
    assert five["left_to_chin_cm"] > 15 and five["front_hand_under_chin_cm"] > 30


def test_there_is_a_card_for_every_frame_in_the_log(measured):
    rows = (REPO_ROOT / SCENES["we_got_it_wrong"].tape.log).read_text().splitlines()
    seen = measured["we_got_it_wrong"]["the_count"]
    tape = json.loads((REPO_ROOT / "artifacts/story.json").read_text())["tape"]
    assert seen["cards"] == tape["frames"] == len(rows) - 1
    assert seen["unclear"] == sum(r["unclear"] for r in tape["rounds"])
    # What David says is what the two walls show.
    said = tape["high_of_100"]["first_count"]
    for name in ("early", "late"):
        high, readable = seen[name]
        assert round(100 * high / readable) == said[name]


def test_the_years_between_are_counted_from_the_two_records(measured):
    seen, line = measured["too_late"], SCENES["too_late"].timeline
    page = seen["the_years_between"]
    ended = [b for b in line.a.bouts if b.how == "stoppage"]
    before = [b for b in ended if b.result == "win" and b.date < line.planned]
    after = [b for b in line.a.bouts if b.date >= line.planned]
    # David says it: four in a row before the date, nobody after it, and once it happened to him.
    assert page["stopped_before"] == len(before) == 4 and page["fights_after"] == len(after)
    assert page["stopped_after"] == sum(b.result == "win" for b in ended if b.date >= line.planned)
    assert page["stopped_after"] == 0 and sum(b.result == "loss" for b in ended) == 1
    assert page["wins_other"] == len(line.b.bouts) == sum(b.result == "win" for b in line.b.bouts)
    assert max(page["stoppage_to_chin_cm"]) < 1 and page["knockout_right_to_chin_cm"] < 1
    # Each of the four ended differently, and is drawn the way the report says.
    assert page["how_it_left_him"] == [b.ended.left_him for b in before]
    height = dict(zip(page["how_it_left_him"], page["head_height_after_cm"], strict=True))
    assert max(height["face_down"], height["flat_out"]) < 40
    assert min(height["on_his_stool"], height["under_fire"]) > 80
    assert page["head_height_when_down_cm"] < 40
    # In 2015 the orthodox man lands, and the southpaw's left does not.
    met = seen["they_met"]
    assert met["jab_to_chin_cm"] < 1 and met["right_to_chin_cm"] < 1
    assert met["left_misses_by_cm"] > 15
    # And in the ring they never shared, each has his own front foot forward.
    missed = seen["the_one_they_missed"]
    assert missed["front_foot"] == {"a": "R", "b": "L"} and missed["starts_over_blank_paper"]
    assert min(missed["trainers_legs_apart_cm"]) > 25  # nobody walks through his own fighter


def test_the_body_shots_land_on_his_ribs_and_every_one_leaves_a_mark(measured):
    seen = measured["the_bill"]
    bill = json.loads((REPO_ROOT / "artifacts/story.json").read_text())["bill"]["b"]
    digs, count = seen["closing_in"], seen["body_shots"]
    assert max(digs["to_ribs_cm"]) < 1 and all(digs["his_left_hand"])
    # This is the middle of a glove about 14 cm deep, so no part of it is low.
    assert min(digs["above_belt_cm"]) > 7
    # What David says is what is on his skin, and what is left hanging in the air.
    assert count["marks"] == [bill["body_shots_usual"], bill["body_shots_here"]]
    assert count["marks_apart_cm"] > 3 and count["lowest_mark_above_belt_cm"] > 1
    assert count["last_mark_before_end"]
    early, late = (sum(bill["pace_here"][part]) / 4 for part in (slice(4), slice(8, 12)))
    assert count["gloves"] == [round(early), round(late)]


def test_cotto_goes_backwards_and_round_nine_turns_on_one_right_hand(measured):
    real, nine = measured["the_bill"]["it_wore_him_down"], measured["the_bill"]["round_nine"]
    assert max(real["to_chin_cm"]) < 1 and real["to_ribs_cm"] < 1
    assert min(real["goes_back_m"]) > 0.3 and real["referee_there_before_end"]
    assert real["other_left_foot_ahead_cm"] > 25  # he was orthodox
    assert nine["left_misses_by_cm"] > 15 and nine["right_to_chin_cm"] < 1
    assert nine["a_goes_to_his_corner"] and nine["b_goes_to_his_corner"]


# --- What We Know: two nights we imagined, and how wrong we may be ------------------------------------------------

STORY = json.loads((REPO_ROOT / "artifacts/story.json").read_text())
KNOW = {b.beat_id: b for b in SCENES["what_we_know"].beats}
CLIPS = ("first_night", "second_night")


def test_every_move_in_an_imagined_fight_has_a_real_fight_behind_it():
    imagined = [b for s in SCENES.values() for b in s.beats if b.shows == "imagined"]
    assert imagined == [KNOW[c] for c in CLIPS]
    for beat in imagined:
        # A year in the name of the fight, and a page that says he did it.
        assert all(re.search(r"\b(19|20)\d\d\b", m.fight) for m in beat.moves), beat.beat_id
        assert all(m.source_ref.startswith("https://") for m in beat.moves), beat.beat_id
        assert {m.by for m in beat.moves} == {"a", "b"}  # great moments for both, in both
        assert not beat.lines and round(beat.end_sec - beat.start_sec, 2) == 22
    # The script the owner approved lists the same pages.
    script = (REPO_ROOT / "matchups/pacquiao-mayweather/SCRIPT_3D.md").read_text()
    assert {m.source_ref for b in imagined for m in b.moves if m.source_ref not in script} == set()


def test_an_imagined_fight_says_so_and_stands_next_to_the_odds():
    # The one before the first clip gives the odds, and the paper after it says them again.
    order = list(KNOW)
    assert order[order.index("first_night") - 1] == "who_wins"
    assert order[order.index("first_night") + 1] == "dont_bet"
    after = KNOW["dont_bet"].note
    assert "imagined" in after and "{b_win_fight}" in after and "{a_win_fight}" in after
    assert order[order.index("second_night") - 1] == "suppose"
    overlays = (REPO_ROOT / "video/src/film/Overlays.tsx").read_text()
    assert "Real moves, in a fight that never happened" in overlays


def test_the_opinion_and_the_failure_are_said_as_they_are():
    for name in ("our_opinion", "suppose"):
        note = KNOW[name].note
        assert "Our opinion, not a finding" in note
        assert "Mayweather said he had offered a fair compromise" in note
    said = " ".join(ln.text for b in KNOW.values() for ln in b.lines).lower()
    assert not re.search(r"\b(ducked|ducking|dodged|scared|afraid|coward\w*|proves|proven)\b", said)
    test = [ln.text for ln in KNOW["final_test"].lines]
    assert STORY["final_test"]["status"] == "FAIL" and STORY["final_test"]["met"]["winners"]
    # The good news is never left standing on its own, and the count of what we missed is the real one.
    missed = [mark for mark, met in STORY["final_test"]["met"].items() if not met]
    assert (len(missed), len(STORY["final_test"]["met"])) == (3, 6) and "levers" in missed
    assert test[1].endswith("winners.")
    assert test[2] == "But we missed three of our six marks, so we failed."
    errors = STORY["final_test"]["round_error"]
    assert "didn't help us call the rounds" in test[3] and errors["ours"] >= errors["without"]
    failed = next(
        c.at for c in SCENES["what_we_know"].sounds if c.sound == "step_heavy" and c.at > 77
    )
    assert 2 < failed - KNOW["final_test"].lines[2].at < 3.2  # the stamp lands on the word


def test_what_is_said_in_words_is_what_the_model_found():
    """Rounds and results said without a number to fill in. If the fight changes, these lines are wrong."""

    def said(scene: str, beat: str) -> str:
        return " ".join(ln.text for b in SCENES[scene].beats if b.beat_id == beat for ln in b.lines)

    won = [r["won_by"] for r in STORY["twins"]["on_time"]["rounds"]]
    late = [r["won_by"] for r in STORY["twins"]["late"]["rounds"]]
    assert "took rounds five and six to draw level" in said("the_bill", "closing_in")
    assert won[4:6] == ["b", "b"] and won[:6].count("a") == won[:6].count("b")
    assert "wins seven, and eight" in said("the_bill", "closing_in")
    assert won[6:8] == ["a", "a"] and won[:8].count("a") - won[:8].count("b") == 2
    assert said("two_endings", "last_three").count("both times") == 3
    assert won[9:] == late[9:] == ["b"] * 3
    assert "Most of the fights Mayweather wins, he still wins" in said("two_endings", "how_often")
    assert STORY["solving"]["his_wins_run_late_of_100"]["b_win"] > 60
    hurt, fresh = STORY["scare"]["if_hurt_of_100"], STORY["scare"]["if_not_of_100"]
    assert "extra wins are all stoppages" in said("the_scare", "the_cost")
    assert hurt["a_stoppage"] > fresh["a_stoppage"] and hurt["a_decision"] <= fresh["a_decision"]
    lasts = STORY["scare"]["if_he_lasts_of_100"]
    assert "still a close fight" in said("the_scare", "the_cost")
    assert abs(lasts["a_win"] - lasts["b_win"]) <= 5


def test_the_newest_reading_of_a_line_is_the_one_we_hear():
    """Every recording named in narrator.yaml says which scene each of its lines is for."""
    again = yaml.safe_load((REPO_ROOT / "film3d/narrator.yaml").read_text())["again"]
    assert len(again) == len(set(again))
    for name in again:
        cuts = REPO_ROOT / f"film3d/voice/{name}_david.json"
        if cuts.exists():  # the recordings are not in Git
            assert all(c["scene"] in SCENES for c in json.loads(cuts.read_text()))


def test_the_two_nights_are_real_exchanges_that_end_on_the_bell(measured):
    know = measured["what_we_know"]
    first, second = (know[c] for c in CLIPS)
    for seen in (first, second):
        assert round(seen["seconds"], 2) == 22 and seen["unseen"] == []
        assert max(seen["chin_cm"] + seen["ribs_cm"]) < 1  # what lands, lands
        assert min(seen["kept_off_chin_cm"]) > 8  # and what is blocked or missed does not
        # Where time stops on a punch, the glove is on his jaw. It gives way a little, but it is never swallowed by his head.
        assert seen["held_in_cm"] and 1 < min(seen["held_in_cm"]) <= max(seen["held_in_cm"]) < 5
        # The last two punches land together, and the camera stays on them. One arm goes over the other, not through it.
        assert len(seen["arms_apart_cm"]) == 1 and seen["arms_apart_cm"][0] > 7
        assert seen["lowest_head_cm"] > 110  # hurt is fine, but nobody goes down
        assert (seen["a_front_foot"], seen["b_front_foot"]) == ("R", "L")
        assert min(seen["landed"].values()) >= 4  # both men have their moments
    # The man whose night it is lands more, and in the second one the other man throws less, as our opinion has it.
    assert first["landed"]["b"] > first["landed"]["a"]
    assert second["landed"]["a"] > second["landed"]["b"]
    assert second["thrown"]["b"] < first["thrown"]["b"]
    # Two gloves are about 11 cm through when they touch.
    assert second["taps_cm"] and max(second["taps_cm"]) < 12


def test_the_rings_the_fan_and_the_cards_are_the_ones_the_model_gave(measured):
    know = measured["what_we_know"]
    usual, other = (
        [odds["a_win"], odds["draw"], odds["b_win"]]
        for odds in (STORY["reading"]["usual_of_100"], STORY["in_his_head"]["of_100"])
    )
    assert know["who_wins"]["a_wrist_to_his_hand_cm"] < 10
    assert know["who_wins"]["b_wrist_to_his_hand_cm"] < 10
    assert know["another_night"] == {
        "changed": STORY["nights"]["result_changes_of_100"],
        "before": usual,
    }
    assert know["suppose"] == {"before": usual, "then": other}
    fan, worlds = know["wrong_numbers"], STORY["how_sure"]["each_world"]
    assert fan["lines"] == len(worlds) and fan["his_side"] and fan["all_there_by"]
    assert fan["a_ahead"] == sum(w["a_win_pct"] > w["b_win_pct"] for w in worlds)
    assert fan["in_the_arc"] / fan["lines"] == pytest.approx(0.8, abs=0.02)  # "eight times in ten"
    table = know["the_judges"]
    assert table["cards"] == 3 and table["down_on_the_sound"] and table["in_the_air_before"]
    assert know["our_opinion"]["men"] == 0  # nobody is in that room


def test_the_same_man_has_a_different_night_the_second_time(measured):
    real = measured["what_we_know"]["two_nights"]
    assert max(real["first_night_right_to_chin_cm"]) < 1 and real["first_night_body_shots"] == 2
    assert real["second_night_nearest_miss_cm"] > 20


def test_a_film_is_never_joined_from_old_pictures(monkeypatch):
    monkeypatch.setattr(join, "_frames", lambda _: 1)
    monkeypatch.setattr(join.Path, "exists", lambda _: True)
    with pytest.raises(SystemExit, match="make film3d SCENE="):
        join.clips(DATA.film3d_scenes, "david")


def test_only_what_someone_could_see_is_filmed_again():
    was = {str(f): {"rest": "ring", "men": [100, 200]} for f in range(40)}
    now = {f: dict(seen) for f, seen in was.items()}
    now["5"] = {"rest": "ring", "men": [100, 206]}  # half a pixel
    now["12"] = {"rest": "ring", "men": [100, 260]}
    now["15"] = {"rest": "another ring", "men": [100, 200]}
    now["30"] = {"rest": "ring", "men": [100, 200, 300]}  # somebody else is there
    again = film.different(was, now)
    assert again == [12, 13, 14, 15, 30]  # a short gap is filmed too
    assert film.runs(again) == [(12, 4), (30, 1)]
    assert film.different({}, now) == list(range(40))


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_new_frames_match_the_colours_of_the_clip_they_go_into(tmp_path):
    def run(*args):
        return subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, capture_output=True, text=True)  # fmt: skip

    # A strong red shows it at once if the two were turned into video in different ways.
    red = ["-f", "lavfi", "-i", "color=0xc0452f:s=64x64:r=30"]
    run(*red, "-frames:v", "12", "-pix_fmt", "rgb24", tmp_path / "%05d.png")
    clip = tmp_path / "clip.mp4"
    run("-framerate", "30", "-start_number", "0", "-i", tmp_path / "%05d.png", *film.ENCODE, clip)
    film.lay_over(clip, tmp_path, [103, 104, 107], 100, 30)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", clip, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
        check=True, capture_output=True,
    ).stdout  # fmt: skip
    frames = np.frombuffer(raw, np.uint8).reshape(-1, 64 * 64 * 3 // 2).astype(int)
    assert len(frames) == 12
    assert np.abs(frames - frames[0]).max() <= 1
