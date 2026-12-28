"""What published whole-fight punch counts say about each fighter's rates.

These are raw averages. fighters/*.yaml holds the same counts adjusted for the opponents they were
earned against (engine/adjusted_rates.py). Only round-by-round rows (data/bouts/) can turn a value
"verified", so nothing here can.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field, model_validator

from engine.schemas import EvidenceTier, StrictModel

RATES = (
    "punches_thrown_per_round",
    "total_connect_pct",
    "power_connect_pct",
    "opponent_connect_pct",
    "knockdown_rate_per_12_rounds",
)


class Counts(StrictModel):
    """One boxer's punches in one fight. A count nobody printed is left out."""

    thrown: int | None = Field(default=None, ge=0)
    landed: int | None = Field(default=None, ge=0)
    power_thrown: int | None = Field(default=None, ge=0)
    power_landed: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _possible(self) -> Counts:
        for part, whole in (
            (self.landed, self.thrown),
            (self.power_landed, self.power_thrown),
            (self.power_landed, self.landed),
            (self.power_thrown, self.thrown),
        ):
            if part is not None and whole is not None and part > whole:
                raise ValueError(f"impossible counts: {part} out of {whole}")
        return self


class WeakCounts(StrictModel):
    """Counts found only on a blog, a forum or Wikipedia. Leads, never used."""

    punches: dict[str, Counts]
    sources: list[str] = Field(min_length=1)


class BoutTotals(StrictModel):
    bout_id: str
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    boxers: list[str] = Field(min_length=2, max_length=2)
    rounds_fought: float = Field(gt=0, le=12)
    punches: dict[str, Counts] = Field(default_factory=dict)
    sources: list[str] = Field(default_factory=list)
    only_weak: WeakCounts | None = None
    knockdowns_scored: dict[str, int] | None = None
    knockdowns_source: str | None = None
    technical_decision: bool = False  # cut short by a cut and scored: neither the distance nor a stoppage
    note: str | None = None

    @model_validator(mode="after")
    def _sourced(self) -> BoutTotals:
        if bool(self.punches) != bool(self.sources):
            raise ValueError(f"{self.bout_id}: punches need sources, and sources need punches")
        if (self.knockdowns_scored is None) != (self.knockdowns_source is None):
            raise ValueError(f"{self.bout_id}: knockdowns need a source")
        if self.knockdowns_scored is not None and set(self.knockdowns_scored) != set(self.boxers):
            raise ValueError(f"{self.bout_id}: give knockdowns for both men, even if none")
        weak = self.only_weak.punches if self.only_weak else {}
        for named in (self.punches, weak):
            if not set(named) <= set(self.boxers):
                raise ValueError(f"{self.bout_id}: counts for someone who was not in the fight")
        urls = [*self.sources, *(self.only_weak.sources if self.only_weak else [])]
        if any(not u.startswith("https://") for u in [*urls, self.knockdowns_source or "https://"]):
            raise ValueError(f"{self.bout_id}: sources must be https links")
        return self

    @property
    def ended_early(self) -> bool:
        """Stopped before the last bell. Every counted fight was made for 12 rounds."""
        return self.rounds_fought < 12 and not self.technical_decision


class PunchTotals(StrictModel):
    schema_version: str
    title: str
    evidence_tier: EvidenceTier
    bouts: list[BoutTotals]


class HandRead(StrictModel):
    """A BoxRec page on the reading list. It counts for its own fight once a person has read it."""

    url: str = Field(pattern=r"^https://boxrec\.com/wiki/")
    bout_id: str
    take: Literal["judges' cards", "punch totals"]
    read_on: str | None = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    not_used: str | None = Field(default=None, min_length=20)

    @model_validator(mode="after")
    def _read_first(self) -> HandRead:
        if self.not_used and not self.read_on:
            raise ValueError(f"{self.bout_id}: a page nobody read cannot be ruled out")
        return self


class ReadingList(StrictModel):
    schema_version: str
    title: str
    pages: list[HandRead]


def _load(path: Path) -> dict[str, BoutTotals]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return {b.bout_id: b for b in PunchTotals.model_validate(raw).bouts}


def load_punch_totals(root: Path) -> dict[str, BoutTotals]:
    """The fights in a baseline window."""
    return _load(root / "data" / "punch_totals.yaml")


def load_linking_fights(root: Path) -> dict[str, BoutTotals]:
    """Other fights by the same men, used only to judge their opponents."""
    return _load(root / "data" / "linking_fights.yaml")


def load_read_by_hand(root: Path) -> list[HandRead]:
    raw = yaml.safe_load((root / "data" / "read_by_hand.yaml").read_text(encoding="utf-8"))
    return ReadingList.model_validate(raw).pages


def rates(boxer: str, bouts: list[BoutTotals]) -> dict[str, tuple[float, int]]:
    """Rate -> (value, fights behind it), pooling every fight that has both counts.

    Treat a knockdown rate with fights missing as too high: reports always mention a knockdown,
    and rarely say there were none.
    """

    def pooled(top: str, bottom: str, mine: bool) -> tuple[float, int] | None:
        pairs = [
            (getattr(c, top), getattr(c, bottom))
            for b in bouts
            for name, c in b.punches.items()
            if (name == boxer) is mine
        ]
        pairs = [(t, n) for t, n in pairs if t is not None and n is not None]
        return (
            (100.0 * sum(t for t, _ in pairs) / sum(n for _, n in pairs), len(pairs))
            if pairs
            else None
        )

    paced = [
        (b.punches[boxer].thrown, b.rounds_fought)
        for b in bouts
        if boxer in b.punches and b.punches[boxer].thrown is not None
    ]
    dropped = [(b.knockdowns_scored[boxer], b.rounds_fought) for b in bouts if b.knockdowns_scored]
    found = {
        "punches_thrown_per_round": (
            sum(t for t, _ in paced) / sum(r for _, r in paced),
            len(paced),
        )
        if paced
        else None,
        "total_connect_pct": pooled("landed", "thrown", True),
        "power_connect_pct": pooled("power_landed", "power_thrown", True),
        "opponent_connect_pct": pooled("landed", "thrown", False),
        "knockdown_rate_per_12_rounds": (
            12.0 * sum(k for k, _ in dropped) / sum(r for _, r in dropped),
            len(dropped),
        )
        if dropped
        else None,
    }
    return {name: value for name, value in found.items() if value is not None}


def main() -> int:
    from engine.loader import REPO_ROOT, load_repo_dataset

    dataset = load_repo_dataset(Path(REPO_ROOT))
    bouts = load_punch_totals(Path(REPO_ROOT))
    fighters = {f.fighter_id: f for f in dataset.all_fighters.values()}
    print("Fighter files (adjusted for opponents) against raw published averages. Nothing is changed.")
    for fighter_id, window in dataset.validation.baseline_windows.items():
        fighter = fighters.get(fighter_id)
        found = rates(window.boxer, [bouts[b] for b in window.bouts])
        print(f"\n{fighter_id}  ({len(window.bouts)} fights in its window)")
        for name in RATES:
            ours = (
                f"{getattr(fighter.empirical_baselines, name).value:7.2f}" if fighter else "   none"
            )
            real = "   none"
            if name in found:
                value, fights = found[name]
                thin = "  TOO FEW" if fights < 2 or 2 * fights < len(window.bouts) else ""
                real = f"{value:7.2f}  from {fights} of {len(window.bouts)} fights{thin}"
            print(f"    {name:30} file {ours}   published {real}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
