import React from "react";
import { AbsoluteFill } from "remotion";
import { theme } from "../theme";
import { go } from "./timing";

/** Where the picture breaks, from the top edge to the bottom one. */
const CRACK = [
  [1088, 0], [1052, 96], [1106, 188], [1030, 292], [1064, 372], [962, 470], [1012, 566], [930, 668], [978, 752], [890, 866], [926, 954], [868, 1080],
] as const;
/** Smaller ones that run off it. */
const SPLINTERS = [
  "M 1106 188 L 1210 236 L 1262 214 L 1378 292",
  "M 962 470 L 836 430 L 772 468 L 640 404",
  "M 1012 566 L 1150 610 L 1196 586 L 1330 668",
  "M 930 668 L 800 722 L 742 700 L 610 786",
];
const line = CRACK.map(([x, y]) => `${x},${y}`).join(" ");
const px = (points: readonly (readonly [number, number])[]) => `polygon(${points.map(([x, y]) => `${x}px ${y}px`).join(", ")})`;
const LEFT = px([[0, 0], ...CRACK, [0, 1080]]);
const RIGHT = px([[1920, 0], ...CRACK, [1920, 1080]]);

/** A drawing that cracks from top to bottom, and can then be torn in two and thrown away. All three run from 0 to 1. */
export const Broken: React.FC<{ crack: number; split?: number; torn?: number; children: React.ReactNode }> = ({ crack, split = 0, torn = 0, children }) => {
  if (crack <= 0) return <>{children}</>;
  if (torn >= 1) return null;
  const open = 5 * go(crack, 0.7, 1) + 9 * split;
  const half = (side: -1 | 1): React.CSSProperties => ({
    clipPath: side < 0 ? LEFT : RIGHT,
    transformOrigin: torn > 0 ? (side < 0 ? "20% 100%" : "80% 100%") : "50% 50%",
    transform: `translate(${side * (open + 1500 * torn ** 2)}px, ${(side < 0 ? 5 : -4) * split + 620 * torn ** 2}px) rotate(${side * (0.25 * split + 24 * torn)}deg) scale(${1 + 0.014 * split})`,
  });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ backgroundColor: theme.surfaces.paper.ink, opacity: torn > 0 ? 0 : 1 }} />
      {([-1, 1] as const).map((side) => (
        <AbsoluteFill key={side} style={half(side)}>
          {children}
          <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute" }}>
            {SPLINTERS.map((d) => (
              <path key={d} d={d} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - split} fill="none" stroke={theme.surfaces.paper.ink} strokeWidth={3} strokeLinejoin="bevel" opacity={split > 0 ? 0.85 : 0} />
            ))}
            {/* The bare edge of torn paper */}
            {torn > 0 && <polyline points={line} fill="none" stroke="#FFFDF8" strokeWidth={14} strokeLinejoin="bevel" />}
          </svg>
        </AbsoluteFill>
      ))}
      <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute", opacity: torn > 0 ? 0 : 1 }}>
        <polyline points={line} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - go(crack, 0, 0.7)} fill="none" stroke={theme.surfaces.paper.ink} strokeWidth={6} strokeLinejoin="bevel" />
      </svg>
    </AbsoluteFill>
  );
};
