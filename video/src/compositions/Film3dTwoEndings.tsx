import React from "react";
import { AbsoluteFill, interpolate, useVideoConfig } from "remotion";
import countAnchors from "../data/anchors/two_endings_how_often.json";
import { find3dScene, nameA, nameB, ownerColor, story } from "../film/cast";
import { Clip3d, Dissolve, type Anchors } from "../film/Clip3d";
import { FilmPlayer } from "../film/FilmPlayer";
import { NineRounds } from "../film/NineRounds";
import { ResultStrip } from "../film/ResultStrip";
import { At } from "../film/At";
import { CLAMP, go, lineAt, soundsIn } from "../film/timing";
import { Verdict } from "../film/Verdict";
import { theme } from "../theme";
import type { FilmBeat, OneFight } from "../types";

const scene = find3dScene("two_endings");
const { on_time: onTime, late } = story.twins;
const pal = theme.surfaces.carbon;
const parted = onTime.rounds.filter((r, i) => r.won_by !== late.rounds[i].won_by).map((r) => r.round);
const SHOWN = 5; // the round we go back to, one of those two
const [LEFT, RIGHT] = [480, 1440];

type Part = React.FC<{ beat: FilmBeat; t: number }>;

const Shade: React.FC<{ side: "left" | "right"; amount: number }> = ({ side, amount }) =>
  amount < 0.01 ? null : (
    <AbsoluteFill
      style={{
        opacity: amount,
        background: `linear-gradient(${side === "left" ? "90deg" : "270deg"}, ${pal.bg} 0%, ${pal.bg} 40%, rgba(17,19,21,0) 52%)`,
      }}
    />
  );

// --- Where we came in ---------------------------------------------------------------------------

const NineGone: Part = ({ beat, t }) => {
  const [came, needs] = [lineAt(beat, 0), lineAt(beat, 1)];
  return (
    <>
      <NineRounds t={t} fill={came + 0.4} score={came + 2.3} needs={needs + 0.6} />
      <AbsoluteFill style={{ backgroundColor: pal.bg, opacity: 1 - go(t, 0, 0.7) }} />
    </>
  );
};

// --- The last three, twice ----------------------------------------------------------------------

const LastThree: Part = ({ beat, t }) => {
  const landed = soundsIn(scene, beat, "punch_head"); // one in each of rounds ten, eleven and twelve
  const said = [2, 3, 4].map((i) => lineAt(beat, i));
  const shown = go(t, lineAt(beat, 1) - 0.4, lineAt(beat, 1) + 0.3);
  const round = 10 + said.slice(1).filter((s) => t >= s - 0.5).length;
  const strip = (fight: OneFight, secret: boolean) => (
    <ResultStrip
      rounds={fight.rounds}
      size={48}
      gap={8}
      box={(r) =>
        r.round <= 9
          ? { won: secret ? 0 : 1, secret, dim: 0.45 }
          : { won: go(t, landed[r.round - 10] + 0.3, landed[r.round - 10] + 0.7) }
      }
    />
  );
  return (
    <>
      <At x={LEFT} y={140} opacity={shown}>
        {strip(onTime, false)}
      </At>
      <At x={RIGHT} y={140} opacity={shown}>
        {strip(late, true)}
      </At>
      <RoundBadge round={round} opacity={go(t, said[0] - 0.4, said[0])} />
    </>
  );
};

const RoundBadge: React.FC<{ round: number; opacity: number }> = ({ round, opacity }) => (
  <At x={960} y={222} opacity={opacity}>
    <div
      style={{
        padding: "10px 24px",
        backgroundColor: pal.bg,
        border: `2px solid ${pal.ink}`,
        fontFamily: theme.fonts.mono,
        fontSize: 42,
        fontWeight: 700,
        letterSpacing: 1.5,
        color: pal.ink,
        whiteSpace: "nowrap",
      }}
    >
      ROUND {round}
    </div>
  </At>
);

