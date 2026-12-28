import React from "react";
import { AbsoluteFill, Freeze, interpolate, useVideoConfig } from "remotion";
import blockAnchors from "../data/anchors/we_got_it_wrong_answer_three.json";
import tapeAnchors from "../data/anchors/we_got_it_wrong_the_count.json";
import guardAnchors from "../data/anchors/we_got_it_wrong_we_took_it_out.json";
import theoryAnchors from "../data/anchors/we_got_it_wrong_we_were_sure.json";
import { Broken } from "../film/Broken";
import { find3dScene, nameA, nameB, ownerColor, ownerColorPaper, story } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { DottedLine } from "../film/DottedLine";
import { FilmPlayer } from "../film/FilmPlayer";
import { RoundStrip } from "../film/Overlays";
import { SketchLabel } from "../film/SketchLabel";
import { CLAMP, go, lineAt, soundsIn } from "../film/timing";
import { theme } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("we_got_it_wrong");
const paper = theme.surfaces.paper;
const carbon = theme.surfaces.carbon;
const { tape, corner, guard, reading, scare } = story;
/** The first round our theory said his hands would be up. */
const from = scene.tape?.expected_from_round ?? 0;

type Part = React.FC<{ beat: FilmBeat; t: number }>;
type Spot = { x: number; y: number } | null;

const useSpot = (anchors: Anchors, beat: FilmBeat, t: number) => {
  const { fps } = useVideoConfig();
  return (name: string) => anchorAt(anchors, name, beat.start_sec + t, fps);
};
const shown = (t: number, start: number, end: number) => go(t, start, start + 0.35) * (1 - go(t, end, end + 0.35));

const big: React.CSSProperties = {
  fontFamily: theme.fonts.editorial,
  fontWeight: 500,
  letterSpacing: -4,
  lineHeight: 0.95,
  fontVariantNumeric: "tabular-nums lining-nums",
};

/** Words standing on a point of the drawing. */
const On: React.FC<{ at: Spot; opacity: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ at, opacity, style, children }) =>
  !at || opacity < 0.01 ? null : (
    <div style={{ position: "absolute", left: at.x, top: at.y, transform: "translate(-50%, -100%)", textAlign: "center", whiteSpace: "nowrap", opacity, ...style }}>
      {children}
    </div>
  );

// --- Answer three -------------------------------------------------------------------------------

const AnswerThree: Part = ({ beat, t }) => {
  const at = useSpot(blockAnchors as Anchors, beat, t);
  const hit = soundsIn(scene, beat, "punch_blocked").at(-1) ?? 0;
  const second = lineAt(beat, 1);
  return (
    <>
      <div
        style={{
          position: "absolute",
          right: theme.layout.safeX,
          top: theme.layout.safeY,
          padding: "4px 20px 10px",
          backgroundColor: "rgba(242, 236, 225, 0.90)",
          borderBottom: `4px solid ${ownerColorPaper.b}`,
          fontFamily: theme.fonts.editorial,
          fontWeight: 600,
          fontSize: 48,
          color: paper.ink,
          opacity: shown(t, 0.3, second + 1.4),
        }}
      >
        <span style={{ fontFamily: theme.fonts.mono, fontWeight: 700, marginRight: 18, color: ownerColorPaper.b }}>3</span>
        Both hands up
      </div>
      <SketchLabel at={at("touch")} offset={[-190, -190]} text="on the glove" color={ownerColorPaper.b} size={46} opacity={go(t, hit + 0.5, hit + 0.8)} />
    </>
  );
};

