"""Strict Pydantic v2 schemas for Fight Science Lab's symmetric Golden-Path Architecture (v0.3)."""

from __future__ import annotations

import re
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

HTTPS_URL_RE = re.compile(r"^https://[^\s/$.?#].[^\s]*$")


def _validate_https_url(url: str | None, field_name: str = "provenance_url") -> None:
    if url is not None and not HTTPS_URL_RE.match(url):
        raise ValueError(f"{field_name} must be a valid https:// URL (got '{url}').")


class VerificationStatus(StrEnum):
    """Explicit epistemic status attached to every empirical, editorial, or modeled entry."""

    VERIFIED = "verified"
    MODELED_PRIOR = "modeled_prior"
    PLACEHOLDER_NEEDS_CITATION = "placeholder_needs_citation"


class EvidenceTier(StrEnum):
    """3-Tier Evidence Standard enforced across all datasets and CI."""

    TIER_1_EMPIRICAL = "tier_1_empirical"
    TIER_2_EDITORIAL_RECORD = "tier_2_editorial_record"
    TIER_3_MODELED_PRIOR = "tier_3_modeled_prior"


ZoneId = Literal["outer_range", "entry_battle", "mid_pocket", "clinch_reset"]
CampMode = Literal["optimal_alignment", "historical_variance"]
FighterSlot = Literal["fighter_a", "fighter_b"]


class StrictModel(BaseModel):
    """Base model forbidding unexpected fields so YAML typos fail fast."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class AuditableMetric(StrictModel):
    """Single measured quantity with strict URL check & 3-tier status enforcement."""

    value: float
    unit: str = Field(min_length=1)
    evidence_tier: EvidenceTier = EvidenceTier.TIER_1_EMPIRICAL
    status: VerificationStatus
    provenance_url: str | None = None
    verification_note: str = Field(min_length=1)

    @model_validator(mode="after")
    def _enforce_epistemic_rules(self) -> AuditableMetric:
        _validate_https_url(self.provenance_url)
        if self.status == VerificationStatus.VERIFIED and not self.provenance_url:
            raise ValueError("status='verified' requires a valid https:// provenance_url.")
        if (
            self.evidence_tier == EvidenceTier.TIER_1_EMPIRICAL
            and self.status == VerificationStatus.MODELED_PRIOR
        ):
            raise ValueError(
                "tier_1_empirical metrics cannot be labeled status='modeled_prior'; "
                "use 'verified' (with provenance_url) or 'placeholder_needs_citation'."
            )
        return self


# ---------------------------------------------------------------------------
# LAYER 1: SYMMETRIC FIGHTER PROFILES (fighters/<slug>.yaml)
# Every fighter — headline or backtest — uses the EXACT SAME schema & fields.
# Every numerical field here drives engine/simulate.py, except matchup_weight_lb, which is a record.
# ---------------------------------------------------------------------------


class FighterBiometrics(StrictModel):
    """Physical measurements. Height and reach drive the engine; weight is a record only."""

    height_cm: AuditableMetric
    reach_cm: AuditableMetric
    matchup_weight_lb: AuditableMetric = Field(
        description="What he weighed. Nothing in the simulator reads it: his measured rates already hold it."
    )

    @model_validator(mode="after")
    def _check_positive_bounds(self) -> FighterBiometrics:
        if not (140.0 <= self.height_cm.value <= 230.0):
            raise ValueError("height_cm must be within [140, 230].")
        if not (140.0 <= self.reach_cm.value <= 240.0):
            raise ValueError("reach_cm must be within [140, 240].")
        if not (100.0 <= self.matchup_weight_lb.value <= 300.0):
            raise ValueError("matchup_weight_lb must be within [100, 300].")
        return self


class FighterEmpiricalBaselines(StrictModel):
    """Measured boxing rates directly driving exchange punch output, accuracy & defense."""

    punches_thrown_per_round: AuditableMetric
    total_connect_pct: AuditableMetric
    power_connect_pct: AuditableMetric
    opponent_connect_pct: AuditableMetric
    # What an average man throws at him. Most men throw less at some opponents than at others.
    opponent_punches_thrown_per_round: AuditableMetric
    body_shot_share_of_landed: AuditableMetric
    late_round_output_retention_ratio: AuditableMetric
    knockdown_rate_per_12_rounds: AuditableMetric

    @model_validator(mode="after")
    def _check_domain_bounds(self) -> FighterEmpiricalBaselines:
        if not (15.0 <= self.punches_thrown_per_round.value <= 140.0):
            raise ValueError("punches_thrown_per_round must be in [15, 140].")
        if not (15.0 <= self.opponent_punches_thrown_per_round.value <= 140.0):
            raise ValueError("opponent_punches_thrown_per_round must be in [15, 140].")
        for name, metric in (
            ("total_connect_pct", self.total_connect_pct),
            ("power_connect_pct", self.power_connect_pct),
            ("opponent_connect_pct", self.opponent_connect_pct),
        ):
            if not (5.0 <= metric.value <= 80.0):
                raise ValueError(f"{name} must be in [5, 80] percent.")
        if not (0.05 <= self.body_shot_share_of_landed.value <= 0.65):
            raise ValueError("body_shot_share_of_landed must be in [0.05, 0.65].")
        if not (0.50 <= self.late_round_output_retention_ratio.value <= 1.25):
            raise ValueError("late_round_output_retention_ratio must be in [0.50, 1.25].")
        if not (0.0 <= self.knockdown_rate_per_12_rounds.value <= 5.0):
            raise ValueError("knockdown_rate_per_12_rounds must be in [0.0, 5.0].")
        return self


class FighterTacticalTraits(StrictModel):
    """Symmetric bounded fighter traits (0-1 or physical range) used identically for Slot A & B."""

    feint_branch_complexity: float = Field(ge=1.0, le=6.5)
    perceptual_download_skill: float = Field(ge=0.05, le=1.0)
    guard_entropy_filter: float = Field(ge=0.05, le=1.0)
    crisis_composure: float = Field(ge=0.05, le=0.98)
    durability_index: float = Field(ge=0.50, le=1.50)
    injury_output_multiplier: float = Field(default=1.0, ge=0.50, le=1.0)
    evidence_tier: EvidenceTier = EvidenceTier.TIER_3_MODELED_PRIOR
    status: VerificationStatus = VerificationStatus.MODELED_PRIOR
    verification_note: str = Field(min_length=1)


class FighterProfile(StrictModel):
    """Layer 1: Symmetric year-stamped fighter profile in fighters/<slug>.yaml."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    fighter_id: str = Field(pattern=r"^[a-z0-9_]+$")
    full_name: str = Field(min_length=1)
    short_name: str = Field(min_length=1, max_length=14)
    era_label: str = Field(min_length=1)
    era_start_year: int = Field(ge=1950, le=2030)
    era_end_year: int = Field(ge=1950, le=2030)
    stance: Literal["southpaw", "orthodox"]
    default_tactical_mode: str = Field(pattern=r"^[a-z0-9_]+$")
    # How he fights a man who stands the other way round, if that differs: from the first bell...
    open_stance_mode: str | None = Field(default=None, pattern=r"^[a-z0-9_]+$")
    # ...and what he changes to once he has learned enough. No peak profile uses this now.
    open_stance_switch_mode: str | None = Field(default=None, pattern=r"^[a-z0-9_]+$")
    tactical_archetype: str = Field(min_length=1)
    biometrics: FighterBiometrics
    empirical_baselines: FighterEmpiricalBaselines
    tactical_traits: FighterTacticalTraits

    def mode_against(self, stance: str) -> str:
        """The tactical mode he starts the fight in, given how the other man stands."""
        return (self.open_stance_mode if stance != self.stance else None) or self.default_tactical_mode

    @model_validator(mode="after")
    def _check_era(self) -> FighterProfile:
        if self.era_end_year < self.era_start_year:
            raise ValueError("era_end_year must be >= era_start_year.")
        return self


