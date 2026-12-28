"""Fighter rates adjusted for the opponents they were earned against.

A raw average flatters a man who fought easy targets. Each counted fight is split into what a man
does and what his opponent lets men do:

    log(punches thrown a round)  = average + his output   + what his opponent lets men throw
    log-odds of a punch landing  = average + his accuracy + how easily his opponent is hit
    log(knockdowns a 12 rounds)  = average + his power    + how easily his opponent goes down

Few fights and many men, so every effect is pulled toward zero. How hard is decided once, by
forecasting meetings of men the fit has never seen together (`python -m engine.adjusted_rates
--choose`). The held-out bouts play no part in that, and the 2015 fight is not in the data.
"""

from __future__ import annotations

import argparse
import copy
import math
import sys
from dataclasses import dataclass
from itertools import product
from typing import TYPE_CHECKING

import numpy as np

from engine.punch_totals import BoutTotals
from engine.schemas import FighterProfile, VerificationStatus

if TYPE_CHECKING:
    from engine.loader import RepoDataset

OUTPUT, ACCURACY, KNOCKDOWNS = "output", "accuracy", "knockdowns"
OFF = 1e6  # a pull this strong removes the effect

# (a man's own effect, his effect on opponents, how far one window may differ from his others).
# The best of GRID at forecasting first meetings; a test repeats the search.
PULL: dict[str, tuple[float, float, float]] = {
    OUTPUT: (2, 1, OFF),
    ACCURACY: (2, 4, 0.25),
    KNOCKDOWNS: (4, 0.5, 2),
}
GRID = tuple(
    product((0.5, 1, 2, 4, 8, 16), (0.25, 0.5, 1, 2, 4, 8, 16, OFF), (0.25, 0.5, 1, 2, 4, 8, OFF))
)


@dataclass(frozen=True)
class Row:
    """What one man did in one fight. `era` marks which of his windows it belongs to."""

    bout_id: str
    man: str
    rival: str
    era: str | None
    rival_era: str | None
    rounds: float
    thrown: int = 0
    landed: int = 0
    knockdowns: int = 0

    @property
    def weight(self) -> float:
        return min(1.0, self.rounds / 12.0)

    def seen(self, what: str) -> float:
        if what == OUTPUT:
            return math.log(self.thrown / self.rounds)
        return math.log(self.landed / (self.thrown - self.landed))


def rows(dataset: RepoDataset, what: str = OUTPUT, *, exclude: str | None = None) -> list[Row]:
    """Every fight that has the counts `what` needs. More fights have knockdowns than punches."""
    windows = dataset.validation.baseline_windows
    boxers = [w.boxer for w in windows.values()]
    # Only a man with two windows can differ between them.
    era = {
        (bout, w.boxer): fighter_id
        for fighter_id, w in windows.items()
        if boxers.count(w.boxer) > 1
        for bout in w.bouts
    }
    found = []
    for bout in dataset.counted_fights.values():
        if bout.bout_id == exclude:
            continue
        for man, rival in (bout.boxers, bout.boxers[::-1]):
            eras = era.get((bout.bout_id, man)), era.get((bout.bout_id, rival))
            who = bout.bout_id, man, rival, *eras, bout.rounds_fought
            punches = bout.punches.get(man)
            if what == KNOCKDOWNS:
                if bout.knockdowns_scored:
                    found.append(Row(*who, knockdowns=bout.knockdowns_scored[man]))
            elif punches and punches.thrown and punches.landed:
                found.append(Row(*who, punches.thrown, punches.landed))
    return found


@dataclass(frozen=True)
class Fit:
    average: float
    effects: dict[tuple[str, str], float]
    # How unsure the average and the effects are, together (a covariance, in that order).
    unsure: np.ndarray | None = None

    def nudged(self, luck: np.ndarray) -> Fit:
        """Another fit the same fights allow. `luck` is one standard normal draw per number."""
        assert self.unsure is not None
        steps = np.linalg.cholesky(self.unsure + 1e-12 * np.eye(len(luck))) @ luck
        moved = {key: value + float(d) for (key, value), d in zip(self.effects.items(), steps[1:], strict=True)}
        return Fit(self.average + float(steps[0]), moved)

    def level(self, side: str, man: str, era: str | None) -> float:
        """The average plus one man's effect: "own" on what he does, "rival" on what he allows."""
        return (
            self.average
            + self.effects.get((side, man), 0.0)
            + self.effects.get((f"{side} era", era or ""), 0.0)
        )

    def forecast(self, row: Row) -> float:
        mine = self.level("own", row.man, row.era)
        return mine + self.level("rival", row.rival, row.rival_era) - self.average


