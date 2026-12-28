import React from "react";
import { go } from "./timing";

type Spot = { x: number; y: number };

/** From an eye to what it watches, or a glove to where it is going: dots, then a ring round the end of it. */
export const DottedLine: React.FC<{ from: Spot | null; to: Spot | null; drawn: number; color: string; opacity?: number }> = ({
  from,
  to,
  drawn,
  color,
  opacity = 1,
}) => {
  if (!from || !to || drawn < 0.01 || opacity < 0.01) return null;
  return (
    <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute", opacity }}>
      <line
        x1={from.x}
        y1={from.y}
        x2={from.x + (to.x - from.x) * drawn}
        y2={from.y + (to.y - from.y) * drawn}
        stroke={color}
        strokeWidth={7}
        strokeDasharray="1 19"
        strokeLinecap="round"
      />
      <circle cx={to.x} cy={to.y} r={46 * drawn} fill="none" stroke={color} strokeWidth={5} opacity={go(drawn, 0.8, 1)} />
    </svg>
  );
};