# ---------------------------------------------------------------------------
# LAYER 2: SYMMETRIC 4-ZONE STYLE CHASSIS (sports/boxing/stance_matrix.yaml)
# Strictly slot-agnostic: identical fighters get identical multipliers!
# ---------------------------------------------------------------------------


class SymmetricZoneMechanics(StrictModel):
    """Slot-agnostic zone physics: favors reach/counter vs. pressure/pocket symmetrically."""

    volume_mult: float = Field(gt=0.0, le=2.5)
    accuracy_mult: float = Field(gt=0.0, le=2.5)
    power_shock_mult: float = Field(gt=0.0, le=2.5)
    reach_advantage_weight: float = Field(ge=-1.0, le=1.0)
    pressure_advantage_weight: float = Field(ge=-1.0, le=1.0)
    counter_advantage_weight: float = Field(ge=-1.0, le=1.0)
    exertion_mult: float = Field(gt=0.0, le=2.5)


class SpatialZoneSpec(StrictModel):
    """One state in the symmetric 4-Zone Stance & Range State Machine."""

    zone_id: ZoneId
    label: str = Field(min_length=1)
    archetype_edge: Literal["outside_boxer", "contested", "pocket_pressure", "clinch_controller"]
    description: str = Field(min_length=1)
    tactical_mechanics: list[str] = Field(min_length=1)
    base_transition_probs: dict[ZoneId, float]
    mechanics: SymmetricZoneMechanics
    evidence_tier: EvidenceTier = EvidenceTier.TIER_3_MODELED_PRIOR
    status: VerificationStatus = VerificationStatus.MODELED_PRIOR

    @model_validator(mode="after")
    def _validate_transition_simplex(self) -> SpatialZoneSpec:
        expected_keys = {"outer_range", "entry_battle", "mid_pocket", "clinch_reset"}
        if set(self.base_transition_probs.keys()) != expected_keys:
            raise ValueError(f"Zone '{self.zone_id}' must specify transitions to all 4 zones.")
        if any(v < 0.0 or v > 1.0 for v in self.base_transition_probs.values()):
            raise ValueError(f"Zone '{self.zone_id}' transition probs must lie in [0, 1].")
        total = sum(self.base_transition_probs.values())
        if abs(total - 1.0) > 1e-4:
            raise ValueError(
                f"Zone '{self.zone_id}' base_transition_probs must sum to 1.0 (got {total:.4f})."
            )
        return self


class TacticalModeSpec(StrictModel):
    """Slot-agnostic boxing guard/footwork mode (applicable to ANY fighter)."""

    mode_id: str = Field(pattern=r"^[a-z0-9_]+$")
    label: str = Field(min_length=1)
    applicable_matchup: Literal["open_stance", "closed_stance", "both"]
    description: str = Field(min_length=1)
    pocket_entry_bias: float = Field(ge=-0.5, le=0.5)
    outer_range_bias: float = Field(ge=-0.5, le=0.5)
    clinch_reset_bias: float = Field(ge=-0.5, le=0.5)
    open_stance_straight_exposure: float = Field(ge=0.0, le=0.5)
    counter_precision_bonus: float = Field(ge=-0.3, le=0.4)
    pocket_power_bonus: float = Field(ge=-0.3, le=0.4)
    evidence_tier: EvidenceTier = EvidenceTier.TIER_3_MODELED_PRIOR
    status: VerificationStatus = VerificationStatus.MODELED_PRIOR
    provenance_url: str | None = None
    verification_note: str = Field(min_length=1)

    @model_validator(mode="after")
    def _check_url(self) -> TacticalModeSpec:
        _validate_https_url(self.provenance_url)
        if self.status == VerificationStatus.VERIFIED and not self.provenance_url:
            raise ValueError(f"Verified tactical mode '{self.mode_id}' requires provenance_url.")
        return self


class BoxingEngineConstants(StrictModel):
    """Shared sport-level physical constants used identically across headline & backtests."""

    exchanges_per_round: int = Field(ge=4, le=20)
    open_stance_switch_threshold: float = Field(ge=0.15, le=0.90)
    open_stance_switch_min_round: int = Field(ge=1, le=8)
    body_shot_fatigue_weight: float = Field(ge=0.0, le=1.0)
    knockdown_carryover_decay: float = Field(ge=0.1, le=0.9)
    round_execution_sigma: float = Field(ge=0.05, le=0.60)
    judge_observation_sigma: float = Field(ge=0.05, le=0.50)
    # How far a man's whole night strays from his rates: log output, and log-odds of landing.
    night_output_sigma: float = Field(ge=0.0, le=0.60)
    night_accuracy_sigma: float = Field(ge=0.0, le=0.80)
    # What ends a fight early: going down, and the hurt and wear a man has taken.
    stoppage_per_knockdown: float = Field(ge=0.0, le=1.0)
    stoppage_from_damage: float = Field(ge=0.0, le=1.0)