// --- The judges ---------------------------------------------------------------------------------

const Decision: Part = ({ beat, t }) => {
  const [left, right] = [lineAt(beat, 1), lineAt(beat, 2)];
  const both = go(t, right + 1.7, right + 2.3);
  return (
    <>
      <Shade side="right" amount={0.6 * go(t, left - 0.3, left + 0.2) * (1 - go(t, right - 0.4, right + 0.1))} />
      <Shade side="left" amount={0.6 * go(t, right - 0.4, right + 0.1) * (1 - both)} />
      {/* Set in from each edge, clear of the raised fists. */}
      <Verdict fight={onTime} x={LEFT + 130} y={128} opacity={go(t, left + 0.9, left + 1.3)} />
      <Verdict fight={late} x={RIGHT - 130} y={128} opacity={go(t, right + 0.9, right + 1.3)} />
    </>
  );
};

/** Both results, one above the other, with everything that is the same put in shadow. */
const Where: Part = ({ beat, t }) => {
  const [size, gap] = [104, 18];
  const only = lineAt(beat, 1);
  const rewind = soundsIn(scene, beat, "rewind")[0];
  const over = go(t, 0.6, 1.4) * (1 - go(t, beat.end_sec - beat.start_sec - 0.4, beat.end_sec - beat.start_sec));
  const named = go(t, only, only + 0.5);
  const pulse = 0.5 + 0.5 * Math.sin((t - only) * 5);
  const left = (1920 - (12 * size + 11 * gap)) / 2;
  // The right-hand side has kept its first nine rounds to itself until now. They turn over as the tape runs back.
  const turned = (round: number) => (round >= 10 ? 1 : go(t, rewind + (9 - round) * 0.28, rewind + 0.35 + (9 - round) * 0.28));
  const row = (fight: OneFight, top: number, secret: boolean) => (
    <div style={{ position: "absolute", left, top }}>
      <div style={{ marginBottom: 16, fontFamily: theme.fonts.editorial, fontSize: 44, fontWeight: 500, color: ownerColor[fight.winner] }}>
        {fight.winner === "a" ? nameA : nameB} wins
      </div>
      <ResultStrip
        rounds={fight.rounds}
        size={size}
        gap={gap}
        box={(r) => ({
          won: secret ? turned(r.round) : 1,
          secret: secret && turned(r.round) < 0.5,
          dim: parted.includes(r.round) ? 0 : 0.85 * named,
          ring: parted.includes(r.round) && named > 0 ? `rgba(240, 235, 225, ${named * (0.45 + 0.55 * pulse)})` : undefined,
        })}
      />
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: over }}>
      <AbsoluteFill style={{ backgroundColor: "rgba(17, 19, 21, 0.66)" }} />
      {row(onTime, 270, false)}
      {row(late, 560, true)}
    </AbsoluteFill>
  );
};

// --- One of those rounds, twice -----------------------------------------------------------------

const RoundFive: Part = ({ beat, t }) => {
  const turn = soundsIn(scene, beat, "rewind")[0]; // the camera leaves for the other side of the glass
  const other = lineAt(beat, 2);
  const { rounds_late } = story.solving;
  const card = (x: number, y: number, title: string, rounds: number, opacity: number) => (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        padding: "14px 24px 16px",
        opacity,
        backgroundColor: "rgba(17, 19, 21, 0.80)",
        borderLeft: `5px solid ${ownerColor.b}`,
        color: pal.ink,
        whiteSpace: "nowrap",
      }}
    >
      <div style={{ fontFamily: theme.fonts.mono, fontSize: 26, fontWeight: 700, letterSpacing: 2, color: pal.inkSoft }}>{title}</div>
      <div style={{ marginTop: 4, fontFamily: theme.fonts.editorial, fontSize: 92, fontWeight: 500, letterSpacing: -2, lineHeight: 1.05 }}>{rounds}</div>
      <div style={{ fontFamily: theme.fonts.display, fontSize: 32 }}>rounds of reading him</div>
    </div>
  );
  return (
    <>
      <div style={{ position: "absolute", right: theme.layout.safeX, top: theme.layout.safeY, padding: "8px 14px", backgroundColor: pal.panel, fontFamily: theme.fonts.mono, fontSize: 26, fontWeight: 700, letterSpacing: 2, color: pal.ink }}>
        ROUND {String(SHOWN).padStart(2, "0")} <span style={{ color: pal.inkSoft, fontWeight: 500 }}>/ 12</span>
      </div>
      {card(1480, 122, "ON TIME", SHOWN - 1, go(t, lineAt(beat, 0) + 2.2, lineAt(beat, 0) + 2.7) * (1 - go(t, turn - 0.4, turn)))}
      {card(1480, 122, `${rounds_late} ROUNDS LATE`, SHOWN - 1 - rounds_late, go(t, other + 0.9, other + 1.4))}
    </>
  );
};

