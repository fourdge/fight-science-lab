import React from "react";
import { theme } from "../theme";
import type { OneFight } from "../types";
import { nameA, nameB, ownerColor } from "./cast";
import { At } from "./At";

const verdict = ({ winner, cards_a_b }: OneFight) => {
  const cards = cards_a_b.map(([a, b]) => (winner === "a" ? [a, b] : [b, a]));
  const won = cards.filter(([mine, his]) => mine > his).length;
  const level = cards.filter(([mine, his]) => mine === his).length;
  return {
    name: winner === "a" ? nameA : nameB,
    color: ownerColor[winner],
    cards: cards.sort(([a, b], [c, d]) => c - d - (a - b)),
    how: won === cards.length ? "Unanimous decision" : level ? "Majority decision" : "Split decision",
  };
};

/** Who won one fight, the three judges' cards, and what that is called. */
export const Verdict: React.FC<{ fight: OneFight; x: number; y: number; opacity: number }> = ({ fight, x, y, opacity }) => {
  const { name, color, cards, how } = verdict(fight);
  return (
    <At x={x} y={y} opacity={opacity}>
      <div style={{ fontFamily: theme.fonts.editorial, fontSize: 78, fontWeight: 500, color, lineHeight: 1.08 }}>{name}</div>
      <div style={{ marginTop: 10, display: "flex", gap: 32, justifyContent: "center", fontFamily: theme.fonts.mono, fontSize: 38, fontWeight: 700 }}>
        {cards.map(([mine, his], i) => (
          <span key={i}>
            {mine}–{his}
          </span>
        ))}
      </div>
      <div style={{ marginTop: 8, fontFamily: theme.fonts.mono, fontSize: 24, letterSpacing: 1.4, textTransform: "uppercase", color: theme.surfaces.carbon.inkSoft }}>
        {how}
      </div>
    </At>
  );
};
