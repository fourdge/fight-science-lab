import React from "react";
import { theme, type Surface } from "../theme";
import { go } from "./timing";

/** Seconds left before the bell, counted down in real time in tabular IBM Plex Mono. */
export const RoundClock: React.FC<{ left: number; surface?: Surface; top?: number }> = ({
  left,
  surface = "paper",
  top = theme.layout.safeY - 4,
}) => {
  const isPaper = surface === "paper";
  const pal = isPaper ? theme.surfaces.paper : theme.surfaces.carbon;
  const seconds = Math.max(0, Math.min(60, Math.ceil(left)));
  const hurry = go(10 - left, 0, 0.4);
  const beat = Math.max(0, 1 - (seconds - left) / 0.25);
  const urgentColor = isPaper ? theme.fighters.a.paper : theme.fighters.a.carbon;

  return (
    <div
      style={{
        position: "absolute",
        right: theme.layout.safeX,
        top,
        padding: "8px 18px",
        backgroundColor: pal.panel,
        borderRight: `4px solid ${hurry > 0.5 ? urgentColor : pal.ink}`,
        fontFamily: theme.fonts.mono,
        fontSize: 78,
        lineHeight: 1.0,
        fontWeight: 700,
        letterSpacing: -2,
        color: hurry > 0.5 ? urgentColor : pal.ink,
        transformOrigin: "100% 50%",
        scale: `${1 + hurry * (0.14 + 0.06 * beat)}`,
      }}
    >
      {seconds === 60 ? "1:00" : `0:${String(seconds).padStart(2, "0")}`}
    </div>
  );
};