// --- A hundred ----------------------------------------------------------------------------------

/** [rounds late, Slot A's, drawn, Slot B's], counted off the rings in the picture. */
const useCount = (seconds: number): number[] => {
  const { fps } = useVideoConfig();
  return (countAnchors as Anchors)[String(Math.round(seconds * fps))]?.count ?? [0, 0, 0, 0];
};

const Tally: React.FC<{ value: number; label: string; color: string; size?: number }> = ({ value, label, color, size = 132 }) => (
  <div style={{ display: "flex", alignItems: "baseline", gap: 22 }}>
    <span style={{ minWidth: size * 1.12, fontFamily: theme.fonts.editorial, fontSize: size, fontWeight: 500, letterSpacing: -3, lineHeight: 1.05, color, fontVariantNumeric: "tabular-nums lining-nums" }}>
      {value}
    </span>
    <span style={{ fontFamily: theme.fonts.display, fontSize: 36, color: pal.ink }}>{label}</span>
  </div>
);

const Beside: React.FC<{ top: number; opacity: number; children: React.ReactNode }> = ({ top, opacity, children }) => (
  <div style={{ position: "absolute", left: 1370, top, width: 480, opacity, color: pal.ink }}>{children}</div>
);

const HowOften: Part = ({ beat, t }) => {
  const [, a, drawn, b] = useCount(beat.start_sec + t);
  const take = lineAt(beat, 1);
  const two = go(t, 0.6, 1.1) * (1 - go(t, take - 1.3, take - 0.8));
  const label = (x: number, text: string, color: string) => (
    <div style={{ position: "absolute", left: x, top: 830, translate: "-50% 0", padding: "4px 16px", backgroundColor: "rgba(17,19,21,0.75)", fontFamily: theme.fonts.editorial, fontStyle: "italic", fontWeight: 600, fontSize: 40, color, opacity: two }}>
      {text}
    </div>
  );
  return (
    <>
      {label(500, "On time", ownerColor.b)}
      {label(1430, "Late", ownerColor.a)}
      <Beside top={330} opacity={go(t, take + 0.3, take + 0.8)}>
        <div style={{ marginBottom: 20, fontFamily: theme.fonts.display, fontSize: 32, color: pal.inkSoft, lineHeight: 1.35 }}>
          100 fights {nameB} wins, run again {story.facts.late} rounds late
        </div>
        <Tally value={b} label="still his" color={ownerColor.b} size={168} />
        <div style={{ opacity: go(t, take + 2, take + 2.6) }}>
          <Tally value={a} label={`now ${nameA}'s`} color={ownerColor.a} size={84} />
          <Tally value={drawn} label={drawn === 1 ? "draw" : "draws"} color={pal.inkSoft} size={84} />
        </div>
      </Beside>
    </>
  );
};