class StanceMatrixDataset(StrictModel):
    """Layer 2: Top-level schema for sports/boxing/stance_matrix.yaml."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    sport: Literal["boxing"] = "boxing"
    title: str = Field(min_length=1)
    constants: BoxingEngineConstants
    zones: list[SpatialZoneSpec] = Field(min_length=4, max_length=4)
    tactical_modes: list[TacticalModeSpec] = Field(min_length=4)

    @model_validator(mode="after")
    def _validate_zones_and_modes(self) -> StanceMatrixDataset:
        z_ids = {z.zone_id for z in self.zones}
        expected = {"outer_range", "entry_battle", "mid_pocket", "clinch_reset"}
        if z_ids != expected:
            raise ValueError(f"stance_matrix.yaml must define exact 4 zones: {sorted(expected)}.")
        m_ids = [m.mode_id for m in self.tactical_modes]
        if len(m_ids) != len(set(m_ids)):
            raise ValueError("Duplicate tactical_mode IDs in stance_matrix.yaml.")
        return self

    def zone_map(self) -> dict[ZoneId, SpatialZoneSpec]:
        return {z.zone_id: z for z in self.zones}

    def mode_map(self) -> dict[str, TacticalModeSpec]:
        return {m.mode_id: m for m in self.tactical_modes}


# ---------------------------------------------------------------------------
# LAYER 3: 7 SCIENCE-BACKED CONSTRUCTS & <= 7 SHARED SHELF LEVERS
# ---------------------------------------------------------------------------


class SupportingCitation(StrictModel):
    """Additional verified academic citation for a psychological construct."""

    citation_label: str = Field(min_length=1)
    citation_doi_or_url: str = Field(min_length=1)
    evidence_tier: EvidenceTier = EvidenceTier.TIER_1_EMPIRICAL
    status: VerificationStatus

    @model_validator(mode="after")
    def _validate_url(self) -> SupportingCitation:
        _validate_https_url(self.citation_doi_or_url, "citation_doi_or_url")
        return self


class PublicRecordProxy(StrictModel):
    """Observable boxing proxy linking a cognitive mechanism to public fight telemetry."""

    proxy_metric: str = Field(min_length=1)
    description: str = Field(min_length=1)
    evidence_tier: EvidenceTier = EvidenceTier.TIER_1_EMPIRICAL
    status: VerificationStatus
    provenance_url: str | None = None
    verification_note: str = Field(min_length=1)

    @model_validator(mode="after")
    def _enforce_proxy_provenance(self) -> PublicRecordProxy:
        _validate_https_url(self.provenance_url)
        if self.status == VerificationStatus.VERIFIED and not self.provenance_url:
            raise ValueError("Verified public_record_proxy requires provenance_url.")
        if (
            self.evidence_tier == EvidenceTier.TIER_1_EMPIRICAL
            and self.status == VerificationStatus.MODELED_PRIOR
        ):
            raise ValueError("tier_1_empirical proxy cannot be tagged modeled_prior.")
        return self


class ModelEffectSpec(StrictModel):
    """Documents how a psychological mechanism maps to one of the <=7 shared engine levers."""

    target_parameter_ids: list[str] = Field(min_length=1)
    affected_zones: list[ZoneId] = Field(min_length=1)
    mathematical_form: str = Field(min_length=1)
    pressure_fighter_edge: str = Field(min_length=1)
    adaptive_boxer_edge: str = Field(min_length=1)


class PsychologicalMechanism(StrictModel):
    """One of the 7 core behavioral-neuroscience / support-system constructs."""

    id: str = Field(pattern=r"^[a-z0-9_]+$")
    name: str = Field(min_length=1)
    construct_family: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    evidence_tier: EvidenceTier
    citation_label: str = Field(min_length=1)
    citation_doi_or_url: str = Field(min_length=1)
    citation_status: VerificationStatus
    paper_supports: Literal["the_idea_only", "the_formula"] = Field(
        description="A real paper about the idea is not evidence for our formula, or for its size."
    )
    secondary_citations: list[SupportingCitation] = Field(default_factory=list)
    public_record_proxy: PublicRecordProxy
    model_effect: ModelEffectSpec

    @model_validator(mode="after")
    def _enforce_doi_for_verified(self) -> PsychologicalMechanism:
        _validate_https_url(self.citation_doi_or_url, "citation_doi_or_url")
        return self


class MechanismsDataset(StrictModel):
    """Top-level schema for data/psychology/mechanisms.yaml."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    title: str = Field(min_length=1)
    mechanisms: list[PsychologicalMechanism] = Field(min_length=7)


# ---------------------------------------------------------------------------
# LAYER 4: PEAK CAMP & HUMAN ECOSYSTEM (data/camps/*.yaml)
# ---------------------------------------------------------------------------


class CampMemberRecord(StrictModel):
    """Observable structural record of a key training camp team member."""

    role: str = Field(min_length=1)
    name: str = Field(min_length=1)
    function_note: str = Field(min_length=1)
    evidence_tier: EvidenceTier = EvidenceTier.TIER_2_EDITORIAL_RECORD
    status: VerificationStatus
    provenance_url: str | None = None
    verification_note: str = Field(min_length=1)

    @model_validator(mode="after")
    def _enforce_member_provenance(self) -> CampMemberRecord:
        _validate_https_url(self.provenance_url)
        if self.status == VerificationStatus.VERIFIED and not self.provenance_url:
            raise ValueError(f"Verified camp member '{self.name}' requires provenance_url.")
        return self


class EditorialFrictionFact(StrictModel):
    """Observable historical friction record (Tier 2 editorial fact only)."""

    fact_id: str = Field(pattern=r"^[a-z0-9_]+$")
    summary: str = Field(min_length=1)
    source_outlet: str = Field(min_length=1)
    evidence_tier: Literal["tier_2_editorial_record"] = "tier_2_editorial_record"
    status: VerificationStatus
    provenance_url: str | None = None
    verification_note: str = Field(min_length=1)

    @model_validator(mode="after")
    def _enforce_fact_provenance(self) -> EditorialFrictionFact:
        _validate_https_url(self.provenance_url)
        if self.status == VerificationStatus.VERIFIED and not self.provenance_url:
            raise ValueError(f"Verified friction fact '{self.fact_id}' requires provenance_url.")
        return self


