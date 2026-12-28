import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import feetAnchors from "../data/anchors/the_mirror_first_bell.json";
import scaleAnchors from "../data/anchors/the_mirror_southpaw_records.json";
import { find3dScene, ownerColorPaper } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { DottedLine } from "../film/DottedLine";
import { FilmPlayer } from "../film/FilmPlayer";
import { RoundStrip } from "../film/Overlays";
import { RealFightPanel } from "../film/RealFightPanel";
import { SketchLabel } from "../film/SketchLabel";
import { go, lineAt, soundsIn } from "../film/timing";
import { surfaceFor, theme } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("the_mirror");
const paper = theme.surfaces.paper;
const carbon = theme.surfaces.carbon;

type Part = React.FC<{ beat: FilmBeat; t: number }>;

const useSpot = (anchors: Anchors, beat: FilmBeat, t: number) => {
  const { fps } = useVideoConfig();
  return (name: string) => anchorAt(anchors, name, beat.start_sec + t, fps);
};

// --- One take, from the lights to the floor -----------------------------------------------------

const FirstBell: Part = ({ t }) => <AbsoluteFill style={{ backgroundColor: paper.bg, opacity: 1 - go(t, 0, 0.6) }} />;

const TheMirror: Part = ({ beat, t }) => {
  const at = useSpot(feetAnchors as Anchors, beat, t);
  const [usual, other, same] = [0, 1, 2].map((i) => lineAt(beat, i));
  const shown = (from: number, to: number) => go(t, from, from + 0.4) * (1 - go(t, to, to + 0.4));
  return (
    <>
      <SketchLabel at={at("front_b")} offset={[-210, -170]} text="left foot in front" color={ownerColorPaper.b} size={44} opacity={shown(usual + 1.7, other - 0.1)} />
      <SketchLabel at={at("front_a")} offset={[210, -170]} text="right foot in front" color={ownerColorPaper.a} size={44} opacity={shown(other + 1.4, same - 0.2)} />
      <SketchLabel at={at("patch")} offset={[0, 215]} text="the patch they both want" color={paper.ink} size={44} opacity={shown(same + 1.5, same + 3.3)} />
    </>
  );
};

const ThePrize: Part = ({ beat, t }) => {
  const at = useSpot(feetAnchors as Anchors, beat, t);
  const [landsA, landsB] = soundsIn(scene, beat, "punch_head");
  const [outA, outB] = soundsIn(scene, beat, "step_heavy");
  const road = (who: "a" | "b", lands: number, ahead: number, takes: number) => (
    <DottedLine
      from={at(`road_from_${who}`)}
      to={at(`road_to_${who}`)}
      color={ownerColorPaper[who]}
      drawn={go(t, lands - ahead, lands - ahead + takes)}
      opacity={1 - go(t, lands - 0.16, lands - 0.04)}
    />
  );
  const foot = (from: number) => go(t, from, from + 0.3) * (1 - go(t, from + 1.0, from + 1.3));
  return (
    <>
      {road("a", landsA, 1.4, 0.85)}
      {t > outB && road("b", landsB, 0.8, 0.5)}
      <SketchLabel at={at("patch")} offset={[0, 215]} text="outside his foot" color={ownerColorPaper.a} size={44} opacity={foot(outA + 0.1)} />
      {/* Beside the patch, not under it: the camera is already on its way up, and the captions are down there. */}
      <SketchLabel at={at("patch")} offset={[-290, 100]} text="and now his" color={ownerColorPaper.b} size={44} opacity={go(t, outB - 0.05, outB + 0.1) * (1 - go(t, outB + 0.55, outB + 0.72))} />
    </>
  );
};

// --- For real -----------------------------------------------------------------------------------

const MetBefore: Part = ({ beat, t }) =>
  scene.real_fight && (
    <RealFightPanel
      real={scene.real_fight}
      surface="paper"
      date={go(t, lineAt(beat, 0) + 1.9, lineAt(beat, 0) + 2.4)}
      quote={go(t, lineAt(beat, 1) + 0.6, lineAt(beat, 1) + 1.2)} // it is about the first two rounds
      result={go(t, lineAt(beat, 2) + 1.2, lineAt(beat, 2) + 1.8)}
      movedOn={go(t, lineAt(beat, 2), lineAt(beat, 2) + 0.5)}
    />
  );

