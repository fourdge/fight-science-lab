import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import doorsAnchors from "../data/anchors/sixty_seconds_two_doors.json";
import callAnchors from "../data/anchors/sixty_seconds_your_call.json";
import { find3dScene, nameB, ownerColor, story } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { DottedLine } from "../film/DottedLine";
import { FilmPlayer } from "../film/FilmPlayer";
import { RealFightPanel } from "../film/RealFightPanel";
import { RoundClock } from "../film/RoundClock";
import { go, lineAt, soundsIn } from "../film/timing";
import { isOnRecord, surfaceFor, theme, type Surface } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("sixty_seconds");
const paper = theme.surfaces.paper;
const carbon = theme.surfaces.carbon;
/** The two bells are a real minute apart. */
const [BELL, NEXT_BELL] = scene.sounds.filter((s) => s.sound === "bell").map((s) => s.at);

type Part = React.FC<{ beat: FilmBeat; t: number }>;

/** In the order they stand on the canvas: film3d/shots/sixty_seconds.py. */
const ANSWERS = ["Keep holding", "Fight back", "Both hands up"] as const;

/** Words over one of the three pairs of small men. */
const Over: React.FC<{
  anchors: Anchors;
  n: number;
  at: number;
  opacity: number;
  surface: Surface;
  children: React.ReactNode;
}> = ({ anchors, n, at, opacity, surface, children }) => {
  const { fps } = useVideoConfig();
  const spot = anchorAt(anchors, `piece_${n}`, at, fps);
  if (!spot || opacity < 0.01) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: Math.min(1700, Math.max(220, spot.x)),
        top: spot.y,
        transform: "translate(-50%, -100%)",
        padding: "4px 18px 8px",
        textAlign: "center",
        whiteSpace: "nowrap",
        backgroundColor: surface === "paper" ? "rgba(242, 236, 225, 0.90)" : "rgba(17, 19, 21, 0.82)",
        color: surface === "paper" ? paper.ink : carbon.ink,
        opacity,
      }}
    >
      {children}
    </div>
  );
};

const Choice: React.FC<{ n: number; color?: string }> = ({ n, color }) => (
  <div style={{ fontFamily: theme.fonts.editorial, fontSize: 40, fontWeight: 600, lineHeight: 1.15 }}>
    <span style={{ fontFamily: theme.fonts.mono, fontWeight: 700, marginRight: 14, color }}>{n + 1}</span>
    {ANSWERS[n]}
  </div>
);

// --- 1981 ---------------------------------------------------------------------------------------

const OneMinute: Part = ({ beat, t }) =>
  scene.real_fight && (
    <RealFightPanel
      real={scene.real_fight}
      surface="paper"
      // His corner pad fills the picture at the cut, and has to sweep clear before the page can come in.
      page={go(t, 0.3, 0.8)}
      date={go(t, lineAt(beat, 0) + 1.4, lineAt(beat, 0) + 1.9)}
      result={go(t, lineAt(beat, 1) + 0.8, lineAt(beat, 1) + 1.4)}
    />
  );

// --- The three answers --------------------------------------------------------------------------

const YourCall: Part = ({ beat, t }) => (
  <>
    {ANSWERS.map((_, n) => (
      <Over key={n} anchors={callAnchors as Anchors} n={n} at={beat.start_sec + t} surface="paper" opacity={go(t, lineAt(beat, n + 1) + 0.5, lineAt(beat, n + 1) + 0.9)}>
        <Choice n={n} />
      </Over>
    ))}
  </>
);

const PickOne: Part = ({ beat, t }) => {
  const [warned] = soundsIn(scene, beat, "clapper");
  const closing = 1 - go(t, warned + 0.6, warned + 1.4);
  return (
    <>
      {ANSWERS.map((_, n) => (
        <Over key={n} anchors={callAnchors as Anchors} n={n} at={beat.start_sec + t} surface="paper" opacity={closing}>
          <Choice n={n} />
        </Over>
      ))}
      <div
        style={{
          position: "absolute",
          right: theme.layout.safeX,
          top: theme.layout.safeY + 124,
          fontFamily: theme.fonts.editorial,
          fontStyle: "italic",
          fontWeight: 600,
          fontSize: 52,
          color: paper.ink,
          opacity: go(t, lineAt(beat, 0) + 0.3, lineAt(beat, 0) + 0.7),
        }}
      >
        1, 2 or 3?
      </div>
    </>
  );
};

