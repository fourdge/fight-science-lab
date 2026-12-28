import type { Shows } from "./theme";

export type VerificationStatus =
  | "verified"
  | "modeled_prior"
  | "placeholder_needs_citation";

export type EvidenceTier =
  | "tier_1_empirical"
  | "tier_2_editorial_record"
  | "tier_3_modeled_prior";

export type FallbackSchematicId =
  | "title_blueprint"
  | "peak_window_timeline"
  | "probability_trajectory"
  | "hicks_law_vectors"
  | "philly_shell_geometry"
  | "tornado_preview"
  | "contributor_slate";

export type OverlayComponentId =
  | "none"
  | "win_probability_curve"
  | "cognitive_vector_overlay"
  | "sensitivity_preview";

export type ZoneShares = {
  outer_range: number;
  entry_battle: number;
  mid_pocket: number;
  clinch_reset: number;
};

export type CredibleBand = {
  p10: number;
  p50: number;
  p90: number;
};

export type FighterMeta = {
  fighter_id: string;
  full_name: string;
  short_name: string;
  era_label: string;
  era_start_year: number;
  era_end_year: number;
  stance: string;
  accent_color_hex: string;
  corner_label: string;
  tactical_archetype: string;
};

export type RoundTrajectoryPoint = {
  round: number;
  fighter_a_round_win_share: number;
  fighter_b_round_win_share: number;
  even_round_share: number;
  fighter_a_live_lead_share: number;
  fighter_b_live_lead_share: number;
  draw_live_share: number;
  fighter_a_adaptation_level: number;
  fighter_b_adaptation_level: number;
  fighter_b_switched_pct: number;
  effective_hick_branches_a: number;
  effective_hick_branches_b: number;
  hick_bits_a: number;
  hick_bits_b: number;
  zone_shares: ZoneShares;
  stoppage_rate_in_round: number;
  crisis_event_rate: number;
};

export type SensitivityRow = {
  parameter_id: string;
  label: string;
  evidence_tier: EvidenceTier;
  status: VerificationStatus;
  mechanism_id: string;
  p10: number;
  p50: number;
  p90: number;
  baseline_fighter_a_win_prob: number;
  baseline_fighter_b_win_prob: number;
  fighter_a_win_prob_at_p10: number;
  fighter_a_win_prob_at_p90: number;
  fighter_b_win_prob_at_p10: number;
  fighter_b_win_prob_at_p90: number;
  fighter_a_delta_at_p10_pp: number;
  fighter_a_delta_at_p90_pp: number;
  min_delta_pp: number;
  max_delta_pp: number;
  total_swing_pp: number;
  favors_at_p90: "fighter_a" | "fighter_b";
};

export type AblationRow = {
  parameter_id: string;
  label: string;
  neutral_value: number;
  fighter_a_win_delta_pp: number;
  mid_pocket_delta_pp: number;
  stoppage_delta_pp: number;
  max_abs_effect_pp: number;
};

export type PhaseSplit = {
  fighter_a_round_win_share: number;
  fighter_b_round_win_share: number;
  even_round_share: number;
};

export type BacktestSummaryRow = {
  backtest_id: string;
  title: string;
  year: number;
  test_type: "historical_backtest" | "scenario_backtest";
  status: "PASS" | "KNOWN MISS" | "FAIL";
  known_miss: string | null;
  failures: string[];
  fighter_a_win_prob: number;
  fighter_b_win_prob: number;
  draw_prob: number;
  stoppage_prob: number;
  fighter_b_switch_rate: number;
  zone_occupancy: ZoneShares;
};

