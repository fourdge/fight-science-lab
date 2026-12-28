import React from "react";
import { AbsoluteFill, interpolate, OffthreadVideo, staticFile, useVideoConfig } from "remotion";
import punchAnchors from "../data/anchors/the_scare_the_punch.json";
import { find3dScene, nameA, nameB, story } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { FilmPlayer } from "../film/FilmPlayer";
import { HundredFights } from "../film/HundredFights";
import { RoundStrip, Vignette } from "../film/Overlays";
import { RealFightPanel } from "../film/RealFightPanel";
import { SketchLabel } from "../film/SketchLabel";
import { SurvivalCount } from "../film/SurvivalCount";
import { CLAMP, go, lineAt, soundsIn } from "../film/timing";
import { surfaceFor, theme } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("the_scare");
const anchors = punchAnchors as Anchors;
const RED = theme.fighters.a.paper;
const BLUE = theme.fighters.b.paper;
/** Seconds into the first shot: the punch has landed and the camera is going round it. */
const PUNCH_AT = 6.9;

/** A name on the canvas, near its man and always above the captions. */
const onFloor = (at: { x: number; y: number } | null) => at && { x: at.x, y: Math.min(at.y - 120, 860) };

// --- The punch, and the same punch from above: one take, two beats ---------------------------

const ThePunch: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  // Gone before the camera is so close that a name would slide up under the label in the corner.
  const named = go(t, 0.3, 0.6) * (1 - go(t, 2.4, 2.8));
  const at = (name: string) => {
    const spot = anchorAt(anchors, name, beat.start_sec + t, fps);
    return spot && { x: spot.x, y: Math.max(spot.y, 134) };
  };
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <SketchLabel at={at("head_a")} text={nameA} color={RED} opacity={named} />
      <SketchLabel at={at("head_b")} text={nameB} color={BLUE} opacity={named} />
    </>
  );
};

const TheLane: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const at = (name: string) => anchorAt(anchors, name, beat.start_sec + t, fps);
  const again = soundsIn(scene, beat, "punch_head")[0];
  const settled = soundsIn(scene, beat, "rewind")[0] + 1.1;
  const named = go(t, settled, settled + 0.4) * (1 - go(t, again - 0.4, again - 0.1));
  const foot = go(t, lineAt(beat, 1) + 0.3, lineAt(beat, 1) + 0.7) * (1 - go(t, lineAt(beat, 2), lineAt(beat, 2) + 0.4));
  const drawn = go(t, lineAt(beat, 2) + 0.5, lineAt(beat, 2) + 1.5);
  const from = at("lane_from");
  const to = at("lane_to");
  const lane = 1 - go(t, again - 0.2, again - 0.05);
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      {from && to && drawn > 0.01 && lane > 0.01 && (
        <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{ position: "absolute", mixBlendMode: "multiply", opacity: 0.78 * lane }}>
          <LaneStroke from={from} to={to} drawn={drawn} />
        </svg>
      )}
      <SketchLabel at={onFloor(at("name_a"))} text={nameA} color={RED} opacity={named} />
      <SketchLabel at={onFloor(at("name_b"))} text={nameB} color={BLUE} opacity={named} />
      <SketchLabel at={at("front_foot")} offset={[-150, -150]} text="front foot" color={BLUE} opacity={foot} />
      <SketchLabel
        at={at("outside_foot")}
        offset={[190, -170]}
        text="steps outside it"
        color={RED}
        opacity={foot * go(t, lineAt(beat, 1) + 1.1, lineAt(beat, 1) + 1.5)}
      />
    </>
  );
};