class CampModeEffect(StrictModel):
    """Bounded scenario switch effect (controls readiness ceiling, corner bandwidth, variance)."""

    readiness_ceiling_mult: float = Field(ge=0.85, le=1.05)
    corner_adaptation_bandwidth: float = Field(ge=0.60, le=1.25)
    outcome_variance_sigma: float = Field(ge=0.0, le=0.20)
    rationale: str = Field(min_length=1)


class CampEcosystemProfile(StrictModel):
    """Layer 4: Top-level schema for data/camps/*.yaml."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    fighter_id: str = Field(pattern=r"^[a-z0-9_]+$")
    camp_window_label: str = Field(min_length=1)
    environment_summary: str = Field(min_length=1)
    camp_locations: list[str] = Field(min_length=1)
    core_team: list[CampMemberRecord] = Field(min_length=3)
    documented_friction_factors: list[EditorialFrictionFact] = Field(min_length=1)
    camp_modes: dict[CampMode, CampModeEffect]

    @model_validator(mode="after")
    def _check_camp_modes(self) -> CampEcosystemProfile:
        expected = {"optimal_alignment", "historical_variance"}
        if set(self.camp_modes.keys()) != expected:
            raise ValueError("camp_modes must define both 'optimal_alignment' and 'historical_variance'.")
        return self


# ---------------------------------------------------------------------------
# MATCHUP MANIFEST, <= 7 SHARED SHELF LEVERS & OVERRIDE-FREE BACKTESTS
# ---------------------------------------------------------------------------


class SimulationConfig(StrictModel):
    """Execution parameters for the deterministic 4-Zone Monte Carlo engine."""

    num_bouts: int = Field(ge=100, le=200000)
    rounds: int = Field(ge=4, le=15)
    seed: int
    judges: int = Field(ge=1, le=5)
    camp_mode: CampMode = "optimal_alignment"
    credible_band_draws: int = Field(default=200, ge=40, le=2000)
    credible_band_bouts_per_draw: int = Field(default=600, ge=200, le=5000)
    prior_correlation_rho: float = Field(default=0.25, ge=0.0, le=0.85)


class SharedShelfLever(StrictModel):
    """SHELF P10/P50/P90 distribution for one of the <=7 shared independent engine levers."""

    id: str = Field(pattern=r"^[a-z0-9_]+$")
    label: str = Field(min_length=1)
    p10: float
    p50: float
    p90: float
    domain_min: float
    domain_max: float
    ablation_neutral_value: float
    unit: str = Field(min_length=1)
    evidence_tier: Literal["tier_3_modeled_prior"] = "tier_3_modeled_prior"
    status: VerificationStatus = VerificationStatus.MODELED_PRIOR
    mechanism_id: str = Field(pattern=r"^[a-z0-9_]+$")
    rationale: str = Field(min_length=1)
    provenance_url: str = Field(min_length=1)
    verification_note: str = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_shelf_quantiles(self) -> SharedShelfLever:
        _validate_https_url(self.provenance_url)
        if not (self.domain_min <= self.p10 < self.p90 <= self.domain_max):
            raise ValueError(
                f"Lever '{self.id}' requires domain_min <= p10 < p90 <= domain_max "
                f"(got domain=[{self.domain_min}, {self.domain_max}], p10={self.p10}, p90={self.p90})."
            )
        if not (self.p10 <= self.p50 <= self.p90):
            raise ValueError(f"Lever '{self.id}' requires p10 <= p50 <= p90.")
        if not (self.domain_min <= self.ablation_neutral_value <= self.domain_max):
            raise ValueError(f"Lever '{self.id}' ablation_neutral_value must lie inside domain.")
        return self


class ModelParametersDataset(StrictModel):
    """Top-level schema for matchups/<slug>/parameters.yaml (capped at 5-7 shared levers)."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    title: str = Field(min_length=1)
    simulation_config: SimulationConfig
    shared_levers: list[SharedShelfLever] = Field(min_length=5, max_length=7)

    @model_validator(mode="after")
    def _unique_ids(self) -> ModelParametersDataset:
        ids = [lv.id for lv in self.shared_levers]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate lever IDs in parameters.yaml.")
        return self

    def by_id(self) -> dict[str, SharedShelfLever]:
        return {lv.id: lv for lv in self.shared_levers}


class MatchupSlotConfig(StrictModel):
    """Configures Slot A or Slot B in a reusable matchup manifest."""

    fighter_file: str = Field(min_length=1)
    camp_file: str = Field(min_length=1)
    accent_color_hex: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$")
    corner_label: str = Field(min_length=1)
    figure_hair_cm: float | None = Field(
        default=None,
        gt=0.0,
        le=8.0,
        description="Hair on the drawn 3D figure, to tell the men apart. None is bald.",
    )


