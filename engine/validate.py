"""3-Tier Evidence validator, JSON Schema exporter, and placeholder auditor (v0.3)."""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from engine.adjusted_rates import stale_values
from engine.loader import DEFAULT_MATCHUP, REPO_ROOT, RepoDataset, load_repo_dataset, load_yaml_raw
from engine.observations import TOLERANCE, derive_baselines, protocol_digest
from engine.schemas import (
    BoutObservation,
    CampEcosystemProfile,
    EvidenceTier,
    FighterProfile,
    Film3dScene,
    HistoricalBacktestsDataset,
    MatchupManifest,
    MechanismsDataset,
    ModelParametersDataset,
    StanceMatrixDataset,
    StoryboardDataset,
    ValidationProtocol,
    VerificationStatus,
)


@dataclass(frozen=True)
class PlaceholderFinding:
    """Single audited field still tagged placeholder_needs_citation."""

    file: str
    yaml_path: str
    evidence_tier: str
    note: str


@dataclass
class ValidationReport:
    """Complete result from validating all 4 orthogonal layers and auditing placeholders."""

    valid: bool
    errors: list[str] = field(default_factory=list)
    placeholders: list[PlaceholderFinding] = field(default_factory=list)
    dataset: RepoDataset | None = None

    @property
    def placeholder_count(self) -> int:
        return len(self.placeholders)

    def placeholders_by_tier(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for item in self.placeholders:
            counts[item.evidence_tier] = counts.get(item.evidence_tier, 0) + 1
        return counts


def _walk_placeholders(
    node: Any,
    rel_file: str,
    path_parts: list[str],
    findings: list[PlaceholderFinding],
) -> None:
    """Recursively collect every dict node marked placeholder_needs_citation."""
    if isinstance(node, dict):
        status_val = node.get("status") or node.get("citation_status")
        if status_val == VerificationStatus.PLACEHOLDER_NEEDS_CITATION.value:
            note = str(
                node.get("verification_note")
                or node.get("citation_ref")
                or "Missing verification_note"
            )
            tier = str(node.get("evidence_tier") or "tier_1_empirical")
            yaml_path = ".".join(path_parts) if path_parts else "<root>"
            findings.append(
                PlaceholderFinding(
                    file=rel_file,
                    yaml_path=yaml_path,
                    evidence_tier=tier,
                    note=note,
                )
            )
        for key, value in node.items():
            _walk_placeholders(value, rel_file, [*path_parts, str(key)], findings)
    elif isinstance(node, list):
        for idx, item in enumerate(node):
            item_label = f"[{idx}]"
            if isinstance(item, dict):
                for id_key in (
                    "id",
                    "backtest_id",
                    "zone_id",
                    "mode_id",
                    "fact_id",
                    "scene_id",
                    "beat_id",
                ):
                    if id_key in item:
                        item_label = f"[{item[id_key]}]"
                        break
            next_parts = (
                [*path_parts[:-1], f"{path_parts[-1]}{item_label}"]
                if path_parts
                else [item_label]
            )
            _walk_placeholders(item, rel_file, next_parts, findings)


def _discover_yaml_files(root: Path, matchup_slug: str = DEFAULT_MATCHUP) -> list[Path]:
    """Collect every structured YAML dataset belonging to the repo & active matchup."""
    paths: list[Path] = []
    for folder in (
        root / "fighters",
        root / "sports" / "boxing",
        root / "data" / "camps",
        root / "data" / "psychology",
        root / "matchups" / matchup_slug,
        root / "matchups" / matchup_slug / "scenes3d",
    ):
        if folder.exists():
            paths.extend(sorted(folder.glob("*.yaml")))
    return paths


def audit_placeholders(
    root: Path = REPO_ROOT,
    matchup_slug: str = DEFAULT_MATCHUP,
) -> list[PlaceholderFinding]:
    """Scan all structured YAML files for status: placeholder_needs_citation."""
    findings: list[PlaceholderFinding] = []
    for abs_path in _discover_yaml_files(root, matchup_slug=matchup_slug):
        rel_file = str(abs_path.relative_to(root))
        raw = load_yaml_raw(abs_path)
        _walk_placeholders(raw, rel_file, [], findings)
    return findings


def export_json_schemas(root: Path = REPO_ROOT) -> list[Path]:
    """Export JSON Schemas from Pydantic v2 models into schemas/."""
    schema_dir = root / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)
    mapping = {
        "matchup.schema.json": MatchupManifest,
        "fighter.schema.json": FighterProfile,
        "stance_matrix.schema.json": StanceMatrixDataset,
        "camp.schema.json": CampEcosystemProfile,
        "mechanisms.schema.json": MechanismsDataset,
        "parameters.schema.json": ModelParametersDataset,
        "backtests.schema.json": HistoricalBacktestsDataset,
        "scenes.schema.json": StoryboardDataset,
        "film_scene.schema.json": Film3dScene,
        "bout_observation.schema.json": BoutObservation,
        "validation_protocol.schema.json": ValidationProtocol,
    }
    written: list[Path] = []
    for filename, model_cls in mapping.items():
        target = schema_dir / filename
        target.write_text(json.dumps(model_cls.model_json_schema(), indent=2) + "\n", encoding="utf-8")
        written.append(target)
    return written


