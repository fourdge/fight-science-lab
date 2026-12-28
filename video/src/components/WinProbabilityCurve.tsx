import React from "react";
import { scaleLinear } from "d3-scale";
import { area, curveMonotoneX, line } from "d3-shape";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";
import type { RoundTrajectoryPoint, SimulationData } from "../types";

type WinProbabilityCurveProps = {
  simulation: SimulationData;
  highlightCrossover?: boolean;
  durationInFrames: number;
};

export const WinProbabilityCurve: React.FC<WinProbabilityCurveProps> = ({
  simulation,
  highlightCrossover = false,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const fa = simulation.fighters.fighter_a;
  const fb = simulation.fighters.fighter_b;
  const data = simulation.round_trajectory;

  const chartWidth = 1140;
  const chartHeight = 520;
  // Extra top padding reserves a dedicated phase-header strip ABOVE the 100% gridline
  const pad = { top: 64, right: 44, bottom: 56, left: 68 };

  const xScale = scaleLinear().domain([1, 12]).range([pad.left, chartWidth - pad.right]);
  const yScale = scaleLinear().domain([0, 1]).range([chartHeight - pad.bottom, pad.top]);

  const aLineGen = line<RoundTrajectoryPoint>()
    .x((d) => xScale(d.round))
    .y((d) => yScale(d.fighter_a_live_lead_share))
    .curve(curveMonotoneX);

  const bLineGen = line<RoundTrajectoryPoint>()
    .x((d) => xScale(d.round))
    .y((d) => yScale(d.fighter_b_live_lead_share))
    .curve(curveMonotoneX);

  const aAreaGen = area<RoundTrajectoryPoint>()
    .x((d) => xScale(d.round))
    .y0(yScale(0))
    .y1((d) => yScale(d.fighter_a_live_lead_share))
    .curve(curveMonotoneX);

  const bAreaGen = area<RoundTrajectoryPoint>()
    .x((d) => xScale(d.round))
    .y0(yScale(0))
    .y1((d) => yScale(d.fighter_b_live_lead_share))
    .curve(curveMonotoneX);

  const aPath = aLineGen(data) ?? "";
  const bPath = bLineGen(data) ?? "";
  const aAreaPath = aAreaGen(data) ?? "";
  const bAreaPath = bAreaGen(data) ?? "";

  // Smooth continuous sweep across most of the beat (prevents dead static frames!)
  const revealEnd = highlightCrossover ? 1.8 * fps : Math.max(3 * fps, durationInFrames * 0.72);
  const revealProgress = interpolate(
    frame,
    [0, revealEnd],
    [highlightCrossover ? 0.50 : 0.05, 1],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.bezier(0.22, 1, 0.36, 1),
    }
  );
  const clipWidth = pad.left + (chartWidth - pad.left - pad.right) * revealProgress;

  // Continuous live round cursor tracking along the trajectory for the entire beat
  const activeRoundFloat = interpolate(frame, [0, Math.max(1, durationInFrames)], [1, 12], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const activeIdx = Math.min(data.length - 1, Math.max(0, Math.round(activeRoundFloat) - 1));
  const livePt = data[activeIdx] ?? data[0];

  // Round-control flip point (first round where Slot B wins more rounds than Slot A)
  const flipPoint =
    data.find((d) => d.fighter_b_round_win_share >= d.fighter_a_round_win_share) ??
    data[Math.min(4, data.length - 1)];

  const flipOpacity = interpolate(
    frame,
    [highlightCrossover ? 0.4 * fps : 2.8 * fps, highlightCrossover ? 1.1 * fps : 3.6 * fps],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const s = simulation.summary;
  const bands = simulation.credible_bands;
  const phases = simulation.phase_splits;
  const pt = simulation.punch_telemetry;
  const switchRd = simulation.metadata.fighter_b_median_switch_round;

  return (
    <div
      style={{
        position: "absolute",
        top: 118,
        left: theme.layout.safeX,
        right: theme.layout.safeX,
        display: "flex",
        gap: 28,
        alignItems: "stretch",
      }}
    >
      {/* Left: Animated D3/SVG Live Lead & Stoppage Share Card */}
      <div
        style={{
          flex: "0 0 1164px",
          backgroundColor: theme.colors.obsidianPanel,
          border: `1px solid ${theme.colors.boneHairline}`,
          borderRadius: theme.layout.radiusMd,
          padding: "18px 16px 14px",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "baseline",
            padding: "0 18px 4px",
          }}
        >
          <div>
            <div
              style={{
                fontFamily: theme.fonts.mono,
                fontSize: 13,
                letterSpacing: 2.5,
                color: theme.colors.boneMuted,
              }}
            >
              {`LIVE SCORECARD LEAD & STOPPAGE SHARE (N = ${simulation.metadata.num_bouts.toLocaleString()} BOUTS)`}
            </div>
            <div
              style={{
                fontFamily: theme.fonts.display,
                fontSize: 27,
                fontWeight: 700,
                color: theme.colors.boneInk,
                marginTop: 3,
              }}
            >
              Early Pocket Chaos vs. Mid-Fight Perceptual Downloading
            </div>
          </div>

          <div
            style={{
              display: "flex",
              gap: 20,
              flexShrink: 0,
              whiteSpace: "nowrap",
              fontFamily: theme.fonts.mono,
              fontSize: 14,
            }}
          >
            <span style={{ color: fa.accent_color_hex }}>
              {`● ${fa.short_name} (${fa.era_start_year}–${String(fa.era_end_year).slice(-2)})`}
            </span>
            <span style={{ color: fb.accent_color_hex }}>
              {`● ${fb.short_name} (${fb.era_start_year}–${String(fb.era_end_year).slice(-2)})`}
            </span>
          </div>
        </div>

        <svg width={chartWidth} height={chartHeight} viewBox={`0 0 ${chartWidth} ${chartHeight}`}>
          <defs>
            <clipPath id="fsl-curve-reveal">
              <rect x={0} y={0} width={clipWidth} height={chartHeight} />
            </clipPath>
          </defs>

          {/* Phase Header Strip ABOVE 100% Gridline (zero line overlap!) */}
          <text
            x={(xScale(1) + xScale(4.5)) / 2}
            y={pad.top - 22}
            textAnchor="middle"
            fill={fa.accent_color_hex}
            fontFamily={theme.fonts.mono}
            fontSize={13}
            letterSpacing={1.5}
          >
            R1–R4: EARLY CHAOS
          </text>
          <text
            x={(xScale(4.5) + xScale(8.5)) / 2}
            y={pad.top - 22}
            textAnchor="middle"
            fill={theme.colors.boneMuted}
            fontFamily={theme.fonts.mono}
            fontSize={13}
            letterSpacing={1.5}
          >
            R5–R8: ADAPTATION WINDOW
          </text>
          <text
            x={(xScale(8.5) + xScale(12)) / 2}
            y={pad.top - 22}
            textAnchor="middle"
            fill={fb.accent_color_hex}
            fontFamily={theme.fonts.mono}
            fontSize={13}
            letterSpacing={1.5}
          >
            R9–R12: CENTRAL GOVERNOR
          </text>

          {/* Phase Shading Bands */}
          <rect
            x={xScale(1)}
            y={pad.top}
            width={xScale(4.5) - xScale(1)}
            height={chartHeight - pad.top - pad.bottom}
            fill={theme.colors.kineticAmberWash}
          />
          <rect
            x={xScale(4.5)}
            y={pad.top}
            width={xScale(8.5) - xScale(4.5)}
            height={chartHeight - pad.top - pad.bottom}
            fill="rgba(244, 241, 234, 0.03)"
          />
          <rect
            x={xScale(8.5)}
            y={pad.top}
            width={xScale(12) - xScale(8.5)}
            height={chartHeight - pad.top - pad.bottom}
            fill={theme.colors.tacticalCyanWash}
          />

          {/* Y-Axis Gridlines */}
          {[0, 0.25, 0.5, 0.75, 1.0].map((tick) => {
            const y = yScale(tick);
            const isFifty = tick === 0.5;
            return (
              <g key={tick}>
                <line
                  x1={pad.left}
                  y1={y}
                  x2={chartWidth - pad.right}
                  y2={y}
                  stroke={isFifty ? "rgba(244, 241, 234, 0.32)" : theme.colors.boneHairline}
                  strokeWidth={isFifty ? 1.5 : 1}
                  strokeDasharray={isFifty ? "6 6" : undefined}
                />
                <text
                  x={pad.left - 12}
                  y={y + 5}
                  textAnchor="end"
                  fill={isFifty ? theme.colors.boneInk : theme.colors.boneMuted}
                  fontFamily={theme.fonts.mono}
                  fontSize={14}
                >
                  {`${Math.round(tick * 100)}%`}
                </text>
              </g>
            );
          })}

          {/* Continuous moving vertical scanner line */}
          <line
            x1={xScale(activeRoundFloat)}
            y1={pad.top}
            x2={xScale(activeRoundFloat)}
            y2={chartHeight - pad.bottom}
            stroke="rgba(244, 241, 234, 0.22)"
            strokeWidth={1.5}
          />

          {/* X-Axis Round Ticks */}
          {data.map((d) => {
            const x = xScale(d.round);
            const isCurrent = d.round === livePt.round;
            return (
              <g key={d.round}>
                <line
                  x1={x}
                  y1={chartHeight - pad.bottom}
                  x2={x}
                  y2={chartHeight - pad.bottom + 8}
                  stroke={isCurrent ? theme.colors.boneInk : theme.colors.boneMuted}
                />
                <text
                  x={x}
                  y={chartHeight - pad.bottom + 28}
                  textAnchor="middle"
                  fill={isCurrent ? theme.colors.boneInk : theme.colors.boneMuted}
                  fontFamily={theme.fonts.mono}
                  fontSize={15}
                  fontWeight={isCurrent ? 700 : 400}
                >
                  {`R${d.round}`}
                </text>
              </g>
            );
          })}

          {/* Animated Trajectories */}
          <g clipPath="url(#fsl-curve-reveal)">
            <path d={aAreaPath} fill="rgba(245, 158, 11, 0.10)" />
            <path d={bAreaPath} fill="rgba(6, 182, 212, 0.10)" />
            <path
              d={aPath}
              fill="none"
              stroke={fa.accent_color_hex}
              strokeWidth={4}
              strokeLinecap="round"
            />
            <path
              d={bPath}
              fill="none"
              stroke={fb.accent_color_hex}
              strokeWidth={4}
              strokeLinecap="round"
            />

            {data.map((d) => (
              <g key={d.round}>
                <circle
                  cx={xScale(d.round)}
                  cy={yScale(d.fighter_a_live_lead_share)}
                  r={d.round === livePt.round ? 6.5 : 4.2}
                  fill={theme.colors.obsidianSlate}
                  stroke={fa.accent_color_hex}
                  strokeWidth={2.5}
                />
                <circle
                  cx={xScale(d.round)}
                  cy={yScale(d.fighter_b_live_lead_share)}
                  r={d.round === livePt.round ? 6.5 : 4.2}
                  fill={theme.colors.obsidianSlate}
                  stroke={fb.accent_color_hex}
                  strokeWidth={2.5}
                />
              </g>
            ))}
          </g>

          {/* Round-Control Flip Callout */}
          {flipPoint && (
            <g opacity={flipOpacity}>
              <line
                x1={xScale(flipPoint.round)}
                y1={pad.top}
                x2={xScale(flipPoint.round)}
                y2={chartHeight - pad.bottom}
                stroke={theme.colors.alertCrimson}
                strokeWidth={2}
                strokeDasharray="5 5"
              />
              <circle
                cx={xScale(flipPoint.round)}
                cy={yScale(flipPoint.fighter_b_live_lead_share)}
                r={8.5}
                fill={theme.colors.alertCrimsonGlow}
                stroke={theme.colors.alertCrimson}
                strokeWidth={2.5}
              />
              <rect
                x={xScale(flipPoint.round) + 14}
                y={Math.max(pad.top + 12, yScale(flipPoint.fighter_b_live_lead_share) - 60)}
                width={310}
                height={54}
                rx={6}
                fill={theme.colors.obsidianScrim}
                stroke={theme.colors.alertCrimson}
                strokeWidth={1.4}
              />
              <text
                x={xScale(flipPoint.round) + 26}
                y={Math.max(pad.top + 34, yScale(flipPoint.fighter_b_live_lead_share) - 38)}
                fill={theme.colors.alertCrimson}
                fontFamily={theme.fonts.mono}
                fontSize={13}
                fontWeight={700}
              >
                {`ROUND-CONTROL FLIP (ROUND ${flipPoint.round})`}
              </text>
              <text
                x={xScale(flipPoint.round) + 26}
                y={Math.max(pad.top + 54, yScale(flipPoint.fighter_b_live_lead_share) - 18)}
                fill={theme.colors.boneInk}
                fontFamily={theme.fonts.mono}
                fontSize={13}
              >
                {switchRd === null
                  ? "ONE GUARD FROM BELL TO BELL"
                  : `GUARD CHANGE MEAN R${switchRd.toFixed(1)} · ${Math.round(
                      flipPoint.fighter_b_switched_pct * 100
                    )}% BY R${flipPoint.round}`}
              </text>
            </g>
          )}
        </svg>

        {/* Continuous live 4-zone occupancy ribbon for current round */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            padding: "4px 18px 0",
            fontFamily: theme.fonts.mono,
            fontSize: 12,
            color: theme.colors.boneMuted,
          }}
        >
          <span style={{ color: theme.colors.boneInk, fontWeight: 700, whiteSpace: "nowrap" }}>
            {`R${livePt.round} 4-ZONE MIX:`}
          </span>
          <span>{`OUTER ${(livePt.zone_shares.outer_range * 100).toFixed(0)}%`}</span>
          <span>·</span>
          <span>{`ENTRY ${(livePt.zone_shares.entry_battle * 100).toFixed(0)}%`}</span>
          <span>·</span>
          <span style={{ color: fa.accent_color_hex }}>
            {`POCKET ${(livePt.zone_shares.mid_pocket * 100).toFixed(0)}%`}
          </span>
          <span>·</span>
          <span style={{ color: fb.accent_color_hex }}>
            {`CLINCH ${(livePt.zone_shares.clinch_reset * 100).toFixed(0)}%`}
          </span>
          <span style={{ marginLeft: "auto", color: theme.colors.boneSubtle }}>
            {`SIM PUNCHES/RD: ${fa.short_name} ${pt.fighter_a_landed_per_round.toFixed(1)}/${pt.fighter_a_thrown_per_round.toFixed(0)} · ${fb.short_name} ${pt.fighter_b_landed_per_round.toFixed(1)}/${pt.fighter_b_thrown_per_round.toFixed(0)}`}
          </span>
        </div>
      </div>

      {/* Right: 80% Credible Probability Bands & Phase Breakdown */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 18 }}>
        <div
          style={{
            backgroundColor: theme.colors.obsidianPanel,
            border: `1px solid ${theme.colors.boneHairline}`,
            borderRadius: theme.layout.radiusMd,
            padding: "20px 24px",
          }}
        >
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 13,
              letterSpacing: 2.2,
              color: theme.colors.boneMuted,
            }}
          >
            80% SHELF CREDIBLE BANDS (P10–P90)
          </div>

          <div style={{ marginTop: 14 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 16,
                  color: fb.accent_color_hex,
                  fontWeight: 700,
                }}
              >
                {fb.short_name}
              </span>
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 34,
                  fontWeight: 800,
                  color: theme.colors.boneInk,
                }}
              >
                {`${(bands.fighter_b_win_prob.p10 * 100).toFixed(0)}–${(
                  bands.fighter_b_win_prob.p90 * 100
                ).toFixed(0)}%`}
              </span>
            </div>
            <div style={{ fontFamily: theme.fonts.mono, fontSize: 13, color: theme.colors.boneMuted, marginTop: 2 }}>
              {`MED ${(s.fighter_b_win_prob * 100).toFixed(1)}% · DEC ${(
                s.fighter_b_decision_prob * 100
              ).toFixed(1)}% · KO ${(s.fighter_b_ko_prob * 100).toFixed(1)}%`}
            </div>
          </div>

          <div style={{ height: 1, backgroundColor: theme.colors.boneHairline, margin: "14px 0" }} />

          <div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 16,
                  color: fa.accent_color_hex,
                  fontWeight: 700,
                }}
              >
                {fa.short_name}
              </span>
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 34,
                  fontWeight: 800,
                  color: theme.colors.boneInk,
                }}
              >
                {`${(bands.fighter_a_win_prob.p10 * 100).toFixed(0)}–${(
                  bands.fighter_a_win_prob.p90 * 100
                ).toFixed(0)}%`}
              </span>
            </div>
            <div style={{ fontFamily: theme.fonts.mono, fontSize: 13, color: theme.colors.boneMuted, marginTop: 2 }}>
              {`MED ${(s.fighter_a_win_prob * 100).toFixed(1)}% · DEC ${(
                s.fighter_a_decision_prob * 100
              ).toFixed(1)}% · KO ${(s.fighter_a_ko_prob * 100).toFixed(1)}%`}
            </div>
          </div>

          <div
            style={{
              marginTop: 14,
              paddingTop: 12,
              borderTop: `1px solid ${theme.colors.boneHairline}`,
              display: "flex",
              justifyContent: "space-between",
              fontFamily: theme.fonts.mono,
              fontSize: 13,
              color: theme.colors.boneMuted,
            }}
          >
            <span>{`DRAW: ${(s.draw_prob * 100).toFixed(1)}%`}</span>
            <span>{`AVG CARD: ${s.avg_completed_scorecard.fighter_b.toFixed(1)}–${s.avg_completed_scorecard.fighter_a.toFixed(1)}`}</span>
          </div>
        </div>

        {/* Phase Win-Share Panel */}
        <div
          style={{
            flex: 1,
            backgroundColor: theme.colors.obsidianPanel,
            border: `1px solid ${theme.colors.boneHairline}`,
            borderRadius: theme.layout.radiusMd,
            padding: "20px 24px",
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 13,
              letterSpacing: 2.2,
              color: theme.colors.boneMuted,
            }}
          >
            ROUND WIN SHARE BY PHASE
          </div>

          {[
            { label: "R1–R4 EARLY CHAOS", data: phases.early_r1_r4 },
            { label: "R5–R8 ADAPTATION", data: phases.middle_r5_r8 },
            { label: "R9–R12 LATE REGULATION", data: phases.late_r9_r12 },
          ].map((row) => (
            <div key={row.label}>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  fontFamily: theme.fonts.mono,
                  fontSize: 13,
                  color: theme.colors.boneInk,
                  marginBottom: 6,
                }}
              >
                <span>{row.label}</span>
                <span>
                  <span style={{ color: fa.accent_color_hex }}>
                    {`${(row.data.fighter_a_round_win_share * 100).toFixed(0)}%`}
                  </span>
                  {" / "}
                  <span style={{ color: fb.accent_color_hex }}>
                    {`${(row.data.fighter_b_round_win_share * 100).toFixed(0)}%`}
                  </span>
                </span>
              </div>
              <div
                style={{
                  display: "flex",
                  height: 12,
                  borderRadius: 4,
                  overflow: "hidden",
                  backgroundColor: "rgba(244,241,234,0.08)",
                }}
              >
                <div
                  style={{
                    width: `${row.data.fighter_a_round_win_share * 100}%`,
                    backgroundColor: fa.accent_color_hex,
                  }}
                />
                <div
                  style={{
                    width: `${row.data.even_round_share * 100}%`,
                    backgroundColor: "rgba(244,241,234,0.28)",
                  }}
                />
                <div
                  style={{
                    width: `${row.data.fighter_b_round_win_share * 100}%`,
                    backgroundColor: fb.accent_color_hex,
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
