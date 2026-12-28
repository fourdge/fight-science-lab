import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import bodyAnchors from "../data/anchors/the_bill_body_shots.json";
import { find3dScene, nameB, ownerColor, story } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { FilmPlayer } from "../film/FilmPlayer";
import { Vignette } from "../film/Overlays";
import { RealFightPanel } from "../film/RealFightPanel";
import { ResultStrip, Score } from "../film/ResultStrip";
import { At } from "../film/At";
import { go, lineAt, soundsIn } from "../film/timing";
import { theme } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("the_bill");
const anchors = bodyAnchors as Anchors;
const { rounds } = story.twins.on_time;
const PAL = theme.surfaces.carbon;

const ahead = (after: number) => ({
  a: rounds.slice(0, after).filter((r) => r.won_by === "a").length,
  b: rounds.slice(0, after).filter((r) => r.won_by === "b").length,
});

// --- Rounds seven and eight -----------------------------------------------------------------------

/** The rounds are out of the way each time the camera goes in to the ribs. */
const ClosingIn: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const [level, more, sum] = beat.lines.map((_, i) => lineAt(beat, i));
  const [dig7, dig8] = soundsIn(scene, beat, "punch_body");
  const between = (from: number, to: number) => go(t, from, from + 0.35) * (1 - go(t, to - 0.35, to));
  const shown = between(0.2, dig7 - 0.6) + between(dig7 + 1.25, dig8 - 0.6) + go(t, dig8 + 0.95, dig8 + 1.35);
  const early = go(t, level + 0.6, level + 0.9) * (1 - go(t, more - 0.3, more)); // the two rounds he took to draw level
  // Each round is filled in once the camera is back from the ribs, and he has said it.
  const seven = Math.max(more + 0.75, dig7 + 1.35);
  const eight = Math.max(sum + 0.2, dig8 + 1.05);
  const filled = (round: number) => (round < 7 ? 1 : round === 7 ? go(t, seven, seven + 0.3) : round === 8 ? go(t, eight, eight + 0.3) : 0);
  const { a, b } = ahead(8);
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="carbon" />
      <At x={960} y={142} opacity={shown}>
        <ResultStrip
          rounds={rounds}
          size={80}
          gap={12}
          box={({ round }) => ({ won: filled(round), dim: round === 5 || round === 6 ? 0 : 0.6 * early })}
        />
        <Score swapped a={a} b={b} opacity={go(t, eight + 0.6, eight + 1)} />
      </At>
      <AbsoluteFill style={{ backgroundColor: PAL.bg, opacity: 1 - go(t, 0, 0.4) }} />
    </>
  );
};

// --- The count --------------------------------------------------------------------------------------

const mono: React.CSSProperties = {
  fontFamily: theme.fonts.mono,
  fontSize: 26,
  fontWeight: 600,
  letterSpacing: 1.4,
  textTransform: "uppercase",
  color: PAL.inkSoft,
  whiteSpace: "nowrap",
};

/** The same splash as on his skin, so that a colour always means the same thing. */
const Splash: React.FC<{ color: string }> = ({ color }) => (
  <svg width="34" height="34" viewBox="-20 -20 40 40" style={{ flex: "none" }}>
    <path
      d={`M ${Array.from({ length: 14 }, (_, k) => {
        const far = [17, 12, 18, 13, 15, 11, 18, 12, 16, 13, 18, 11, 15, 12][k];
        const a = (2 * Math.PI * k) / 14;
        return `${far * Math.cos(a)} ${far * Math.sin(a)}`;
      }).join(" L ")} Z`}
      fill={color}
    />
  </svg>
);

const Marks: React.FC<{ says: string; count: number; big: number; opacity: number; children: React.ReactNode }> = ({
  says,
  count,
  big,
  opacity,
  children,
}) => (
  <div style={{ opacity, marginBottom: 34 }}>
    <div style={{ ...mono, display: "flex", alignItems: "center", gap: 12 }}>
      {children}
      <span>{says}</span>
    </div>
    <div style={{ fontFamily: theme.fonts.mono, fontSize: big, lineHeight: 1.05, fontWeight: 700, letterSpacing: -6, color: PAL.ink }}>
      {count}
    </div>
  </div>
);

