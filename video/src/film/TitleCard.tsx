import React from "react";
import { theme } from "../theme";
import { BrandMark } from "./BrandMark";
import { eraA, eraB, nameA, nameB, ownerColor } from "./cast";

/** The film's name, and the two men it is about, with the years each was at his best. */
export const TitleCard: React.FC<{ title: string; opacity: number; top: number; size?: number }> = ({ title, opacity, top, size = 128 }) => {
  const pal = theme.surfaces.carbon;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top, opacity, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, marginBottom: 20 }}>
        <BrandMark size={42} surface="carbon" />
        <span style={{ fontFamily: theme.fonts.mono, fontSize: 24, fontWeight: 700, letterSpacing: 3.4, color: pal.inkSoft }}>
          FIGHT SCIENCE LAB
        </span>
      </div>
      <div style={{ fontFamily: theme.fonts.editorial, fontSize: size, fontWeight: 500, letterSpacing: -2.2, lineHeight: 1, color: pal.ink }}>{title}</div>
      <div style={{ display: "flex", width: 520, height: 3, marginTop: 24, marginBottom: 20 }}>
        {/* In the order they stand in under it: slot B is on the left all through the film. */}
        <div style={{ flex: 1, backgroundColor: ownerColor.b }} />
        <div style={{ flex: 1, backgroundColor: ownerColor.a }} />
      </div>
      <div style={{ fontFamily: theme.fonts.mono, fontSize: 30, letterSpacing: 1.4, color: pal.inkSoft }}>
        <span style={{ color: ownerColor.b, fontWeight: 700 }}>{nameB.toUpperCase()}</span> {eraB}
        <span style={{ margin: "0 26px", opacity: 0.45 }}>·</span>
        <span style={{ color: ownerColor.a, fontWeight: 700 }}>{nameA.toUpperCase()}</span> {eraA}
      </div>
    </div>
  );
};
