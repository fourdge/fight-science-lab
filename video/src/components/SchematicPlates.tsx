import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";
import type { FallbackSchematicId, SimulationData } from "../types";

type SchematicPlateProps = {
  id: FallbackSchematicId;
  simulation: SimulationData;
  showTelemetryGrid?: boolean;
  transparentBackdrop?: boolean;
};

const DraftingGrid: React.FC<{ visible?: boolean }> = ({ visible = true }) => {
  if (!visible) return null;
  return (
    <g opacity={0.9}>
      <defs>
        <pattern id="fsl-fine-grid" width="48" height="48" patternUnits="userSpaceOnUse">
          <path d="M 48 0 L 0 0 0 48" fill="none" stroke={theme.colors.boneGrid} strokeWidth="1" />
        </pattern>
        <pattern id="fsl-major-grid" width="240" height="240" patternUnits="userSpaceOnUse">
          <rect width="240" height="240" fill="url(#fsl-fine-grid)" />
          <path
            d="M 240 0 L 0 0 0 240"
            fill="none"
            stroke="rgba(244, 241, 234, 0.11)"
            strokeWidth="1.2"
          />
        </pattern>
      </defs>
      <rect width="1920" height="1080" fill="url(#fsl-major-grid)" />
    </g>
  );
};

const TitleBlueprintPlate: React.FC<{ simulation: SimulationData }> = ({ simulation }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fa = simulation.fighters.fighter_a;
  const fb = simulation.fighters.fighter_b;

  const titleOpacity = interpolate(frame, [0, 0.7 * fps], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const vectorSweep = interpolate(frame, [0, 1.8 * fps], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const pulseRadius = 155 + Math.sin(frame / 18) * 6;

  return (
    <g>
      <rect
        x={220}
        y={150}
        width={1480}
        height={720}
        fill="none"
        stroke="rgba(244, 241, 234, 0.16)"
        strokeWidth={1.5}
        strokeDasharray="10 8"
      />
      <circle cx={960} cy={510} r={280} fill="none" stroke="rgba(244, 241, 234, 0.12)" strokeWidth={1.5} />
      <circle
        cx={960}
        cy={510}
        r={pulseRadius}
        fill="none"
        stroke={fb.accent_color_hex}
        strokeWidth={1.5}
        strokeDasharray="6 6"
        opacity={0.35}
      />
      <line
        x1={260}
        y1={760}
        x2={260 + 1380 * vectorSweep}
        y2={760 - 500 * vectorSweep}
        stroke={fa.accent_color_hex}
        strokeWidth={2.5}
        opacity={0.7}
      />
      <line
        x1={1660}
        y1={760}
        x2={1660 - 1380 * vectorSweep}
        y2={760 - 500 * vectorSweep}
        stroke={fb.accent_color_hex}
        strokeWidth={2.5}
        opacity={0.7}
      />
      <g opacity={titleOpacity}>
        <text
          x={960}
          y={355}
          textAnchor="middle"
          fill={fa.accent_color_hex}
          fontFamily={theme.fonts.mono}
          fontSize={22}
          letterSpacing={6}
        >
          FIGHT SCIENCE LAB // OPEN-SOURCE DOCUMENTARY PILOT
        </text>
        <text
          x={960}
          y={465}
          textAnchor="middle"
          fill={theme.colors.boneInk}
          fontFamily={theme.fonts.display}
          fontSize={82}
          fontWeight={800}
          letterSpacing={-2}
        >
          {`PEAK ${fa.short_name} vs. PEAK ${fb.short_name}`}
        </text>
        <text
          x={960}
          y={540}
          textAnchor="middle"
          fill={theme.colors.boneMuted}
          fontFamily={theme.fonts.editorial}
          fontSize={34}
          fontStyle="italic"
        >
          A Reproducible 4-Zone Sports Psychology &amp; Behavioral Neuroscience Simulation
        </text>
        <rect
          x={460}
          y={605}
          width={1000}
          height={64}
          rx={6}
          fill={theme.colors.obsidianPanel}
          stroke={theme.colors.boneHairline}
        />
        <text
          x={960}
          y={645}
          textAnchor="middle"
          fill={theme.colors.boneInk}
          fontFamily={theme.fonts.mono}
          fontSize={20}
          letterSpacing={1.4}
        >
          {`N = ${simulation.metadata.num_bouts.toLocaleString()} BOUTS  |  SEED = ${simulation.metadata.seed}  |  HASH ${simulation.metadata.config_hash.toUpperCase()}  |  v${simulation.metadata.engine_version}`}
        </text>
      </g>
    </g>
  );
};

const PeakWindowTimelinePlate: React.FC<{ simulation: SimulationData }> = ({ simulation }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fa = simulation.fighters.fighter_a;
  const fb = simulation.fighters.fighter_b;

  const barReveal = interpolate(frame, [0, 2.4 * fps], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const collisionPulse = interpolate(frame, [1.8 * fps, 3.0 * fps], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  // Continuous subtle playhead sweep across 2005 -> 2016 during the 12s beat
  const scanX = interpolate(frame, [0, 12 * fps], [170, 1750], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const years = [2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016];
  const xForYear = (year: number) => 170 + ((year - 2005) / 11) * 1580;

  const aStart = xForYear(fa.era_start_year);
  const aWidth = (xForYear(fa.era_end_year + 0.7) - aStart) * barReveal;

  const bStart = xForYear(fb.era_start_year);
  const bWidth = (xForYear(fb.era_end_year + 0.6) - bStart) * barReveal;

  const actualFightX = xForYear(2015.33);
  const beaconR = 11 + Math.sin(frame / 10) * 3;

  return (
    <g>
      <text
        x={140}
        y={175}
        fill={theme.colors.boneMuted}
        fontFamily={theme.fonts.mono}
        fontSize={20}
        letterSpacing={4}
      >
        SCENE 01 // CHRONOLOGICAL DIVERGENCE SCHEMATIC
      </text>
      <text
        x={140}
        y={236}
        fill={theme.colors.boneInk}
        fontFamily={theme.fonts.display}
        fontSize={56}
        fontWeight={700}
        letterSpacing={-1}
      >
        The Peak-Window Paradox (2006–2015)
      </text>

      <rect
        x={120}
        y={285}
        width={1680}
        height={535}
        rx={10}
        fill={theme.colors.obsidianPanel}
        stroke={theme.colors.boneHairline}
      />

      {/* Continuous subtle timeline scanner */}
      <line
        x1={scanX}
        y1={325}
        x2={scanX}
        y2={750}
        stroke="rgba(244, 241, 234, 0.18)"
        strokeWidth={1.5}
      />

      {years.map((yr) => {
        const x = xForYear(yr);
        return (
          <g key={yr}>
            <line
              x1={x}
              y1={325}
              x2={x}
              y2={750}
              stroke={yr === 2015 ? "rgba(239, 68, 68, 0.35)" : "rgba(244, 241, 234, 0.1)"}
              strokeWidth={yr === 2015 ? 2 : 1}
              strokeDasharray={yr === 2015 ? "6 4" : undefined}
            />
            <text
              x={x}
              y={788}
              textAnchor="middle"
              fill={yr === 2015 ? theme.colors.alertCrimson : theme.colors.boneMuted}
              fontFamily={theme.fonts.mono}
              fontSize={20}
              fontWeight={yr === 2015 ? 700 : 400}
            >
              {yr}
            </text>
          </g>
        );
      })}

      {/* Overlap band */}
      <rect
        x={xForYear(Math.max(fa.era_start_year, fb.era_start_year))}
        y={325}
        width={
          xForYear(Math.min(fa.era_end_year, fb.era_end_year) + 0.7) -
          xForYear(Math.max(fa.era_start_year, fb.era_start_year))
        }
        height={425}
        fill="rgba(244, 241, 234, 0.045)"
      />
      <text
        x={
          (xForYear(Math.max(fa.era_start_year, fb.era_start_year)) +
            xForYear(Math.min(fa.era_end_year, fb.era_end_year) + 0.7)) /
          2
        }
        y={355}
        textAnchor="middle"
        fill={theme.colors.boneInk}
        fontFamily={theme.fonts.mono}
        fontSize={16}
        letterSpacing={2}
      >
        COUNTERFACTUAL PEAK OVERLAP
      </text>

      {/* Fighter A Peak Bar */}
      <text
        x={170}
        y={420}
        fill={fa.accent_color_hex}
        fontFamily={theme.fonts.mono}
        fontSize={20}
        fontWeight={700}
      >
        {`${fa.full_name.toUpperCase()} // ${fa.era_label.toUpperCase()}`}
      </text>
      <rect
        x={aStart}
        y={438}
        width={Math.max(4, aWidth)}
        height={78}
        rx={6}
        fill={theme.colors.kineticAmberGlow}
        stroke={fa.accent_color_hex}
        strokeWidth={2.5}
      />
      <text
        x={aStart + 14}
        y={483}
        fill={theme.colors.boneInk}
        fontFamily={theme.fonts.mono}
        fontSize={14}
        opacity={barReveal}
      >
        De La Hoya · Hatton · Cotto · Margarito
      </text>

      {/* Fighter B Peak Bar */}
      <text
        x={170}
        y={590}
        fill={fb.accent_color_hex}
        fontFamily={theme.fonts.mono}
        fontSize={20}
        fontWeight={700}
      >
        {`${fb.full_name.toUpperCase()} // ${fb.era_label.toUpperCase()}`}
      </text>
      <rect
        x={bStart}
        y={608}
        width={Math.max(4, bWidth)}
        height={78}
        rx={6}
        fill={theme.colors.tacticalCyanGlow}
        stroke={fb.accent_color_hex}
        strokeWidth={2.5}
      />
      <text
        x={bStart + 18}
        y={655}
        fill={theme.colors.boneInk}
        fontFamily={theme.fonts.mono}
        fontSize={18}
        opacity={barReveal}
      >
        Judah (Southpaw) · Hatton · Mosley · Cotto · Canelo
      </text>

      {/* Historical May 2, 2015 Collision Marker */}
      <g opacity={collisionPulse}>
        <line
          x1={actualFightX}
          y1={325}
          x2={actualFightX}
          y2={750}
          stroke={theme.colors.alertCrimson}
          strokeWidth={3.5}
        />
        <circle cx={actualFightX} cy={540} r={beaconR} fill={theme.colors.alertCrimson} />
        <rect
          x={actualFightX - 245}
          y={500}
          width={225}
          height={82}
          rx={6}
          fill="rgba(239, 68, 68, 0.16)"
          stroke={theme.colors.alertCrimson}
          strokeWidth={1.8}
        />
        <text
          x={actualFightX - 132}
          y={534}
          textAnchor="middle"
          fill={theme.colors.alertCrimson}
          fontFamily={theme.fonts.mono}
          fontSize={17}
          fontWeight={700}
        >
          ACTUAL BOUT: MAY 2015
        </text>
        <text
          x={actualFightX - 132}
          y={562}
          textAnchor="middle"
          fill={theme.colors.boneInk}
          fontFamily={theme.fonts.mono}
          fontSize={15}
        >
          +5 YRS POST-PEAK GAP
        </text>
      </g>
    </g>
  );
};

const SubtleRingBackdropPlate: React.FC<{ accentColor: string }> = ({ accentColor }) => (
  <g opacity={0.45}>
    <circle cx={960} cy={520} r={420} fill="none" stroke={accentColor} strokeWidth={1.2} strokeDasharray="8 10" />
    <circle cx={960} cy={520} r={240} fill="none" stroke={theme.colors.boneHairline} strokeWidth={1} />
    <line x1={120} y1={520} x2={1800} y2={520} stroke={theme.colors.boneGrid} strokeWidth={1} />
    <line x1={960} y1={90} x2={960} y2={960} stroke={theme.colors.boneGrid} strokeWidth={1} />
  </g>
);

const ContributorSlatePlate: React.FC<{ simulation: SimulationData }> = ({ simulation }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const opacity = interpolate(frame, [0, 0.6 * fps], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const steps = [
    { num: "01", label: "FORK REPO", sub: "github.com/fourdge/fight-science-lab" },
    { num: "02", label: "SHELF PR", sub: "Edit fighters/ or parameters.yaml" },
    { num: "03", label: "BACKTEST", sub: "make ci (4 historical bouts + sim)" },
    { num: "04", label: "OPEN PR", sub: "CI reports exact credible-band delta" },
  ];

  return (
    <g opacity={opacity}>
      <text
        x={960}
        y={255}
        textAnchor="middle"
        fill={theme.colors.tacticalCyan}
        fontFamily={theme.fonts.mono}
        fontSize={22}
        letterSpacing={5}
      >
        GIT-AS-TRUTH // OPEN-SOURCE SPORTS SCIENCE
      </text>
      <text
        x={960}
        y={355}
        textAnchor="middle"
        fill={theme.colors.boneInk}
        fontFamily={theme.fonts.display}
        fontSize={76}
        fontWeight={800}
        letterSpacing={-1.5}
      >
        CHALLENGE THE MODEL ON GITHUB
      </text>
      <text
        x={960}
        y={420}
        textAnchor="middle"
        fill={theme.colors.kineticAmber}
        fontFamily={theme.fonts.mono}
        fontSize={32}
        fontWeight={700}
      >
        https://github.com/fourdge/fight-science-lab
      </text>

      {steps.map((step, idx) => {
        const x = 190 + idx * 395;
        return (
          <g key={step.num}>
            <rect
              x={x}
              y={490}
              width={360}
              height={165}
              rx={8}
              fill={theme.colors.obsidianPanel}
              stroke={theme.colors.boneHairline}
              strokeWidth={1.5}
            />
            <text
              x={x + 22}
              y={534}
              fill={idx % 2 === 0 ? theme.colors.kineticAmber : theme.colors.tacticalCyan}
              fontFamily={theme.fonts.mono}
              fontSize={22}
              fontWeight={700}
            >
              {`${step.num} // ${step.label}`}
            </text>
            <text
              x={x + 22}
              y={585}
              fill={theme.colors.boneMuted}
              fontFamily={theme.fonts.mono}
              fontSize={13.5}
            >
              {step.sub}
            </text>
          </g>
        );
      })}

      <text
        x={960}
        y={748}
        textAnchor="middle"
        fill={theme.colors.boneMuted}
        fontFamily={theme.fonts.mono}
        fontSize={19}
      >
        {`NEXT IN SERIES — SCENE 03: THE INVISIBLE CORNER  |  SEED ${simulation.metadata.seed} · HASH ${simulation.metadata.config_hash}`}
      </text>
    </g>
  );
};

export const SchematicPlate: React.FC<SchematicPlateProps> = ({
  id,
  simulation,
  showTelemetryGrid = true,
  transparentBackdrop = false,
}) => (
  <svg
    viewBox="0 0 1920 1080"
    width="100%"
    height="100%"
    style={{
      display: "block",
      backgroundColor: transparentBackdrop ? "transparent" : theme.colors.obsidianSlate,
    }}
  >
    <DraftingGrid visible={showTelemetryGrid && !transparentBackdrop} />
    {id === "title_blueprint" && <TitleBlueprintPlate simulation={simulation} />}
    {id === "peak_window_timeline" && <PeakWindowTimelinePlate simulation={simulation} />}
    {!transparentBackdrop && id === "probability_trajectory" && (
      <SubtleRingBackdropPlate accentColor={theme.colors.tacticalCyan} />
    )}
    {!transparentBackdrop && id === "hicks_law_vectors" && (
      <SubtleRingBackdropPlate accentColor={theme.colors.kineticAmber} />
    )}
    {!transparentBackdrop && id === "philly_shell_geometry" && (
      <SubtleRingBackdropPlate accentColor={theme.colors.tacticalCyan} />
    )}
    {!transparentBackdrop && id === "tornado_preview" && (
      <SubtleRingBackdropPlate accentColor={theme.colors.boneHairline} />
    )}
    {id === "contributor_slate" && <ContributorSlatePlate simulation={simulation} />}
  </svg>
);
