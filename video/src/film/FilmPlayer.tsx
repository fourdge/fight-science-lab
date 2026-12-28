import React from "react";
import { Audio } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import assetManifestRaw from "../data/assetManifest.json";
import { isOnRecord, surfaceFor, theme } from "../theme";
import type { AssetManifest, FilmBeat, Film3dScene } from "../types";
import { FolioFrame, HonestyTag, OnRecord, Subtitle } from "./Overlays";

const assets = assetManifestRaw as AssetManifest;

type DrawBeat = (beat: FilmBeat, t: number) => React.ReactNode;

const Beat: React.FC<{ beat: FilmBeat; captions: boolean; codex: boolean; draw: DrawBeat; above?: DrawBeat }> = ({
  beat,
  captions,
  codex,
  draw,
  above,
}) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps;
  const surface = codex ? surfaceFor(beat.shows) : "carbon";
  const onRecord = isOnRecord(beat.shows);
  return (
    <AbsoluteFill>
      {draw(beat, t)}
      {onRecord && <OnRecord />}
      {codex && <FolioFrame surface={surface} onRecord={onRecord} />}
      {above?.(beat, t)}
      <HonestyTag shows={beat.shows} source={beat.source} note={beat.note} surface={surface} />
      {captions && <Subtitle lines={beat.lines} t={t + beat.start_sec} until={beat.end_sec} surface={surface} onRecord={onRecord} />}
    </AbsoluteFill>
  );
};

export type FilmProps = { readonly showCaptions: boolean };

/** Plays one film scene: its soundtrack, each beat's picture, the honesty label and captions. */
export const FilmPlayer: React.FC<
  FilmProps & {
    scene: Film3dScene;
    draw: DrawBeat;
    /** Drawn over the real-fight band, such as a clock in the top corner. */
    above?: DrawBeat;
    codex?: boolean;
  }
> = ({
  scene,
  draw,
  above,
  showCaptions,
  codex = true,
}) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: codex ? theme.surfaces.carbon.bg : theme.colors.obsidianSlate }}>
      {assets.audio.includes(scene.audio_filename) && (
        <Audio src={staticFile(`audio/${scene.audio_filename}`)} />
      )}
      {scene.beats.map((beat) => (
        <Sequence
          key={beat.beat_id}
          name={beat.beat_id}
          from={Math.round(beat.start_sec * fps)}
          durationInFrames={Math.round((beat.end_sec - beat.start_sec) * fps)}
        >
          <Beat beat={beat} captions={showCaptions} codex={codex} draw={draw} above={above} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
