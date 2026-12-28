import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";
import type { SimulationData } from "../types";

type SensitivityPreviewProps = {
  simulation: SimulationData;
};

/**
 * True Asymmetric Two-Sided Butterfly Tornado Chart across all 7 shared SHELF levers.
 * Left of 0.0 pp = shift toward Slot B; right of 0.0 pp = shift toward Slot A.
 */
export const SensitivityPreview: React.FC<SensitivityPreviewProps> = ({
  simulation,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const fa = simulation.fighters.fighter_a;
  const fb = simulation.fighters.fighter_b;
  const drivers = simulation.sensitivity.slice(0, 7);

  // Symmetric scale half-width anchored on the largest single-sided shift from baseline
  const maxAbsShift = Math.max(
    5,
    ...drivers.map((d) => Math.max(Math.abs(d.min_delta_pp), Math.abs(d.max_delta_pp)))
  );

  // Gentle row highlight scan across the 13s beat to keep motion alive
  const activeScanRow = Math.floor((frame / (1.8 * fps)) % Math.max(1, drivers.length));

  return (
    <div
      style={{
        position: "absolute",
        top: 118,
        left: theme.layout.safeX,
        right: theme.layout.safeX,
        backgroundColor: theme.colors.obsidianPanel,
        border: `1px solid ${theme.colors.boneHairline}`,
        borderRadius: theme.layout.radiusMd,
        padding: "24px 32px",
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "baseline",
          marginBottom: 18,
        }}
      >
        <div>
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 13,
              letterSpacing: 2.5,
              color: fa.accent_color_hex,
            }}
          >
            {`ASYMMETRIC SHELF TORNADO (P10 → P90 SWEEP · 7 SHARED LEVERS · SEED ${simulation.metadata.seed})`}
          </div>
          <div
            style={{
              fontFamily: theme.fonts.display,
              fontSize: 30,
              fontWeight: 700,
              color: theme.colors.boneInk,
              marginTop: 4,
            }}
          >
            {`Exact Win-% Shift From Baseline (${fa.short_name} ${(
              simulation.summary.fighter_a_win_prob * 100
            ).toFixed(1)}%)`}
          </div>
        </div>

        <div
          style={{
            display: "flex",
            gap: 18,
            flexShrink: 0,
            whiteSpace: "nowrap",
            fontFamily: theme.fonts.mono,
            fontSize: 13,
          }}
        >
          <span style={{ color: fb.accent_color_hex }}>{`◀ FAVORS ${fb.short_name}`}</span>
          <span style={{ color: fa.accent_color_hex }}>{`FAVORS ${fa.short_name} ▶`}</span>
        </div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        {drivers.map((row, idx) => {
          const delay = idx * 4;
          const barProgress = interpolate(frame, [delay, delay + 0.9 * fps], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.22, 1, 0.36, 1),
          });

          const negPct = (Math.abs(row.min_delta_pp) / maxAbsShift) * 50 * barProgress;
          const posPct = (Math.abs(row.max_delta_pp) / maxAbsShift) * 50 * barProgress;
          const isHighlighted = idx === activeScanRow && barProgress > 0.95;

          return (
            <div
              key={row.parameter_id}
              style={{
                display: "grid",
                gridTemplateColumns: "470px 1fr 220px",
                alignItems: "center",
                gap: 20,
                padding: "4px 8px",
                borderRadius: 6,
                backgroundColor: isHighlighted ? "rgba(244,241,234,0.04)" : "transparent",
              }}
            >
              <div>
                <div
                  style={{
                    fontFamily: theme.fonts.display,
                    fontSize: 18,
                    fontWeight: 600,
                    color: theme.colors.boneInk,
                  }}
                >
                  {row.label}
                </div>
                <div
                  style={{
                    fontFamily: theme.fonts.mono,
                    fontSize: 12,
                    color: theme.colors.boneMuted,
                    marginTop: 2,
                  }}
                >
                  {`SHELF [P10 ${row.p10} / P50 ${row.p50} / P90 ${row.p90}]`}
                </div>
              </div>

              {/* True Two-Sided Butterfly Bar centered at 50% (0.0 pp baseline) */}
              <div
                style={{
                  position: "relative",
                  height: 24,
                  borderRadius: 5,
                  backgroundColor: "rgba(244,241,234,0.05)",
                  border: `1px solid ${theme.colors.boneHairline}`,
                  overflow: "hidden",
                }}
              >
                {/* Left negative wing (favors Slot B) */}
                <div
                  style={{
                    position: "absolute",
                    right: "50%",
                    top: 0,
                    bottom: 0,
                    width: `${negPct}%`,
                    backgroundColor: fb.accent_color_hex,
                    opacity: 0.9,
                  }}
                />
                {/* Right positive wing (favors Slot A) */}
                <div
                  style={{
                    position: "absolute",
                    left: "50%",
                    top: 0,
                    bottom: 0,
                    width: `${posPct}%`,
                    backgroundColor: fa.accent_color_hex,
                    opacity: 0.9,
                  }}
                />
                {/* Center 0.0 pp baseline hairline */}
                <div
                  style={{
                    position: "absolute",
                    left: "50%",
                    top: 0,
                    bottom: 0,
                    width: 2,
                    backgroundColor: theme.colors.boneInk,
                    opacity: 0.75,
                  }}
                />
              </div>

              <div
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 15,
                  fontWeight: 700,
                  textAlign: "right",
                  whiteSpace: "nowrap",
                }}
              >
                <span style={{ color: fb.accent_color_hex }}>
                  {`${row.min_delta_pp.toFixed(1)}`}
                </span>
                <span style={{ color: theme.colors.boneMuted }}> / </span>
                <span style={{ color: fa.accent_color_hex }}>
                  {`+${row.max_delta_pp.toFixed(1)} pp`}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
