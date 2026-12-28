import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { theme } from "../theme";
import type { StoryData } from "../types";
import { CLAMP, go } from "./timing";

type HundredFightsProps = {
  /** Seconds since this view appeared. */
  t: number;
  scare: StoryData["scare"];
  nameA: string;
  nameB: string;
  /** Seconds each part appears. `key` holds the colour key back, for a camera that is still arriving. */
  timing: { usual: number; punch: number; stoppages: number; cards: number; lasts: number; key?: number };
};

/**
 * Codex Machine Carbon causal comparison for `the_cost`:
 * Opens with a sharp vermilion drafting-rule wipe from rag paper into Matte Machine Carbon, then compares
 * paired 100-fight tracks (without vs. with the Round 4 punch) and the bell-survival split.
 * Every number traces directly to `artifacts/story.json`.
 */
export const HundredFights: React.FC<HundredFightsProps> = ({
  t,
  scare,
  nameA,
  nameB,
  timing,
}) => {
  const { if_not_of_100: usual, if_hurt_of_100: hurt, if_he_lasts_of_100: lasts } = scare;
  const rawFights = (scare as StoryData["scare"] & { if_hurt?: { fights?: number } }).if_hurt?.fights;
  const fightsLabel = rawFights
    ? `${rawFights.toLocaleString("en-US")} SIMULATED FIGHTS REACHING ROUND ${scare.round}`
    : `SIMULATED FIGHTS REACHING ROUND ${scare.round}`;

  const wipe = go(t, 0.0, 0.44);
  const headerIn = go(t, 0.25, 0.75);
  const keyIn = timing.key === undefined ? headerIn : go(t, timing.key, timing.key + 0.5);
  const row1In = go(t, timing.usual - 0.1, timing.usual + 0.75);
  const row2In = go(t, timing.punch, timing.punch + 0.9);
  const stopIn = go(t, timing.stoppages, timing.stoppages + 0.65);
  const cardsIn = go(t, timing.cards, timing.cards + 0.65);
  const bellIn = go(t, timing.lasts, timing.lasts + 0.85);

  const TRACK_X = 160;
  const TRACK_W = 1160; // 100 fights = 1160px => 11.6px per fight
  const px = (n: number) => (n / 100) * TRACK_W;

  const stopDelta = hurt.a_stoppage - usual.a_stoppage;
  const decDelta = hurt.a_decision - usual.a_decision;
  const row2DisplayedTotal = Math.round(
    interpolate(row2In, [0, 1], [usual.a_win, hurt.a_win], CLAMP)
  );
  const row2StopW = px(interpolate(row2In, [0, 1], [usual.a_stoppage, hurt.a_stoppage], CLAMP));
  const row2DecW = px(interpolate(row2In, [0, 1], [usual.a_decision, hurt.a_decision], CLAMP));

  return (
    <AbsoluteFill style={{ backgroundColor: theme.surfaces.paper.bg }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundColor: theme.surfaces.carbon.bg,
          clipPath: `inset(0 0 0 ${((1 - wipe) * 100).toFixed(2)}%)`,
        }}
      >
        <svg viewBox="0 0 1920 1080" width="100%" height="100%">
          <defs>
            {/* Color-blind safe diagonal hatch distinguishing stoppage wins from decision wins */}
            <pattern id="stoppage-hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <rect width="12" height="12" fill={theme.fighters.a.carbon} />
              <line x1="0" y1="0" x2="0" y2="12" stroke="#111315" strokeOpacity="0.28" strokeWidth="3" />
            </pattern>
          </defs>

          <rect width="1920" height="1080" fill={theme.surfaces.carbon.bg} />

          {/* Header */}
          <g opacity={headerIn}>
            <text
              x={TRACK_X}
              y={192}
              fontFamily={theme.fonts.editorial}
              fontSize={54}
              fontWeight={500}
              fill={theme.surfaces.carbon.ink}
            >
              What that one punch in round {scare.round} changes
            </text>
            <text
              x={TRACK_X}
              y={234}
              fontFamily={theme.fonts.mono}
              fontSize={24}
              letterSpacing={1.4}
              fill={theme.surfaces.carbon.inkSoft}
            >
              {fightsLabel}, EACH RUN WITH THE PUNCH AND WITHOUT IT
            </text>
            <line
              x1={TRACK_X}
              y1={262}
              x2={1760}
              y2={262}
              stroke={theme.surfaces.carbon.hairline}
              strokeWidth={1.5}
            />
          </g>

          {/* Scale ticks (0, 25, 50, 75, 100) */}
          <g opacity={row1In * 0.75} fontFamily={theme.fonts.mono} fontSize={24} fill={theme.surfaces.carbon.inkMuted}>
            {[0, 25, 50, 75, 100].map((v) => {
              const x = TRACK_X + px(v);
              return (
                <g key={v}>
                  <line
                    x1={x}
                    y1={284}
                    x2={x}
                    y2={bellIn > 0.05 ? 856 : 642}
                    stroke={theme.surfaces.carbon.ink}
                    strokeOpacity={v === 50 ? 0.22 : 0.07}
                    strokeDasharray={v === 50 ? "5 6" : undefined}
                  />
                  <text x={x} y={298} textAnchor="middle">
                    {v}
                  </text>
                </g>
              );
            })}
          </g>

          {/* ROW 1: Without that punch */}
          <g opacity={row1In * (1 - 0.35 * bellIn)}>
            <text
              x={TRACK_X}
              y={346}
              fontFamily={theme.fonts.display}
              fontSize={28}
              fontWeight={600}
              fill={theme.surfaces.carbon.inkSoft}
            >
              Without that punch ({nameA} wins)
            </text>
            <rect x={TRACK_X} y={366} width={TRACK_W} height={64} fill={theme.surfaces.carbon.elevated} />
            <rect
              x={TRACK_X}
              y={366}
              width={px(usual.a_stoppage) * row1In}
              height={64}
              fill="url(#stoppage-hatch)"
            />
            <rect
              x={TRACK_X + px(usual.a_stoppage) * row1In}
              y={366}
              width={px(usual.a_decision) * row1In}
              height={64}
              fill={theme.fighters.a.tintCarbon}
            />
            {/* Boundary tick between stoppages and decisions */}
            <line
              x1={TRACK_X + px(usual.a_stoppage) * row1In}
              y1={360}
              x2={TRACK_X + px(usual.a_stoppage) * row1In}
              y2={436}
              stroke={theme.surfaces.carbon.ink}
              strokeOpacity={0.7}
              strokeWidth={1.8}
            />
            <text
              x={TRACK_X + TRACK_W + 34}
              y={414}
              fontFamily={theme.fonts.mono}
              fontSize={52}
              fontWeight={700}
              fill={theme.surfaces.carbon.inkSoft}
            >
              {usual.a_win}{" "}
              <tspan fontSize={24} fontWeight={400}>
                in 100
              </tspan>
            </text>
            <text
              x={TRACK_X}
              y={462}
              fontFamily={theme.fonts.mono}
              fontSize={24}
              fill={theme.surfaces.carbon.inkSoft}
            >
              {usual.a_stoppage} stoppages · {usual.a_decision} on the scorecards
            </text>
          </g>

          {/* ROW 2: Land that punch in round 4 */}
          <g opacity={row2In * (1 - 0.35 * bellIn)}>
            <text
              x={TRACK_X}
              y={530}
              fontFamily={theme.fonts.display}
              fontSize={28}
              fontWeight={700}
              fill={theme.surfaces.carbon.ink}
            >
              Land that punch in round {scare.round} ({nameA} wins)
            </text>
            <rect x={TRACK_X} y={550} width={TRACK_W} height={64} fill={theme.surfaces.carbon.elevated} />
            <rect x={TRACK_X} y={550} width={row2StopW} height={64} fill="url(#stoppage-hatch)" />
            <rect
              x={TRACK_X + row2StopW}
              y={550}
              width={row2DecW}
              height={64}
              fill={theme.fighters.a.tintCarbon}
              stroke={cardsIn > 0.1 ? theme.surfaces.carbon.ink : "none"}
              strokeOpacity={cardsIn * 0.7}
              strokeWidth={2}
            />
            {/* Highlight outline around stoppages when narrator calls out stoppages */}
            {stopIn > 0.05 && (
              <rect
                x={TRACK_X}
                y={550}
                width={row2StopW}
                height={64}
                fill="none"
                stroke={theme.surfaces.carbon.ink}
                strokeWidth={2.5}
                opacity={stopIn * (1 - 0.5 * cardsIn)}
              />
            )}
            <line
              x1={TRACK_X + row2StopW}
              y1={542}
              x2={TRACK_X + row2StopW}
              y2={622}
              stroke={theme.surfaces.carbon.ink}
              strokeWidth={2.2}
            />
            <text
              x={TRACK_X + TRACK_W + 34}
              y={598}
              fontFamily={theme.fonts.mono}
              fontSize={56}
              fontWeight={700}
              fill={theme.fighters.a.carbon}
            >
              {row2DisplayedTotal}{" "}
              <tspan fontSize={24} fontWeight={400} fill={theme.surfaces.carbon.ink}>
                in 100
              </tspan>
            </text>
            <text x={TRACK_X} y={646} fontFamily={theme.fonts.mono} fontSize={24} fill={theme.surfaces.carbon.ink}>
              <tspan fill={theme.fighters.a.carbon} fontWeight={700} opacity={0.62 + 0.38 * stopIn}>
                {hurt.a_stoppage} stoppages ({stopDelta >= 0 ? `+${stopDelta}` : stopDelta})
              </tspan>
              <tspan fill={theme.surfaces.carbon.inkSoft}> · </tspan>
              <tspan opacity={0.62 + 0.38 * cardsIn}>
                {hurt.a_decision} on the scorecards ({decDelta >= 0 ? `+${decDelta}` : decDelta})
              </tspan>
            </text>
          </g>

          {/* ROW 3: If Mayweather survives to hear the bell (head-to-head split) */}
          {bellIn > 0.01 && (
            <g opacity={bellIn}>
              <line
                x1={TRACK_X}
                y1={694}
                x2={1760}
                y2={694}
                stroke={theme.surfaces.carbon.hairline}
                strokeWidth={1.5}
              />
              <text
                x={TRACK_X}
                y={744}
                fontFamily={theme.fonts.display}
                fontSize={30}
                fontWeight={700}
                fill={theme.surfaces.carbon.ink}
              >
                If {nameB} makes it to the bell
              </text>
              {/* Pacquiao (left) | Draw (middle) | Mayweather (right) = 100 fights */}
              <rect x={TRACK_X} y={766} width={px(lasts.a_win) * bellIn} height={66} fill={theme.fighters.a.carbon} />
              <rect
                x={TRACK_X + px(lasts.a_win) * bellIn}
                y={766}
                width={px(lasts.draw) * bellIn}
                height={66}
                fill={theme.fighters.draw.carbon}
              />
              <rect
                x={TRACK_X + px(lasts.a_win + lasts.draw) * bellIn}
                y={766}
                width={px(lasts.b_win) * bellIn}
                height={66}
                fill={theme.fighters.b.carbon}
              />
              {/* 50-50 level marker */}
              <line
                x1={TRACK_X + px(50)}
                y1={754}
                x2={TRACK_X + px(50)}
                y2={844}
                stroke={theme.surfaces.carbon.ink}
                strokeWidth={2.4}
              />
              {/* Inside labels appear cleanly once bar finishes extending (zero clip!) */}
              <g opacity={go(bellIn, 0.58, 1.0)}>
                <text
                  x={TRACK_X + 20}
                  y={809}
                  fontFamily={theme.fonts.mono}
                  fontSize={26}
                  fontWeight={700}
                  fill="#111315"
                >
                  {nameA.toUpperCase()} {lasts.a_win}
                </text>
                <text
                  x={TRACK_X + TRACK_W - 20}
                  y={809}
                  textAnchor="end"
                  fontFamily={theme.fonts.mono}
                  fontSize={26}
                  fontWeight={700}
                  fill="#111315"
                >
                  {lasts.b_win} {nameB.toUpperCase()}
                </text>
              </g>
              <text
                x={TRACK_X + TRACK_W + 34}
                y={812}
                fontFamily={theme.fonts.mono}
                fontSize={36}
                fontWeight={700}
                fill={theme.surfaces.carbon.ink}
              >
                {lasts.a_win} – {lasts.b_win}
              </text>
              <text
                x={TRACK_X + TRACK_W + 34}
                y={842}
                fontFamily={theme.fonts.mono}
                fontSize={24}
                fill={theme.surfaces.carbon.inkSoft}
              >
                {lasts.draw} draws
              </text>
            </g>
          )}

          {/* Legend */}
          <g transform="translate(160 894)" opacity={keyIn * (1 - bellIn)}>
            <rect x={0} y={0} width={22} height={22} fill="url(#stoppage-hatch)" />
            <text x={34} y={18} fontFamily={theme.fonts.display} fontSize={24} fill={theme.surfaces.carbon.ink}>
              Stoppage wins (hatched)
            </text>
            <rect x={340} y={0} width={22} height={22} fill={theme.fighters.a.tintCarbon} />
            <text x={374} y={18} fontFamily={theme.fonts.display} fontSize={24} fill={theme.surfaces.carbon.inkSoft}>
              Scorecard wins
            </text>
          </g>
        </svg>
      </div>

      {/* Crisp vermilion drafting rule sweeping across during paper -> carbon wipe */}
      {wipe > 0.01 && wipe < 0.99 && (
        <div
          style={{
            position: "absolute",
            top: 0,
            bottom: 0,
            width: 4,
            backgroundColor: theme.fighters.a.carbon,
            left: `${((1 - wipe) * 1920).toFixed(1)}px`,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
