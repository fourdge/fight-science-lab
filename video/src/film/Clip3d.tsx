import React from "react";
import { AbsoluteFill, Freeze, OffthreadVideo, staticFile, useVideoConfig } from "remotion";
import type { Film3dScene, FilmBeat } from "../types";
import { go } from "./timing";

/** Where points of a shot fall in the picture, 0 to 1 across and down, by frame of the scene. Made by film3d/film.py. */
export type Anchors = Record<string, Record<string, number[]>>;

/** The shot a beat belongs to. A shot can run through several beats without a cut. */
export const shotOf = (scene: Film3dScene, beat: FilmBeat) =>
  scene.beats
    .filter((b) => scene.shots.includes(b.beat_id) && b.start_sec <= beat.start_sec)
    .reduce((last, b) => (b.start_sec > last.start_sec ? b : last));

/** A 3D shot, already filmed, picked up at the right moment for this beat. */
export const Clip3d: React.FC<{ scene: Film3dScene; beat: FilmBeat; style?: React.CSSProperties }> = ({
  scene,
  beat,
  style,
}) => {
  const { fps } = useVideoConfig();
  const shot = shotOf(scene, beat);
  return (
    <AbsoluteFill style={style}>
      <OffthreadVideo
        muted
        src={staticFile(`clips/${scene.scene_id}_${shot.beat_id}.mp4`)}
        trimBefore={Math.round((beat.start_sec - shot.start_sec) * fps)}
        style={{ width: "100%", height: "100%" }}
      />
    </AbsoluteFill>
  );
};

/** The last picture of the shot before, fading over the start of this one. For a cut that skips some time. */
export const Dissolve: React.FC<{ scene: Film3dScene; beat: FilmBeat; t: number; seconds?: number }> = ({ scene, beat, t, seconds = 0.45 }) => {
  const { fps } = useVideoConfig();
  const before = shotOf(scene, scene.beats[scene.beats.indexOf(beat) - 1]);
  if (t >= seconds) return null;
  return (
    <AbsoluteFill style={{ opacity: 1 - go(t, 0, seconds) }}>
      <Freeze frame={0}>
        <OffthreadVideo
          muted
          src={staticFile(`clips/${scene.scene_id}_${before.beat_id}.mp4`)}
          trimBefore={Math.round((beat.start_sec - before.start_sec) * fps) - 1}
          style={{ width: "100%", height: "100%" }}
        />
      </Freeze>
    </AbsoluteFill>
  );
};

/** A point in the picture, in pixels, or null while the shot has not marked it. */
export const anchorAt = (anchors: Anchors, name: string, sceneSeconds: number, fps: number) => {
  const spot = anchors[String(Math.round(sceneSeconds * fps))]?.[name];
  return spot ? { x: spot[0] * 1920, y: spot[1] * 1080 } : null;
};
