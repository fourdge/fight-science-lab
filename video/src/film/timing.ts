import { interpolate } from "remotion";
import type { FilmBeat, Film3dScene } from "../types";

export const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const smooth = (k: number) => k * k * (3 - 2 * k);
/** 0 before `from`, 1 after `to`, eased in between. */
export const go = (t: number, from: number, to: number) => smooth(interpolate(t, [from, to], [0, 1], CLAMP));

/** When a spoken line starts, so pictures follow the words if the YAML timing changes. */
export const lineAt = (beat: FilmBeat, index: number) => beat.lines[index].at - beat.start_sec;

/** Seconds into a beat of one kind of sound, so a blow is seen when it is heard. */
export const soundsIn = (scene: Film3dScene, beat: FilmBeat, sound: string) =>
  scene.sounds
    .filter((s) => s.sound === sound && s.at >= beat.start_sec && s.at < beat.end_sec)
    .map((s) => s.at - beat.start_sec);