def _most_likely(x: np.ndarray, pulls: np.ndarray, seen: np.ndarray, rounds: np.ndarray) -> np.ndarray:
    """Effects that best explain counts of rare events (Poisson), by Newton's method."""
    found = np.zeros(x.shape[1])
    found[0] = math.log(12.0 * seen.sum() / rounds.sum())
    for _ in range(60):
        expected = rounds / 12.0 * np.exp(x @ found)
        step = np.linalg.solve(
            x.T @ (x * expected[:, None]) + np.diag(pulls), x.T @ (seen - expected) - pulls * found
        )
        size = float(np.abs(step).max())
        found += step * min(1.0, 2.0 / max(size, 1e-9))
        if size < 1e-7:
            return found
    raise RuntimeError("the knockdown fit did not settle")


def fit(data: list[Row], what: str, pull: tuple[float, float, float] | None = None) -> Fit:
    """Ridge regression, weighted by rounds fought. The average itself is not pulled."""
    own, rival, era = pull or PULL[what]
    keys: dict[tuple[str, str], float] = {}
    for r in data:
        for man in (r.man, r.rival):
            keys[("own", man)], keys[("rival", man)] = own, rival
        for name in (r.era, r.rival_era):
            if name:
                keys[("own era", name)], keys[("rival era", name)] = era * own, era * rival
    column = {key: i + 1 for i, key in enumerate(keys)}
    x = np.zeros((len(data), len(keys) + 1))
    x[:, 0] = 1.0
    for i, r in enumerate(data):
        x[i, column[("own", r.man)]] = x[i, column[("rival", r.rival)]] = 1.0
        if r.era:
            x[i, column[("own era", r.era)]] = 1.0
        if r.rival_era:
            x[i, column[("rival era", r.rival_era)]] = 1.0
    pulls = np.array([1e-9, *keys.values()])
    if what == KNOCKDOWNS:
        seen, rounds = (np.array([getattr(r, k) for r in data]) for k in ("knockdowns", "rounds"))
        solved = _most_likely(x, pulls, seen, rounds)
        expected = rounds / 12.0 * np.exp(x @ solved)
        unsure = np.linalg.inv(x.T @ (x * expected[:, None]) + np.diag(pulls))
    else:
        w = np.array([r.weight for r in data])
        y = np.array([r.seen(what) for r in data])
        system = x.T @ (x * w[:, None]) + np.diag(pulls)
        solved = np.linalg.solve(system, x.T @ (w * y))
        # A pull is a prior, so what is left over, pulls included, sizes one night's stray.
        left_over = float(np.sum(w * (y - x @ solved) ** 2) + np.sum(pulls * solved**2))
        unsure = left_over / (len(data) - 1) * np.linalg.inv(system)
    return Fit(float(solved[0]), {key: float(solved[i]) for key, i in column.items()}, unsure)


def forecasts(
    data: list[Row], what: str, held_out: set[str], pull: tuple[float, float, float] | None = None
) -> list[tuple[Row, float]]:
    """A forecast of every fight, with all meetings of the same two men hidden.

    Held-out fights are neither forecast nor learned from: this sets numbers every fight shares.
    """
    out = []
    for pair in dict.fromkeys(frozenset((r.man, r.rival)) for r in data):
        known = [r for r in data if {r.man, r.rival} != pair and r.bout_id not in held_out]
        men = {m for r in known for m in (r.man, r.rival)}
        if not pair <= men:
            continue  # one of them fights nobody else, so there is nothing to forecast from
        fitted = fit(known, what, pull)
        out += [
            (r, fitted.forecast(r))
            for r in data
            if {r.man, r.rival} == pair and r.bout_id not in held_out
        ]
    return out


def misses(
    data: list[Row], what: str, held_out: set[str], pull: tuple[float, float, float] | None = None
) -> list[tuple[Row, float]]:
    """How far each fight strayed from its forecast. Punches only."""
    return [(r, r.seen(what) - told) for r, told in forecasts(data, what, held_out, pull)]


