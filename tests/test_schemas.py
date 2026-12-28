"""Schema integrity, 3-Tier Evidence Standard, strict URL/YAML-key & isolated placeholder tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from engine.loader import REPO_ROOT, load_repo_dataset, load_yaml_raw
from engine.schemas import (
    AuditableMetric,
    EvidenceTier,
    FighterTacticalTraits,
    SharedShelfLever,
    SpatialZoneSpec,
    SymmetricZoneMechanics,
    VerificationStatus,
)
from engine.validate import _walk_placeholders, validate_repo


def test_repo_yaml_datasets_pass_4_layer_validation() -> None:
    report = validate_repo(REPO_ROOT)
    assert report.valid, f"Validation failed with errors: {report.errors}"
    assert report.dataset is not None
    assert len(report.dataset.mechanisms.mechanisms) == 7
    assert len(report.dataset.stance_matrix.zones) == 4
    assert len(report.dataset.parameters.shared_levers) <= 7
    assert len(report.dataset.backtests.bouts) >= 4
    assert len(report.dataset.storyboard.scenes) == 7


def test_placeholder_auditor_detects_placeholders_on_synthetic_fixture(tmp_path: Path) -> None:
    """Test placeholder detection in isolation so validate-strict and pytest never conflict."""
    sample = tmp_path / "sample.yaml"
    sample.write_text(
        "biometrics:\n"
        "  reach_cm:\n"
        "    value: 183.0\n"
        "    unit: cm\n"
        "    evidence_tier: tier_1_empirical\n"
        "    status: placeholder_needs_citation\n"
        "    verification_note: Needs primary NSAC record.\n",
        encoding="utf-8",
    )
    findings = []
    _walk_placeholders(load_yaml_raw(sample), "sample.yaml", [], findings)
    assert len(findings) == 1
    assert findings[0].yaml_path == "biometrics.reach_cm"
    assert findings[0].evidence_tier == "tier_1_empirical"


def test_verified_status_requires_valid_https_url() -> None:
    with pytest.raises(ValidationError, match="https://"):
        AuditableMetric(
            value=72.0,
            unit="inches",
            evidence_tier=EvidenceTier.TIER_1_EMPIRICAL,
            status=VerificationStatus.VERIFIED,
            provenance_url="trust me",
            verification_note="Invalid URL should fail validation.",
        )


def test_tier1_empirical_cannot_be_relabeled_as_modeled_prior() -> None:
    with pytest.raises(ValidationError, match="cannot be labeled status='modeled_prior'"):
        AuditableMetric(
            value=74.0,
            unit="punches_per_round",
            evidence_tier=EvidenceTier.TIER_1_EMPIRICAL,
            status=VerificationStatus.MODELED_PRIOR,
            provenance_url=None,
            verification_note="Relabeling empirical stat to bypass strict gate must fail.",
        )


def test_duplicate_yaml_keys_are_rejected(tmp_path: Path) -> None:
    bad_yaml = tmp_path / "dup.yaml"
    bad_yaml.write_text("key_a: 1\nkey_a: 2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate YAML key"):
        load_yaml_raw(bad_yaml)


def test_tactical_traits_enforce_physical_bounds() -> None:
    with pytest.raises(ValidationError):
        FighterTacticalTraits(
            feint_branch_complexity=4.0,
            perceptual_download_skill=0.5,
            guard_entropy_filter=0.5,
            crisis_composure=1.5,  # Invalid (> 0.98)
            durability_index=1.0,
            verification_note="Invalid composure",
        )


def test_shelf_lever_rejects_invalid_p10_p50_p90_order() -> None:
    with pytest.raises(ValidationError, match="p10 <= p50 <= p90"):
        SharedShelfLever(
            id="bad_lever",
            label="Bad SHELF",
            p10=0.20,
            p50=0.80,
            p90=0.50,
            domain_min=0.0,
            domain_max=1.0,
            ablation_neutral_value=0.0,
            unit="ratio",
            mechanism_id="perceptual_adaptation",
            rationale="Invalid order",
            provenance_url="https://doi.org/10.1038/nature02169",
            verification_note="Test",
        )


def test_zone_transition_probs_must_sum_to_one() -> None:
    with pytest.raises(ValidationError, match="must sum to 1.0"):
        SpatialZoneSpec(
            zone_id="outer_range",
            label="Broken simplex",
            archetype_edge="outside_boxer",
            description="Invalid probability simplex",
            tactical_mechanics=["jab"],
            base_transition_probs={
                "outer_range": 0.50,
                "entry_battle": 0.50,
                "mid_pocket": 0.20,
                "clinch_reset": 0.10,
            },
            mechanics=SymmetricZoneMechanics(
                volume_mult=1.0,
                accuracy_mult=1.0,
                power_shock_mult=1.0,
                reach_advantage_weight=0.0,
                pressure_advantage_weight=0.0,
                counter_advantage_weight=0.0,
                exertion_mult=1.0,
            ),
        )


def test_all_seven_core_mechanisms_have_verified_academic_dois() -> None:
    dataset = load_repo_dataset(REPO_ROOT)
    expected_ids = {
        "perceptual_adaptation",
        "cognitive_overload",
        "crisis_composure",
        "risk_discipline_vs_killer_instinct",
        "late_round_output_regulation",
        "coach_athlete_synergy",
        "human_support_and_friction",
    }
    actual_ids = {m.id for m in dataset.mechanisms.mechanisms}
    assert expected_ids.issubset(actual_ids)
    for mech in dataset.mechanisms.mechanisms:
        assert mech.citation_status == VerificationStatus.VERIFIED
        assert mech.citation_doi_or_url.startswith("https://doi.org/")
        # A real paper about the idea. None of them measured what our formula says.
        assert mech.paper_supports == "the_idea_only"
