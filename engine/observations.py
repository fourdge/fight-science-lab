"""Derive fighter baselines from observed bout rows, and freeze the validation protocol.

What is counted, and what a predicted bout may not touch, is part of the pre-registered protocol:
CI refuses a PR that changes this file together with fighter data or the model. How counts are
adjusted for opponents is part of the model being tested (engine/adjusted_rates.py), so rows go
through the same adjustment as published totals and mean the same thing to the simulator.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import sys
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

from engine.adjusted_rates import adjusted_rates, with_rates
from engine.punch_totals import BoutTotals, Counts
from engine.schemas import BoutObservation, FighterProfile, ValidationProtocol

if TYPE_CHECKING:
    from engine.loader import RepoDataset

# metric -> allowed gap between a 'verified' YAML value and the value derived from rows
TOLERANCE: dict[str, float] = {
    "punches_thrown_per_round": 0.1,
    "total_connect_pct": 0.1,
    "power_connect_pct": 0.1,
    "opponent_connect_pct": 0.1,
    "opponent_punches_thrown_per_round": 0.1,
    "body_shot_share_of_landed": 0.01,
    "late_round_output_retention_ratio": 0.01,
    "knockdown_rate_per_12_rounds": 0.01,
}

# Fields that describe how well the roster is sourced, not what it commits us to.
_UNFROZEN = {"title", "status", "provenance_url", "verification_note", "evidence_tier"}


def protocol_digest(protocol: ValidationProtocol) -> str:
    """SHA-256 over every binding field: roster, windows, opponent policy and pass marks."""
    body = protocol.model_dump(mode="json", exclude=_UNFROZEN)
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()


def mismatch(bout: BoutObservation, counted: BoutTotals | None) -> str | None:
    """Why a table cannot stand in for the published totals of the same fight."""
    if counted is None:
        return f"'{bout.bout_id}' has no entry in data/punch_totals.yaml to say how long it lasted"
    if set(bout.boxers) != set(counted.boxers):
        return f"'{bout.bout_id}' names {bout.boxers}, the published totals {counted.boxers}"
    if math.ceil(counted.rounds_fought) != bout.result.ending_round:
        return (
            f"'{bout.bout_id}' ends in round {bout.result.ending_round}, "
            f"the published totals after {counted.rounds_fought} rounds"
        )
    return None


def counts_from_rows(dataset: RepoDataset) -> RepoDataset:
    """Round-by-round tables in place of published totals, for every fight that has one."""
    counted = dict(dataset.counted_fights)
    for bout_id, bout in dataset.bout_observations.items():
        if not bout.punch_rounds or mismatch(bout, counted.get(bout_id)):
            continue
        sums = {
            man: {
                name: sum(getattr(p, name) for p in bout.punch_rounds if p.boxer == man)
                for name in (*Counts.model_fields, "knockdowns_scored")
            }
            for man in bout.boxers
        }
        downs = {man: found.pop("knockdowns_scored") for man, found in sums.items()}
        counted[bout_id] = counted[bout_id].model_copy(
            update={
                "punches": {man: Counts(**found) for man, found in sums.items()},
                "sources": sorted({p.source_url for p in bout.punch_rounds}),
                "knockdowns_scored": downs,
                "knockdowns_source": bout.punch_rounds[-1].source_url,
            }
        )
    return replace(dataset, counted_fights=counted)


def derive_baselines(
    dataset: RepoDataset, fighter_id: str, *, exclude: str | None = None
) -> tuple[dict[str, float], list[str]]:
    """Return (metric -> value, problems). Any problem means no values at all.

    Every bout in the window must have a file, so a researcher cannot keep only the
    bouts that flatter a fighter. `exclude` drops the bout being predicted.

    Punch and knockdown rates are what he would do against an average opponent, the units the
    simulator reads. Body share and late fade are plain shares of his own rows.
    """
    protocol, bouts = dataset.validation, dataset.bout_observations
    window = protocol.baseline_windows.get(fighter_id)
    if window is None:
        return {}, [f"no baseline window for '{fighter_id}'"]

    wanted = [b for b in window.bouts if b != exclude]
    missing = [b for b in wanted if b not in bouts]
    if missing:
        return {}, [f"missing data/bouts/{b}.yaml" for b in missing]
    wrong = [b for b in wanted if window.boxer not in bouts[b].boxers]
    if wrong:
        return {}, [f"bout '{b}' does not include boxer '{window.boxer}'" for b in wrong]

    usable = [bouts[b] for b in wanted if bouts[b].punch_rounds]
    if len(usable) < protocol.min_window_bouts:
        return {}, [f"only {len(usable)} bouts with punch data; need {protocol.min_window_bouts}"]
    clashes = [mismatch(b, dataset.counted_fights.get(b.bout_id)) for b in usable]
    if any(clashes):
        return {}, [clash for clash in clashes if clash]

    body = body_base = 0
    early: list[int] = []
    late: list[int] = []
    for bout in usable:
        stopped = bout.result.method == "stoppage"
        mine = [p for p in bout.punch_rounds if p.boxer == window.boxer]
        if not (sum(p.landed for p in mine) and sum(p.power_thrown for p in mine)):
            return {}, [f"rows for '{bout.bout_id}' lack punches"]
        with_body = [p for p in mine if p.body_landed is not None]
        body += sum(p.body_landed for p in with_body)
        body_base += sum(p.landed for p in with_body)
        # A stoppage's last round is partial, so it says nothing about his usual pace.
        full = [p for p in mine if not (stopped and p.round == bout.result.ending_round)]
        if any(p.round >= 9 for p in full):
            early += [p.thrown for p in full if p.round <= 4]
            late += [p.thrown for p in full if 9 <= p.round <= 12]

    if not (body_base and sum(early)):
        return {}, ["rows lack body shots or a bout reaching round 9"]

    return {
        **adjusted_rates(counts_from_rows(dataset), exclude=exclude)[fighter_id],
        "body_shot_share_of_landed": body / body_base,
        "late_round_output_retention_ratio": (sum(late) / len(late)) / (sum(early) / len(early)),
    }, []


def _on(fighter: FighterProfile, values: dict[str, float]) -> FighterProfile:
    clone = copy.deepcopy(fighter)
    for name, value in values.items():
        getattr(clone.empirical_baselines, name).value = round(value, 4)
    return clone


def with_derived_baselines(
    dataset: RepoDataset, fighter: FighterProfile, *, exclude: str
) -> tuple[FighterProfile, list[str]]:
    """Copy of `fighter` whose baselines ignore the bout being predicted.

    Returns the profile unchanged, with the reasons, while the rows are incomplete.
    """
    values, problems = derive_baselines(dataset, fighter.fighter_id, exclude=exclude)
    return (fighter, problems) if problems else (_on(fighter, values), [])


def _whole_fight_baselines(
    dataset: RepoDataset, fighter_id: str, *, exclude: str
) -> tuple[dict[str, float], list[str]]:
    """The same rates from published whole-fight totals, for want of round-by-round rows.

    Totals cannot say where punches landed or when he tired, so he gets the average man's body share and
    late fade. His file's own values are not used, because some were checked against held-out bouts.
    """
    protocol = dataset.validation
    window = protocol.baseline_windows.get(fighter_id)
    if window is None:
        return {}, [f"no baseline window for '{fighter_id}'"]
    dataset = counts_from_rows(dataset)
    wanted = [b for b in window.bouts if b != exclude]
    counts = [dataset.counted_fights[b].punches.get(window.boxer) for b in wanted if b in dataset.counted_fights]
    usable = [c for c in counts if c and c.thrown and c.landed]
    if len(usable) < protocol.min_window_bouts:
        found = f"{fighter_id} has punch counts for {len(usable)} of {len(wanted)} window bouts"
        return {}, [f"{found}; need {protocol.min_window_bouts}"]
    average = dataset.league_average.empirical_baselines
    shared = ("body_shot_share_of_landed", "late_round_output_retention_ratio")
    return {
        **adjusted_rates(dataset, exclude=exclude)[fighter_id],
        **{name: getattr(average, name).value for name in shared},
    }, []


def forecast_baselines(
    dataset: RepoDataset, fighter: FighterProfile, *, exclude: str
) -> tuple[FighterProfile, list[str]]:
    """What a held-out forecast may know about `fighter`: from rows if they are complete, else from totals."""
    window = dataset.validation.baseline_windows.get(fighter.fighter_id)
    tables = [dataset.bout_observations.get(b) for b in (window.bouts if window else []) if b != exclude]
    clashes = [mismatch(b, dataset.counted_fights.get(b.bout_id)) for b in tables if b]
    if any(clashes):  # a wrong table is an error to fix, not a reason to fall back
        return fighter, [clash for clash in clashes if clash]
    profile, problems = with_derived_baselines(dataset, fighter, exclude=exclude)
    if not problems:
        return profile, []
    values, problems = _whole_fight_baselines(dataset, fighter.fighter_id, exclude=exclude)
    return (fighter, problems) if problems else (_on(fighter, values), [])


def _not_to_be_seen(dataset: RepoDataset, bout_id: str) -> set[str]:
    """The bout being predicted and, if it is held out, the opponent's fights outside his frozen window.

    Those windows hold earlier fights only, so nothing he did later may help to forecast him. A headline
    fighter's window spans his peak on purpose, and he keeps all of it but the bout itself.
    """
    protocol, hidden = dataset.validation, {bout_id}
    for spec in protocol.holdout_bouts:
        if spec.bout_id != bout_id:
            continue
        for fighter_id in {spec.fighter_a_id, spec.fighter_b_id} & set(
            protocol.holdout_opponent_policy.fighter_ids
        ):
            window = protocol.baseline_windows[fighter_id]
            hidden |= {
                k
                for k, b in dataset.counted_fights.items()
                if window.boxer in b.boxers and k not in window.bouts
            }
    return hidden


def without_bout(dataset: RepoDataset, bout_id: str) -> RepoDataset:
    """The dataset as if nobody had counted this bout: every rate fitted again, the average man's too.

    A held-out opponent's later fights are hidden with it. A verified fighter value is left for
    `with_derived_baselines`, which says when it cannot be.
    """
    dataset, hidden = counts_from_rows(dataset), _not_to_be_seen(dataset, bout_id)
    dataset = replace(
        dataset, counted_fights={k: b for k, b in dataset.counted_fights.items() if k not in hidden}
    )
    unseen = adjusted_rates(dataset)
    average = dataset.league_average
    return replace(
        dataset,
        league_average=_on(average, unseen[average.fighter_id]),
        all_fighters={k: with_rates(f, unseen) for k, f in dataset.all_fighters.items()},
    )


def main(argv: list[str] | None = None) -> int:
    from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, load_repo_dataset

    parser = argparse.ArgumentParser(description="Print baselines derived from data/bouts/.")
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP)
    parser.add_argument("--digest", action="store_true", help="Print the protocol digest.")
    args = parser.parse_args(argv)

    dataset = load_repo_dataset(Path(REPO_ROOT), matchup_slug=args.matchup)
    if args.digest:
        print(protocol_digest(dataset.validation))
        return 0
    for fighter_id in dataset.validation.baseline_windows:
        values, problems = derive_baselines(dataset, fighter_id)
        print(f"[derive] {fighter_id}")
        for name, value in values.items():
            print(f"    {name}: {value:.3f}")
        if problems:
            more = f" (+{len(problems) - 1} more)" if len(problems) > 1 else ""
            print(f"    PENDING: {problems[0]}{more}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