/** One loaded brush pulled from the glove to the chin. */
const LaneStroke: React.FC<{ from: { x: number; y: number }; to: { x: number; y: number }; drawn: number }> = ({ from, to, drawn }) => {
  const angle = (Math.atan2(to.y - from.y, to.x - from.x) * 180) / Math.PI;
  const long = Math.hypot(to.x - from.x, to.y - from.y);
  const bristles = [-17, -11, -6, 0, 5, 11, 17];
  return (
    <g transform={`translate(${from.x} ${from.y}) rotate(${angle})`}>
      {bristles.map((y, i) => {
        const start = 4 + ((i * 37) % 19);
        const end = Math.max(start, (long - ((i * 53) % 23)) * drawn);
        return (
          <path
            key={y}
            d={`M ${start} ${y * 0.8} Q ${(start + end) / 2} ${y * 1.15 + ((i % 3) - 1) * 2} ${end} ${y}`}
            stroke={RED}
            strokeOpacity={0.62 + ((i * 29) % 30) / 100}
            strokeWidth={7 + (i % 3) * 1.6}
            strokeLinecap="round"
            fill="none"
          />
        );
      })}
    </g>
  );
};

// --- The hold --------------------------------------------------------------------------------

const TheHold: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const grab = soundsIn(scene, beat, "clinch")[0];
  const dazed = 1 - go(t, grab - 0.5, grab + 0.7);
  const phase = (((t - 0.2) % 0.82) + 0.82) % 0.82 / 0.82;
  const thump = t > 0.2 ? Math.exp(-7 * phase) : 0;
  const drift = 20 * dazed * Math.sin(t * 2.4);
  return (
    <>
      <Clip3d scene={scene} beat={beat} style={{ transform: `scale(${1.02 + 0.008 * thump})` }} />
      {dazed > 0.02 && (
        <Clip3d
          scene={scene}
          beat={beat}
          style={{ transform: `translate(${drift}px, ${-5 * dazed}px) scale(1.035)`, mixBlendMode: "screen", opacity: 0.42 * dazed }}
        />
      )}
      <Vignette surface="carbon" alarm={(0.3 + 0.7 * thump) * (0.35 + 0.65 * dazed)} />
      <SurvivalCount shown={go(t, lineAt(beat, 2), lineAt(beat, 2) + 0.55)} />
    </>
  );
};

// --- For real, and the count ------------------------------------------------------------------

const ItHappened: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => (
  <>
    {/* Lowered so that the black "real fight" bar never crops a head. */}
    <Clip3d scene={scene} beat={beat} style={{ transform: "translateY(60px)" }} />
    {scene.real_fight && (
      <RealFightPanel
        real={scene.real_fight}
        surface="paper"
        date={go(t, lineAt(beat, 1), lineAt(beat, 1) + 0.5)}
        result={go(t, lineAt(beat, 2) + 0.9, lineAt(beat, 2) + 1.5)}
      />
    )}
  </>
);

/** The exact chart, on a sheet the camera flies down to and then studies row by row. It is flat whenever a number lands. */
/** The punch the numbers are about, still landing behind them: slow, faint, and only where the chart is empty. */
const StillLanding: React.FC<{ opacity: number }> = ({ opacity }) => (
  <AbsoluteFill
    style={{
      opacity,
      mixBlendMode: "screen",
      maskImage: "radial-gradient(ellipse 32% 46% at 80% 74%, black 25%, transparent 100%)",
    }}
  >
    <OffthreadVideo
      muted
      src={staticFile(`clips/${scene.scene_id}_the_punch.mp4`)}
      trimBefore={Math.round(PUNCH_AT * scene.fps)}
      playbackRate={0.3}
      style={{ width: "100%", height: "100%", transform: "translate(22%, 12%) scale(1.05)", filter: "invert(1) grayscale(1) contrast(1.5) brightness(0.8)" }}
    />
  </AbsoluteFill>
);