class MatchupManifest(StrictModel):
    """Golden-path matchup manifest: matchups/<slug>/matchup.yaml."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    matchup_id: str = Field(pattern=r"^[a-z0-9_-]+$")
    title: str = Field(min_length=1)
    subtitle: str = Field(min_length=1)
    sport_matrix_file: str = Field(min_length=1)
    league_average_file: str = Field(min_length=1)
    mechanisms_file: str = Field(min_length=1)
    parameters_file: str = Field(min_length=1)
    backtests_file: str = Field(min_length=1)
    storyboard_file: str = Field(min_length=1)
    film3d_scene_files: list[str] = Field(default_factory=list)
    validation_file: str = Field(min_length=1)
    fighter_a: MatchupSlotConfig
    fighter_b: MatchupSlotConfig


class BacktestExpectation(StrictModel):
    """Quantitative & structural assertions an override-free backtest must satisfy."""

    expected_winner: FighterSlot
    min_winner_prob: float = Field(ge=0.5, le=1.0)
    min_decision_share_of_wins: float | None = Field(default=None, ge=0.0, le=1.0)
    min_stoppage_prob: float | None = Field(default=None, ge=0.0, le=1.0)
    max_stoppage_prob: float | None = Field(default=None, ge=0.0, le=1.0)
    require_early_to_late_flip_for_slot_b: bool = False
    require_round_2_crisis_survival_for_slot_b: bool = False
    min_mid_pocket_share_r1_r4: float | None = Field(default=None, ge=0.0, le=1.0)
    max_mid_pocket_share_overall: float | None = Field(default=None, ge=0.0, le=1.0)


class HistoricalBacktestBout(StrictModel):
    """Override-free historical validation bout referencing ordinary fighter YAML files."""

    backtest_id: str = Field(pattern=r"^[a-z0-9_]+$")
    title: str = Field(min_length=1)
    year: int = Field(ge=1950, le=2030)
    test_type: Literal["historical_backtest", "scenario_backtest"] = "historical_backtest"
    fighter_a_file: str = Field(min_length=1)
    fighter_b_file: str = Field(min_length=1)
    camp_mode: CampMode = "optimal_alignment"
    forced_shock_round_on_b: int | None = Field(default=None, ge=1, le=12)
    historical_benchmark_note: str = Field(min_length=1)
    evidence_tier: EvidenceTier = EvidenceTier.TIER_1_EMPIRICAL
    status: VerificationStatus
    provenance_url: str | None = None
    verification_note: str = Field(min_length=1)
    expectations: BacktestExpectation
    # Why the model misses these marks. Excuses them only, and each only while it is missed.
    known_miss: str | None = Field(default=None, min_length=40)
    # Each with a floor just under what the model gives now, so a miss cannot quietly get worse.
    missed_marks: dict[
        Literal["winner", "wins_on_the_cards", "early_to_late_rise", "too_few_early_endings"], float
    ] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _enforce_backtest_rules(self) -> HistoricalBacktestBout:
        _validate_https_url(self.provenance_url)
        if self.status == VerificationStatus.VERIFIED and not self.provenance_url:
            raise ValueError(f"Verified backtest '{self.backtest_id}' requires provenance_url.")
        if (
            self.evidence_tier == EvidenceTier.TIER_1_EMPIRICAL
            and self.status == VerificationStatus.MODELED_PRIOR
        ):
            raise ValueError("tier_1_empirical backtest cannot be labeled modeled_prior.")
        if (self.known_miss is None) != (not self.missed_marks):
            raise ValueError(f"Backtest '{self.backtest_id}': a known miss names the marks it misses.")
        mark_is_set = {
            "wins_on_the_cards": self.expectations.min_decision_share_of_wins is not None,
            "early_to_late_rise": self.expectations.require_early_to_late_flip_for_slot_b,
            "too_few_early_endings": self.expectations.min_stoppage_prob is not None,
        }
        if not all(mark_is_set.get(mark, True) for mark in self.missed_marks):
            raise ValueError(f"Backtest '{self.backtest_id}' declares a miss on a mark it does not set.")
        if self.forced_shock_round_on_b is not None and self.test_type != "scenario_backtest":
            raise ValueError(
                f"Backtest '{self.backtest_id}' injects a forced shock round and MUST be labeled "
                "test_type='scenario_backtest'."
            )
        return self


class HistoricalBacktestsDataset(StrictModel):
    """Top-level schema for matchups/<slug>/backtests.yaml."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    title: str = Field(min_length=1)
    bouts: list[HistoricalBacktestBout] = Field(min_length=4)


# ---------------------------------------------------------------------------
# STORYBOARD SCENES (matchups/<slug>/storyboard.yaml)
# ---------------------------------------------------------------------------


class EvidenceBadgeSpec(StrictModel):
    """Provenance tag rendered on screen by the Remotion EvidenceBadge component."""

    source_label: str = Field(min_length=1)
    evidence_tier: EvidenceTier
    status: VerificationStatus
    citation_ref: str = Field(min_length=1)
    more_refs: list[str] = Field(
        default_factory=list,
        description="Every other page that something said or shown here rests on. Never only in a comment.",
    )

    @model_validator(mode="after")
    def _no_tier1_modeled_prior(self) -> EvidenceBadgeSpec:
        if (
            self.evidence_tier == EvidenceTier.TIER_1_EMPIRICAL
            and self.status == VerificationStatus.MODELED_PRIOR
        ):
            raise ValueError("tier_1_empirical badge cannot be labeled modeled_prior.")
        if self.status == VerificationStatus.VERIFIED:
            _validate_https_url(self.citation_ref, "citation_ref")
        for url in self.more_refs:
            _validate_https_url(url, "more_refs")
        return self


class StoryboardBeat(StrictModel):
    """Timed narrative and visual beat inside a pilot scene."""

    beat_id: str = Field(pattern=r"^[a-z0-9_]+$")
    start_sec: float = Field(ge=0.0)
    end_sec: float = Field(gt=0.0)
    narration: str = Field(min_length=1)
    visual_cue: str = Field(min_length=1)
    asset_filename: str = Field(min_length=1)
    fallback_schematic_id: Literal[
        "title_blueprint",
        "peak_window_timeline",
        "probability_trajectory",
        "hicks_law_vectors",
        "philly_shell_geometry",
        "tornado_preview",
        "contributor_slate",
    ]
    overlay_component: Literal[
        "none",
        "win_probability_curve",
        "cognitive_vector_overlay",
        "sensitivity_preview",
    ]
    telemetry_bindings: list[str] = Field(default_factory=list)
    evidence_badge: EvidenceBadgeSpec

    @model_validator(mode="after")
    def _validate_timing(self) -> StoryboardBeat:
        if self.end_sec <= self.start_sec:
            raise ValueError(f"Beat '{self.beat_id}' end_sec must be > start_sec.")
        return self


class DocumentaryScene(StrictModel):
    """Single scene entry in matchups/<slug>/storyboard.yaml."""

    scene_id: str = Field(pattern=r"^scene_\d{2}$")
    scene_number: int = Field(ge=1, le=20)
    title: str = Field(min_length=1)
    detail_level: Literal["full_pilot", "outline"]
    start_sec: float | None = Field(default=None, ge=0.0)
    end_sec: float | None = Field(default=None, gt=0.0)
    estimated_duration_sec: float = Field(gt=0.0)
    thesis: str = Field(min_length=1)
    linked_mechanism_ids: list[str] = Field(default_factory=list)
    telemetry_bindings: list[str] = Field(default_factory=list)
    visual_motif: str = Field(min_length=1)
    beats: list[StoryboardBeat] = Field(default_factory=list)
    outline_points: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_detail_level_requirements(self) -> DocumentaryScene:
        if self.detail_level == "full_pilot":
            if self.start_sec is None or self.end_sec is None:
                raise ValueError(f"Full pilot scene '{self.scene_id}' requires start_sec and end_sec.")
            if self.end_sec <= self.start_sec:
                raise ValueError(f"Scene '{self.scene_id}' end_sec must exceed start_sec.")
            if not self.beats:
                raise ValueError(f"Full pilot scene '{self.scene_id}' must define timed beats.")
        elif not self.outline_points:
            raise ValueError(f"Outline scene '{self.scene_id}' must provide outline_points.")
        return self


