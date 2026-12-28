import React from "react";
import { theme, type Surface } from "../theme";

/** A word written beside something in the drawing, with a short pencil line to it. */
export const SketchLabel: React.FC<{
  at: { x: number; y: number } | null;
  /** Where the words sit, from the point they name. */
  offset?: [number, number];
  text: string;
  color: string;
  opacity: number;
  surface?: Surface;
  size?: number;
}> = ({ at, offset = [0, 0], text, color, opacity, surface = "paper", size = 34 }) => {
  if (!at || opacity < 0.01) return null;
  const [dx, dy] = offset;
  const far = Math.hypot(dx, dy);
  const paper = surface === "paper";
  return (
    <div style={{ position: "absolute", inset: 0, opacity, pointerEvents: "none" }}>
      {far > 30 && (
        <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute" }}>
          <path
            d={`M ${at.x} ${at.y} Q ${at.x + dx * 0.35 - dy * 0.12} ${at.y + dy * 0.55} ${at.x + dx * 0.86} ${at.y + dy * 0.86}`}
            fill="none"
            stroke={color}
            strokeWidth={3}
            strokeLinecap="round"
          />
        </svg>
      )}
      <div
        style={{
          position: "absolute",
          left: at.x + dx,
          top: at.y + dy,
          transform: `translate(${dx > 60 ? "0" : dx < -60 ? "-100%" : "-50%"}, -50%)`,
          padding: "2px 12px",
          fontFamily: theme.fonts.editorial,
          fontStyle: "italic",
          fontWeight: 600,
          fontSize: size,
          whiteSpace: "nowrap",
          color,
          backgroundColor: paper ? "rgba(242, 236, 225, 0.82)" : "rgba(17, 19, 21, 0.72)",
        }}
      >
        {text}
      </div>
    </div>
  );
};