const EveryRound: Part = ({ beat, t }) => {
  const [lateBy, a, drawn, b] = useCount(beat.start_sec + t);
  const [before] = useCount(beat.start_sec + t - 0.2);
  const top = story.solving.a_is_favourite_from + 1; // where the dial ends: film3d/shots/two_endings.py
  const wide = 420;
  const swap = go(t, 0, 0.5);
  const lead = a === b ? null : a > b ? nameA : nameB;
  // Stopped there, and not on its way past: the name would flash up for a frame.
  const settled = Math.abs(lateBy - Math.round(lateBy)) < 0.02 && Math.abs(lateBy - before) < 0.005;
  return (
    <Beside top={250} opacity={swap}>
      <div style={{ fontFamily: theme.fonts.display, fontSize: 32, color: pal.inkSoft }}>Rounds late</div>
      <svg width={wide + 40} height={130} style={{ margin: "14px 0 10px -20px", overflow: "visible" }}>
        <line x1={20} x2={wide + 20} y1={34} y2={34} stroke={pal.inkSoft} strokeWidth={3} />
        <line x1={20} x2={20 + (wide * lateBy) / top} y1={34} y2={34} stroke={ownerColor.a} strokeWidth={8} strokeLinecap="round" />
        {new Array(top + 1).fill(0).map((_, k) => (
          <g key={k} transform={`translate(${20 + (wide * k) / top} 0)`}>
            <line y1={20} y2={48} stroke={pal.ink} strokeWidth={3} />
            <text y={98} textAnchor="middle" fontFamily={theme.fonts.mono} fontSize={34} fontWeight={700} fill={Math.abs(lateBy - k) < 0.3 ? pal.ink : pal.inkMuted}>
              {k}
            </text>
          </g>
        ))}
        <circle cx={20 + (wide * lateBy) / top} cy={34} r={17} fill={pal.ink} />
      </svg>
      <Tally value={a} label={`${nameA} wins`} color={ownerColor.a} />
      <Tally value={b} label={`${nameB} wins`} color={ownerColor.b} />
      <div style={{ marginTop: 8, fontFamily: theme.fonts.display, fontSize: 32, color: pal.inkSoft }}>
        and {drawn} draws, in 100 fights
      </div>
      <div style={{ marginTop: 28, fontFamily: theme.fonts.editorial, fontSize: 52, fontWeight: 500, color: lead ? (lead === nameA ? ownerColor.a : ownerColor.b) : pal.ink, opacity: t > lineAt(beat, 2) && settled ? 1 : 0 }}>
        {lead ? `${lead} ahead` : "Level"}
      </div>
    </Beside>
  );
};

// --- Too late -----------------------------------------------------------------------------------

const TooLate: Part = ({ beat, t }) => {
  const long = beat.end_sec - beat.start_sec;
  return (
    <>
      <AbsoluteFill style={{ backgroundColor: pal.bg, opacity: interpolate(t, [0, 0.35, long - 0.7, long - 0.05], [1, 0, 0, 1], CLAMP) }} />
    </>
  );
};

// ------------------------------------------------------------------------------------------------

const BEATS: Record<string, Part> = {
  nine_gone: NineGone,
  last_three: LastThree,
  decision: Decision,
  where: Where,
  round_five: RoundFive,
  how_often: HowOften,
  every_round: EveryRound,
  too_late: TooLate,
};

export const twoEndings3dScene = scene;

/** Scene 9 in 3D: one fight run twice either side of a sheet of glass, and how late is too late. */
export const Film3dTwoEndings: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
  <FilmPlayer
    scene={voice ? { ...scene, audio_filename: scene.audio_filename.replace(".m4a", `_${voice}.m4a`) } : scene}
    showCaptions={showCaptions}
    codex
    draw={(beat, t) => {
      const Words = BEATS[beat.beat_id];
      return (
        <>
          <Clip3d scene={scene} beat={beat} />
          {beat.beat_id === "decision" && <Dissolve scene={scene} beat={beat} t={t} />}
          {Words && <Words beat={beat} t={t} />}
        </>
      );
    }}
  />
);