const TwoDoors: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const { hold, fight_back } = story.corner.plans;
  const wins = [hold.of_100.b_win, fight_back.of_100.b_win];
  const [holds, fights, road, last] = beat.lines.map((_, i) => lineAt(beat, i));
  const said = [holds + 1.9, fights + 1.5];
  const [hit] = soundsIn(scene, beat, "punch_head");
  const gone = 1 - go(t, last - 0.1, last + 0.35);
  const at = (name: string) => anchorAt(doorsAnchors as Anchors, name, beat.start_sec + t, fps);
  return (
    <>
      {wins.map((count, n) => (
        <React.Fragment key={n}>
          <Over anchors={doorsAnchors as Anchors} n={n} at={beat.start_sec + t} surface="carbon" opacity={go(t, [holds, fights][n] - 0.1, [holds, fights][n] + 0.3) * gone}>
            <div style={{ fontFamily: theme.fonts.display, fontSize: 30, color: carbon.inkSoft }}>{ANSWERS[n]}</div>
            <div style={{ opacity: go(t, said[n], said[n] + 0.25), color: ownerColor.b, fontFamily: theme.fonts.editorial, fontSize: 132, fontWeight: 500, letterSpacing: -4, lineHeight: 0.95, fontVariantNumeric: "tabular-nums lining-nums" }}>
              {count}
            </div>
            <div style={{ opacity: go(t, said[n], said[n] + 0.25), fontFamily: theme.fonts.display, fontSize: 28 }}>{nameB} wins, in 100</div>
          </Over>
          <DottedLine
            from={at(`road_from_${n}`)}
            to={at(`road_to_${n}`)}
            color={ownerColor.a}
            drawn={go(t, road + 0.35, road + 0.95)}
            opacity={(1 - go(t, hit - 0.12, hit)) * gone}
          />
        </React.Fragment>
      ))}
      <Over anchors={doorsAnchors as Anchors} n={2} at={beat.start_sec + t} surface="carbon" opacity={go(t, last, last + 0.3) * (1 - go(t, last + 1.0, last + 1.3))}>
        <Choice n={2} color={ownerColor.b} />
      </Over>
    </>
  );
};

// ------------------------------------------------------------------------------------------------

const BEATS: Record<string, Part> = {
  one_minute: OneMinute,
  your_call: YourCall,
  pick_one: PickOne,
  two_doors: TwoDoors,
};

export const sixtySeconds3dScene = scene;

/** Scene 6 in 3D: a real minute on a stool, once round, and the viewer has to say what to tell him. */
export const Film3dSixtySeconds: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
  <FilmPlayer
    scene={voice ? { ...scene, audio_filename: scene.audio_filename.replace(".m4a", `_${voice}.m4a`) } : scene}
    showCaptions={showCaptions}
    codex
    draw={(beat, t) => {
      const Words = BEATS[beat.beat_id];
      return (
        <>
          <Clip3d scene={scene} beat={beat} />
          {beat.start_sec === 0 && <AbsoluteFill style={{ backgroundColor: paper.bg, opacity: 1 - go(t, 0, 0.4) }} />}
          {Words && <Words beat={beat} t={t} />}
        </>
      );
    }}
    above={(beat, t) => {
      const now = beat.start_sec + t;
      const onRecord = isOnRecord(beat.shows);
      return (
        <AbsoluteFill style={{ opacity: 1 - go(now, NEXT_BELL + 0.9, NEXT_BELL + 1.3) }}>
          <RoundClock left={60 - (now - BELL)} surface={onRecord ? "carbon" : surfaceFor(beat.shows)} top={onRecord ? 13 : undefined} />
        </AbsoluteFill>
      );
    }}
  />
);