class StoryboardDataset(StrictModel):
    """Top-level schema for matchups/<slug>/storyboard.yaml."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    project_title: str = Field(min_length=1)
    subtitle: str = Field(min_length=1)
    fps: int = Field(ge=24, le=60)
    width: int = Field(ge=1280)
    height: int = Field(ge=720)
    pilot_scene_ids: list[str] = Field(min_length=1)
    pilot_duration_seconds: float = Field(ge=60.0, le=90.0)
    narration_audio_filename: str = Field(min_length=1)
    scenes: list[DocumentaryScene] = Field(min_length=7, max_length=7)


# ---------------------------------------------------------------------------
# FILM SCENES (matchups/<slug>/scenes3d/<scene_id>.yaml)
# ---------------------------------------------------------------------------


class FilmLine(StrictModel):
    """One spoken line. {names} are filled in from engine/story.py."""

    at: float = Field(ge=0.0)
    text: str = Field(min_length=1, max_length=120)


class FilmMove(StrictModel):
    """One move in an imagined fight, and the real fight it was seen in. No source, no move."""

    at: float = Field(ge=0.0, description="When it lands, or when he starts it.")
    by: Literal["a", "b"]
    move: str = Field(min_length=1, max_length=48)
    fight: str = Field(min_length=1, max_length=48, description="Who it was against, the year, and the round if we know it.")
    source_ref: str

    @model_validator(mode="after")
    def _check_ref(self) -> FilmMove:
        _validate_https_url(self.source_ref, "source_ref")
        return self


class FilmBeat(StrictModel):
    """One idea on screen, honestly labelled as drawn, imagined, simulated or real."""

    beat_id: str = Field(pattern=r"^[a-z0-9_]+$")
    start_sec: float = Field(ge=0.0)
    end_sec: float = Field(gt=0.0)
    shows: Literal["illustrated", "imagined", "simulated", "real_fight", "real_study"]
    idea: str = Field(min_length=1)
    note: str | None = Field(default=None, description="Said beside the label, after the source if there is one.")
    lines: list[FilmLine] = Field(default_factory=list)
    moves: list[FilmMove] = Field(default_factory=list, description="Only in an imagined fight, and then every one of them.")
    source: EvidenceBadgeSpec | None = None

    @model_validator(mode="after")
    def _check_beat(self) -> FilmBeat:
        for what, starts in (("lines", [x.at for x in self.lines]), ("moves", [x.at for x in self.moves])):
            if starts and (starts != sorted(starts) or starts[0] < self.start_sec or starts[-1] >= self.end_sec):
                raise ValueError(f"Beat '{self.beat_id}': {what} must run in order inside the beat.")
        if (self.shows == "imagined") != bool(self.moves) or not (self.lines or self.moves):
            raise ValueError(f"Beat '{self.beat_id}': an imagined fight names its moves, and anything else is spoken.")
        if self.shows in ("real_fight", "real_study") and self.source is None:
            raise ValueError(f"Beat '{self.beat_id}' shows something real and needs a source.")
        return self


class FilmRealFight(StrictModel):
    """On-screen facts of the real fight a scene points to; covered by the beat's source."""

    opponent: str = Field(min_length=1, description="Both names if neither man is ours.")
    date_label: str = Field(min_length=1)
    round: int = Field(ge=1, le=15)
    moment: str | None = Field(default=None, description="Shown in place of 'Round N'.")
    later: str | None = Field(default=None, description="What that becomes when the words move on to the rest of the fight.")
    quote: str = Field(min_length=1)
    quoted: str = Field(min_length=1)
    cards: list[str] = Field(min_length=3, max_length=3)
    cards_ref: str | None = Field(
        default=None, description="Where the scorecards were read, if not at the beat's source."
    )
    verdict: str = Field(min_length=1)
    won_by: Literal["a", "b", "draw", "neither"] = Field(description="Colours the verdict.")
    note: str | None = Field(default=None, description="What an expert would say is missing.")

    @model_validator(mode="after")
    def _check_cards_ref(self) -> FilmRealFight:
        _validate_https_url(self.cards_ref, "cards_ref")
        return self


class FilmStudy(StrictModel):
    """What a published study counted: pick one of each kind of boxer, and see who has the better record."""

    boxers: int = Field(ge=1)
    southpaws: int | None = Field(default=None, ge=1, description="How many of them are southpaws.")
    who: str = Field(min_length=1)
    southpaw_better_pct: float = Field(ge=0.0, le=100.0, description="As the study prints it.")


class FilmEnding(StrictModel):
    """How a stopped man ended the night, so that the film draws what happened, and the account that says so."""

    left_him: Literal["face_down", "flat_out", "on_his_stool", "under_fire"]
    source_ref: str

    @model_validator(mode="after")
    def _has_a_source(self) -> FilmEnding:
        _validate_https_url(self.source_ref, "source_ref")
        return self


class FilmBout(StrictModel):
    """One real result on a career timeline."""

    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    opponent: str = Field(min_length=1)
    result: Literal["win", "loss", "draw"]
    how: Literal["decision", "stoppage"]
    ended: FilmEnding | None = None  # only for the ones the film shows close up

    @model_validator(mode="after")
    def _ended_early(self) -> FilmBout:
        if self.ended and self.how != "stoppage":
            raise ValueError("Only a stoppage can say how it left him.")
        return self


class FilmCareer(StrictModel):
    """One man's real fights in date order, every one between the timeline's two ends."""

    source_ref: str
    bouts: list[FilmBout] = Field(min_length=1)

    @model_validator(mode="after")
    def _check_career(self) -> FilmCareer:
        _validate_https_url(self.source_ref, "source_ref")
        dates = [bout.date for bout in self.bouts]
        if dates != sorted(dates):
            raise ValueError("Bouts must run in date order.")
        return self


class FilmTimeline(StrictModel):
    """Both men's records either side of a fight that was planned and never happened."""

    from_year: int
    planned: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="The date they missed.")
    fought: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="The date they met.")
    a: FilmCareer
    b: FilmCareer

    @model_validator(mode="after")
    def _ends_with_their_fight(self) -> FilmTimeline:
        if not self.planned < self.fought == self.a.bouts[-1].date == self.b.bouts[-1].date:
            raise ValueError("Both careers must end on the date they met, after the planned one.")
        return self