def _validate_cross_references(dataset: RepoDataset) -> list[str]:
    """Verify referential integrity across fighters, stance matrix, mechanisms, camps, backtests & storyboard."""
    errors: list[str] = []
    mechanism_ids = {m.id for m in dataset.mechanisms.mechanisms}
    lever_ids = set(dataset.parameters.by_id().keys())
    zone_ids = set(dataset.stance_matrix.zone_map().keys())
    mode_ids = set(dataset.stance_matrix.mode_map().keys())

    # 1. Every fighter's tactical modes must exist in sports/boxing/stance_matrix.yaml
    for rel_path, fighter in dataset.all_fighters.items():
        if fighter.default_tactical_mode not in mode_ids:
            errors.append(
                f"Fighter '{rel_path}' default_tactical_mode '{fighter.default_tactical_mode}' "
                "not found in stance_matrix.yaml."
            )
        for name in ("open_stance_mode", "open_stance_switch_mode"):
            mode_id = getattr(fighter, name)
            if mode_id and mode_id not in mode_ids:
                errors.append(f"Fighter '{rel_path}' {name} '{mode_id}' not found in stance_matrix.yaml.")

    league = dataset.league_average.empirical_baselines
    if league.total_connect_pct.value != league.opponent_connect_pct.value:
        errors.append(
            "league_average: total_connect_pct must equal opponent_connect_pct "
            "(across a division, every punch landed is a punch absorbed)."
        )

    # 2. Shared levers <-> Mechanisms 1-to-1 cross-check
    for lv in dataset.parameters.shared_levers:
        if lv.mechanism_id not in mechanism_ids:
            errors.append(f"Shared lever '{lv.id}' references unknown mechanism_id '{lv.mechanism_id}'.")

    for mech in dataset.mechanisms.mechanisms:
        for pid in mech.model_effect.target_parameter_ids:
            if pid not in lever_ids:
                errors.append(f"Mechanism '{mech.id}' targets unknown lever '{pid}'.")
        for zid in mech.model_effect.affected_zones:
            if zid not in zone_ids:
                errors.append(f"Mechanism '{mech.id}' references unknown zone '{zid}'.")

    # 3. Backtest fighter files must exist in fighters/
    for bout in dataset.backtests.bouts:
        if bout.fighter_a_file not in dataset.all_fighters:
            errors.append(
                f"Backtest '{bout.backtest_id}' fighter_a_file '{bout.fighter_a_file}' not found."
            )
        if bout.fighter_b_file not in dataset.all_fighters:
            errors.append(
                f"Backtest '{bout.backtest_id}' fighter_b_file '{bout.fighter_b_file}' not found."
            )

    # 4. Camp fighter_id alignment
    if dataset.camp_a.fighter_id != dataset.fighter_a.fighter_id:
        errors.append(
            f"camp_a fighter_id '{dataset.camp_a.fighter_id}' does not match "
            f"fighter_a '{dataset.fighter_a.fighter_id}'."
        )
    if dataset.camp_b.fighter_id != dataset.fighter_b.fighter_id:
        errors.append(
            f"camp_b fighter_id '{dataset.camp_b.fighter_id}' does not match "
            f"fighter_b '{dataset.fighter_b.fighter_id}'."
        )

    # 5. Storyboard cross-references & pilot beat timeline integrity
    scenes_by_id = {s.scene_id: s for s in dataset.storyboard.scenes}
    for scene in dataset.storyboard.scenes:
        for mid in scene.linked_mechanism_ids:
            if mid not in mechanism_ids:
                errors.append(
                    f"Scene '{scene.scene_id}' references unknown mechanism_id '{mid}'."
                )

    pilot_beats = []
    for pilot_id in dataset.storyboard.pilot_scene_ids:
        scene = scenes_by_id.get(pilot_id)
        if scene is None:
            errors.append(f"pilot_scene_id '{pilot_id}' not found in storyboard.yaml.")
            continue
        if scene.detail_level != "full_pilot":
            errors.append(f"Pilot scene '{pilot_id}' must have detail_level='full_pilot'.")
        pilot_beats.extend(scene.beats)

    pilot_beats.sort(key=lambda b: b.start_sec)
    if pilot_beats:
        if abs(pilot_beats[0].start_sec - 0.0) > 1e-6:
            errors.append(
                f"First pilot beat must start at 0.0s (found {pilot_beats[0].start_sec}s)."
            )
        for prev, curr in itertools.pairwise(pilot_beats):
            if curr.start_sec < prev.end_sec - 1e-6:
                errors.append(
                    f"Overlapping pilot beats: '{prev.beat_id}' ends at {prev.end_sec}s "
                    f"while '{curr.beat_id}' starts at {curr.start_sec}s."
                )
        final_end = pilot_beats[-1].end_sec
        if abs(final_end - dataset.storyboard.pilot_duration_seconds) > 1e-6:
            errors.append(
                f"Last pilot beat ends at {final_end}s, which does not match "
                f"pilot_duration_seconds ({dataset.storyboard.pilot_duration_seconds}s)."
            )

    return errors


