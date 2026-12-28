import React from "react";
import { theme } from "../theme";
import type { FilmBeat } from "../types";
import { nameA, nameB, ownerColor } from "./cast";
import { go } from "./timing";

const PAL = theme.surfaces.carbon;
const STAYS = 2.3; // seconds, or until the next one

/**
 * In an imagined fight, what we are looking at and the real fight it comes from, in pencil, as it lands.
 * There is no narrator in these clips, so it takes the captions' place.
 */
export const MoveLabels: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const now = beat.start_sec + t;
  const n = beat.moves.filter((m) => m.at <= now).length - 1;
  if (n < 0) return null;
  const { at, by, move, fight } = beat.moves[n];
  const until = Math.min(at + STAYS, beat.moves[n + 1]?.at ?? beat.end_sec);
  const shown = go(now, at, at + 0.12) * (1 - go(now, until - 0.2, until));
  const drawn = go(now, at + 0.05, at + 0.45);
  return (
    <div
      style={{
        position: "absolute",
        left: theme.layout.safeX,
        bottom: 60,
        padding: "14px 34px 18px 22px",
        backgroundColor: "rgba(17, 19, 21, 0.78)",
        opacity: shown,
        whiteSpace: "nowrap",
      }}
    >
      <div style={{ fontFamily: theme.fonts.mono, fontSize: 26, fontWeight: 700, letterSpacing: 2, color: ownerColor[by] }}>
        {(by === "a" ? nameA : nameB).toUpperCase()}
      </div>
      <div style={{ fontFamily: theme.fonts.editorial, fontStyle: "italic", fontWeight: 600, fontSize: 50, lineHeight: 1.16, color: PAL.ink }}>{move}</div>
      <svg width="100%" height="12" viewBox="0 0 100 12" preserveAspectRatio="none" style={{ display: "block", clipPath: `inset(-4px ${100 * (1 - drawn)}% -4px -4px)` }}>
        <path
          d="M 0 7 C 18 3, 34 10, 52 6 S 86 4, 100 7"
          fill="none"
          stroke={ownerColor[by]}
          strokeWidth={3}
          strokeLinecap="round"
          vectorEffect="non-scaling-stroke"
        />
      </svg>
      <div style={{ marginTop: 4, fontFamily: theme.fonts.display, fontSize: 30, color: PAL.inkSoft }}>From {fight}</div>
    </div>
  );
};
