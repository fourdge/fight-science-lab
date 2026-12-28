import React from "react";
import { theme } from "../theme";
import { nameA, nameB, ownerColor, story } from "./cast";
import { ResultStrip } from "./ResultStrip";
import { go } from "./timing";

export const GONE = 9;
const NEVER = 1e6;
const { on_time: fight } = story.twins;
const won = (side: "a" | "b") => fight.rounds.slice(0, GONE).filter((r) => r.won_by === side).length;

/** Top right: who has won each of the nine rounds so far, the score, and the three still to come. */
export const NineRounds: React.FC<{ t: number; fill: number; score: number; needs?: number; gone?: number }> = ({
  t,
  fill,
  score,
  needs = NEVER,
  gone = NEVER,
}) => {
  const pulse = 0.5 + 0.5 * Math.sin((t - needs) * 5);
  return (
    <div
      style={{
        position: "absolute",
        right: theme.layout.safeX,
        top: 128,
        display: "flex",
        flexDirection: "column",
        alignItems: "flex-end",
        padding: "16px 18px",
        backgroundColor: theme.surfaces.carbon.panel,
        opacity: go(t, fill - 0.4, fill) * (1 - go(t, gone, gone + 0.5)),
      }}
    >
      <ResultStrip
        rounds={fight.rounds}
        size={52}
        gap={8}
        box={({ round }) =>
          round <= GONE
            ? { won: go(t, fill + round * 0.12, fill + 0.2 + round * 0.12) }
            : { ring: t > needs ? `rgba(92, 169, 204, ${0.35 + 0.65 * pulse})` : undefined }
        }
      />
      <div style={{ marginTop: 14, fontFamily: theme.fonts.mono, fontSize: 36, fontWeight: 700, opacity: go(t, score, score + 0.5) }}>
        <span style={{ color: ownerColor.a }}>
          {nameA.toUpperCase()} {won("a")}
        </span>
        <span style={{ color: theme.surfaces.carbon.inkSoft, margin: "0 18px" }}>–</span>
        <span style={{ color: ownerColor.b }}>
          {won("b")} {nameB.toUpperCase()}
        </span>
      </div>
    </div>
  );
};
