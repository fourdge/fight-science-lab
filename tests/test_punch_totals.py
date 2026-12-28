"""data/punch_totals.yaml: real counts only, each with a source we were allowed to read."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from engine.loader import load_repo_dataset
from engine.punch_totals import (
    BoutTotals,
    Counts,
    HandRead,
    load_linking_fights,
    load_punch_totals,
    load_read_by_hand,
    rates,
)

ROOT = Path(__file__).resolve().parents[1]
# CompuBox forbids redistribution. The others refuse automated reading.
OFF_LIMITS = ("compuboxdata.com", "boxingscene.com", "boxrec.com", "espn.", "badlefthook.com")
OFF_LIMITS += ("rappler.com", "cleveland.com", "bleacherreport.com", "mlive.com", "yahoo.com")
OFF_LIMITS += ("worldboxingnews.com", "tapology.com", "taipeitimes.com", "spokesman.com")


def _bout(**changes) -> BoutTotals:
    fight = {
        "bout_id": "x_vs_y_2000",
        "date": "2000-01-01",
        "boxers": ["x", "y"],
        "rounds_fought": 10,
        "punches": {"x": {"thrown": 500, "landed": 200}, "y": {"thrown": 300, "landed": 30}},
        "sources": ["https://example.org/a"],
    }
    return BoutTotals.model_validate({**fight, **changes})


def test_every_fight_we_validate_against_is_listed_once() -> None:
    windows = load_repo_dataset(ROOT).validation.baseline_windows.values()
    assert set(load_punch_totals(ROOT)) == {b for w in windows for b in w.bouts}


def _barred(url: str, pages: list[HandRead], bout_id: str = "", take: str = "") -> bool:
    """A site that said no, unless a person read this very page for this fight and this purpose."""
    by_hand = any(p.read_on and (p.url, p.bout_id, p.take) == (url, bout_id, take) for p in pages)
    return not by_hand and any(host in url for host in OFF_LIMITS)


def test_no_count_comes_from_a_site_that_said_no() -> None:
    pages = load_read_by_hand(ROOT)
    for bout in [*load_punch_totals(ROOT).values(), *load_linking_fights(ROOT).values()]:
        weak = bout.only_weak.sources if bout.only_weak else []
        for url in bout.sources:
            assert not _barred(url, pages, bout.bout_id, "punch totals"), (bout.bout_id, url)
        for url in [*weak, bout.knockdowns_source or ""]:
            assert not _barred(url, pages), (bout.bout_id, url)
    for bout_id, bout in load_repo_dataset(ROOT).bout_observations.items():
        for row in bout.score_rounds:
            assert not _barred(row.source_url, pages, bout_id, "judges' cards"), (bout_id, row.source_url)
        for row in [bout.result, *bout.punch_rounds]:
            assert not _barred(row.source_url, pages), (bout_id, row.source_url)


def test_a_boxrec_page_counts_only_once_read_and_only_for_its_own_fight() -> None:
    url = "https://boxrec.com/wiki/index.php/X_vs._Y"
    page = {"url": url, "bout_id": "x_vs_y_2000", "take": "punch totals"}
    unread, read = HandRead(**page), HandRead(**page, read_on="2026-12-26")
    asked = ("x_vs_y_2000", "punch totals")
    assert _barred(url, [], *asked) and _barred(url, [unread], *asked)
    assert not _barred(url, [read], *asked)
    assert _barred(url, [read], "x_vs_z_2001", "punch totals")
    assert _barred(url, [read], "x_vs_y_2000", "judges' cards")
    assert _barred(url + "_(2nd_meeting)", [read], *asked)
    with pytest.raises(ValidationError):
        HandRead(**{**page, "url": "https://www.boxingscene.com/x-vs-y"})
    with pytest.raises(ValidationError, match="nobody read"):
        HandRead(**page, not_used="The page has no punch table.")


def test_the_reading_list_covers_every_gap_and_drops_nothing() -> None:
    """Reading only the pages that help, or forgetting one that did not, would be tuning."""
    pages, totals = load_read_by_hand(ROOT), load_punch_totals(ROOT)
    dataset = load_repo_dataset(ROOT)
    tables = dataset.bout_observations
    listed = {(p.bout_id, p.take) for p in pages}
    assert len(listed) == len({p.url for p in pages}) == len(pages)
    for bout_id, bout in totals.items():
        counted = [c for c in bout.punches.values() if c.thrown and c.landed]
        assert len(counted) == 2 or (bout_id, "punch totals") in listed, bout_id
    for spec in dataset.validation.holdout_bouts:
        carded = spec.bout_id in tables and tables[spec.bout_id].score_rounds
        assert carded or (spec.bout_id, "judges' cards") in listed, spec.bout_id
    for page in pages:
        assert page.bout_id in totals
        if page.read_on and not page.not_used:
            cards = tables[page.bout_id].score_rounds if page.bout_id in tables else []
            cited = {row.source_url for row in cards} if page.take == "judges' cards" else totals[page.bout_id].sources
            assert page.url in cited, f"{page.bout_id}: read, then neither used nor explained"


def test_no_verified_measurement_comes_from_a_site_that_said_no() -> None:
    checked = 0
    for fighter in load_repo_dataset(ROOT).all_fighters.values():
        for name, metric in fighter.biometrics:
            if metric.status == "verified":
                checked += 1
                where = (fighter.fighter_id, name)
                assert not any(host in metric.provenance_url for host in OFF_LIMITS), where
    assert checked


def test_impossible_or_unsourced_counts_are_refused() -> None:
    with pytest.raises(ValidationError, match="impossible"):
        Counts(thrown=100, landed=118)
    with pytest.raises(ValidationError, match="need sources"):
        _bout(sources=[])
    with pytest.raises(ValidationError, match="not in the fight"):
        _bout(punches={"z": {"thrown": 1}})
    seen = {"knockdowns_source": "https://example.org/a"}
    with pytest.raises(ValidationError, match="both men"):
        _bout(knockdowns_scored={"x": 1}, **seen)
    with pytest.raises(ValidationError, match="knockdowns need a source"):
        _bout(knockdowns_scored={"x": 1, "y": 0})


def test_every_counted_fight_says_who_went_down() -> None:
    """A fight left out for want of a report would make everyone look harder to floor, or easier."""
    for bout in [*load_punch_totals(ROOT).values(), *load_linking_fights(ROOT).values()]:
        assert bout.knockdowns_scored is not None, bout.bout_id


def test_rates_pool_fights_and_count_part_rounds() -> None:
    short = _bout(rounds_fought=2.5, punches={"x": {"thrown": 125, "landed": 25}})
    found = rates("x", [_bout(), short])
    assert found["punches_thrown_per_round"] == (pytest.approx(625 / 12.5), 2)
    assert found["total_connect_pct"] == (pytest.approx(36.0), 2)
    assert found["opponent_connect_pct"] == (pytest.approx(10.0), 1)
    assert "power_connect_pct" not in found  # nobody printed it, so we do not guess


def test_weak_counts_never_reach_a_rate() -> None:
    lead = {"punches": {"x": {"power_thrown": 9, "power_landed": 9}}, "sources": ["https://a.org"]}
    assert "power_connect_pct" not in rates("x", [_bout(only_weak=lead)])