const BestAnswer: Part = ({ beat, t }) => {
  const { hold, fight_back, hands_high } = corner.plans;
  const said = lineAt(beat, 0) + 2.5;
  const best = lineAt(beat, 0) + 3.9;
  const others = [
    { says: "Fight back", wins: fight_back.of_100.b_win },
    { says: "Keep holding", wins: hold.of_100.b_win },
  ].sort((x, y) => y.wins - x.wins);
  return (
    <div style={{ position: "absolute", left: 1130, top: 214, width: 620, color: carbon.ink, textShadow: "0 0 26px rgba(17,19,21,0.95)" }}>
      <div style={{ fontFamily: theme.fonts.editorial, fontSize: 46, fontWeight: 600, opacity: go(t, said - 1.3, said - 0.9) }}>Both hands up</div>
      <div style={{ opacity: go(t, said, said + 0.3) }}>
        <div style={{ ...big, fontSize: 240, letterSpacing: -9, lineHeight: 0.9, marginTop: 16, color: ownerColor.b }}>{hands_high.of_100.b_win}</div>
        <div style={{ fontFamily: theme.fonts.display, fontSize: 34, marginTop: 6 }}>{nameB} wins, in 100</div>
      </div>
      <div style={{ marginTop: 34, width: 430, fontFamily: theme.fonts.display, fontSize: 32, color: carbon.inkSoft, opacity: go(t, best, best + 0.4) }}>
        {others.map(({ says, wins }) => (
          <div key={says} style={{ display: "flex", justifyContent: "space-between", padding: "8px 0", borderTop: `1px solid ${carbon.hairline}` }}>
            <span>{says}</span>
            <span style={{ fontWeight: 700, color: carbon.ink, fontVariantNumeric: "tabular-nums" }}>{wins}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

// --- The theory ---------------------------------------------------------------------------------

const Theory: Part = ({ beat, t }) => {
  const at = useSpot(theoryAnchors as Anchors, beat, t);
  const [, low, checked] = beat.lines.map((_, i) => lineAt(beat, i));
  const up = low + 1.95;
  const span = (first: number, last: number, words: string, color: string, opacity: number) => {
    const [a, b] = [at(`head_${first}`), at(`head_${last}`)];
    if (!a || !b || opacity < 0.01) return null;
    const [left, right, top] = [a.x - 44, b.x + 44, Math.min(a.y, b.y) - 26];
    return (
      <div style={{ position: "absolute", left, width: right - left, top: top - 78, height: 78, borderBottom: `5px solid ${color}`, textAlign: "center", fontFamily: theme.fonts.editorial, fontStyle: "italic", fontWeight: 600, fontSize: 50, color, opacity }}>
        {words}
      </div>
    );
  };
  const wide = go(t, checked - 0.5, checked);
  const over = (n: number) => {
    const head = at(`head_${n}`);
    return head && { x: head.x, y: Math.max(head.y, 184) }; // stays under the title while he is close
  };
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <div style={{ position: "absolute", right: theme.layout.safeX, top: theme.layout.safeY - 6, padding: "0 16px 6px", backgroundColor: "rgba(242, 236, 225, 0.86)", fontFamily: theme.fonts.editorial, fontSize: 56, fontWeight: 600, color: paper.ink, opacity: go(t, 0.5, 1) }}>
        What we expected
      </div>
      {new Array(12).fill(0).map((_, i) => (
        <On key={i} at={at(`round_${i + 1}`)} opacity={go(t, 0.6, 1.1)} style={{ transform: "translate(-50%, 10px)", fontFamily: theme.fonts.mono, fontWeight: 700, fontSize: 30, color: paper.inkSoft }}>
          {i + 1}
        </On>
      ))}
      <SketchLabel at={over(from - 1)} offset={[0, -30]} text="hands low" color={paper.ink} size={46} opacity={shown(t, low, up + 0.1)} />
      <SketchLabel at={over(from + 1)} offset={[0, -30]} text="hands high" color={ownerColorPaper.b} size={46} opacity={shown(t, up + 0.4, checked - 0.8)} />
      {span(1, from - 1, "hands low", paper.ink, wide)}
      {span(from, 12, "hands high", ownerColorPaper.b, wide)}
    </>
  );
};

const WeWereSure: Part = ({ beat, t }) => {
  const [first, second] = soundsIn(scene, beat, "crack");
  return (
    <Broken crack={interpolate(t, [first + 0.06, first + 0.36], [0, 1], CLAMP)} split={go(t, second, second + 0.5)}>
      <Theory beat={beat} t={t} />
    </Broken>
  );
};

// --- The tape -----------------------------------------------------------------------------------

const PILES = [
  { id: "high", says: "High" },
  { id: "middle", says: "In between" },
  { id: "low", says: "Low" },
  { id: "unclear", says: "Can\u2019t tell" },
] as const;
const total = (id: (typeof PILES)[number]["id"]) => tape.rounds.reduce((sum, r) => sum + r[id], 0);
/** What we wrote down for the three stops of film3d/shots/we_got_it_wrong.py. */
const STOPS = [0, 2, 3];

const TheCount: Part = ({ beat, t }) => {
  const at = useSpot(tapeAnchors as Anchors, beat, t);
  const clicks = soundsIn(scene, beat, "shutter");
  const cut = clicks[STOPS.length];
  const [, , read, sums, wrong] = beat.lines.map((_, i) => lineAt(beat, i));
  const stopped = STOPS.findIndex((_, i) => t >= clicks[i] && t < clicks[i] + 0.5);
  const hands = at("his_hands");
  const counted = Math.round(interpolate(t, [cut, (clicks.at(-1) ?? cut) + 0.3], [1, tape.frames], { ...CLAMP, easing: (k) => k ** 2.4 }));
  const piled = go(t, read + 1.7, read + 2.1) * (1 - go(t, sums - 0.4, sums - 0.1));
  const { first_count: ours, second_count: again } = tape.high_of_100;
  const fallen = wrong + 1.4;
  const wall = (name: "early" | "late", words: string, said: number) => {
    const [top, bottom, share] = [at(`${name}_left`), at(`${name}_right`), at(`${name}_share`)];
    if (!top || !bottom || !share) return null;
    const side = name === "early" ? -1 : 1;
    const edge = side < 0 ? top.x - 16 : bottom.x + 16;
    const here = go(t, sums + 0.6, sums + 1.0) * (1 - go(t, fallen, fallen + 0.3));
    const number = go(t, said, said + 0.3) * here;
    return (
      <>
        <On at={{ x: (top.x + bottom.x) / 2, y: top.y - 12 }} opacity={here} style={{ fontFamily: theme.fonts.editorial, fontWeight: 600, fontSize: 40, color: paper.ink }}>
          {words}
        </On>
        <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute", opacity: number }}>
          <path d={`M ${edge - side * 12} ${bottom.y - 4} H ${edge} V ${share.y} H ${edge - side * 12}`} fill="none" stroke={ownerColorPaper.b} strokeWidth={6} />
        </svg>
        <div
          style={{
            position: "absolute",
            top: share.y - 128,
            ...(side < 0 ? { right: 1920 - edge + 18 } : { left: edge + 18 }),
            textAlign: side < 0 ? "right" : "left",
            fontFamily: theme.fonts.display,
            whiteSpace: "nowrap",
            color: paper.ink,
            opacity: number,
          }}
        >
          <div style={{ ...big, fontSize: 150, color: ownerColorPaper.b }}>{ours[name]}</div>
          <div style={{ fontSize: 28, fontWeight: 600 }}>in 100 high</div>
          <div style={{ marginTop: 12, fontSize: 26, lineHeight: 1.2, color: paper.ink, opacity: go(t, sums + 4.2, sums + 4.6) }}>
            second
            <br />
            count: <b>{again[name]}</b>
          </div>
        </div>
      </>
    );
  };
  return (
    <>
      {stopped >= 0 && hands && (
        <>
          <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute" }}>
            {([[-1, -1], [1, -1], [1, 1], [-1, 1]] as const).map(([dx, dy]) => (
              <path key={`${dx}${dy}`} d={`M ${hands.x + dx * 290} ${dy < 0 ? Math.max(142, hands.y - 290) : hands.y + 290} v ${-dy * 60} m 0 ${dy * 60} h ${-dx * 60}`} fill="none" stroke={theme.fighters.a.paper} strokeWidth={7} />
            ))}
          </svg>
          <div style={{ position: "absolute", right: 1920 - hands.x + 330, top: Math.max(142, hands.y - 290), padding: "2px 26px 12px", backgroundColor: "rgba(242, 236, 225, 0.94)", borderLeft: `7px solid ${theme.fighters.a.paper}`, fontFamily: theme.fonts.editorial, fontWeight: 600, fontSize: 76, color: paper.ink }}>
            {PILES[STOPS[stopped]].says}
          </div>
        </>
      )}
      <div style={{ position: "absolute", left: 0, right: 0, top: 138, textAlign: "center", color: paper.ink, opacity: go(t, cut, cut + 0.1) * (1 - go(t, read - 0.1, read + 0.3)) }}>
        <span style={{ display: "inline-block", padding: "2px 30px 14px", backgroundColor: "rgba(242, 236, 225, 0.90)" }}>
          <span style={{ ...big, display: "block", fontSize: 168 }}>{counted}</span>
          <span style={{ fontFamily: theme.fonts.display, fontSize: 32 }}>frames, picked at random</span>
        </span>
      </div>
      {PILES.map(({ id, says }) => (
        <On key={id} at={at(`pile_${id}`)} opacity={piled * (id === "unclear" ? 1 - go(t, sums - 1.4, sums - 1.1) : 1)} style={{ color: paper.ink }}>
          <div style={{ ...big, fontSize: 92, letterSpacing: -2 }}>{total(id)}</div>
          <div style={{ fontFamily: theme.fonts.editorial, fontSize: 36, fontWeight: 600 }}>{says}</div>
        </On>
      ))}
      {wall("early", `Rounds 1 to ${from - 1}`, sums + 1.6)}
      {wall("late", `Rounds ${from} to 12`, sums + 3.3)}
      <div style={{ position: "absolute", left: 0, right: 0, top: 138, textAlign: "center", fontFamily: theme.fonts.display, fontWeight: 600, fontSize: 30, color: paper.ink, opacity: go(t, sums + 4.2, sums + 4.6) }}>
        {scene.tape?.coders}
      </div>
    </>
  );
};

// --- Without it ---------------------------------------------------------------------------------

const WeTookItOut: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const at = useSpot(guardAnchors as Anchors, beat, t);
  const [, high, low] = beat.lines.map((_, i) => lineAt(beat, i));
  const [tear] = soundsIn(scene, beat, "tear");
  const long = beat.end_sec - beat.start_sec;
  const gone = 1 - go(t, long - 1.2, long - 0.9);
  const sure = scene.beats.find((b) => b.beat_id === "we_were_sure");
  const men = [
    { says: "High all night", wins: guard.high_all_night_of_100.a_win, at: high + 2.7 },
    { says: "Low all night", wins: guard.low_all_night_of_100.a_win, at: low + 0.8 },
    { says: "As we counted them", wins: reading.usual_of_100.a_win, at: low + 3.2 },
  ];
  const torn = interpolate(t, [tear + 0.45, tear + 1.5], [0, 1], CLAMP);
  return (
    <>
      {men.map(({ says, wins, at: said }, n) => {
        const spot = at(`man_${n}`);
        return (
          <On key={says} at={spot && { x: spot.x, y: spot.y + 38 }} opacity={gone * go(t, tear + 1.5, tear + 1.9)}>
            <div style={{ opacity: go(t, said, said + 0.3) }}>
              <div style={{ ...big, fontSize: 124, color: ownerColor.a }}>{wins}</div>
              <div style={{ fontFamily: theme.fonts.display, fontSize: 28, color: carbon.ink }}>{nameA} wins, in 100</div>
            </div>
            <div style={{ marginTop: 6, fontFamily: theme.fonts.editorial, fontSize: 38, fontWeight: 600, color: carbon.inkSoft }}>{says}</div>
          </On>
        );
      })}
      {sure && torn < 1 && (
        <Broken crack={1} split={1} torn={torn}>
          <Freeze frame={Math.round((sure.end_sec - sure.start_sec) * fps) - 1}>
            <Theory beat={sure} t={sure.end_sec - sure.start_sec - 1 / fps} />
          </Freeze>
        </Broken>
      )}
    </>
  );
};

const SameHands: Part = ({ beat, t }) => {
  const at = useSpot(guardAnchors as Anchors, beat, t);
  const [, miss] = soundsIn(scene, beat, "punch_miss");
  const long = beat.end_sec - beat.start_sec;
  return (
    <>
      <div style={{ position: "absolute", right: theme.layout.safeX, top: theme.layout.safeY, opacity: go(t, 0.6, 1) }}>
        <RoundStrip round={scare.round + 1} surface="carbon" compact />
      </div>
      <DottedLine from={at("his_eyes")} to={at("shoulder")} color={ownerColor.b} drawn={go(t, miss - 1.5, miss - 0.8)} opacity={1 - go(t, miss - 0.25, miss - 0.08)} />
      <AbsoluteFill style={{ backgroundColor: carbon.bg, opacity: go(t, long - 0.5, long - 0.03) }} />
    </>
  );
};

// ------------------------------------------------------------------------------------------------

const BEATS: Record<string, Part> = {
  answer_three: AnswerThree,
  best_answer: BestAnswer,
  we_were_sure: WeWereSure,
  the_count: TheCount,
  we_took_it_out: WeTookItOut,
  same_hands: SameHands,
};

export const weGotItWrong3dScene = scene;

/** Scene 7 in 3D: the advice that works, the theory behind it, and the tape that said no. */
export const Film3dWeGotItWrong: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
  <FilmPlayer
    scene={voice ? { ...scene, audio_filename: scene.audio_filename.replace(".m4a", `_${voice}.m4a`) } : scene}
    showCaptions={showCaptions}
    codex
    draw={(beat, t) => {
      const Words = BEATS[beat.beat_id];
      return (
        <>
          {/* The theory draws its own clip, because it has to break in two with everything written on it. */}
          {beat.beat_id !== "we_were_sure" && <Clip3d scene={scene} beat={beat} />}
          {Words && <Words beat={beat} t={t} />}
        </>
      );
    }}
  />
);
