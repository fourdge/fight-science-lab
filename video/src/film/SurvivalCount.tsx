import React from "react";
import { theme } from "../theme";
import { story } from "./cast";

/** How often he makes it to the bell after the scare, big, with a hundred ticks to match. `shown` is 0 to 1. */
export const SurvivalCount: React.FC<{ shown: number }> = ({ shown }) => {
  const survives = Math.round(story.scare.survives_round_pct);
  return (
    <div
      style={{
        position: "absolute",
        left: 112,
        top: 230,
        width: 660,
        opacity: shown,
        paddingLeft: 28,
        borderLeft: `3px solid ${theme.fighters.b.carbon}`,
        color: theme.surfaces.carbon.ink,
      }}
    >
      <div
        style={{
          fontFamily: theme.fonts.mono,
          fontSize: 24,
          letterSpacing: 2,
          color: theme.surfaces.carbon.inkSoft,
          textTransform: "uppercase",
        }}
      >
        Hurt in round {story.scare.round}
      </div>
      <div
        style={{
          fontFamily: theme.fonts.mono,
          fontSize: 210,
          lineHeight: 0.96,
          fontWeight: 700,
          letterSpacing: -6,
          color: theme.fighters.b.carbon,
          marginTop: 10,
        }}
      >
        {survives}
      </div>
      <div style={{ fontFamily: theme.fonts.editorial, fontSize: 40, fontWeight: 500, marginTop: 14, lineHeight: 1.2 }}>
        times in 100,
        <br />
        <span style={{ color: theme.surfaces.carbon.inkSoft }}>he makes it to the bell</span>
      </div>
      {/* 100-tick precision bar visualizing survival share */}
      <svg width={520} height={22} viewBox="0 0 520 22" style={{ marginTop: 26 }}>
        {Array.from({ length: 100 }, (_, i) => (
          <rect
            key={i}
            x={i * 5.2}
            y={2}
            width={3.4}
            height={18}
            fill={i < survives ? theme.fighters.b.carbon : theme.fighters.a.carbon}
            opacity={i < survives ? 0.92 : 0.45}
          />
        ))}
      </svg>
    </div>
  );
};