def surprise(row: Row, forecast: float) -> float:
    """How unlikely the knockdowns were under the forecast: minus the log of their chance."""
    expected = row.rounds / 12.0 * math.exp(forecast)
    return expected - row.knockdowns * math.log(expected) + math.lgamma(row.knockdowns + 1)


def typical(found: list[tuple[Row, float]]) -> float:
    return math.sqrt(sum(r.weight * e * e for r, e in found) / len(found))


def typical_miss(
    dataset: RepoDataset, what: str, pull: tuple[float, float, float] | None = None
) -> float:
    """Lower is better. Punches: the usual stray, in logs. Knockdowns: the average surprise."""
    held_out = {b.bout_id for b in dataset.validation.holdout_bouts}
    data = rows(dataset, what)
    if what == KNOCKDOWNS:
        return float(np.mean([surprise(*f) for f in forecasts(data, what, held_out, pull)]))
    return typical(misses(data, what, held_out, pull))


def choose(dataset: RepoDataset, what: str) -> tuple[float, float, float]:
    return min(GRID, key=lambda pull: typical_miss(dataset, what, pull))


def _power_over_total(bouts: list[BoutTotals], man: str | None) -> float | None:
    """How much better power punches land than punches overall. None if too few fights say."""
    full = [
        c
        for b in bouts
        for name, c in b.punches.items()
        if man in (None, name) and None not in (c.thrown, c.landed, c.power_thrown, c.power_landed)
    ]
    if man and (len(full) < 2 or 2 * len(full) < len(bouts)):
        return None
    thrown, landed, power_thrown, power_landed = (
        sum(getattr(c, k) for c in full)
        for k in ("thrown", "landed", "power_thrown", "power_landed")
    )
    return (power_landed / power_thrown) / (landed / thrown)


def _fits(dataset: RepoDataset, exclude: str | None = None) -> dict[str, Fit]:
    data = rows(dataset, exclude=exclude)
    downs = rows(dataset, KNOCKDOWNS, exclude=exclude)
    return {
        what: fit(downs if what == KNOCKDOWNS else data, what)
        for what in (OUTPUT, ACCURACY, KNOCKDOWNS)
    }


def adjusted_rates(
    dataset: RepoDataset, *, exclude: str | None = None, fits: dict[str, Fit] | None = None
) -> dict[str, dict[str, float]]:
    """fighter_id -> metric -> value, for every fighter with a window, and the league average.

    `exclude` hides one bout, so that it can be predicted without using its own counts. `fits` are
    used in place of the best ones.
    """
    fits = fits or _fits(dataset, exclude)
    output, accuracy, knockdowns = (fits[k] for k in (OUTPUT, ACCURACY, KNOCKDOWNS))
    known = {man for side, man in output.effects if side == "own"}
    fights = {k: b for k, b in dataset.counted_fights.items() if k != exclude}
    everyones = _power_over_total(list(fights.values()), None)
    assert everyones is not None

    def percent(log_odds: float) -> float:
        return 100.0 / (1.0 + math.exp(-log_odds))

    def metrics(man: str, era: str | None, power: float) -> dict[str, float]:
        connect = percent(accuracy.level("own", man, era))
        values = {
            "punches_thrown_per_round": math.exp(output.level("own", man, era)),
            "total_connect_pct": connect,
            "power_connect_pct": power * connect,
            "opponent_connect_pct": percent(accuracy.level("rival", man, era)),
            "opponent_punches_thrown_per_round": math.exp(output.level("rival", man, era)),
        }
        return {
            **{name: round(value, 1) for name, value in values.items()},
            "knockdown_rate_per_12_rounds": round(math.exp(knockdowns.level("own", man, era)), 2),
        }

    found = {dataset.league_average.fighter_id: metrics("", None, everyones)}
    for fighter_id, window in dataset.validation.baseline_windows.items():
        if window.boxer in known:
            bouts = [fights[b] for b in window.bouts if b in fights]
            power = _power_over_total(bouts, window.boxer) or everyones
            found[fighter_id] = metrics(window.boxer, fighter_id, power)
    return found