const TheCost: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const skip = 0.5; // the chart's own page wipe, not needed here
  const [without, land, difference, bell] = [0, 1, 2, 3].map((i) => lineAt(beat, i));
  const away = 1 - go(t, 0, 2.3);
  const jolt = t > land + 0.1 ? Math.exp(-6 * (t - land - 0.1)) : 0;
  const near = interpolate(t, [2.3, land, land + 0.6, bell - 0.4, bell + 0.6, bell + 6], [1, 1.01, 1.03, 1.035, 1.0, 1.02], CLAMP);
  return (
    <AbsoluteFill style={{ backgroundColor: theme.surfaces.carbon.bg, perspective: 1500, overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transformOrigin: "42% 22%",
          transform: [
            `translate3d(${-260 * away}px, ${220 * away}px, ${-900 * away}px)`,
            `rotateX(${46 * away}deg) rotateY(${-22 * away}deg) rotateZ(${-9 * away}deg)`,
            `scale(${near + 0.012 * jolt})`,
          ].join(" "),
          opacity: go(t, 0, 0.5),
        }}
      >
        <HundredFights
          t={t + skip}
          scare={story.scare}
          nameA={nameA}
          nameB={nameB}
          timing={{
            key: 2.1 + skip,
            usual: without + 2.2 + skip,
            punch: land + skip,
            stoppages: difference + 0.2 + skip,
            cards: difference + 2 + skip,
            lasts: bell + 0.4 + skip,
          }}
        />
        <StillLanding opacity={0.2 * go(t, 2.4, 4) * (1 - go(t, bell - 0.6, bell + 0.3))} />
        {/* The sheet's drafting grid, seen only while the camera is flying over it. */}
        <div
          style={{
            position: "absolute",
            inset: "-90% -70%",
            opacity: 0.9 * Math.min(1, 2 * away),
            backgroundImage: ["90deg", "0deg"]
              .map((way) => `repeating-linear-gradient(${way}, ${theme.surfaces.carbon.hairline} 0 2px, transparent 2px 80px)`)
              .join(","),
          }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// --- The bell ---------------------------------------------------------------------------------

const TheBell: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const long = beat.end_sec - beat.start_sec;
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <div
        style={{
          // On the empty canvas between the two men, once the far man has walked clear of it.
          position: "absolute",
          top: 694,
          left: 812,
          opacity: go(t, 1.2, 1.7),
        }}
      >
        <div style={{ padding: "18px 26px 14px", backgroundColor: theme.surfaces.paper.panel, textAlign: "center" }}>
          <RoundStrip round={story.scare.round} large surface="paper" />
          <div style={{ marginTop: 14, fontFamily: theme.fonts.mono, fontSize: 24, letterSpacing: 2.2, color: theme.surfaces.paper.inkSoft }}>
            ROUND {String(story.scare.round).padStart(2, "0")} COMPLETE · {12 - story.scare.round} ROUNDS REMAINING
          </div>
        </div>
      </div>
      <AbsoluteFill style={{ backgroundColor: theme.surfaces.paper.bg, opacity: go(t, long - 0.8, long - 0.05) }} />
    </>
  );
};

// ----------------------------------------------------------------------------------------------

const BEATS: Record<string, React.FC<{ beat: FilmBeat; t: number }>> = {
  the_punch: ThePunch,
  the_lane: TheLane,
  the_hold: TheHold,
  it_happened: ItHappened,
  the_cost: TheCost,
  the_bell: TheBell,
};
const IN_RING = ["the_punch", "the_lane", "the_hold"];

export const theScare3dScene = scene;

/** Scene 5 in 3D: one clean left hand, seen from all round it, and what it costs. `voice` picks the soundtrack. */
export const Film3dTheScare: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
  <FilmPlayer
    scene={voice ? { ...scene, audio_filename: scene.audio_filename.replace(".m4a", `_${voice}.m4a`) } : scene}
    showCaptions={showCaptions}
    codex
    draw={(beat, t) => {
      const Draw = BEATS[beat.beat_id];
      return (
        <>
          {Draw && <Draw beat={beat} t={t} />}
          {IN_RING.includes(beat.beat_id) && (
            <div style={{ position: "absolute", right: theme.layout.safeX, top: theme.layout.safeY }}>
              <RoundStrip round={story.scare.round} surface={surfaceFor(beat.shows)} compact />
            </div>
          )}
        </>
      );
    }}
  />
);
