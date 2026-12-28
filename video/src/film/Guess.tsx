import React from "react";
import { theme } from "../theme";
import { go } from "./timing";

type PunchKind = "left" | "right" | "body";

export const PUNCH_NAMES: Record<PunchKind, string> = { left: "Left hand", right: "Right hand", body: "To the body" };
const CHOICES: PunchKind[] = ["left", "right", "body"];

type GuessProps = {
  t: number;
  answer: PunchKind;
  timing: { ask: number; clock: number; seconds: number };
};

/** Which punch is coming? Three answers, a clock, and then the right one stays lit. */
export const Guess: React.FC<GuessProps> = ({ t, answer, timing }) => {
  const { ask, clock, seconds } = timing;
  const left = clock + seconds - t;
  const over = go(t, clock + seconds + 0.25, clock + seconds + 0.55);
  const ring = 2 * Math.PI * 88;
  const pal = theme.surfaces.paper;

  return (
    <div style={{ fontFamily: theme.fonts.display, color: pal.ink }}>
      <div style={{ position: "absolute", left: 1410, top: 290, display: "grid", gap: 18, width: 410 }}>
        {CHOICES.map((kind, i) => {
          const right = kind === answer;
          const shown = go(t, ask + i * 0.22, ask + 0.35 + i * 0.22);
          return (
            <div
              key={kind}
              style={{
                opacity: shown * (right ? 1 : 1 - 0.72 * over),
                translate: `${(1 - shown) * 32}px 0`,
                border: `1.5px solid ${pal.ink}`,
                borderLeft: `5px solid ${right && over > 0.4 ? theme.fighters.a.paper : pal.ink}`,
                padding: "22px 28px",
                fontFamily: theme.fonts.editorial,
                fontSize: 44,
                fontWeight: 500,
                backgroundColor: pal.panel,
                position: "relative",
                overflow: "hidden",
              }}
            >
              {right && (
                <div style={{ position: "absolute", inset: 0, backgroundColor: pal.ink, opacity: over }} />
              )}
              <span style={{ position: "relative", color: right && over > 0.5 ? pal.bg : pal.ink }}>
                {PUNCH_NAMES[kind]}
              </span>
            </div>
          );
        })}
      </div>

      {/* Crisp drafting stopwatch dial */}
      <svg
        viewBox="-112 -112 224 224"
        width={236}
        height={236}
        style={{ position: "absolute", left: 210, top: 365 }}
        opacity={go(t, clock - 0.3, clock) * (1 - go(-left, 0, 0.15))}
      >
        <circle r={100} fill={pal.panel} stroke={pal.ink} strokeWidth={2} />
        <circle r={88} fill="none" stroke={pal.hairline} strokeWidth={8} />
        <circle
          r={88}
          fill="none"
          stroke={theme.fighters.a.paper}
          strokeWidth={9}
          strokeLinecap="butt"
          strokeDasharray={ring}
          strokeDashoffset={ring * (1 - Math.max(0, Math.min(1, left / seconds)))}
          transform="rotate(-90)"
        />
        <text
          y={28}
          textAnchor="middle"
          fontFamily={theme.fonts.mono}
          fontSize={82}
          fontWeight={700}
          fill={pal.ink}
        >
          {Math.max(1, Math.min(seconds, Math.ceil(left)))}
        </text>
      </svg>
    </div>
  );
};