def _validate_protocol(root: Path, dataset: RepoDataset) -> list[str]:
    """Frozen digest, held-out isolation, fixed opponent traits and sourced baselines."""
    errors: list[str] = []
    protocol = dataset.validation

    lock = root / Path(dataset.matchup.validation_file).with_suffix(".lock")
    frozen = lock.read_text(encoding="utf-8").strip() if lock.exists() else None
    if frozen != protocol_digest(protocol):
        errors.append(
            "validation.yaml no longer matches validation.lock: the pre-registered protocol "
            "changed. Do that in its own PR (python -m engine.observations --digest)."
        )

    calibration = {b.backtest_id for b in dataset.backtests.bouts}
    for bout in protocol.holdout_bouts:
        if bout.bout_id in calibration:
            errors.append(f"Held-out bout '{bout.bout_id}' is also a tuning backtest.")

    policy = protocol.holdout_opponent_policy
    fixed = policy.model_dump(exclude={"fighter_ids"})
    for rel_path, fighter in dataset.all_fighters.items():
        if fighter.fighter_id in policy.fighter_ids:
            actual = {
                key: getattr(fighter if hasattr(fighter, key) else fighter.tactical_traits, key)
                for key in fixed
            }
            if actual != fixed:
                errors.append(f"'{rel_path}' must use the frozen holdout_opponent_policy values.")

        derived, problems = derive_baselines(dataset, fighter.fighter_id)
        for name, tolerance in TOLERANCE.items():
            metric = getattr(fighter.empirical_baselines, name)
            where = f"'{rel_path}' {name}"
            if metric.evidence_tier != EvidenceTier.TIER_1_EMPIRICAL:
                errors.append(f"{where} is a measured rate and must stay tier_1_empirical.")
            if metric.status != VerificationStatus.VERIFIED:
                continue
            if problems:
                errors.append(f"{where} says verified but cannot be derived: {problems[0]}.")
            elif abs(metric.value - derived[name]) > tolerance:
                errors.append(f"{where} is {metric.value}; bout rows give {derived[name]:.3f}.")
    return errors + stale_values(dataset)


