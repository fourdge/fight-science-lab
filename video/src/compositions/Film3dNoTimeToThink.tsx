import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import clockAnchors from "../data/anchors/no_time_to_think_the_clock.json";
import moreAnchors from "../data/anchors/no_time_to_think_once_more.json";
import tellAnchors from "../data/anchors/no_time_to_think_the_tell.json";
import { find3dScene, nameA, nameB, ownerColor, ownerColorPaper } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { DottedLine } from "../film/DottedLine";
import { FilmPlayer } from "../film/FilmPlayer";
import { RoundStrip } from "../film/Overlays";
import { RealFightPanel } from "../film/RealFightPanel";
import { SketchLabel } from "../film/SketchLabel";
import { Guess, PUNCH_NAMES } from "../film/Guess";
import { go, lineAt, soundsIn } from "../film/timing";
import { surfaceFor, theme } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("no_time_to_think");
const paper = theme.surfaces.paper;
const carbon = theme.surfaces.carbon;
const RED = ownerColorPaper.a;

type Part = React.FC<{ beat: FilmBeat; t: number }>;
type Spot = { x: number; y: number };

// --- Through his eyes ---------------------------------------------------------------------------

/** His eyes open. */
const HisEyes: Part = ({ t }) => {
  const open = go(t, 0.15, 0.95);
  if (open > 0.995) return null;
  const tall = 760 * open * open;
  return (
    <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute", filter: "blur(14px)", scale: "1.04" }}>
      <path
        fillRule="evenodd"
        fill={carbon.bg}
        d={`M -60 -60 H 1980 V 1140 H -60 Z M -240 540 Q 960 ${540 - 2 * tall} 2160 540 Q 960 ${540 + 2 * tall} -240 540 Z`}
      />
    </svg>
  );
};

/** The count runs out just before the punch leaves his shoulder. */
const clockFor = (lands: number, seconds: number) => lands - 0.22 - seconds;

const YourTurn: Part = ({ beat, t }) => {
  const lands = soundsIn(scene, beat, "punch_body")[0];
  const back = soundsIn(scene, beat, "rewind")[0];
  return (
    <AbsoluteFill style={{ opacity: 1 - go(t, back - 0.3, back) }}>
      <Guess t={t} answer="body" timing={{ ask: lineAt(beat, 0) + 0.9, clock: clockFor(lands, 3), seconds: 3 }} />
    </AbsoluteFill>
  );
};

/** One pencil line across both shoulders, so that a tilt can't be missed. */
const ShoulderLine: React.FC<{ from: Spot | null; to: Spot | null; opacity: number }> = ({ from, to, opacity }) => {
  if (!from || !to || opacity < 0.01) return null;
  const [dx, dy] = [to.x - from.x, to.y - from.y];
  const beyond = 110 / Math.max(60, Math.hypot(dx, dy));
  const [a, b] = [
    { x: from.x - dx * beyond, y: from.y - dy * beyond },
    { x: to.x + dx * beyond, y: to.y + dy * beyond },
  ];
  return (
    <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute", opacity }}>
      {[0, 1].map((k) => (
        <path
          key={k}
          d={`M ${a.x} ${a.y + 3 * k} Q ${(a.x + b.x) / 2 + 4 * k} ${(a.y + b.y) / 2 - 5 + 9 * k} ${b.x} ${b.y - 2 * k}`}
          fill="none"
          stroke={RED}
          strokeWidth={k ? 4 : 9}
          strokeOpacity={k ? 0.9 : 0.55}
          strokeLinecap="round"
        />
      ))}
      {[from, to].map((p, k) => (
        <circle key={k} cx={p.x} cy={p.y} r={15} fill={paper.elevated} stroke={RED} strokeWidth={5} />
      ))}
    </svg>
  );
};

/** In the order the shot shows them: film3d/shots/no_time_to_think.py. */
const TELLS = [
  { kind: "left", says: "back shoulder drops" },
  { kind: "right", says: "front shoulder drops" },
  { kind: "body", says: "both drop" },
] as const;

