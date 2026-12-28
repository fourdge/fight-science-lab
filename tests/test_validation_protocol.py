"""Observation rows, the frozen protocol and the held-out scorer.

Every number here is synthetic and only ever written under tmp_path.
"""

from __future__ import annotations

import math
import re
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

import engine.holdout
from engine.adjusted_rates import adjusted_rates
from engine.backtest import evaluate_backtest
from engine.holdout import evaluate_holdout, grade, protocol_conflicts, score_bout
from engine.loader import REPO_ROOT, load_repo_dataset
from engine.observations import TOLERANCE, derive_baselines, protocol_digest, without_bout
from engine.punch_totals import BoutTotals, Counts
from engine.schemas import BoutObservation, FighterEmpiricalBaselines, HoldoutThresholds
from engine.validate import audit_placeholders, validate_repo

URL = "https://example.org/synthetic"
SLUG = "pacquiao-mayweather"


def _bout(
    bout_id: str, a: str, b: str, *, thrown: tuple[int, int] = (50, 50), rounds: float = 12.0
) -> dict:
    """A synthetic fight with constant rows, won by `a`. Under 12 rounds means a stoppage."""
    last = math.ceil(rounds)
    rows = [
        {"round": r, "boxer": who, "thrown": n, "landed": n // 4, "power_thrown": n // 2,
         "power_landed": n // 8, "body_landed": n // 20, "source_url": URL}
        for r in range(1, last + 1)
        for who, n in ((a, thrown[0]), (b, thrown[1]))
    ]
    stopped = rounds < 12
    cards = [
        {"round": r, "judge": j, "points": {a: 10, b: 9}, "source_url": URL}
        for r in range(1, last + (not stopped))
        for j in ("one", "two", "three")
    ]
    method = "stoppage" if stopped else "decision"
    result = {"winner": a, "method": method, "ending_round": last, "source_url": URL}
    return {"schema_version": "0.3.0", "bout_id": bout_id, "boxers": [a, b],
            "result": result, "punch_rounds": rows, "score_rounds": cards}


def _copy_repo(dest: Path) -> Path:
    for folder in ("fighters", "sports", "data", "matchups"):
        shutil.copytree(REPO_ROOT / folder, dest / folder)
    shutil.rmtree(dest / "data" / "bouts", ignore_errors=True)
    (dest / "data" / "bouts").mkdir()
    return dest


def _write(path: Path, data: dict) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def _window_bouts(root: Path) -> dict[str, dict]:
    """Write one synthetic file for every bout named in any baseline window, held-out ones included."""
    data = load_repo_dataset(root)
    named = {b for w in data.validation.baseline_windows.values() for b in w.bouts}
    bouts = {}
    for bout_id in sorted(named | {spec.bout_id for spec in data.validation.holdout_bouts}):
        counted = data.counted_fights[bout_id]
        bouts[bout_id] = _bout(bout_id, *counted.boxers, rounds=counted.rounds_fought)
        _write(root / "data" / "bouts" / f"{bout_id}.yaml", bouts[bout_id])
    return bouts


def _derive(root: Path, fighter_id: str, **kwargs) -> tuple[dict[str, float], list[str]]:
    return derive_baselines(load_repo_dataset(root), fighter_id, **kwargs)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return _copy_repo(tmp_path)


def test_every_measured_rate_is_derived() -> None:
    assert set(TOLERANCE) == set(FighterEmpiricalBaselines.model_fields)


def test_derivation_uses_every_window_bout_and_leaves_out_the_one_predicted(repo: Path) -> None:
    bouts = _window_bouts(repo)
    target = "mayweather_vs_mosley_2010"
    usual, problems = _derive(repo, "mosley_2010")
    assert not problems and set(usual) == set(TOLERANCE)
    assert usual["late_round_output_retention_ratio"] == pytest.approx(1.0)
    assert usual["body_shot_share_of_landed"] == pytest.approx(2 / 12)
    unseen = _derive(repo, "mosley_2010", exclude=target)[0]

    # Change only the predicted bout, for both men: the leave-one-out values must not move.
    path = repo / "data" / "bouts" / f"{target}.yaml"
    _write(path, _bout(target, *bouts[target]["boxers"], thrown=(100, 100)))
    assert _derive(repo, "mosley_2010", exclude=target)[0] == unseen
    assert _derive(repo, "mosley_2010")[0]["punches_thrown_per_round"] > usual["punches_thrown_per_round"] + 5


def _spread(total: int, rounds: int) -> list[int]:
    share, left = divmod(total, rounds)
    return [share + (i < left) for i in range(rounds)]


def test_rows_mean_the_same_as_published_totals(repo: Path) -> None:
    """Rows that add up to the published totals must give the rates the simulator already runs on."""
    data = load_repo_dataset(repo)
    tabled = set()
    for bout_id in {b for w in data.validation.baseline_windows.values() for b in w.bouts}:
        counted = data.counted_fights[bout_id]
        table = _bout(bout_id, *counted.boxers, rounds=counted.rounds_fought)
        counts = {man: c.model_dump() for man, c in counted.punches.items()}
        if len(counts) == 2 and all(None not in c.values() for c in counts.values()):
            tabled.add(bout_id)
            last = table["result"]["ending_round"]
            spread = {
                (man, name): _spread(total, last) for man, c in counts.items() for name, total in c.items()
            }
            for row in table["punch_rounds"]:
                man, at = row["boxer"], row["round"] - 1
                row.update({name: spread[man, name][at] for name in counts[man]}, body_landed=0)
                row["knockdowns_scored"] = _spread(counted.knockdowns_scored[man], last)[at]
        else:
            table.update(punch_rounds=[], punch_data_unavailable="Synthetic: some totals were never printed.")
        _write(repo / "data" / "bouts" / f"{bout_id}.yaml", table)

    after, published = load_repo_dataset(repo), adjusted_rates(data)
    assert len(tabled) >= 10  # few published totals are complete for both men
    checked = set()
    for fighter_id in data.validation.baseline_windows:
        values, problems = derive_baselines(after, fighter_id)
        if not problems:
            checked.add(fighter_id)
            assert {name: values[name] for name in published[fighter_id]} == published[fighter_id]
    assert {f.fighter_id for f in (data.fighter_a, data.fighter_b)} <= checked


def test_derived_rates_are_adjusted_for_the_opponent(repo: Path) -> None:
    """The same rows are worth less against a man who lets everybody throw."""
    bouts = _window_bouts(repo)
    before = _derive(repo, "mosley_2010")[0]
    for bout_id in ("margarito_vs_cintron_2008", "cotto_vs_margarito_2008"):
        men = bouts[bout_id]["boxers"]
        busy = tuple(50 if man == "margarito" else 100 for man in men)
        length = load_repo_dataset(repo).counted_fights[bout_id].rounds_fought
        _write(repo / "data" / "bouts" / f"{bout_id}.yaml", _bout(bout_id, *men, thrown=busy, rounds=length))
    after = _derive(repo, "mosley_2010")[0]
    # Margarito is one of three opponents, and every effect is pulled toward average, so it moves a little.
    assert after["punches_thrown_per_round"] < before["punches_thrown_per_round"] - 0.3


def test_a_table_that_contradicts_the_published_fight_is_refused(repo: Path) -> None:
    bouts = _window_bouts(repo)
    target = "mosley_vs_margarito_2009"
    path = repo / "data" / "bouts" / f"{target}.yaml"
    _write(path, _bout(target, *bouts[target]["boxers"], rounds=12.0))
    assert "ends in round 12" in _derive(repo, "mosley_2010")[1][0]
    _write(path, _bout(target, "mosley", "someone_else", rounds=9.0))
    assert "someone_else" in _derive(repo, "mosley_2010")[1][0]


def test_a_window_with_a_missing_bout_yields_nothing(repo: Path) -> None:
    _window_bouts(repo)
    (repo / "data" / "bouts" / "mosley_vs_margarito_2009.yaml").unlink()
    values, problems = _derive(repo, "mosley_2010")
    assert values == {}
    assert "mosley_vs_margarito_2009" in problems[0]


def test_partial_round_tables_are_rejected() -> None:
    bout = _bout("x", "a", "b")
    bout["punch_rounds"] = bout["punch_rounds"][:-1]
    with pytest.raises(ValidationError, match="must cover rounds"):
        BoutObservation.model_validate(bout)


def test_verified_baseline_must_match_the_rows(repo: Path) -> None:
    _window_bouts(repo)
    path = repo / "fighters" / "mosley_2010.yaml"
    fighter = yaml.safe_load(path.read_text(encoding="utf-8"))
    metric = fighter["empirical_baselines"]["punches_thrown_per_round"]
    right = _derive(repo, "mosley_2010")[0]["punches_thrown_per_round"]
    metric.update(status="verified", provenance_url=URL, value=right)
    _write(path, fighter)
    assert validate_repo(repo).valid

    metric["value"] = right + 0.2
    _write(path, fighter)
    assert any("bout rows give" in e for e in validate_repo(repo).errors)

    metric.update(evidence_tier="tier_3_modeled_prior", status="modeled_prior")
    _write(path, fighter)
    assert any("must stay tier_1_empirical" in e for e in validate_repo(repo).errors)


def test_a_backtest_that_cannot_exclude_its_own_bout_fails_as_circular(repo: Path) -> None:
    _window_bouts(repo)
    # One Mosley bout has no punch data, leaving a single bout once the tested one is removed.
    path = repo / "data" / "bouts" / "mosley_vs_mayorga_2008.yaml"
    bout = yaml.safe_load(path.read_text(encoding="utf-8"))
    bout.update(punch_rounds=[], punch_data_unavailable="Synthetic: no punch report found.")
    _write(path, bout)

    def mosley_failures() -> list[str]:
        data = load_repo_dataset(repo)
        spec = next(b for b in data.backtests.bouts if b.backtest_id.endswith("mosley_2010"))
        return [f for f in evaluate_backtest(data, spec, num_bouts=200)["failures"]
                if f.startswith("circular")]

    assert mosley_failures() == []  # placeholder values are fitted again without the bout
    fighter_path = repo / "fighters" / "mosley_2010.yaml"
    fighter = yaml.safe_load(fighter_path.read_text(encoding="utf-8"))
    fighter["empirical_baselines"]["total_connect_pct"].update(
        status="verified", provenance_url=URL
    )
    _write(fighter_path, fighter)
    assert len(mosley_failures()) == 1


def test_changing_a_pass_mark_breaks_the_lock_but_verifying_the_roster_does_not(
    repo: Path,
) -> None:
    path = repo / "matchups" / SLUG / "validation.yaml"
    protocol = yaml.safe_load(path.read_text(encoding="utf-8"))
    digest = protocol_digest(load_repo_dataset(repo).validation)

    protocol.update(status="verified", provenance_url=URL)
    _write(path, protocol)
    assert protocol_digest(load_repo_dataset(repo).validation) == digest
    assert validate_repo(repo).valid

    protocol["thresholds"]["max_mean_round_brier"] += 0.01
    _write(path, protocol)
    assert any("validation.lock" in e for e in validate_repo(repo).errors)


def test_round_brier_and_punch_errors_are_computed_from_the_rows() -> None:
    bout = BoutObservation.model_validate(_bout("x", "a", "b", thrown=(50, 40)))
    point = {"fighter_a_round_win_share": 0.8, "fighter_b_round_win_share": 0.2,
             "even_round_share": 0.0}
    sim = {
        "round_trajectory": [point] * 12,
        "summary": {"fighter_a_win_prob": 0.9, "fighter_b_win_prob": 0.1, "draw_prob": 0.0},
        "punch_telemetry": {
            "fighter_a_thrown_per_round": 40.0, "fighter_a_landed_per_round": 9.6,
            "fighter_b_thrown_per_round": 40.0, "fighter_b_landed_per_round": 10.0,
        },
    }
    score = score_bout(sim, bout, "a", "b")
    assert score["round_brier"] == pytest.approx(0.08)
    assert score["actual_result_prob"] == 0.9
    assert score["thrown_rel_errors"] == pytest.approx([0.2, 0.0])
    # Swapping which boxer sits in slot A must flip the verdict.
    assert score_bout(sim, bout, "b", "a")["round_brier"] == pytest.approx(1.28)

    # Without rows, the published totals are marked the same way. A part round counts as a fraction.
    table = dict(_bout("x", "a", "b", rounds=9.5), punch_rounds=[], punch_data_unavailable="Synthetic: totals only.")
    cards = BoutObservation.model_validate(table)
    totals = BoutTotals(
        bout_id="x", date="2000-01-01", boxers=["a", "b"], rounds_fought=9.5, sources=[URL],
        punches={"a": Counts(thrown=475, landed=114), "b": Counts(thrown=380, landed=76)},
    )
    from_totals = score_bout(sim, cards, "a", "b", totals)
    assert from_totals["thrown_rel_errors"] == pytest.approx([0.2, 0.0])
    assert from_totals["connect_rel_errors"] == pytest.approx([0.0, 0.25])
    # Rows win when a bout has both.
    assert score_bout(sim, bout, "a", "b", totals) == score


def test_grade_applies_every_pass_mark() -> None:
    limits = HoldoutThresholds(
        max_mean_round_brier=0.4, max_bout_round_brier=0.6, max_median_thrown_rel_error=0.15,
        max_median_connect_rel_error=0.15, min_winner_calls=1,
    )
    good = {"round_briers": [0.1], "round_brier": 0.1, "actual_result_prob": 0.8,
            "thrown_rel_errors": [0.05], "connect_rel_errors": [0.05]}
    assert grade([good], levers_off_brier=0.3, limits=limits)[1] == []
    bad = {"round_briers": [0.9], "round_brier": 0.9, "actual_result_prob": 0.2,
           "thrown_rel_errors": [0.4], "connect_rel_errors": [0.4]}
    assert len(grade([bad], levers_off_brier=0.3, limits=limits)[1]) == 6


def test_guard_rejects_protocol_and_model_changes_in_one_pr() -> None:
    assert protocol_conflicts(["matchups/x/validation.yaml", "fighters/a.yaml"])
    assert protocol_conflicts(["engine/holdout.py", "engine/simulate.py"])
    # What feeds the fitted rates is part of the model too.
    assert protocol_conflicts(["engine/observations.py", "engine/adjusted_rates.py"])
    assert protocol_conflicts(["engine/observations.py", "data/linking_fights.yaml"])
    assert not protocol_conflicts(["matchups/x/validation.yaml", "matchups/x/validation.lock"])
    assert not protocol_conflicts(["fighters/a.yaml", "data/bouts/b.yaml"])


def test_holdout_is_pending_without_scorecards(repo: Path) -> None:
    report = evaluate_holdout(load_repo_dataset(repo), num_bouts=200)
    assert report["status"] == "PENDING"
    assert len(report["pending"]) == 4


def _watch(repo: Path, monkeypatch) -> tuple[list[list[dict]], Callable[[], dict]]:
    """Record what each held-out forecast is given: both men and the average man. Nothing is simulated."""
    seen: list[list[dict]] = []

    def no_fight(dataset, *, fighter_a, fighter_b, **_) -> dict:
        men = (fighter_a, fighter_b, dataset.league_average)
        seen.append([
            {name: getattr(man.empirical_baselines, name).value for name in TOLERANCE} for man in men
        ])
        point = {"fighter_a_round_win_share": 0.5, "fighter_b_round_win_share": 0.5, "even_round_share": 0.0}
        return {
            "round_trajectory": [point] * 12,
            "summary": {"fighter_a_win_prob": 0.5, "fighter_b_win_prob": 0.5, "draw_prob": 0.0},
            "punch_telemetry": {f"fighter_{s}_{k}_per_round": 10.0 for s in "ab" for k in ("thrown", "landed")},
        }

    monkeypatch.setattr(engine.holdout, "run_monte_carlo", no_fight)

    def run() -> dict:
        seen.clear()
        report = evaluate_holdout(load_repo_dataset(repo))
        del seen[1::2]  # the second run of each bout is the same men with the levers off
        return report

    return seen, run


def _held_out_opponents(repo: Path) -> None:
    """A file for each held-out opponent, on the frozen traits."""
    policy = load_repo_dataset(repo).validation.holdout_opponent_policy
    template = yaml.safe_load((repo / "fighters" / "cotto_2009.yaml").read_text("utf-8"))
    for fighter_id in policy.fighter_ids:
        traits = policy.model_dump(
            exclude={"fighter_ids", "default_tactical_mode", "open_stance_switch_mode"}
        )
        fighter = dict(
            template, fighter_id=fighter_id, stance="orthodox",
            default_tactical_mode=policy.default_tactical_mode,
            open_stance_switch_mode=policy.open_stance_switch_mode,
            tactical_traits=dict(template["tactical_traits"], **traits),
        )
        _write(repo / "fighters" / f"{fighter_id}.yaml", fighter)


def test_held_out_opponents_share_every_number_nobody_measured() -> None:
    """One man's own guess would be a way to tune the final test."""
    dataset = load_repo_dataset(REPO_ROOT)
    files = {f.fighter_id: f.empirical_baselines for f in dataset.all_fighters.values()}
    average = dataset.league_average.empirical_baselines
    for fighter_id in dataset.validation.holdout_opponent_policy.fighter_ids:
        for name in ("body_shot_share_of_landed", "late_round_output_retention_ratio"):
            metric = getattr(files[fighter_id], name)
            assert metric.status == "verified" or metric.value == getattr(average, name).value, fighter_id


def test_a_held_out_forecast_never_sees_its_own_bout(repo: Path, monkeypatch) -> None:
    """Not in either man's rates, and not in the average man they are measured against."""
    bouts = _window_bouts(repo)
    _held_out_opponents(repo)
    seen, run = _watch(repo, monkeypatch)

    def inputs() -> list[list[dict]]:
        assert run()["status"] != "PENDING"
        return list(seen)

    before = inputs()
    specs = load_repo_dataset(repo).validation.holdout_bouts
    target = specs[0].bout_id
    path = repo / "data" / "bouts" / f"{target}.yaml"
    _write(path, _bout(target, *bouts[target]["boxers"], thrown=(120, 110)))
    after = inputs()
    assert after[0] == before[0]
    # The other three may use it, and the average man is fitted again for each, not read from the file.
    assert all(a[2] != b[2] for a, b in zip(after[1:], before[1:], strict=True))

    # What an opponent did later is hidden too, but only from his own forecast.
    later = "pacquiao_vs_de_la_hoya_2008"
    path = repo / "data" / "bouts" / f"{later}.yaml"
    length = load_repo_dataset(repo).counted_fights[later].rounds_fought
    _write(path, _bout(later, *bouts[later]["boxers"], thrown=(120, 110), rounds=length))
    newest = inputs()
    assert newest[0] == after[0]
    assert all(a[2] != b[2] for a, b in zip(newest[1:], after[1:], strict=True))


def _set_totals(repo: Path, changes: dict[str, tuple[int, int] | None]) -> None:
    """Give both men in a fight the same (thrown, landed), or take the fight's counts away."""
    path = repo / "data" / "punch_totals.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    for bout in data["bouts"]:
        if bout["bout_id"] in changes:
            bout.pop("punches", None), bout.pop("sources", None)
            if counts := changes[bout["bout_id"]]:
                both = {man: dict(zip(("thrown", "landed"), counts, strict=True)) for man in bout["boxers"]}
                bout.update(punches=both, sources=[URL])
    _write(path, data)


def _cards_only(repo: Path) -> list[str]:
    """Official cards for the four held-out bouts, and no round-by-round punches anywhere."""
    data = load_repo_dataset(repo)
    held_out = [spec.bout_id for spec in data.validation.holdout_bouts]
    for bout_id in held_out:
        counted = data.counted_fights[bout_id]
        table = _bout(bout_id, *counted.boxers, rounds=counted.rounds_fought)
        table.update(punch_rounds=[], punch_data_unavailable="Synthetic: only fight totals were printed.")
        _write(repo / "data" / "bouts" / f"{bout_id}.yaml", table)
    return held_out


THIN = ("hatton_vs_urango_2007", "hatton_vs_castillo_2007", "margarito_vs_cintron_2008", "mosley_vs_margarito_2009")


def test_nothing_is_simulated_until_every_held_out_bout_is_ready(repo: Path, monkeypatch) -> None:
    """Two bouts are ready here. Running them early would let us peek at half the final test."""
    _cards_only(repo)
    _set_totals(repo, dict.fromkeys(THIN))
    seen, run = _watch(repo, monkeypatch)
    pending = run()["pending"]
    assert seen == []
    assert [line.split(":")[0] for line in pending] == ["mayweather_vs_hatton_2007", "pacquiao_vs_margarito_2010"]
    assert all("counts for 1 of 3 window bouts; need 2" in line for line in pending)


def test_fight_totals_stand_in_for_missing_round_tables(repo: Path, monkeypatch) -> None:
    held_out = _cards_only(repo)
    _set_totals(repo, dict.fromkeys(THIN, (500, 150)))
    seen, run = _watch(repo, monkeypatch)
    report = run()
    before = list(seen)
    assert report["status"] != "PENDING" and len(before) == 4
    assert {b["punches_from"] for b in report["bouts"]} == {"whole-fight totals"}
    # Nobody counted these by the round, so neither man gets a number of his own.
    for name in ("body_shot_share_of_landed", "late_round_output_retention_ratio"):
        assert all(len({man[name] for man in men}) == 1 for men in before)

    # The predicted bout's totals mark the forecast. They must not feed it.
    _set_totals(repo, {held_out[0]: (1100, 500)})
    changed = run()
    assert seen[0] == before[0]
    assert all(a[2] != b[2] for a, b in zip(seen[1:], before[1:], strict=True))
    assert changed["bouts"][0]["thrown_rel_errors"] != report["bouts"][0]["thrown_rel_errors"]


def test_a_scorecard_that_contradicts_the_published_fight_is_refused(repo: Path, monkeypatch) -> None:
    held_out = _cards_only(repo)
    _set_totals(repo, dict.fromkeys(THIN, (500, 150)))
    table = _bout(held_out[0], *load_repo_dataset(repo).counted_fights[held_out[0]].boxers, rounds=7.5)
    table.update(punch_rounds=[], punch_data_unavailable="Synthetic: only fight totals were printed.")
    _write(repo / "data" / "bouts" / f"{held_out[0]}.yaml", table)
    seen, run = _watch(repo, monkeypatch)
    refused = run()["pending"][0]
    assert refused.startswith(f"{held_out[0]}:") and "ends in round 8" in refused
    assert seen == []


def test_held_out_opponents_are_judged_on_their_earlier_fights_only() -> None:
    dataset = load_repo_dataset(REPO_ROOT)
    protocol, fights = dataset.validation, dataset.counted_fights
    dropped = set()
    for spec in protocol.holdout_bouts:
        left = without_bout(dataset, spec.bout_id).counted_fights
        ids = {spec.fighter_a_id, spec.fighter_b_id}
        (opponent,) = ids & set(protocol.holdout_opponent_policy.fighter_ids)
        (headline,) = ids - {opponent}
        window = protocol.baseline_windows[opponent]
        assert {k for k, b in left.items() if window.boxer in b.boxers} == set(window.bouts)
        assert all(fights[k].date < fights[spec.bout_id].date for k in window.bouts)
        # The headline fighter's peak runs past this bout on purpose.
        assert set(protocol.baseline_windows[headline].bouts) - {spec.bout_id} <= set(left)
        dropped |= set(fights) - set(left) - {spec.bout_id}
    assert dropped == {"pacquiao_vs_de_la_hoya_2008", "pacquiao_vs_hatton_2009"}
    assert set(fights) - set(without_bout(dataset, "mayweather_vs_judah_2006").counted_fights) == {
        "mayweather_vs_judah_2006"
    }


def test_a_properly_sourced_repo_passes_strict_validation_and_gets_a_verdict(repo: Path) -> None:
    """Filling every placeholder through bout rows must not dead-end on any gate."""
    _window_bouts(repo)
    _held_out_opponents(repo)
    data = load_repo_dataset(repo)
    for path in (repo / "fighters").glob("*.yaml"):
        fighter = yaml.safe_load(path.read_text(encoding="utf-8"))
        values, problems = derive_baselines(data, fighter["fighter_id"])
        assert not problems, problems
        for name, value in values.items():
            fighter["empirical_baselines"][name]["value"] = round(value, 4)
        _write(path, fighter)

    for path in repo.rglob("*.yaml"):
        text = path.read_text(encoding="utf-8")
        text = text.replace("placeholder_needs_citation", "verified")
        # A badge can only be verified against a page, so one that names no page gets one too.
        text = re.sub(r'citation_ref: "(?!https://)[^"]*"', f'citation_ref: "{URL}"', text)
        path.write_text(text.replace("provenance_url: null", f"provenance_url: {URL}"), "utf-8")

    report = validate_repo(repo)
    assert report.valid, report.errors
    assert audit_placeholders(repo) == []
    assert evaluate_holdout(load_repo_dataset(repo), num_bouts=500)["status"] in {"PASS", "FAIL"}