def validate_repo(
    root: Path = REPO_ROOT,
    matchup_slug: str = DEFAULT_MATCHUP,
) -> ValidationReport:
    """Validate all YAML schemas, 3-Tier Evidence compliance, and audit placeholders."""
    errors: list[str] = []
    dataset: RepoDataset | None = None
    try:
        dataset = load_repo_dataset(root, matchup_slug=matchup_slug)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"Schema validation error: {exc}")

    if dataset is not None:
        errors.extend(_validate_cross_references(dataset))
        errors.extend(_validate_protocol(root, dataset))

    placeholders = audit_placeholders(root, matchup_slug=matchup_slug)
    return ValidationReport(
        valid=len(errors) == 0,
        errors=errors,
        placeholders=placeholders,
        dataset=dataset,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate Fight Science Lab golden-path YAML datasets and 3-Tier Evidence rules."
    )
    parser.add_argument("--matchup", default=DEFAULT_MATCHUP, help="Matchup slug under matchups/.")
    parser.add_argument(
        "--strict",
        "--release-check",
        action="store_true",
        dest="strict",
        help="Block production/release builds if any placeholder_needs_citation fields remain.",
    )
    parser.add_argument(
        "--export-schemas",
        action="store_true",
        help="Export Pydantic v2 JSON Schemas into schemas/.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit machine-readable validation summary as JSON.",
    )
    args = parser.parse_args(argv)

    if args.export_schemas:
        written = export_json_schemas(REPO_ROOT)
        if not args.as_json:
            print(f"[schemas] Exported {len(written)} JSON Schema files to schemas/")

    report = validate_repo(REPO_ROOT, matchup_slug=args.matchup)

    if args.as_json:
        payload = {
            "valid": report.valid,
            "errors": report.errors,
            "placeholder_count": report.placeholder_count,
            "placeholders_by_tier": report.placeholders_by_tier(),
            "placeholders": [
                {
                    "file": p.file,
                    "yaml_path": p.yaml_path,
                    "evidence_tier": p.evidence_tier,
                    "note": p.note,
                }
                for p in report.placeholders
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        if report.valid:
            print(
                "[validate] PASS: All 4 orthogonal layers conform to Pydantic v2, "
                "3-Tier Evidence Standard, and golden-path cross-references."
            )
        else:
            print("[validate] FAIL: Schema or cross-reference errors found:")
            for err in report.errors:
                print(f"  - {err}")

        tier_counts = report.placeholders_by_tier()
        tier_summary = ", ".join(f"{k}={v}" for k, v in sorted(tier_counts.items()))
        print(
            f"[audit] Found {report.placeholder_count} fields tagged "
            f"status='placeholder_needs_citation' ({tier_summary or 'none'}):"
        )
        by_file: dict[str, list[PlaceholderFinding]] = {}
        for item in report.placeholders:
            by_file.setdefault(item.file, []).append(item)
        for rel_file, items in by_file.items():
            print(f"  * {rel_file} ({len(items)} placeholders)")

    if not report.valid:
        return 1
    if args.strict and report.placeholder_count > 0:
        if not args.as_json:
            print(
                f"[validate] STRICT RELEASE GATE FAILED: {report.placeholder_count} "
                "placeholder_needs_citation fields must be verified before production render."
            )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
