import React from "react";
import { Audio } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile, useVideoConfig } from "remotion";
import assetManifestRaw from "../data/assetManifest.json";
import simulationRaw from "../data/simulation.json";
import storyboardRaw from "../data/storyboard.json";
import { CognitiveVectorOverlay } from "../components/CognitiveVectorOverlay";
import { DocumentaryCaptions } from "../components/DocumentaryCaptions";
import { EvidenceBadge } from "../components/EvidenceBadge";
import { SensitivityPreview } from "../components/SensitivityPreview";
import {
  StoryboardFrame,
  type KenBurnsDirection,
} from "../components/StoryboardFrame";
import { WinProbabilityCurve } from "../components/WinProbabilityCurve";
import { theme } from "../theme";
import type {
  AssetManifest,
  DocumentaryScene,
  SimulationData,
  StoryboardBeat,
  StoryboardData,
} from "../types";

const simulation = simulationRaw as SimulationData;
const storyboard = storyboardRaw as StoryboardData;
const assetManifest = assetManifestRaw as AssetManifest;

export type PilotCompositionProps = {
  readonly showTelemetryGrid: boolean;
  readonly showCaptions: boolean;
  readonly sceneFilter?: "all" | "scene_01" | "scene_02";
};

const KEN_BURNS_CYCLE: KenBurnsDirection[] = ["in", "pan-right", "out", "pan-left"];

const renderBeatOverlay = (beat: StoryboardBeat, durationInFrames: number) => {
  switch (beat.overlay_component) {
    case "win_probability_curve":
      return (
        <WinProbabilityCurve
          simulation={simulation}
          highlightCrossover={beat.beat_id === "s01_b04_crossover_thesis"}
          durationInFrames={durationInFrames}
        />
      );
    case "cognitive_vector_overlay":
      return (
        <CognitiveVectorOverlay
          simulation={simulation}
          mode={
            beat.fallback_schematic_id === "philly_shell_geometry"
              ? "philly_shell_filter"
              : "hicks_overload"
          }
        />
      );
    case "sensitivity_preview":
      return <SensitivityPreview simulation={simulation} />;
    case "none":
    default:
      return null;
  }
};

export const PilotScenes1And2: React.FC<PilotCompositionProps> = ({
  showTelemetryGrid,
  showCaptions,
  sceneFilter = "all",
}) => {
  const { fps } = useVideoConfig();

  const pilotScenes: DocumentaryScene[] = storyboard.scenes.filter((scene) => {
    if (!storyboard.pilot_scene_ids.includes(scene.scene_id)) {
      return false;
    }
    if (sceneFilter !== "all") {
      return scene.scene_id === sceneFilter;
    }
    return true;
  });

  const sceneOffsetSec =
    sceneFilter !== "all" && pilotScenes[0]?.start_sec != null
      ? pilotScenes[0].start_sec
      : 0;

  const hasNarrationAudio =
    sceneFilter === "all" &&
    assetManifest.audio.includes(storyboard.narration_audio_filename);

  let beatCounter = 0;

  return (
    <AbsoluteFill style={{ backgroundColor: theme.colors.obsidianSlate }}>
      {hasNarrationAudio && (
        <Audio src={staticFile(`audio/${storyboard.narration_audio_filename}`)} />
      )}

      {pilotScenes.map((scene) =>
        scene.beats.map((beat) => {
          const fromFrame = Math.round((beat.start_sec - sceneOffsetSec) * fps);
          const durationFrames = Math.max(
            1,
            Math.round((beat.end_sec - beat.start_sec) * fps)
          );
          const kbDir = KEN_BURNS_CYCLE[beatCounter % KEN_BURNS_CYCLE.length];
          beatCounter += 1;

          return (
            <Sequence
              key={beat.beat_id}
              name={`${scene.scene_id} · ${beat.beat_id}`}
              from={fromFrame}
              durationInFrames={durationFrames}
            >
              <StoryboardFrame
                assetFilename={beat.asset_filename}
                fallbackSchematicId={beat.fallback_schematic_id}
                durationInFrames={durationFrames}
                kenBurns={kbDir}
                simulation={simulation}
                sceneLabel={`SCENE 0${scene.scene_number} // ${scene.title}`}
                showTelemetryGrid={showTelemetryGrid}
                hasDataOverlay={beat.overlay_component !== "none"}
              >
                {renderBeatOverlay(beat, durationFrames)}
                <EvidenceBadge badge={beat.evidence_badge} />
                {showCaptions && (
                  <DocumentaryCaptions
                    narration={beat.narration}
                    beatLabel={beat.beat_id.replace(/_/g, " ")}
                    durationInFrames={durationFrames}
                  />
                )}
              </StoryboardFrame>
            </Sequence>
          );
        })
      )}
    </AbsoluteFill>
  );
};