def plausible_rates(dataset: RepoDataset, count: int, seed: int) -> list[dict[str, dict[str, float]]]:
    """`count` versions of `adjusted_rates` that so few fights allow, in mirrored pairs.

    A man's numbers move together the way the fit ties them together. Each pair errs by the same amount in
    opposite directions, so the errors average nothing.
    """
    best, rng = _fits(dataset), np.random.default_rng(seed)
    found = []
    for _ in range((count + 1) // 2):
        luck = {what: rng.standard_normal(len(f.effects) + 1) for what, f in best.items()}
        found += [
            adjusted_rates(dataset, fits={k: f.nudged(side * luck[k]) for k, f in best.items()})
            for side in (1.0, -1.0)
        ]
    return found[:count]


def with_rates(fighter: FighterProfile, found: dict[str, dict[str, float]]) -> FighterProfile:
    """Copy of `fighter` on these rates. A value verified against bout rows is left alone."""
    clone = copy.deepcopy(fighter)
    for name, value in found.get(fighter.fighter_id, {}).items():
        metric = getattr(clone.empirical_baselines, name)
        if metric.status != VerificationStatus.VERIFIED:
            metric.value = value
    return clone


def simulated_miss(dataset: RepoDataset, *, num_bouts: int = 4000) -> dict[str, float]:
    """How far simulated nights stray from a man's rates, in the units of `typical_miss`.

    Averaged over every fighter against average opposition. The night sigmas in the stance matrix
    are set so that this equals what real fights show, luck already in the engine included.
    """
    from engine.simulate import matchup_norms, run_monte_carlo

    strays: dict[str, list[float]] = {OUTPUT: [], ACCURACY: []}
    league = dataset.league_average
    for fighter in dataset.all_fighters.values():
        probe: dict = {"trace": []}
        run_monte_carlo(
            dataset,
            fighter_a=fighter,
            fighter_b=league,
            norms=matchup_norms(dataset, fighter, league),
            num_bouts=num_bouts,
            probe=probe,
        )
        fought = np.sum([r["active"] for r in probe["trace"]], axis=0)
        thrown, landed = (
            np.sum([np.where(r["active"], r[key][:, 0], 0.0) for r in probe["trace"]], axis=0)
            for key in ("thrown", "landed")
        )
        weight, base = np.minimum(1.0, fought / 12.0), fighter.empirical_baselines
        rate = base.total_connect_pct.value / 100.0
        for what, seen, usual in (
            (OUTPUT, np.log(thrown / fought), math.log(base.punches_thrown_per_round.value)),
            (ACCURACY, np.log(landed / (thrown - landed)), math.log(rate / (1.0 - rate))),
        ):
            strays[what].append(float(np.mean(weight * (seen - usual) ** 2)))
    return {what: math.sqrt(sum(found) / len(found)) for what, found in strays.items()}


def stale_values(dataset: RepoDataset) -> list[str]:
    """Fighter-file values that no longer match the counted fights."""
    found = adjusted_rates(dataset)
    files = {**dataset.all_fighters, "league average": dataset.league_average}
    return [
        f"'{where}' {name} is {metric.value}; the counted fights give {value} (make adjusted)."
        for where, fighter in files.items()
        for name, value in found.get(fighter.fighter_id, {}).items()
        if (metric := getattr(fighter.empirical_baselines, name)).status
        != VerificationStatus.VERIFIED
        and abs(metric.value - value) > 1e-6
    ]


def main(argv: list[str] | None = None) -> int:
    from engine.loader import load_repo_dataset

    parser = argparse.ArgumentParser(description="Fighter rates adjusted for their opponents.")
    parser.add_argument("--choose", action="store_true", help="Search again for the best pull.")
    dataset = load_repo_dataset()
    if parser.parse_args(argv).choose:
        for what, pull in PULL.items():
            print(f"[adjusted] {what}: best pull {choose(dataset, what)}, in use {pull}")
    for what, (own, _, era) in PULL.items():
        print(
            f"[adjusted] {what}: typical miss {typical_miss(dataset, what):.3f}, "
            f"{typical_miss(dataset, what, (own, OFF, era)):.3f} if opponents are ignored"
        )
    simulated = ", ".join(f"{what} {miss:.3f}" for what, miss in simulated_miss(dataset).items())
    print(f"[adjusted] simulated nights stray by: {simulated}")
    for fighter_id, metrics in adjusted_rates(dataset).items():
        print(f"\n{fighter_id}")
        for name, value in metrics.items():
            print(f"    {name:34} {value}")
    stale = stale_values(dataset)
    print("\n" + ("\n".join(stale) or "Every fighter file matches."))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
