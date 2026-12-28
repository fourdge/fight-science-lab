import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { theme } from "../theme";

type DocumentaryCaptionsProps = {
  narration: string;
  beatLabel: string;
  durationInFrames: number;
};

export const DocumentaryCaptions: React.FC<DocumentaryCaptionsProps> = ({
  narration,
  beatLabel,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const safeDuration = Math.max(1, durationInFrames);

  const entryOpacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  const entryTranslateY = interpolate(frame, [0, 12], [12, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  const progressPct = interpolate(frame, [0, safeDuration], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        left: theme.layout.safeX + 64,
        right: theme.layout.safeX + 64,
        bottom: theme.layout.safeY,
        opacity: entryOpacity,
        translate: `0px ${entryTranslateY.toFixed(2)}px`,
      }}
    >
      <div
        style={{
          backgroundColor: theme.colors.obsidianScrim,
          border: `1px solid ${theme.colors.boneHairline}`,
          borderRadius: theme.layout.radiusMd,
          padding: "20px 30px 18px",
          position: "relative",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: 8,
            fontFamily: theme.fonts.mono,
            fontSize: 13,
            letterSpacing: 2,
            color: theme.colors.kineticAmber,
            textTransform: "uppercase",
          }}
        >
          <span>NARRATION // {beatLabel}</span>
          <span style={{ color: theme.colors.boneMuted }}>
            CC · SYNCED TO MATCHUP STORYBOARD
          </span>
        </div>

        <div
          style={{
            fontFamily: theme.fonts.display,
            fontSize: 31,
            fontWeight: 500,
            lineHeight: 1.38,
            color: theme.colors.boneInk,
            letterSpacing: -0.2,
          }}
        >
          {narration}
        </div>

        {/* Subtle bottom beat timeline hairline */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 0,
            height: 3,
            backgroundColor: "rgba(244,241,234,0.08)",
          }}
        >
          <div
            style={{
              height: "100%",
              width: `${progressPct}%`,
              backgroundColor: theme.colors.tacticalCyan,
            }}
          />
        </div>
      </div>
    </div>
  );
};
