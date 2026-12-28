"""Duplicate-key-safe YAML loader & Golden-Path Matchup bundle loader (v0.3)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel

from engine.punch_totals import BoutTotals, load_linking_fights, load_punch_totals
from engine.schemas import (
    BoutObservation,
    CampEcosystemProfile,
    FighterProfile,
    Film3dScene,
    HistoricalBacktestsDataset,
    MatchupManifest,
    MechanismsDataset,
    ModelParametersDataset,
    StanceMatrixDataset,
    StoryboardDataset,
    ValidationProtocol,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MATCHUP = "pacquiao-mayweather"


class UniqueKeySafeLoader(yaml.SafeLoader):
    """YAML SafeLoader subclass that fails fast on duplicate mapping keys."""


def _construct_mapping_no_duplicates(
    loader: yaml.SafeLoader, node: yaml.nodes.MappingNode, deep: bool = False
) -> dict[Any, Any]:
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise ValueError(f"Duplicate YAML key '{key}' at line {key_node.start_mark.line + 1}.")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeySafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_mapping_no_duplicates,
)


@dataclass(frozen=True)
class RepoDataset:
    """Slot-agnostic typed dataset bundle loaded from a matchup manifest."""

    root: Path
    matchup: MatchupManifest
    fighter_a: FighterProfile
    fighter_b: FighterProfile
    camp_a: CampEcosystemProfile
    camp_b: CampEcosystemProfile
    stance_matrix: StanceMatrixDataset
    league_average: FighterProfile
    mechanisms: MechanismsDataset
    parameters: ModelParametersDataset
    backtests: HistoricalBacktestsDataset
    storyboard: StoryboardDataset
    film3d_scenes: list[Film3dScene]
    all_fighters: dict[str, FighterProfile]
    validation: ValidationProtocol
    bout_observations: dict[str, BoutObservation]
    counted_fights: dict[str, BoutTotals]


def load_yaml_raw(path: Path) -> Any:
    """Parse a YAML file safely while rejecting duplicate mapping keys."""
    with path.open("r", encoding="utf-8") as handle:
        return yaml.load(handle, Loader=UniqueKeySafeLoader)


def load_model[T: BaseModel](path: Path, model_cls: type[T]) -> T:
    """Load and validate a single YAML file into a Pydantic v2 model."""
    raw = load_yaml_raw(path)
    return model_cls.model_validate(raw)


def load_bout_observations(root: Path) -> dict[str, BoutObservation]:
    """Load data/bouts/*.yaml, keyed by bout_id (which must equal the file name)."""
    bouts: dict[str, BoutObservation] = {}
    for path in sorted((root / "data" / "bouts").glob("*.yaml")):
        bout = load_model(path, BoutObservation)
        if bout.bout_id != path.stem:
            raise ValueError(f"{path.name}: bout_id '{bout.bout_id}' must match the file name.")
        bouts[bout.bout_id] = bout
    return bouts


def load_repo_dataset(
    root: Path = REPO_ROOT,
    matchup_slug: str = DEFAULT_MATCHUP,
) -> RepoDataset:
    """Load and validate an entire matchup bundle and all fighter profiles."""
    matchup_dir = root / "matchups" / matchup_slug
    manifest = load_model(matchup_dir / "matchup.yaml", MatchupManifest)

    fighters_dir = root / "fighters"
    all_fighters: dict[str, FighterProfile] = {}
    for fighter_path in sorted(fighters_dir.glob("*.yaml")):
        rel = str(fighter_path.relative_to(root))
        all_fighters[rel] = load_model(fighter_path, FighterProfile)

    return RepoDataset(
        root=root,
        matchup=manifest,
        fighter_a=load_model(root / manifest.fighter_a.fighter_file, FighterProfile),
        fighter_b=load_model(root / manifest.fighter_b.fighter_file, FighterProfile),
        camp_a=load_model(root / manifest.fighter_a.camp_file, CampEcosystemProfile),
        camp_b=load_model(root / manifest.fighter_b.camp_file, CampEcosystemProfile),
        stance_matrix=load_model(root / manifest.sport_matrix_file, StanceMatrixDataset),
        league_average=load_model(root / manifest.league_average_file, FighterProfile),
        mechanisms=load_model(root / manifest.mechanisms_file, MechanismsDataset),
        parameters=load_model(root / manifest.parameters_file, ModelParametersDataset),
        backtests=load_model(root / manifest.backtests_file, HistoricalBacktestsDataset),
        storyboard=load_model(root / manifest.storyboard_file, StoryboardDataset),
        film3d_scenes=[load_model(root / f, Film3dScene) for f in manifest.film3d_scene_files],
        all_fighters=all_fighters,
        validation=load_model(root / manifest.validation_file, ValidationProtocol),
        bout_observations=load_bout_observations(root),
        counted_fights={**load_punch_totals(root), **load_linking_fights(root)},
    )
