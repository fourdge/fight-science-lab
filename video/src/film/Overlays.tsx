import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { isOnRecord, theme, type Surface } from "../theme";
import type { FilmBeat, FilmLine } from "../types";
import { CLAMP } from "./timing";

const PROMISE: Record<FilmBeat["shows"], { tag: string; note: string; accent: string }> = {
  illustrated: {
    tag: "ILLUSTRATED",
    note: "Movement is drawn, not recorded",
    accent: theme.honesty.illustrated.accent,
  },
  imagined: {
    tag: theme.honesty.imagined.tag,
    note: "Real moves, in a fight that never happened",
    accent: theme.honesty.imagined.accent,
  },
  simulated: {
    tag: "SIMULATED",
    note: "Model output. Fighter stats not yet verified",
    accent: theme.honesty.simulated.accent,
  },
  real_fight: {
    tag: "REAL FIGHT",
    note: "",
    accent: theme.honesty.real_fight.accent,
  },
  real_study: {
    tag: "REAL STUDY",
    note: "",
    accent: theme.honesty.real_study.accent,
  },
};

/**
 * Marks a beat as history: the paper under it turns to cold, dotted newsprint, below a solid black band.
 * It has to be plain with the sound off and the label unread, because our own fight is drawn on the same paper.
 */
export const OnRecord: React.FC = () => (
  <>
    <AbsoluteFill style={{ backgroundColor: theme.surfaces.record.tint, mixBlendMode: "multiply", pointerEvents: "none" }} />
    <AbsoluteFill
      style={{
        backgroundImage: "radial-gradient(circle at center, rgba(24,22,20,0.26) 0 1.5px, rgba(24,22,20,0) 2.1px)",
        backgroundSize: "10px 10px",
        maskImage: "linear-gradient(180deg, rgba(0,0,0,0.9), rgba(0,0,0,0.32) 34%, rgba(0,0,0,0.32) 70%, rgba(0,0,0,0.9))",
        mixBlendMode: "multiply",
        pointerEvents: "none",
      }}
    />
    <div
      style={{
        position: "absolute",
        inset: "0 0 auto 0",
        height: theme.surfaces.record.bandHeight,
        backgroundColor: theme.surfaces.record.band,
      }}
    />
  </>
);

/** Subtle architectural sheet border uniting rag paper and matte carbon plates. */
export const FolioFrame: React.FC<{ surface: Surface; onRecord?: boolean }> = ({ surface, onRecord = false }) => {
  const border = surface === "paper" ? theme.surfaces.paper.border : theme.surfaces.carbon.border;
  return (
    <div
      style={{
        position: "absolute",
        left: theme.layout.frameInsetX,
        right: theme.layout.frameInsetX,
        top: onRecord ? theme.surfaces.record.bandHeight + 20 : theme.layout.frameInsetY,
        bottom: theme.layout.frameInsetY,
        border: `1px solid ${border}`,
        pointerEvents: "none",
      }}
    />
  );
};

/**
 * Says whether the viewer is looking at a drawing, a model or history. Always on screen, high contrast.
 * Left-bar archival stamp replaces colored pill outlines so it works identically for colour-blind viewers.
 */
export const HonestyTag: React.FC<
  Pick<FilmBeat, "shows" | "source" | "note"> & { surface?: Surface }
> = ({ shows, source, note, surface = "carbon" }) => {
  const { tag, note: usualNote, accent } = PROMISE[shows];
  const isPaper = surface === "paper";
  const pal = isPaper ? theme.surfaces.paper : theme.surfaces.carbon;
  const desc = [source?.source_label, note ?? usualNote].filter(Boolean).join(". ");
  const onRecord = isOnRecord(shows);
  const { band, bandInk, bandSoft, bandHeight } = theme.surfaces.record;

  return (
    <div
      style={{
        position: "absolute",
        left: theme.layout.safeX,
        display: "flex",
        alignItems: "center",
        ...(onRecord
          ? { top: 0, height: bandHeight, gap: 24 }
          : {
              top: theme.layout.safeY,
              gap: 16,
              padding: "10px 18px 10px 14px",
              backgroundColor: pal.panel,
              borderLeft: `4px solid ${accent}`,
              borderBottom: `1px solid ${pal.hairline}`,
            }),
      }}
    >
      <span
        style={{
          fontFamily: theme.fonts.mono,
          fontSize: onRecord ? 32 : 24,
          fontWeight: 700,
          letterSpacing: 2.2,
          color: onRecord ? band : pal.ink,
          backgroundColor: onRecord ? bandInk : undefined,
          padding: onRecord ? "8px 18px" : undefined,
          whiteSpace: "nowrap",
        }}
      >
        {tag}
      </span>
      {desc && (
        <>
          {!onRecord && <span style={{ width: 1, height: 20, backgroundColor: pal.inkSoft, opacity: 0.45 }} />}
          <span
            style={{
              fontFamily: theme.fonts.display,
              fontSize: 26,
              fontWeight: 400,
              color: onRecord ? bandSoft : pal.inkSoft,
            }}
          >
            {desc}
          </span>
        </>
      )}
    </div>
  );
};

