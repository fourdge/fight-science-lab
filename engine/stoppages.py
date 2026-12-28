"""Does a simulated fight end early as often as a real one, with and without a knockdown?

Knockdown rates are fitted to real fights (engine/adjusted_rates.py). This module does the same for what
comes next. Every counted pairing is simulated on the two men's fitted rates, and two settings in
sports/boxing/stance_matrix.yaml are set so that two shares match the real ones:

    of fights with a knockdown, how many ended early     -> stoppage_per_knockdown
    of fights where nobody went down, how many did       -> stoppage_from_damage

The past fights we test on and the held-out bouts are never part of the target, nor of the rates used here.

So few fights leave both settings loose. `plausible` draws pairs of them that the same fights allow, for the
film's re-runs (engine/story.py).
"""

from __future__ import annotations

import argparse
import copy
import math
import sys
from collections.abc import Callable, Iterable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import partial
from typing import Any

import numpy as np

from engine.adjusted_rates import ACCURACY, KNOCKDOWNS, OUTPUT, Fit, Row, fit, rows
from engine.loader import REPO_ROOT, RepoDataset, load_repo_dataset
from engine.schemas import FighterProfile
from engine.simulate import matchup_norms, run_monte_carlo

FIGHTS_EACH = 4000
CALIBRATION = 1500
SETTINGS = ("stoppage_per_knockdown", "stoppage_from_damage")

# Where `plausible` looks. The first setting is a chance, so it stops at 1. The second is not.
GRID_FIGHTS = 1500
PER_KNOCKDOWN = (0.0, 0.05, 0.1, 0.2, 0.35, 0.53, 0.75, 1.0)
FROM_DAMAGE = (0.0, 0.05, 0.1, 0.2, 0.38, 0.7, 1.1, 1.7, 2.6, 4.0)


@dataclass(frozen=True)
class Shares:
    """Fractions of fights, except `fights`."""

    fights: int
    early: float
    knockdown: float
    early_if_knockdown: float
    early_if_none: float


def _kept_back(dataset: RepoDataset) -> set[str]:
    """The fights we are judged on. Neither their results nor their counts are used here."""
    return {b.backtest_id for b in dataset.backtests.bouts} | {
        b.bout_id for b in dataset.validation.holdout_bouts
    }


def target_bouts(dataset: RepoDataset) -> list[str]:
    kept_back = _kept_back(dataset)
    return [
        k
        for k, b in dataset.counted_fights.items()
        if k not in kept_back and b.knockdowns_scored and not b.technical_decision
    ]


def real(dataset: RepoDataset) -> Shares:
    bouts = [dataset.counted_fights[k] for k in target_bouts(dataset)]
    down = [sum((b.knockdowns_scored or {}).values()) > 0 for b in bouts]
    return _shares(
        [
            (float(b.ended_early), float(d), float(b.ended_early and d))
            for b, d in zip(bouts, down, strict=True)
        ]
    )


def _shares(found: Iterable[tuple[float, float, float]]) -> Shares:
    """From (ended early, had a knockdown, both) for each pairing."""
    table = np.array(list(found))
    early, down, both = table.mean(axis=0)
    return Shares(len(table), early, down, both / down, (early - both) / (1.0 - down))


def _fighter(dataset: RepoDataset, fits: dict[str, Fit], row: Row) -> FighterProfile:
    """An average man on this man's fitted rates. His knockdown rate is the one for this rival."""
    man = copy.deepcopy(dataset.league_average)
    base = man.empirical_baselines
    power = base.power_connect_pct.value / base.total_connect_pct.value

    def percent(log_odds: float) -> float:
        return 100.0 / (1.0 + math.exp(-log_odds))

    base.punches_thrown_per_round.value = math.exp(fits[OUTPUT].level("own", row.man, row.era))
    base.opponent_punches_thrown_per_round.value = math.exp(
        fits[OUTPUT].level("rival", row.man, row.era)
    )
    base.total_connect_pct.value = percent(fits[ACCURACY].level("own", row.man, row.era))
    base.power_connect_pct.value = power * base.total_connect_pct.value
    base.opponent_connect_pct.value = percent(fits[ACCURACY].level("rival", row.man, row.era))
    base.knockdown_rate_per_12_rounds.value = math.exp(fits[KNOCKDOWNS].forecast(row))
    return man


def _pairing(
    dataset: RepoDataset, hide: bool, bout_id: str
) -> tuple[FighterProfile, FighterProfile, dict[str, Any]]:
    """Both men on their fitted rates, and what is normal when they meet."""
    unseen = _kept_back(dataset) | ({bout_id} if hide else set())
    fits = {
        what: fit([r for r in rows(dataset, what) if r.bout_id not in unseen], what)
        for what in (OUTPUT, ACCURACY, KNOCKDOWNS)
    }
    a, b = (_fighter(dataset, fits, r) for r in rows(dataset, KNOCKDOWNS) if r.bout_id == bout_id)
    return a, b, {"norms": matchup_norms(dataset, a, b, num_bouts=CALIBRATION)}


