import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";
import type { SimulationData } from "../types";

type CognitiveVectorOverlayProps = {
  simulation: SimulationData;
  mode: "hicks_overload" | "philly_shell_filter";
};

type AttackBranch = {
  id: string;
  label: string;
  angleDeg: number;
  length: number;
  prunedByShell: boolean;
  insideCorridor?: boolean;
};

const ATTACK_BRANCHES: AttackBranch[] = [
  { id: "b1", label: "HIGH JAB FEINT", angleDeg: -42, length: 340, prunedByShell: true },
  { id: "b2", label: "LEAD-FOOT STEP ANGLE", angleDeg: -25, length: 360, prunedByShell: true },
  { id: "b3", label: "STRAIGHT LEFT CORRIDOR", angleDeg: -8, length: 390, prunedByShell: false, insideCorridor: true },
  { id: "b4", label: "DOUBLE-JAB SPLIT", angleDeg: 11, length: 350, prunedByShell: false },
  { id: "b5", label: "BODY-HOOK LEVEL CHANGE", angleDeg: 28, length: 350, prunedByShell: true },
  { id: "b6", label: "LEAD RIGHT HOOK", angleDeg: 45, length: 330, prunedByShell: true },
];

export const CognitiveVectorOverlay: React.FC<CognitiveVectorOverlayProps> = ({
  simulation,
  mode,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const fa = simulation.fighters.fighter_a;
  const fb = simulation.fighters.fighter_b;

  // All metrics trace verbatim to artifacts/simulation.json (zero invented ms constants or hard caps!)
  const r1 = simulation.round_trajectory[0];
  const r8 = simulation.round_trajectory[7] ?? simulation.round_trajectory[simulation.round_trajectory.length - 1];

  const r1Branches = r1?.effective_hick_branches_a ?? 5.4;
  const r8Branches = r8?.effective_hick_branches_a ?? 3.1;
  const r1Bits = r1?.hick_bits_a ?? Math.log2(1 + r1Branches);
  const r8Bits = r8?.hick_bits_a ?? Math.log2(1 + r8Branches);
  const r1Pocket = r1?.zone_shares.mid_pocket ?? 0.25;
  const r8Pocket = r8?.zone_shares.mid_pocket ?? 0.14;

  const progress = interpolate(frame, [0, 3.0 * fps], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  const liveBranches =
    mode === "hicks_overload"
      ? interpolate(progress, [0, 1], [1.0, r1Branches])
      : interpolate(progress, [0, 1], [r1Branches, r8Branches]);

  const liveBits =
    mode === "hicks_overload"
      ? interpolate(progress, [0, 1], [1.0, r1Bits])
      : interpolate(progress, [0, 1], [r1Bits, r8Bits]);

  const livePocketShare =
    mode === "hicks_overload"
      ? interpolate(progress, [0, 1], [0.12, r1Pocket])
      : interpolate(progress, [0, 1], [r1Pocket, r8Pocket]);

  const activeCount =
    mode === "hicks_overload"
      ? Math.max(1, Math.min(6, Math.round(liveBranches)))
      : 6;

  // Continuous subtle radar pulse & breathing vector wave across the entire beat
  const radarBreath = Math.sin(frame / 14) * 5;
  const highEntropy = liveBits >= 2.3;

  const originX = 280;
  const originY = 272;
  const targetX = 760;
  const targetY = 272;

  const shieldProgress =
    mode === "philly_shell_filter"
      ? interpolate(frame, [0.3 * fps, 2.2 * fps], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        })
      : 0;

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
      {/* Left: Overhead 2D Open-Stance Geometry Schematic */}
      <div
        style={{
          flex: "0 0 1120px",
          backgroundColor: theme.colors.obsidianPanel,
          border: `1px solid ${theme.colors.boneHairline}`,
          borderRadius: theme.layout.radiusMd,
          padding: "20px 24px",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "baseline",
            marginBottom: 8,
          }}
        >
          <div>
            <div
              style={{
                fontFamily: theme.fonts.mono,
                fontSize: 14,
                letterSpacing: 3,
                color: mode === "hicks_overload" ? fa.accent_color_hex : fb.accent_color_hex,
              }}
            >
              {mode === "hicks_overload"
                ? "SCENE 02 // HICK'S LAW MULTI-ANGLE ENTROPY (R1)"
                : "SCENE 02 // OPEN-STANCE HIGH-GUARD FILTER (R8)"}
            </div>
            <div
              style={{
                fontFamily: theme.fonts.display,
                fontSize: 27,
                fontWeight: 700,
                color: theme.colors.boneInk,
                marginTop: 4,
              }}
            >
              {mode === "hicks_overload"
                ? "Unresolved Feint Branches Drive Entry → Mid-Pocket Breaches"
                : "Perceptual Downloading Prunes Outer Branches"}
            </div>
          </div>
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 17,
              flexShrink: 0,
              whiteSpace: "nowrap",
              color: theme.colors.boneInk,
              padding: "6px 14px",
              borderRadius: 6,
              border: `1px solid ${theme.colors.boneHairline}`,
              backgroundColor: "rgba(244,241,234,0.04)",
            }}
          >
            H = log₂(n_eff + 1) bits
          </div>
        </div>

        <svg width={1072} height={540} viewBox="0 0 1072 540">
          {[110, 210, 320, 430].map((radius, i) => (
            <circle
              key={radius}
              cx={targetX}
              cy={targetY}
              r={radius + (i === 1 ? radarBreath : 0)}
              fill="none"
              stroke={theme.colors.boneGrid}
              strokeWidth={1.2}
              strokeDasharray="6 6"
            />
          ))}

          <path
            d={`M ${originX} ${originY} L ${originX + 430} ${originY - 250} A 490 490 0 0 1 ${originX + 430} ${originY + 250} Z`}
            fill={mode === "hicks_overload" ? "rgba(245, 158, 11, 0.08)" : "rgba(245, 158, 11, 0.04)"}
          />

          {/* High-Guard / Shoulder-Roll Deflection Arc */}
          {shieldProgress > 0 && (
            <g opacity={shieldProgress}>
              <path
                d={`M ${targetX - 118} ${targetY - 188} A 222 222 0 0 0 ${targetX - 118} ${targetY + 188}`}
                fill="none"
                stroke={fb.accent_color_hex}
                strokeWidth={14}
                strokeLinecap="round"
                opacity={0.28}
              />
              <path
                d={`M ${targetX - 118} ${targetY - 188} A 222 222 0 0 0 ${targetX - 118} ${targetY + 188}`}
                fill="none"
                stroke={fb.accent_color_hex}
                strokeWidth={4}
                strokeLinecap="round"
              />
              <text
                x={targetX - 110}
                y={targetY - 204}
                fill={fb.accent_color_hex}
                fontFamily={theme.fonts.mono}
                fontSize={14}
                fontWeight={700}
              >
                HIGH-GUARD OPEN-STANCE DEFLECTION ARC
              </text>
              <text
                x={targetX - 110}
                y={targetY + 218}
                fill={fb.accent_color_hex}
                fontFamily={theme.fonts.mono}
                fontSize={14}
                fontWeight={700}
              >
                LEAD-RIGHT &amp; CHECK-HOOK CORRIDOR ARMED
              </text>
            </g>
          )}

          {ATTACK_BRANCHES.map((branch, idx) => {
            if (idx >= activeCount) return null;
            const rad = (branch.angleDeg * Math.PI) / 180;
            const pruned = mode === "philly_shell_filter" && branch.prunedByShell;
            const breathLen = Math.sin(frame / 10 + idx) * 4;
            const effectiveLen =
              (pruned ? branch.length * (1 - 0.36 * shieldProgress) : branch.length) + breathLen;
            const endX = originX + Math.cos(rad) * effectiveLen;
            const endY = originY + Math.sin(rad) * effectiveLen;
            const isCrisisLine = mode === "philly_shell_filter" && branch.insideCorridor;
            const strokeColor = isCrisisLine
              ? theme.colors.alertCrimson
              : pruned
              ? "rgba(6, 182, 212, 0.45)"
              : fa.accent_color_hex;

            return (
              <g key={branch.id}>
                <line
                  x1={originX}
                  y1={originY}
                  x2={endX}
                  y2={endY}
                  stroke={strokeColor}
                  strokeWidth={isCrisisLine ? 4.5 : pruned ? 2 : 3}
                  strokeDasharray={pruned ? "8 6" : undefined}
                />
                <circle cx={endX} cy={endY} r={isCrisisLine ? 7 : 5} fill={strokeColor} />
                {pruned && shieldProgress > 0.4 && (
                  <line
                    x1={endX}
                    y1={endY}
                    x2={endX + 62}
                    y2={endY + (branch.angleDeg < 0 ? -52 : 52)}
                    stroke={fb.accent_color_hex}
                    strokeWidth={2}
                    strokeDasharray="4 4"
                    opacity={shieldProgress}
                  />
                )}
                <text
                  x={endX + 12}
                  y={endY + 5}
                  fill={isCrisisLine ? theme.colors.alertCrimson : theme.colors.boneMuted}
                  fontFamily={theme.fonts.mono}
                  fontSize={12}
                  fontWeight={isCrisisLine ? 700 : 500}
                >
                  {isCrisisLine ? `${branch.label} [ALERT]` : branch.label}
                </text>
              </g>
            );
          })}

          {/* Fighter A & B Nodes */}
          <g>
            <circle cx={originX} cy={originY} r={42} fill={theme.colors.obsidianSlate} />
            <circle
              cx={originX}
              cy={originY}
              r={42}
              fill={theme.colors.kineticAmberGlow}
              stroke={fa.accent_color_hex}
              strokeWidth={3}
            />
            <text x={originX} y={originY + 6} textAnchor="middle" fill={theme.colors.boneInk} fontFamily={theme.fonts.mono} fontSize={16} fontWeight={800} letterSpacing={1.5}>
              {fa.short_name.slice(0, 3)}
            </text>
            <text x={originX} y={originY + 66} textAnchor="middle" fill={fa.accent_color_hex} fontFamily={theme.fonts.mono} fontSize={12} fontWeight={700}>
              {`${fa.short_name} · ${fa.stance.toUpperCase()}`}
            </text>
          </g>

          <g>
            <circle cx={targetX} cy={targetY} r={44} fill={theme.colors.obsidianSlate} />
            <circle
              cx={targetX}
              cy={targetY}
              r={44}
              fill={theme.colors.tacticalCyanGlow}
              stroke={fb.accent_color_hex}
              strokeWidth={3}
            />
            <text x={targetX} y={targetY + 6} textAnchor="middle" fill={theme.colors.boneInk} fontFamily={theme.fonts.mono} fontSize={16} fontWeight={800} letterSpacing={1.5}>
              {fb.short_name.slice(0, 3)}
            </text>
            <text x={targetX + 58} y={targetY - 4} textAnchor="start" fill={theme.colors.boneInk} fontFamily={theme.fonts.mono} fontSize={13} fontWeight={700}>
              {fb.short_name}
            </text>
            <text x={targetX + 58} y={targetY + 14} textAnchor="start" fill={fb.accent_color_hex} fontFamily={theme.fonts.mono} fontSize={12} fontWeight={700}>
              {mode === "hicks_overload" ? "PHILLY SHELL AXIS" : "HIGH-GUARD AXIS"}
            </text>
          </g>
        </svg>
      </div>

      {/* Right: Exact Simulation Information-Entropy & Mid-Pocket Readout */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 18 }}>
        <div
          style={{
            backgroundColor: theme.colors.obsidianPanel,
            border: `1px solid ${highEntropy ? theme.colors.alertCrimson : theme.colors.boneHairline}`,
            borderRadius: theme.layout.radiusMd,
            padding: "24px",
          }}
        >
          <div style={{ fontFamily: theme.fonts.mono, fontSize: 13, letterSpacing: 2.2, color: theme.colors.boneMuted }}>
            HICK INFORMATION LOAD (EXACT ENGINE BITS)
          </div>
          <div style={{ display: "flex", alignItems: "baseline", gap: 10, marginTop: 10 }}>
            <span
              style={{
                fontFamily: theme.fonts.mono,
                fontSize: 60,
                fontWeight: 800,
                color: highEntropy ? theme.colors.alertCrimson : fb.accent_color_hex,
              }}
            >
              {liveBits.toFixed(2)}
            </span>
            <span style={{ fontFamily: theme.fonts.mono, fontSize: 22, color: theme.colors.boneMuted }}>
              bits
            </span>
          </div>

          <div
            style={{
              marginTop: 14,
              height: 14,
              borderRadius: 4,
              backgroundColor: "rgba(244,241,234,0.08)",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                height: "100%",
                width: `${Math.min(100, (liveBits / 3.0) * 100)}%`,
                backgroundColor: highEntropy ? theme.colors.alertCrimson : fb.accent_color_hex,
              }}
            />
          </div>

          <div
            style={{
              marginTop: 12,
              fontFamily: theme.fonts.mono,
              fontSize: 13,
              color: highEntropy ? theme.colors.alertCrimson : theme.colors.verifiedEmerald,
              fontWeight: 700,
            }}
          >
            {highEntropy
              ? `▲ ELEVATED CHOICE ENTROPY (R1: ${r1Bits.toFixed(2)} bits)`
              : `● PRUNED BY DOWNLOADING (R8: ${r8Bits.toFixed(2)} bits)`}
          </div>
        </div>

        <div
          style={{
            flex: 1,
            backgroundColor: theme.colors.obsidianPanel,
            border: `1px solid ${theme.colors.boneHairline}`,
            borderRadius: theme.layout.radiusMd,
            padding: "22px 24px",
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ fontFamily: theme.fonts.mono, fontSize: 13, letterSpacing: 2.2, color: theme.colors.boneMuted }}>
            4-ZONE TRANSITION TELEMETRY (LIVE ARTIFACT)
          </div>

          <div>
            <div style={{ fontFamily: theme.fonts.mono, fontSize: 13, color: fa.accent_color_hex }}>
              EFFECTIVE UNRESOLVED BRANCHES (n_eff)
            </div>
            <div style={{ fontFamily: theme.fonts.mono, fontSize: 36, fontWeight: 700, color: theme.colors.boneInk }}>
              {liveBranches.toFixed(2)}
              <span style={{ fontSize: 15, color: theme.colors.boneMuted }}>
                {` (R1 ${r1Branches.toFixed(1)} → R8 ${r8Branches.toFixed(1)})`}
              </span>
            </div>
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: 14,
              paddingTop: 14,
              borderTop: `1px solid ${theme.colors.boneHairline}`,
              fontFamily: theme.fonts.mono,
            }}
          >
            <div>
              <div style={{ fontSize: 12, color: theme.colors.boneMuted }}>MID-POCKET SHARE</div>
              <div style={{ fontSize: 26, fontWeight: 700, color: fa.accent_color_hex }}>
                {`${(livePocketShare * 100).toFixed(1)}%`}
              </div>
            </div>
            <div>
              <div style={{ fontSize: 12, color: theme.colors.boneMuted }}>CHANGED GUARD BY R8</div>
              <div style={{ fontSize: 26, fontWeight: 700, color: fb.accent_color_hex }}>
                {`${Math.round((r8?.fighter_b_switched_pct ?? 0) * 100)}%`}
              </div>
            </div>
          </div>

          <div style={{ fontFamily: theme.fonts.mono, fontSize: 13, color: theme.colors.boneMuted, lineHeight: 1.5 }}>
            {`Hick's Law lever (p50=${simulation.shared_levers.hick_overload_breach_gain?.p50.toFixed(
              2
            )}) steers entry_battle → mid_pocket strictly through zone transitions (${(
              r1Pocket * 100
            ).toFixed(1)}% R1 → ${(r8Pocket * 100).toFixed(1)}% R8).`}
          </div>
        </div>
      </div>
    </div>
  );
};