const SouthpawRecords: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const at = useSpot(scaleAnchors as Anchors, beat, t);
  const { study } = scene;
  if (!study) return null;
  const [compared, pick, toss] = [1, 2, 3].map((i) => lineAt(beat, i));
  const [left, right] = (scaleAnchors as Anchors)[String(Math.round((beat.start_sec + t) * fps))]?.count ?? [0, 0];
  const southpaws = study.southpaws ?? 0;
  const total = go(t, compared + 0.9, compared + 1.4) * (1 - go(t, pick - 0.9, pick - 0.4));
  const groups = go(t, compared + 2.0, compared + 2.5) * (1 - go(t, pick - 0.6, pick - 0.2));
  const weighed = go(t, pick + 0.5, pick + 0.9);
  const half = 50;
  const side = (pan: string, count: number, name: string, color: string) => {
    const x = at(pan)?.x;
    return x === undefined ? null : (
      <div style={{ position: "absolute", left: x, top: 140, transform: "translateX(-50%)", textAlign: "center", opacity: weighed, color }}>
        <div style={{ fontFamily: theme.fonts.editorial, fontSize: 150, fontWeight: 500, letterSpacing: -4, lineHeight: 1, fontVariantNumeric: "tabular-nums lining-nums" }}>{count}</div>
        <div style={{ marginTop: 4, fontFamily: theme.fonts.display, fontSize: 34, color: paper.ink, whiteSpace: "nowrap" }}>{name}</div>
      </div>
    );
  };
  return (
    <>
      <div style={{ position: "absolute", width: "100%", top: 164, textAlign: "center", opacity: total, color: paper.ink }}>
        <div style={{ fontFamily: theme.fonts.editorial, fontSize: 168, fontWeight: 500, letterSpacing: -5, lineHeight: 1 }}>{study.boxers.toLocaleString("en-US")}</div>
        <div style={{ marginTop: 8, fontFamily: theme.fonts.display, fontSize: 38 }}>{study.who}</div>
      </div>
      <SketchLabel at={at("southpaws")} text={`${southpaws.toLocaleString("en-US")} southpaws`} color={paper.ink} size={44} opacity={groups} />
      <SketchLabel at={at("usual")} text={`${(study.boxers - southpaws).toLocaleString("en-US")} the usual way`} color={paper.ink} size={44} opacity={groups} />
      {side("left_pan", left, "the southpaw", paper.ink)}
      {side("right_pan", right, "the other man", paper.inkSoft)}
      <div style={{ position: "absolute", width: "100%", top: 176, textAlign: "center", fontFamily: theme.fonts.display, fontSize: 36, lineHeight: 1.3, color: paper.ink, opacity: weighed }}>
        Who has the better record,
        <br />
        in 100 pairs?
        <div style={{ marginTop: 10, fontFamily: theme.fonts.editorial, fontStyle: "italic", fontWeight: 600, fontSize: 40, opacity: go(t, toss + 0.4, toss + 0.9) }}>
          A coin toss is {half}.
        </div>
      </div>
    </>
  );
};

// --- Back to round one --------------------------------------------------------------------------

const ReadingHim: Part = ({ beat, t }) => {
  const long = beat.end_sec - beat.start_sec;
  return <AbsoluteFill style={{ backgroundColor: carbon.bg, opacity: 1 - go(t, 0, 0.4) + go(t, long - 0.5, long - 0.03) }} />;
};

// ------------------------------------------------------------------------------------------------

const BEATS: Record<string, Part> = {
  first_bell: FirstBell,
  the_mirror: TheMirror,
  the_prize: ThePrize,
  met_before: MetBefore,
  southpaw_records: SouthpawRecords,
  reading_him: ReadingHim,
};
const IN_RING = ["first_bell", "the_mirror", "the_prize", "reading_him"];

export const theMirror3dScene = scene;

/** Scene 3 in 3D: down from the lights to the patch of floor both men want, and how little it usually decides. */
export const Film3dTheMirror: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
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
          {IN_RING.includes(beat.beat_id) && (
            <div style={{ position: "absolute", right: theme.layout.safeX, top: theme.layout.safeY }}>
              <RoundStrip round={1} surface={surfaceFor(beat.shows)} compact />
            </div>
          )}
        </>
      );
    }}
  />
);