const TheTell: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const at = (name: string) => anchorAt(tellAnchors as Anchors, name, beat.start_sec + t, fps);
  const [gloves, shoulders] = [lineAt(beat, 0), lineAt(beat, 1)];
  const each = [1, 2.2, 3.4].map((s) => shoulders + s);
  const on = t < each[0] - 0.2 ? -1 : t < each[1] - 0.2 ? 0 : t < each[2] - 0.2 ? 1 : 2;
  const same = go(t, gloves + 0.9, gloves + 1.3) * (1 - go(t, shoulders - 0.3, shoulders));
  const lost = 1 - go(t, beat.end_sec - beat.start_sec - 0.35, beat.end_sec - beat.start_sec - 0.05);
  return (
    <>
      <SketchLabel at={at("glove.R")} offset={[-20, -190]} text="the same every time" color={paper.ink} size={42} opacity={same} />
      <ShoulderLine from={at("shoulder.R")} to={at("shoulder.L")} opacity={go(t, shoulders + 0.2, shoulders + 0.7) * lost} />
      <div style={{ position: "absolute", left: 1410, top: 290, display: "grid", gap: 18, width: 440, fontFamily: theme.fonts.editorial }}>
        {TELLS.map(({ kind, says }, i) => {
          const lit = i === on;
          return (
            <div
              key={kind}
              style={{
                opacity: go(t, each[i] - 0.25, each[i] + 0.05) * lost * (lit ? 1 : 0.45),
                padding: "16px 28px 18px",
                backgroundColor: paper.panel,
                border: `1.5px solid ${paper.ink}`,
                borderLeft: `5px solid ${lit ? RED : paper.ink}`,
                color: paper.ink,
              }}
            >
              <div style={{ fontSize: 44, fontWeight: 500 }}>{PUNCH_NAMES[kind]}</div>
              <div style={{ marginTop: 2, fontFamily: theme.fonts.display, fontSize: 30, color: paper.inkSoft }}>{says}</div>
            </div>
          );
        })}
      </div>
    </>
  );
};

const OnceMore: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const at = (name: string) => anchorAt(moreAnchors as Anchors, name, beat.start_sec + t, fps);
  const passes = soundsIn(scene, beat, "punch_miss")[0];
  const reads = lineAt(beat, 1) + 1.45;
  const line = go(t, reads, reads + 0.45);
  return (
    <>
      <AbsoluteFill style={{ opacity: 1 - go(t, passes + 0.9, passes + 1.3) }}>
        <Guess t={t} answer="left" timing={{ ask: lineAt(beat, 0) + 0.7, clock: clockFor(passes, 2), seconds: 2 }} />
      </AbsoluteFill>
      <DottedLine from={at("his_eyes")} to={at("shoulder.L")} drawn={line} color={ownerColorPaper.b} />
    </>
  );
};

// --- It has been done ---------------------------------------------------------------------------

const ItWasDone: Part = ({ beat, t }) => {
  const downs = soundsIn(scene, beat, "punch_head").slice(0, 3);
  const worked = lineAt(beat, 2);
  if (!scene.real_fight) return null;
  return (
    <>
      <RealFightPanel
        real={scene.real_fight}
        surface="paper"
        date={go(t, lineAt(beat, 0) + 1.3, lineAt(beat, 0) + 1.8)}
        result={go(t, worked + 1.3, worked + 1.9)}
        movedOn={go(t, worked, worked + 0.5)}
      />
      <div style={{ position: "absolute", left: 1168, top: 372, opacity: go(t, lineAt(beat, 1), lineAt(beat, 1) + 0.4) * (1 - go(t, worked + 0.7, worked + 1.2)) }}>
        <div style={{ fontFamily: theme.fonts.display, fontSize: 36, color: paper.ink }}>Knocked down</div>
        <svg width={420} height={230} style={{ marginTop: 14 }}>
          {downs.map((down, i) => {
            const k = go(t, down, down + 0.16);
            return (
              <path
                key={down}
                d={`M ${40 + 92 * i} 14 Q ${28 + 92 * i} ${14 + 100 * k} ${34 + 92 * i} ${14 + 200 * k}`}
                fill="none"
                stroke={paper.ink}
                strokeWidth={17}
                strokeLinecap="round"
                opacity={k > 0.02 ? 1 : 0}
              />
            );
          })}
        </svg>
      </div>
    </>
  );
};

