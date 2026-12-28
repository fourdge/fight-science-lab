"""engine/stoppages.py: what follows a knockdown must match real fights too."""

from __future__ import annotations

import copy
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pytest

from engine.loader import REPO_ROOT, load_repo_dataset
from engine.stoppages import SETTINGS, plausible, real, share_ranges, simulated, target_bouts


@pytest.fixture(scope="module")
def dataset():
    return load_repo_dataset(REPO_ROOT)


def test_the_target_leaves_out_every_fight_we_are_judged_on(dataset) -> None:
    target = set(target_bouts(dataset))
    assert not target & {b.backtest_id for b in dataset.backtests.bouts}
    assert not target & {b.bout_id for b in dataset.validation.holdout_bouts}
    assert not any(dataset.counted_fights[k].technical_decision for k in target)
    assert len(target) == real(dataset).fights >= 40


def test_changing_a_held_out_result_changes_nothing(dataset) -> None:
    changed = copy.deepcopy(dataset)
    for spec in dataset.validation.holdout_bouts:
        bout = changed.counted_fights[spec.bout_id]
        bout.rounds_fought = 1.0
        bout.knockdowns_scored = {man: 4 for man in bout.boxers}
        for punches in bout.punches.values():
            punches.landed = 1
    assert real(changed) == real(dataset)
    # Nor may its counts reach the settings through the pairings they are fitted on.
    assert simulated(changed) == simulated(dataset)


def test_simulated_fights_end_early_as_often_as_real_ones(dataset) -> None:
    seen, want = simulated(dataset), real(dataset)
    assert seen.early_if_knockdown == pytest.approx(want.early_if_knockdown, abs=0.03)
    assert seen.early_if_none == pytest.approx(want.early_if_none, abs=0.02)
    # Not fitted, so these two say something: how many end early in all, and how many have a knockdown.
    assert seen.early == pytest.approx(want.early, abs=0.05)
    assert seen.knockdown == pytest.approx(want.knockdown, abs=0.05)
    assert all(getattr(dataset.stance_matrix.constants, name) > 0 for name in SETTINGS)


def test_drawn_settings_give_the_shares_they_were_drawn_for(dataset) -> None:
    """The film's re-runs use these. Check the two draws farthest apart on what a knockdown does."""
    seed, count = 7, 50
    with ProcessPoolExecutor() as pool:
        settings = plausible(dataset, count, seed, over=pool.map)
        shares = share_ranges(dataset, count, seed)
        assert all(0.0 <= pair["stoppage_per_knockdown"] <= 1.0 for pair in settings)
        for i in (int(shares[:, 0].argmin()), int(shares[:, 0].argmax())):
            world = copy.deepcopy(dataset)
            for name, value in settings[i].items():
                setattr(world.stance_matrix.constants, name, value)
            seen = simulated(world, over=pool.map)
            assert (seen.early_if_knockdown, seen.early_if_none) == pytest.approx(shares[i], abs=0.02)


def test_the_draws_cover_what_so_few_fights_allow(dataset) -> None:
    """The ranges printed in docs/reviews/early_endings.md."""
    after, none = np.percentile(share_ranges(dataset, 20_000, 1), [10, 90], axis=0).T
    assert after == pytest.approx([0.43, 0.69], abs=0.01)
    assert none == pytest.approx([0.03, 0.17], abs=0.01)