export type SimulationData = {
  metadata: {
    engine_version: string;
    architecture: string;
    matchup_id: string;
    seed: number;
    num_bouts: number;
    rounds: number;
    judges: number;
    camp_mode: "optimal_alignment" | "historical_variance";
    fighter_b_median_switch_round: number | null;
    fighter_b_switch_rate: number;
    config_hash: string;
  };
  summary: {
    fighter_a_win_prob: number;
    fighter_b_win_prob: number;
    draw_prob: number;
    majority_draw_prob: number;
    fighter_a_ko_prob: number;
    fighter_a_decision_prob: number;
    fighter_b_ko_prob: number;
    fighter_b_decision_prob: number;
    decision_breakdown: {
      fighter_a_ud_prob: number;
      fighter_a_md_prob: number;
      fighter_a_sd_prob: number;
      fighter_b_ud_prob: number;
      fighter_b_md_prob: number;
      fighter_b_sd_prob: number;
    };
    avg_completed_scorecard: {
      fighter_a: number;
      fighter_b: number;
    };
  };
  punch_telemetry: {
    fighter_a_thrown_per_round: number;
    fighter_a_landed_per_round: number;
    fighter_a_body_per_round: number;
    fighter_b_thrown_per_round: number;
    fighter_b_landed_per_round: number;
    fighter_b_body_per_round: number;
  };
  credible_bands: {
    method: string;
    fighter_a_win_prob: CredibleBand;
    fighter_b_win_prob: CredibleBand;
    draw_prob: CredibleBand;
    fighter_a_ko_prob: CredibleBand;
    fighter_b_decision_prob: CredibleBand;
  };
  camp_comparison: {
    optimal_alignment: {
      fighter_a_win_prob: number;
      fighter_b_win_prob: number;
      draw_prob: number;
    };
    historical_variance: {
      fighter_a_win_prob: number;
      fighter_b_win_prob: number;
      draw_prob: number;
    };
  };
  zone_occupancy: ZoneShares;
  crisis_metrics: {
    avg_crises_on_b_per_bout: number;
    avg_crises_on_a_per_bout: number;
    fighter_a_knockdowns_per_bout: number;
    fighter_b_knockdowns_per_bout: number;
    overall_stoppage_prob: number;
  };
  phase_splits: {
    early_r1_r4: PhaseSplit;
    middle_r5_r8: PhaseSplit;
    late_r9_r12: PhaseSplit;
  };
  round_trajectory: RoundTrajectoryPoint[];
  fighters: {
    fighter_a: FighterMeta;
    fighter_b: FighterMeta;
  };
  mechanisms: Array<{
    id: string;
    name: string;
    evidence_tier: EvidenceTier;
    citation_label: string;
    citation_doi_or_url: string;
    citation_status: VerificationStatus;
  }>;
  shared_levers: Record<
    string,
    {
      label: string;
      p10: number;
      p50: number;
      p90: number;
      evidence_tier: EvidenceTier;
      status: VerificationStatus;
      mechanism_id: string;
    }
  >;
  sensitivity: SensitivityRow[];
  ablation: AblationRow[];
  backtests: BacktestSummaryRow[];
  citation_audit: {
    placeholder_count: number;
    verified_mechanism_citations: number;
    total_mechanisms: number;
  };
};

export type EvidenceBadgeSpec = {
  source_label: string;
  evidence_tier: EvidenceTier;
  status: VerificationStatus;
  citation_ref: string;
};

export type StoryboardBeat = {
  beat_id: string;
  start_sec: number;
  end_sec: number;
  narration: string;
  visual_cue: string;
  asset_filename: string;
  fallback_schematic_id: FallbackSchematicId;
  overlay_component: OverlayComponentId;
  telemetry_bindings: string[];
  evidence_badge: EvidenceBadgeSpec;
};

export type DocumentaryScene = {
  scene_id: string;
  scene_number: number;
  title: string;
  detail_level: "full_pilot" | "outline";
  start_sec: number | null;
  end_sec: number | null;
  estimated_duration_sec: number;
  thesis: string;
  linked_mechanism_ids: string[];
  telemetry_bindings: string[];
  visual_motif: string;
  beats: StoryboardBeat[];
  outline_points: string[];
};

export type StoryboardData = {
  schema_version: string;
  project_title: string;
  subtitle: string;
  fps: number;
  width: number;
  height: number;
  pilot_scene_ids: string[];
  pilot_duration_seconds: number;
  narration_audio_filename: string;
  scenes: DocumentaryScene[];
};

export type AssetManifest = {
  assets: string[];
  audio: string[];
};

export type FilmLine = { at: number; text: string };

export type FilmMove = { at: number; by: "a" | "b"; move: string; fight: string; source_ref: string };

export type FilmBeat = {
  beat_id: string;
  start_sec: number;
  end_sec: number;
  shows: Shows;
  idea: string;
  lines: FilmLine[];
  /** Only in an imagined fight: what each man does, and the real fight he did it in. */
  moves: FilmMove[];
  source: EvidenceBadgeSpec | null;
  /** Replaces the usual text beside the label. */
  note: string | null;
};

export type Film3dScene = {
  schema_version: string;
  scene_id: string;
  title: string;
  question: string;
  fps: number;
  width: number;
  height: number;
  duration_sec: number;
  audio_filename: string;
  beats: FilmBeat[];
  /** Pictures time themselves to these, so a blow is seen when it is heard. */
  sounds: { at: number; sound: string }[];
  real_fight: {
    opponent: string;
    date_label: string;
    round: number;
    /** Shown in place of "Round N". */
    moment: string | null;
    /** What that becomes when the words move on to the rest of the fight. */
    later?: string | null;
    quote: string;
    quoted: string;
    cards: string[];
    verdict: string;
    won_by: "a" | "b" | "draw" | "neither";
    /** What an expert would say is missing. */
    note: string | null;
  } | null;
  /** Both men's real fights either side of the one they missed. */
  timeline: { from_year: number; planned: string; fought: string; a: FilmCareer; b: FilmCareer } | null;
  /** The fight we coded ourselves, and when our old theory said his hands go up. */
  tape: { expected_from_round: number; coders: string } | null;
  /** A published count: one southpaw, one other boxer, picked at random. Who has the better record? */
  study: { boxers: number; southpaws: number | null; who: string; southpaw_better_pct: number } | null;
  title_card: string | null;
  /** Where to read more, on the end card. */
  page_address: string | null;
  /** Unbroken takes, each named after the beat it starts in. */
  shots: string[];
  /** Beats that are a chart, not a filmed shot. */
  flat: string[];
};