class FilmTape(StrictModel):
    """A fight we coded ourselves, frame by frame. engine/story.py counts the log."""

    log: str = Field(pattern=r"^docs/reviews/[a-z0-9_]+\.csv$")
    expected_from_round: int = Field(ge=2, le=12, description="When our old theory said it changes.")
    coders: str = Field(min_length=1, description="Who did the counting, said on screen.")


class Film3dCue(StrictModel):
    """One recorded sound in the 3D film: an id from film3d/sounds.yaml, and which take of it."""

    at: float = Field(ge=0.0)
    sound: str = Field(pattern=r"^[a-z0-9_]+$")
    take: int = Field(default=1, ge=1, le=8)
    until: float | None = None
    level: float = Field(default=1.0, gt=0.0, le=1.0)
    pan: float = Field(default=0.0, ge=-1.0, le=1.0, description="-1 is the left ear, 1 the right.")


class Film3dMusic(StrictModel):
    """A stretch of one piece from film3d/music.yaml, under a scene."""

    at: float = Field(ge=0.0)
    until: float
    track: str = Field(pattern=r"^[a-z0-9_]+$")
    start: float = Field(ge=0.0, description="How far into the piece we begin, in seconds.")
    level: float = Field(gt=0.0, le=1.0)
    grows_from: float = Field(
        default=1.0, gt=0.0, le=1.0, description="The share of `level` it starts at. It climbs evenly from there."
    )
    fade_in: float = Field(default=0.02, gt=0.0)
    fade_out: float = Field(default=0.5, gt=0.0)


class Film3dScene(StrictModel):
    """One scene of the film: timing, spoken lines, sounds, music and sources.

    Its camera work and choreography are film3d/shots/<scene_id>.py.
    """

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    scene_id: str = Field(pattern=r"^[a-z0-9_]+$")
    title: str = Field(min_length=1)
    question: str = Field(min_length=1)
    fps: int = Field(ge=24, le=60)
    width: int = Field(ge=1280)
    height: int = Field(ge=720)
    duration_sec: float = Field(gt=0.0)
    audio_filename: str = Field(min_length=1)
    beats: list[FilmBeat] = Field(min_length=1)
    sounds: list[Film3dCue] = Field(default_factory=list)
    real_fight: FilmRealFight | None = None
    timeline: FilmTimeline | None = None
    tape: FilmTape | None = None
    study: FilmStudy | None = None
    title_card: str | None = Field(default=None, description="The film's name, where it appears.")
    page_address: str | None = Field(default=None, description="Where to read more, on the end card.")
    music: list[Film3dMusic] = Field(default_factory=list)
    other_fighter_file: str | None = Field(
        default=None, description="Whose height and reach the third man has, in a real fight."
    )
    other_stance: Literal["orthodox", "southpaw"] | None = Field(
        default=None,
        description="For a third man with no file: he is drawn the same size as Slot A, and claims no size.",
    )
    shots: list[str] = Field(
        min_length=1, description="Unbroken takes, each named after the beat it starts in."
    )
    flat: list[str] = Field(
        default_factory=list, description="Beats that are a chart, not a 3D shot."
    )

    @model_validator(mode="after")
    def _beats_cover_the_scene(self) -> Film3dScene:
        edges = [0.0, *(b.end_sec for b in self.beats)]
        if [b.start_sec for b in self.beats] != edges[:-1] or edges[-1] != self.duration_sec:
            raise ValueError(f"Scene '{self.scene_id}': beats must cover it without gaps.")
        return self

    @model_validator(mode="after")
    def _cues_stay_inside(self) -> Film3dScene:
        for cue in self.sounds:
            if cue.at >= self.duration_sec or (cue.until or cue.at + 0.1) <= cue.at:
                raise ValueError(f"Scene '{self.scene_id}': '{cue.sound}' at {cue.at} has no room.")
        free = 0.0
        for piece in self.music:
            if not free <= piece.at < piece.until <= self.duration_sec:
                raise ValueError(f"Scene '{self.scene_id}': music at {piece.at} overlaps, or runs past the end.")
            if piece.fade_in + piece.fade_out > piece.until - piece.at:
                raise ValueError(f"Scene '{self.scene_id}': music at {piece.at} is too short for its fades.")
            free = piece.until
        unknown = {*self.shots, *self.flat} - {b.beat_id for b in self.beats}
        if unknown or self.beats[0].beat_id not in self.shots + self.flat:
            raise ValueError(f"Scene '{self.scene_id}': shots must be named after beats: {unknown}")
        return self

    def with_facts(self, facts: dict[str, Any]) -> Film3dScene:
        """Fill every {name} from the simulation; an unknown name is an error."""
        filled = self.model_copy(deep=True)
        for beat in filled.beats:
            if beat.note:
                beat.note = beat.note.format_map(facts)
            for line in beat.lines:
                line.text = line.text.format_map(facts)
        return filled

    def shot_end(self, name: str) -> float:
        """Where a take stops: at the next shot or chart, or at the end of the scene."""
        cuts = [b.start_sec for b in self.beats if b.beat_id in {*self.shots, *self.flat}]
        start = next(b.start_sec for b in self.beats if b.beat_id == name)
        return min((c for c in cuts if c > start), default=self.duration_sec)


# ---------------------------------------------------------------------------
# OBSERVATIONS (data/bouts/<bout_id>.yaml): what actually happened, row by row
# ---------------------------------------------------------------------------


class PunchRound(StrictModel):
    """One boxer's punch counts for one round, with the source they came from."""

    round: int = Field(ge=1, le=12)
    boxer: str = Field(pattern=r"^[a-z0-9_]+$")
    thrown: int = Field(ge=0, le=300)
    landed: int = Field(ge=0, le=300)
    power_thrown: int = Field(ge=0, le=300)
    power_landed: int = Field(ge=0, le=300)
    body_landed: int | None = Field(default=None, ge=0, le=300)
    knockdowns_scored: int = Field(default=0, ge=0, le=5)
    source_url: str = Field(min_length=1)

    @model_validator(mode="after")
    def _check_counts(self) -> PunchRound:
        _validate_https_url(self.source_url, "source_url")
        if self.landed > self.thrown:
            raise ValueError("landed cannot exceed thrown.")
        if self.power_thrown > self.thrown:
            raise ValueError("power_thrown cannot exceed thrown.")
        if self.power_landed > min(self.power_thrown, self.landed):
            raise ValueError("power_landed cannot exceed power_thrown or landed.")
        if self.body_landed is not None and self.body_landed > self.landed:
            raise ValueError("body_landed cannot exceed landed.")
        return self


