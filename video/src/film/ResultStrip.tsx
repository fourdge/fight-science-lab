import React from "react";
import { theme, type Surface } from "../theme";
import type { FightRound } from "../types";
import { nameA, nameB, ownerColor, ownerColorPaper } from "./cast";

export type StripBox = {
  won?: number;
  secret?: boolean;
  dim?: number;
  ring?: string;
};

type ResultStripProps = {
  rounds: readonly FightRound[];
  size: number;
  gap: number;
  box: (round: FightRound) => StripBox;
  surface?: Surface;
};

/** Architectural round-by-round scorecard strip in tabular IBM Plex Mono. */
export const ResultStrip: React.FC<ResultStripProps> = ({ rounds, size, gap, box, surface = "carbon" }) => {
  const isPaper = surface === "paper";
  const pal = isPaper ? theme.surfaces.paper : theme.surfaces.carbon;
  const colors = isPaper ? ownerColorPaper : ownerColor;
  return (
    <div style={{ display: "flex", gap, fontFamily: theme.fonts.mono }}>
      {rounds.map((round) => {
        const { won = 0, secret = false, dim = 0, ring } = box(round);
        return (
          <div
            key={round.round}
            style={{
              position: "relative",
              width: size,
              height: size,
              boxSizing: "border-box",
              borderRadius: 3,
              border: `${Math.max(1.5, size * 0.03)}px solid ${ring ?? pal.hairline}`,
              backgroundColor: isPaper ? pal.elevated : "rgba(25, 28, 32, 0.72)",
              overflow: "hidden",
              opacity: 1 - 0.78 * dim,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: Math.max(24, size * 0.38),
              fontWeight: 700,
              color: pal.inkSoft,
            }}
          >
            <div style={{ position: "absolute", inset: 0, backgroundColor: colors[round.won_by], opacity: won }} />
            <span style={{ position: "relative", color: won > 0.5 ? (isPaper ? "#FAF7F0" : "#111315") : undefined }}>
              {secret ? "?" : String(round.round).padStart(2, "0")}
            </span>
          </div>
        );
      })}
    </div>
  );
};

/** `swapped` puts slot B's score first, for a picture where he is the man on the left. */
export const Score: React.FC<{ a: number; b: number; opacity: number; surface?: Surface; swapped?: boolean }> = ({
  a,
  b,
  opacity,
  surface = "carbon",
  swapped = false,
}) => {
  const isPaper = surface === "paper";
  const pal = isPaper ? theme.surfaces.paper : theme.surfaces.carbon;
  const colors = isPaper ? ownerColorPaper : ownerColor;
  return (
    <div style={{ marginTop: 18, fontFamily: theme.fonts.mono, fontSize: 38, fontWeight: 700, opacity }}>
      <span style={{ color: swapped ? colors.b : colors.a }}>
        {(swapped ? nameB : nameA).toUpperCase()} {swapped ? b : a}
      </span>
      <span style={{ color: pal.inkSoft, margin: "0 20px" }}>–</span>
      <span style={{ color: swapped ? colors.a : colors.b }}>
        {swapped ? a : b} {(swapped ? nameA : nameB).toUpperCase()}
      </span>
    </div>
  );
};