export type FilmBout = { date: string; opponent: string; result: "win" | "loss" | "draw"; how: "decision" | "stoppage" };
export type FilmCareer = { bouts: FilmBout[] };

export type InAHundred = {
  a_win: number;
  a_decision: number;
  a_stoppage: number;
  draw: number;
  b_win: number;
};

/** One round fought a hundred times. */
export type RoundOfAHundred = { a_win: number; draw: number; b_win: number };

export type BodyBill = {
  body_shots_usual: number;
  body_shots_here: number;
  pace_usual: number[];
  pace_here: number[];
  /** Fewer punches a round in the last four rounds than in the first four. */
  late_drop_usual: number;
  late_drop_here: number;
};

export type FightRound = {
  round: number;
  won_by: "a" | "even" | "b";
  a_landed: number;
  b_landed: number;
  b_hurt: boolean;
};

export type OneFight = {
  fight_number: number;
  winner: "a" | "draw" | "b";
  cards_a_b: [number, number][];
  rounds: FightRound[];
};

/** The part of artifacts/story.json the film scenes draw. */
export type StoryData = {
  metadata: { config_hash: string; fights: number };
  /** The same words and whole numbers the narration uses. */
  facts: { a_pace: number; b_pace: number; b_hit: number; fights: string; late: string; each_round_late: string };
  scare: {
    round: number;
    survives_round_pct: number;
    if_hurt_of_100: InAHundred;
    if_not_of_100: InAHundred;
    /** Hurt, and he lasts the round. */
    if_he_lasts_of_100: InAHundred;
  };
  /** Round one as it is, and with Slot A standing the ordinary way. */
  mirror: { round_one_of_100: RoundOfAHundred; if_ordinary_of_100: RoundOfAHundred };
  /** Slot A's first rounds, and the fight if Slot B never learned. */
  reading: {
    rounds_of_100: RoundOfAHundred[];
    usual_of_100: InAHundred;
    b_never_learns_of_100: InAHundred;
  };
  /** The fight if Slot B holds one guard all night, not the mix seen on tape. */
  guard: Record<"low_all_night_of_100" | "high_all_night_of_100", InAHundred>;
  /** Slot B is hurt and hears the bell: what each plan is worth from there. */
  corner: { plans: Record<"hold" | "fight_back" | "hands_high", { of_100: InAHundred }> };
  /** The body shots each man takes over twelve rounds, and punches thrown round by round. */
  bill: Record<"a" | "b", BodyBill>;
  /** How high Slot B held his hands in the real fight we coded, a random frame at a time. */
  tape: {
    frames: number;
    /** The first count, in frames. */
    rounds: { round: number; high: number; middle: number; low: number; unclear: number }[];
    /** High hands in a hundred readable frames, before and after the round our theory named. */
    high_of_100: Record<"first_count" | "second_count", { early: number; late: number }>;
    counts_agree_of_100: number;
  };
  /** Who has won more rounds, after each round. */
  ahead_of_100: (RoundOfAHundred & { round: number })[];
  /** Slot B's wins run again with him learning late, and every fight for each round of being late. */
  solving: {
    rounds_late: number;
    his_wins_run_late_of_100: InAHundred;
    by_rounds_late: (InAHundred & { rounds: number })[];
    a_draws_level_at: number;
    a_is_favourite_from: number;
  };
  /** The same two men twice in one year, and how often another night changes the result. */
  nights: {
    rematch: { man: string; other: string; nights: [RealNight, RealNight] };
    result_changes_of_100: number;
    result_changes_if_only_ring_luck_of_100: number;
  };
  /** The second model: our opinion that the fight was in Slot B's head, as a typical bad night for him. */
  in_his_head: {
    of_100: InAHundred;
    /** How far below his usual night it is, in spreads of his real nights. */
    spreads_below_usual: number;
    b_throws_less_pct: number;
    b_lands_of_100: { usual: number; here: number };
  };
  /** The one run on real fights we had set aside, copied from its saved output. */
  final_test: {
    status: "PASS" | "FAIL";
    met: Record<"winners" | "rounds" | "landed" | "thrown" | "worst_fight" | "levers", boolean>;
    fights: { winner: "a" | "b"; opponent: string; year: number; gave_of_100: number }[];
    settings: number;
    round_error: { ours: number; without: number };
  };
  /** One fight, run twice. */
  twins: { fights_searched: number; on_time: OneFight; late: OneFight };
  /** The fight re-run with its inputs nudged, over and over. */
  how_sure: {
    a_win_pct_p10_p50_p90: [number, number, number];
    a_win_pct_p10_p50_p90_if_only: Record<"punch_stats" | "knockdowns" | "traits" | "theories" | "stoppages" | "guards" | "body_shots", [number, number, number]>;
    each_world: VariedWorld[];
    /** What stayed true, in a hundred of those re-runs. */
    holds_in_pct_of_worlds: Record<"most_fights_go_the_distance", number>;
  };
};

export type RealNight = { date: string; thrown: number; landed: number; other_landed: number };

export type VariedWorld = {
  a_win_pct: number;
  b_win_pct: number;
  goes_the_distance: boolean;
  late_helps_a: boolean;
};