class ScoreRound(StrictModel):
    """One official judge's card for one round."""

    round: int = Field(ge=1, le=12)
    judge: str = Field(min_length=1)
    points: dict[str, int]
    source_url: str = Field(min_length=1)

    @model_validator(mode="after")
    def _check_points(self) -> ScoreRound:
        _validate_https_url(self.source_url, "source_url")
        if len(self.points) != 2 or any(not 6 <= p <= 10 for p in self.points.values()):
            raise ValueError("points must map both boxers to 6..10.")
        return self


class BoutResult(StrictModel):
    """Official result. winner is null for a draw."""

    winner: str | None
    method: Literal["decision", "stoppage"]
    ending_round: int = Field(ge=1, le=12)
    source_url: str = Field(min_length=1)

    @model_validator(mode="after")
    def _check_url(self) -> BoutResult:
        _validate_https_url(self.source_url, "source_url")
        return self


class BoutObservation(StrictModel):
    """Full observed record of one real bout. Tables are all-or-nothing: no picked rounds."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    bout_id: str = Field(pattern=r"^[a-z0-9_]+$")
    boxers: list[str] = Field(min_length=2, max_length=2)
    result: BoutResult
    punch_rounds: list[PunchRound] = Field(default_factory=list)
    punch_data_unavailable: str | None = Field(default=None, min_length=20)
    score_rounds: list[ScoreRound] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_tables(self) -> BoutObservation:
        names = set(self.boxers)
        if len(names) != 2:
            raise ValueError("boxers must be two different ids.")
        if self.result.winner is not None and self.result.winner not in names:
            raise ValueError("result.winner must be one of the two boxers or null.")
        if bool(self.punch_rounds) == bool(self.punch_data_unavailable):
            raise ValueError("Give either punch_rounds or punch_data_unavailable, not both.")

        last = self.result.ending_round
        if self.punch_rounds:
            got = [(p.round, p.boxer) for p in self.punch_rounds]
            want = {(r, b) for r in range(1, last + 1) for b in names}
            if len(got) != len(set(got)) or set(got) != want:
                raise ValueError(f"punch_rounds must cover rounds 1..{last} for both boxers once.")
        if self.score_rounds:
            scored = last - 1 if self.result.method == "stoppage" else last
            judges = {s.judge for s in self.score_rounds}
            keys = [(s.round, s.judge) for s in self.score_rounds]
            want_keys = {(r, j) for r in range(1, scored + 1) for j in judges}
            if len(judges) != 3 or len(keys) != len(set(keys)) or set(keys) != want_keys:
                raise ValueError(f"score_rounds must cover rounds 1..{scored} for 3 judges once.")
            if any(set(s.points) != names for s in self.score_rounds):
                raise ValueError("Every score row must name both boxers.")
        return self


# ---------------------------------------------------------------------------
# PRE-REGISTERED VALIDATION PROTOCOL (matchups/<slug>/validation.yaml)
# ---------------------------------------------------------------------------


class BaselineWindow(StrictModel):
    """Which real bouts feed one fighter profile's measured baselines."""

    boxer: str = Field(pattern=r"^[a-z0-9_]+$")
    bouts: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique(self) -> BaselineWindow:
        if len(self.bouts) != len(set(self.bouts)):
            raise ValueError("Duplicate bout id in baseline window.")
        return self


class HoldoutBout(StrictModel):
    """A bout the model must predict and may never be tuned against."""

    bout_id: str = Field(pattern=r"^[a-z0-9_]+$")
    fighter_a_id: str = Field(pattern=r"^[a-z0-9_]+$")
    fighter_b_id: str = Field(pattern=r"^[a-z0-9_]+$")


class OpponentPolicy(StrictModel):
    """Fixed modeled values for held-out opponents, so their traits cannot be tuned."""

    fighter_ids: list[str] = Field(min_length=1)
    default_tactical_mode: str = Field(pattern=r"^[a-z0-9_]+$")
    open_stance_switch_mode: str | None = None
    feint_branch_complexity: float
    perceptual_download_skill: float
    guard_entropy_filter: float
    crisis_composure: float
    durability_index: float
    injury_output_multiplier: float


class HoldoutThresholds(StrictModel):
    """Pass marks, fixed before any observation is collected."""

    max_mean_round_brier: float = Field(gt=0.0, lt=0.5)
    max_bout_round_brier: float = Field(gt=0.0, le=2.0)
    max_median_thrown_rel_error: float = Field(gt=0.0, le=1.0)
    max_median_connect_rel_error: float = Field(gt=0.0, le=1.0)
    min_winner_calls: int = Field(ge=1)
    require_beating_levers_off: bool = True


class ValidationProtocol(StrictModel):
    """Pre-registered bout roster, baseline windows and pass marks."""

    schema_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    title: str = Field(min_length=1)
    evidence_tier: EvidenceTier = EvidenceTier.TIER_2_EDITORIAL_RECORD
    status: VerificationStatus
    provenance_url: str | None = None
    verification_note: str = Field(min_length=1)
    min_window_bouts: int = Field(ge=1, le=10)
    baseline_windows: dict[str, BaselineWindow]
    holdout_bouts: list[HoldoutBout] = Field(min_length=4)
    holdout_opponent_policy: OpponentPolicy
    thresholds: HoldoutThresholds

    @model_validator(mode="after")
    def _check(self) -> ValidationProtocol:
        _validate_https_url(self.provenance_url)
        if self.status == VerificationStatus.VERIFIED and not self.provenance_url:
            raise ValueError("A verified roster requires provenance_url.")
        ids = [b.bout_id for b in self.holdout_bouts]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate held-out bout id.")
        for bout in self.holdout_bouts:
            for fid in (bout.fighter_a_id, bout.fighter_b_id):
                if fid not in self.baseline_windows:
                    raise ValueError(f"Held-out fighter '{fid}' has no baseline window.")
        if self.thresholds.min_winner_calls > len(ids):
            raise ValueError("min_winner_calls exceeds the number of held-out bouts.")
        return self