def _ended(
    dataset: RepoDataset, a: FighterProfile, b: FighterProfile, **run: Any
) -> tuple[float, float, float]:
    probe: dict[str, Any] = {"trace": []}
    run_monte_carlo(dataset, fighter_a=a, fighter_b=b, probe=probe, **run)
    down = np.any([r["active"] & ((r["down_a"] + r["down_b"]) > 0) for r in probe["trace"]], axis=0)
    early = probe["method"] == 1
    return float(early.mean()), float(down.mean()), float((early & down).mean())


def _one_pairing(dataset: RepoDataset, hide: bool, bout_id: str) -> tuple[float, float, float]:
    a, b, run = _pairing(dataset, hide, bout_id)
    return _ended(dataset, a, b, num_bouts=FIGHTS_EACH, **run)


def simulated(
    dataset: RepoDataset, *, hide: bool = False, over: Callable[..., Iterable] = map
) -> Shares:
    """The same pairings in the model. `hide` keeps each fight out of its own rates."""
    return _shares(over(partial(_one_pairing, dataset, hide), target_bouts(dataset)))


def choose(dataset: RepoDataset, over: Callable[..., Iterable] = map) -> dict[str, float]:
    """The two settings that make both shares match, to two figures."""
    world, want = copy.deepcopy(dataset), real(dataset)
    settings = world.stance_matrix.constants

    def odds(share: float) -> float:
        return share / (1.0 - share)

    for _ in range(6):
        seen = simulated(world, over=over)
        settings.stoppage_per_knockdown = min(
            1.0,
            settings.stoppage_per_knockdown
            * (odds(want.early_if_knockdown) / odds(seen.early_if_knockdown)) ** 0.8,
        )
        settings.stoppage_from_damage = min(
            1.0, settings.stoppage_from_damage * (want.early_if_none / seen.early_if_none) ** 0.8
        )
    return {name: float(f"{getattr(settings, name):.2g}") for name in SETTINGS}


def _over_the_grid(dataset: RepoDataset, bout_id: str) -> np.ndarray:
    world = copy.deepcopy(dataset)
    settings = world.stance_matrix.constants
    a, b, run = _pairing(world, False, bout_id)
    found = np.empty((len(PER_KNOCKDOWN), len(FROM_DAMAGE), 3))
    for i, chance in enumerate(PER_KNOCKDOWN):
        for j, damage in enumerate(FROM_DAMAGE):
            settings.stoppage_per_knockdown, settings.stoppage_from_damage = chance, damage
            found[i, j] = _ended(world, a, b, num_bouts=GRID_FIGHTS, **run)
    return found


def share_ranges(dataset: RepoDataset, count: int, seed: int) -> np.ndarray:
    """What the two real shares could be, given so few fights: with a knockdown, and without."""
    seen, rng = real(dataset), np.random.default_rng(seed)
    down = round(seen.fights * seen.knockdown)
    drawn = []
    for share, fights in ((seen.early_if_knockdown, down), (seen.early_if_none, seen.fights - down)):
        yes = round(share * fights)
        drawn.append(rng.beta(yes + 1, fights - yes + 1, count))
    return np.array(drawn).T


def plausible(
    dataset: RepoDataset, count: int, seed: int, over: Callable[..., Iterable] = map
) -> list[dict[str, float]]:
    """`count` pairs of settings, each giving one pair of shares the real fights allow."""
    table = np.mean(list(over(partial(_over_the_grid, dataset), target_bouts(dataset))), axis=0)
    early, down, both = np.moveaxis(table, -1, 0)
    after, none = both / down, ((early - both) / (1.0 - down)).mean(axis=0)
    pairs = []
    for want_after, want_none in share_ranges(dataset, count, seed):
        # What happens without a knockdown depends on the damage setting alone, so settle that first.
        damage = float(np.interp(want_none, none, FROM_DAMAGE))
        at_this_damage = [np.interp(damage, FROM_DAMAGE, row) for row in after]
        chance = float(np.interp(want_after, at_this_damage, PER_KNOCKDOWN))
        pairs.append(dict(zip(SETTINGS, (chance, damage), strict=True)))
    return pairs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare early endings with real fights.")
    parser.add_argument("--choose", action="store_true", help="Fit the two settings again.")
    args = parser.parse_args(argv)
    dataset = load_repo_dataset(REPO_ROOT)
    with ProcessPoolExecutor() as pool:
        over = partial(pool.map, chunksize=4)
        if args.choose:
            print(f"[stoppages] best settings: {choose(dataset, over)}")
        found = {
            "real fights": real(dataset),
            "the model": simulated(dataset, over=over),
            "each fight hidden": simulated(dataset, hide=True, over=over),
        }
        allowed = plausible(dataset, 2000, dataset.parameters.simulation_config.seed, over)
    for name, s in found.items():
        print(
            f"[stoppages] {name:18} {s.fights} fights: {100 * s.early:.0f} in 100 end early, "
            f"{100 * s.early_if_knockdown:.0f} after a knockdown, {100 * s.early_if_none:.0f} without one. "
            f"{100 * s.knockdown:.0f} have a knockdown"
        )
    for name in SETTINGS:
        low, high = np.percentile([pair[name] for pair in allowed], [10, 90])
        print(f"[stoppages] {name}: the real fights allow {low:.2f} to {high:.2f}, 8 times in 10")
    return 0


if __name__ == "__main__":
    sys.exit(main())