const BodyShots: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const now = beat.start_sec + t;
  const { marks = [0, 0], gloves = [0, 0] } = anchors[String(Math.round(now * fps))] ?? {};
  const [usual, tonight, slows, , byTheEnd, affords] = beat.lines.map((_, i) => lineAt(beat, i));
  const [first] = soundsIn(scene, beat, "punch_body");
  const [jab] = soundsIn(scene, beat, "punch_miss");
  const [falls] = soundsIn(scene, beat, "time_stops");
  const second = go(t, tonight, tonight + 0.4);
  const left = 1 - go(t, slows + 0.9, slows + 1.5);
  const row = anchorAt(anchors, "hung", now, fps);
  const late = go(t, falls, falls + 0.5);
  const hung = go(t, jab, jab + 0.4) * (1 - go(t, affords, affords + 0.4));
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="carbon" />
      {left > 0 && (
        <div style={{ position: "absolute", left: 1330, top: 236, width: 520, opacity: left }}>
          <div style={{ fontFamily: theme.fonts.editorial, fontSize: 38, fontWeight: 500, color: PAL.ink, marginBottom: 34, opacity: go(t, usual, usual + 0.5) }}>
            Body shots {nameB} takes in twelve rounds
          </div>
          <Marks says="A normal night" count={marks[0]} big={150 - 40 * second} opacity={go(t, first - 0.3, first) * (1 - 0.35 * second)}>
            <Splash color={ownerColor.b} />
          </Marks>
          <Marks says="Tonight" count={marks[1]} big={190} opacity={second}>
            <Splash color={ownerColor.b} />
            <Splash color={ownerColor.a} />
          </Marks>
        </div>
      )}
      {row && hung > 0 && t >= byTheEnd - 0.2 && (
        <div style={{ position: "absolute", left: row.x, top: Math.max(row.y - 232, 134), opacity: hung }}>
          <div style={{ position: "relative", ...mono }}>
            <span style={{ opacity: 1 - late }}>Rounds 1 to 4</span>
            <span style={{ position: "absolute", left: 0, opacity: late, color: PAL.ink }}>Rounds 9 to 12</span>
          </div>
          <div style={{ display: "flex", alignItems: "baseline", gap: 22 }}>
            <span style={{ fontFamily: theme.fonts.mono, fontSize: 128, lineHeight: 1.1, fontWeight: 700, letterSpacing: -5, color: ownerColor.b }}>
              {t < falls ? gloves[0] : gloves[1]}
            </span>
            <span style={{ fontFamily: theme.fonts.editorial, fontSize: 42, fontWeight: 500, color: PAL.ink }}>punches thrown a round</span>
          </div>
        </div>
      )}
    </>
  );
};

// --- For real ----------------------------------------------------------------------------------------

const WoreHimDown: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const [, slows, stopped] = beat.lines.map((_, i) => lineAt(beat, i));
  return (
    <>
      {/* Lowered so that the black "real fight" bar never crops a head. */}
      <Clip3d scene={scene} beat={beat} style={{ transform: "translateY(60px)" }} />
      {scene.real_fight && (
        <RealFightPanel
          real={scene.real_fight}
          surface="paper"
          date={go(t, 1.4, 1.9)}
          result={go(t, slows + 0.4, slows + 1)}
          noted={go(t, stopped + 0.2, stopped + 0.8)}
        />
      )}
    </>
  );
};

// --- Round nine --------------------------------------------------------------------------------------

const RoundNine: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const [nine, one] = beat.lines.map((_, i) => lineAt(beat, i));
  const [hit] = soundsIn(scene, beat, "punch_head");
  const [bell] = soundsIn(scene, beat, "bell");
  const long = beat.end_sec - beat.start_sec;
  const shown = go(t, 0.2, 0.6) * (1 - go(t, hit - 0.75, hit - 0.45)) + go(t, hit + 1.0, hit + 1.4) * (1 - go(t, bell + 0.5, bell + 1.0));
  const { a, b } = ahead(9);
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="carbon" />
      <At x={960} y={142} opacity={shown}>
        <ResultStrip
          rounds={rounds}
          size={80}
          gap={12}
          box={({ round }) => ({
            won: round < 9 ? 1 : round === 9 ? go(t, nine + 0.6, nine + 0.9) : 0,
            ring: round === 9 ? PAL.ink : undefined,
          })}
        />
        <Score swapped a={a} b={b} opacity={go(t, one, one + 0.4)} />
      </At>
      <AbsoluteFill style={{ backgroundColor: PAL.bg, opacity: go(t, long - 0.7, long - 0.05) }} />
    </>
  );
};

// ----------------------------------------------------------------------------------------------------

const BEATS: Record<string, React.FC<{ beat: FilmBeat; t: number }>> = {
  closing_in: ClosingIn,
  body_shots: BodyShots,
  it_wore_him_down: WoreHimDown,
  round_nine: RoundNine,
};

export const theBill3dScene = scene;

/** Scene 8 in 3D: what the body shots cost him, counted on his own ribs. `voice` picks the soundtrack. */
export const Film3dTheBill: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
  <FilmPlayer
    scene={voice ? { ...scene, audio_filename: scene.audio_filename.replace(".m4a", `_${voice}.m4a`) } : scene}
    showCaptions={showCaptions}
    codex
    draw={(beat, t) => {
      const Draw = BEATS[beat.beat_id];
      return Draw && <Draw beat={beat} t={t} />;
    }}
  />
);
