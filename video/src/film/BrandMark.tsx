import React from "react";
import { theme, type Surface } from "../theme";

type BrandMarkProps = {
  size?: number;
  surface?: Surface;
};

/**
 * Fight Science Lab geometric mark:
 * An architectural ring folio square bisected by a southpaw diagonal sightline and target centre.
 */
export const BrandMark: React.FC<BrandMarkProps> = ({ size = 44, surface = "paper" }) => {
  const isPaper = surface === "paper";
  const frame = isPaper ? theme.surfaces.paper.ink : theme.surfaces.carbon.ink;
  const a = isPaper ? theme.fighters.a.paper : theme.fighters.a.carbon;
  const b = isPaper ? theme.fighters.b.paper : theme.fighters.b.carbon;
  return (
    <svg viewBox="0 0 40 40" width={size} height={size} style={{ display: "block", flexShrink: 0 }}>
      <rect x={2} y={2} width={36} height={36} fill="none" stroke={frame} strokeWidth={2.4} />
      <line x1={2} y1={38} x2={38} y2={2} stroke={a} strokeWidth={2.2} />
      <circle cx={20} cy={20} r={8.5} fill="none" stroke={b} strokeWidth={2.4} />
      <circle cx={20} cy={20} r={2.8} fill={frame} />
    </svg>
  );
};