// --- A hundred, round by round ------------------------------------------------------------------

const TheClock: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const [a, draws, b] = (clockAnchors as Anchors)[String(Math.round((beat.start_sec + t) * fps))]?.count ?? [0, 0, 0];
  const [lit, flood] = soundsIn(scene, beat, "time_starts");
  const wound = soundsIn(scene, beat, "rewind")[0];
  const [second, never] = [1, 2].map((i) => lineAt(beat, i));
  const long = beat.end_sec - beat.start_sec;
  // Each change waits for its own number: film3d/shots/no_time_to_think.py.
  const titles: [number, string, string][] = [
    [lit, "Round 1", "100 times"],
    [second + 0.65, "Round 2", "100 times"],
    [second + 2.3, "Round 3", "100 times"],
    [never + 0.45, "The whole fight", "100 times"],
    [flood - 0.2, "If he never reads him", "100 whole fights"],
    [wound - 0.1, "But he does", "100 whole fights"],
  ];
  const [since, title, of] = titles.filter(([from]) => t >= from).pop() ?? titles[0];
  const shown = go(t, lit + 1.2, lit + 1.8) * (1 - go(t, wound + 0.7, wound + 1.3));
  const fresh = go(t, since, since + 0.3);
  const side = (count: number, name: string, color: string, where: "left" | "right") => (
    <div style={{ position: "absolute", [where]: 170, top: 150, textAlign: where, color }}>
      <div style={{ fontFamily: theme.fonts.editorial, fontSize: 210, fontWeight: 500, letterSpacing: -6, lineHeight: 0.95, fontVariantNumeric: "tabular-nums lining-nums" }}>{count}</div>
      <div style={{ marginTop: 6, fontFamily: theme.fonts.display, fontSize: 36, color: carbon.ink }}>{name} wins</div>
    </div>
  );
  return (
    <>
      <AbsoluteFill style={{ opacity: shown }}>
        {side(a, nameA, ownerColor.a, "left")}
        {side(b, nameB, ownerColor.b, "right")}
        <div style={{ position: "absolute", width: "100%", top: 196, textAlign: "center", color: carbon.ink, opacity: fresh }}>
          <div style={{ fontFamily: theme.fonts.editorial, fontSize: 72, fontWeight: 500, letterSpacing: -1 }}>{title}</div>
          <div style={{ marginTop: 10, fontFamily: theme.fonts.display, fontSize: 32, color: carbon.inkSoft }}>
            {of}. {draws} even.
          </div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ backgroundColor: carbon.bg, opacity: 1 - go(t, 0, 0.35) + go(t, long - 0.45, long - 0.03) }} />
    </>
  );
};

// ------------------------------------------------------------------------------------------------

const BEATS: Record<string, Part> = {
  his_eyes: HisEyes,
  your_turn: YourTurn,
  the_tell: TheTell,
  once_more: OnceMore,
  it_was_done: ItWasDone,
  the_clock: TheClock,
};
const ROUND_OF: Record<string, number> = { his_eyes: 2, your_turn: 2, the_tell: 2, once_more: 3 };

export const noTimeToThink3dScene = scene;

/** Scene 4 in 3D: the viewer stands behind his eyes and learns to read a punch, the way he has to. */
export const Film3dNoTimeToThink: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
  <FilmPlayer
    scene={voice ? { ...scene, audio_filename: scene.audio_filename.replace(".m4a", `_${voice}.m4a`) } : scene}
    showCaptions={showCaptions}
    codex
    draw={(beat, t) => {
      const Words = BEATS[beat.beat_id];
      return (
        <>
          <Clip3d scene={scene} beat={beat} />
          {Words && <Words beat={beat} t={t} />}
          {ROUND_OF[beat.beat_id] && (
            <div style={{ position: "absolute", right: theme.layout.safeX, top: theme.layout.safeY }}>
              <RoundStrip round={ROUND_OF[beat.beat_id]} surface={surfaceFor(beat.shows)} compact />
            </div>
          )}
        </>
      );
    }}
  />
);