/** One spoken line at a time, bottom centre, adapted cleanly to rag paper or carbon surface. */
export const Subtitle: React.FC<{
  lines: readonly FilmLine[];
  t: number;
  until: number;
  surface?: Surface;
  onRecord?: boolean;
}> = ({ lines, t, until, surface = "carbon", onRecord = false }) => {
  const index = lines.filter((line) => line.at <= t).length - 1;
  if (index < 0) return null;
  const line = lines[index];
  const end = Math.min(lines[index + 1]?.at ?? until, line.at + 1.4 + line.text.length / 14);
  const opacity = interpolate(t, [line.at, line.at + 0.15, end - 0.2, end], [0, 1, 1, 0], CLAMP);
  const isPaper = surface === "paper";

  return (
    <div
      style={{
        position: "absolute",
        left: 140,
        right: 140,
        bottom: theme.layout.safeY + 4,
        textAlign: "center",
        fontFamily: theme.fonts.display,
        fontSize: 40,
        fontWeight: 500,
        opacity,
      }}
    >
      <span
        style={
          isPaper
            ? {
                display: "inline-block",
                color: theme.surfaces.paper.ink,
                backgroundColor: onRecord ? theme.surfaces.record.slip : "rgba(242, 236, 225, 0.94)",
                padding: "8px 22px",
                borderBottom: `2px solid ${theme.surfaces.paper.hairline}`,
              }
            : {
                display: "inline-block",
                color: theme.surfaces.carbon.ink,
                backgroundColor: "rgba(17, 19, 21, 0.84)",
                padding: "8px 22px",
                borderBottom: `1px solid ${theme.surfaces.carbon.hairline}`,
              }
        }
      >
        {line.text}
      </span>
    </div>
  );
};

/** Restrained edge framing; `alarm` breathes deep crimson in with the heartbeat on carbon crisis beats. */
export const Vignette: React.FC<{ alarm?: number; surface?: Surface }> = ({ alarm = 0, surface = "carbon" }) => {
  if (surface === "paper") {
    return (
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at center, rgba(24,22,20,0) 62%, rgba(24,22,20,0.09) 100%)",
          pointerEvents: "none",
        }}
      />
    );
  }
  return (
    <AbsoluteFill
      style={{
        background: [
          `radial-gradient(ellipse at center, rgba(184,59,42,0) 48%, rgba(184,59,42,${(alarm * 0.34).toFixed(3)}) 100%)`,
          "radial-gradient(ellipse at center, rgba(0,0,0,0) 54%, rgba(0,0,0,0.58) 100%)",
        ].join(","),
        pointerEvents: "none",
      }}
    />
  );
};

/** Twelve architectural round ticks, or compact `ROUND 04 / 12` tabular stamp. */
export const RoundStrip: React.FC<{
  round: number;
  opacity?: number;
  large?: boolean;
  surface?: Surface;
  compact?: boolean;
}> = ({ round, opacity = 1, large = false, surface = "carbon", compact = false }) => {
  const isPaper = surface === "paper";
  const pal = isPaper ? theme.surfaces.paper : theme.surfaces.carbon;
  const activeColor = isPaper ? theme.fighters.a.paper : theme.fighters.a.carbon;

  if (compact) {
    return (
      <div
        style={{
          opacity,
          fontFamily: theme.fonts.mono,
          fontSize: 24,
          fontWeight: 700,
          letterSpacing: 2,
          color: pal.ink,
          padding: "8px 14px",
          backgroundColor: pal.panel,
          borderRight: `3px solid ${activeColor}`,
        }}
      >
        ROUND {String(round).padStart(2, "0")}{" "}
        <span style={{ color: pal.inkSoft, fontWeight: 500 }}>/ 12</span>
      </div>
    );
  }

  const size = large ? 70 : 26;
  return (
    <div style={{ display: "flex", gap: large ? 12 : 6, opacity, fontFamily: theme.fonts.mono }}>
      {new Array(12).fill(0).map((_, i) => {
        const done = i + 1 < round;
        const now = i + 1 === round;
        return (
          <div
            key={i}
            style={{
              width: size,
              height: size,
              borderRadius: large ? 3 : 2,
              border: `1.5px solid ${now ? activeColor : pal.hairline}`,
              backgroundColor: now
                ? activeColor
                : done
                  ? isPaper
                    ? "rgba(24, 22, 20, 0.18)"
                    : "rgba(240, 235, 225, 0.24)"
                  : "transparent",
              color: now ? "#FAF7F0" : pal.ink,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: large ? 28 : 13,
              fontWeight: 700,
            }}
          >
            {large || now ? String(i + 1).padStart(2, "0") : ""}
          </div>
        );
      })}
    </div>
  );
};
