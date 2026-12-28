import React from "react";
import { Video } from "@remotion/media";
import {
  AbsoluteFill,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import assetManifestRaw from "../data/assetManifest.json";
import { theme } from "../theme";
import type {
  AssetManifest,
  FallbackSchematicId,
  SimulationData,
} from "../types";
import { SchematicPlate } from "./SchematicPlates";

const assetManifest = assetManifestRaw as AssetManifest;

export type KenBurnsDirection = "in" | "out" | "pan-left" | "pan-right";

type StoryboardFrameProps = {
  assetFilename: string;
  fallbackSchematicId: FallbackSchematicId;
  durationInFrames: number;
  kenBurns?: KenBurnsDirection;
  simulation: SimulationData;
  sceneLabel: string;
  showTelemetryGrid?: boolean;
  hasDataOverlay?: boolean;
  children?: React.ReactNode;
};

const VIDEO_EXTENSIONS = [".mp4", ".webm", ".mov"];
const EDITORIAL_PLATE_IDS = new Set<FallbackSchematicId>([
  "title_blueprint",
  "peak_window_timeline",
  "contributor_slate",
]);

const isVideoAsset = (filename: string): boolean => {
  const lower = filename.toLowerCase();
  return VIDEO_EXTENSIONS.some((ext) => lower.endsWith(ext));
};

export const StoryboardFrame: React.FC<StoryboardFrameProps> = ({
  assetFilename,
  fallbackSchematicId,
  durationInFrames,
  kenBurns = "in",
  simulation,
  sceneLabel,
  showTelemetryGrid = true,
  hasDataOverlay = false,
  children,
}) => {
  const frame = useCurrentFrame();
  const safeDuration = Math.max(1, durationInFrames);

  const hasCustomAsset = assetManifest.assets.includes(assetFilename);
  const customIsVideo = hasCustomAsset && isVideoAsset(assetFilename);

  const scaleStart = kenBurns === "out" ? 1.055 : 1.0;
  const scaleEnd = kenBurns === "out" ? 1.0 : 1.055;
  const txStart =
    kenBurns === "pan-left" ? 18 : kenBurns === "pan-right" ? -18 : 0;
  const txEnd =
    kenBurns === "pan-left" ? -18 : kenBurns === "pan-right" ? 18 : 0;

  const currentScale = interpolate(frame, [0, safeDuration], [scaleStart, scaleEnd], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const currentTx = interpolate(frame, [0, safeDuration], [txStart, txEnd], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const beatOpacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const grainOffsetX = (frame * 17) % 120;
  const grainOffsetY = (frame * 29) % 120;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.colors.obsidianSlate,
        overflow: "hidden",
        opacity: beatOpacity,
      }}
    >
      {/* Background plate layer (custom raster/video plate or SVG editorial schematic fallback) */}
      <AbsoluteFill
        style={{
          scale: String(hasCustomAsset ? currentScale : 1.0 + (currentScale - 1.0) * 0.35),
          translate: `${(hasCustomAsset ? currentTx : currentTx * 0.25).toFixed(2)}px 0px`,
        }}
      >
        {hasCustomAsset ? (
          customIsVideo ? (
            <Video
              src={staticFile(`assets/${assetFilename}`)}
              muted
              objectFit="cover"
              style={{ width: "100%", height: "100%" }}
            />
          ) : (
            <Img
              src={staticFile(`assets/${assetFilename}`)}
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          )
        ) : (
          <SchematicPlate
            id={fallbackSchematicId}
            simulation={simulation}
            showTelemetryGrid={showTelemetryGrid}
          />
        )}
      </AbsoluteFill>

      {/* Noir editorial contrast scrim over custom artwork */}
      {hasCustomAsset && (
        <AbsoluteFill
          style={{
            pointerEvents: "none",
            backgroundColor: hasDataOverlay
              ? "rgba(11, 13, 16, 0.58)"
              : "rgba(11, 13, 16, 0.44)",
          }}
        />
      )}

      {/* Vector title / timeline / contributor editorial layers over custom artwork */}
      {hasCustomAsset && EDITORIAL_PLATE_IDS.has(fallbackSchematicId) && (
        <AbsoluteFill style={{ pointerEvents: "none" }}>
          <SchematicPlate
            id={fallbackSchematicId}
            simulation={simulation}
            showTelemetryGrid={false}
            transparentBackdrop
          />
        </AbsoluteFill>
      )}

      {/* Noir radial vignette */}
      <AbsoluteFill
        style={{
          pointerEvents: "none",
          background:
            "radial-gradient(ellipse at center, rgba(11,13,16,0) 52%, rgba(11,13,16,0.74) 100%)",
        }}
      />

      {/* Subtle procedural film grain */}
      <svg
        width="100%"
        height="100%"
        style={{
          position: "absolute",
          inset: 0,
          pointerEvents: "none",
          opacity: 0.04,
          mixBlendMode: "screen",
        }}
      >
        <defs>
          <filter id="fsl-film-grain">
            <feTurbulence
              type="fractalNoise"
              baseFrequency="0.82"
              numOctaves="2"
              seed={11 + (frame % 7)}
            />
            <feColorMatrix type="saturate" values="0" />
          </filter>
        </defs>
        <rect
          x={-grainOffsetX}
          y={-grainOffsetY}
          width={2160}
          height={1320}
          filter="url(#fsl-film-grain)"
        />
      </svg>

      {/* Clean broadcast editorial scene header (zero debug filenames) */}
      <div
        style={{
          position: "absolute",
          top: theme.layout.safeY - 12,
          left: theme.layout.safeX,
          display: "flex",
          alignItems: "center",
          gap: 12,
          fontFamily: theme.fonts.mono,
          fontSize: 15,
          letterSpacing: 2.2,
          color: theme.colors.boneMuted,
          textTransform: "uppercase",
        }}
      >
        <span
          style={{
            display: "inline-block",
            width: 8,
            height: 8,
            borderRadius: "50%",
            backgroundColor: simulation.fighters.fighter_a.accent_color_hex,
          }}
        />
        <span>{sceneLabel}</span>
      </div>

      {children}
    </AbsoluteFill>
  );
};
