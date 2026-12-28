import React from "react";
import { AbsoluteFill } from "remotion";
import { theme, type Surface } from "../theme";
import type { Film3dScene } from "../types";
import { ownerColor, ownerColorPaper } from "./cast";
import { Vignette } from "./Overlays";

type RealFightPanelProps = {
  real: NonNullable<Film3dScene["real_fight"]>;
  /** How visible each part is, 0 to 1. */
  date: number;
  result: number;
  /** Set to bring the quote in at its own moment, when it is about a round before the end. */
  quote?: number;
  /** From 0 to 1 as the words move on from the round we are watching to the rest of the fight. */
  movedOn?: number;
  /** Set to bring the note in later, on its own, with the rest dimmed. */
  noted?: number;
  /** From 0 to 1 as the record's side comes in over the drawing, when a cut hides behind something passing. */
  page?: number;
  surface?: Surface;
};

/** The record of a real fight, composed as an archival folio broadsheet on the right 45%. */
export const RealFightPanel: React.FC<RealFightPanelProps> = ({
  real,
  date,
  result,
  quote = result,
  movedOn = 0,
  noted,
  page = 1,
  surface = "carbon",
}) => {
  const isPaper = surface === "paper";
  const pal = isPaper ? theme.surfaces.paper : theme.surfaces.carbon;
  const winColors = isPaper ? ownerColorPaper : ownerColor;
  const kickerColor = isPaper ? theme.fighters.a.paper : theme.fighters.a.carbon;
  const scrim = isPaper
    ? "linear-gradient(90deg, rgba(242,236,225,0) 50%, rgba(242,236,225,0.97) 58.5%)"
    : "linear-gradient(90deg, rgba(17,19,21,0) 50%, rgba(17,19,21,0.94) 62%)";

  return (
    <>
      <AbsoluteFill style={{ background: scrim, opacity: page, pointerEvents: "none" }} />
      <Vignette surface={surface} />
      {/* Delicate vertical folio rule dividing drawing from archival record */}
      {isPaper && (
        <div
          style={{
            position: "absolute",
            left: 1126,
            top: 136,
            bottom: 136,
            width: 1,
            backgroundColor: pal.hairline,
            opacity: page,
          }}
        />
      )}
      <div
        style={{
          position: "absolute",
          left: isPaper ? 1168 : 1190,
          top: real.note ? 160 : 210,
          width: 650,
          fontFamily: theme.fonts.display,
          color: pal.ink,
        }}
      >
        <div style={{ opacity: date * (1 - 0.65 * (noted ?? 0)) }}>
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 24,
              fontWeight: 600,
              letterSpacing: 2.2,
              textTransform: "uppercase",
              color: kickerColor,
            }}
          >
            {real.date_label} ·{" "}
            <span style={{ opacity: Math.abs(1 - 2 * movedOn) }}>
              {(movedOn > 0.5 && real.later) || (real.moment ?? `Round ${real.round}`)}
            </span>
          </div>
          <div
            style={{
              fontFamily: theme.fonts.editorial,
              fontSize: 68,
              fontWeight: 500,
              lineHeight: 1.08,
              letterSpacing: -0.8,
              marginTop: 14,
              color: pal.ink,
            }}
          >
            {real.opponent}
          </div>
        </div>

        <div style={{ marginTop: 46 }}>
          <div style={{ opacity: 1 - 0.65 * (noted ?? 0) }}>
            <div
              style={{
                opacity: quote,
                fontFamily: theme.fonts.editorial,
                fontStyle: "italic",
                fontSize: 38,
                lineHeight: 1.34,
                borderLeft: `3.5px solid ${pal.ink}`,
                paddingLeft: 24,
                color: pal.ink,
              }}
            >
              “{real.quote}”
              <div
                style={{
                  fontFamily: theme.fonts.mono,
                  fontStyle: "normal",
                  fontSize: 24,
                  letterSpacing: 1.4,
                  textTransform: "uppercase",
                  color: pal.inkSoft,
                  marginTop: 14,
                }}
              >
                — {real.quoted}
              </div>
            </div>

            <div
              style={{
                opacity: result,
                marginTop: 46,
                paddingTop: 24,
                borderTop: `1px solid ${pal.hairline}`,
              }}
            >
              <div
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 24,
                  fontWeight: 600,
                  letterSpacing: 2,
                  textTransform: "uppercase",
                  color: pal.inkSoft,
                }}
              >
                Official Scorecards
              </div>
              <div
                style={{
                  marginTop: 10,
                  display: "flex",
                  gap: 36,
                  fontFamily: theme.fonts.mono,
                  fontSize: 40,
                  fontWeight: 700,
                  fontVariantNumeric: "tabular-nums",
                  color: pal.ink,
                }}
              >
                {real.cards.map((card, i) => (
                  <span key={i}>{card.replace("-", "–")}</span>
                ))}
              </div>
              <div
                style={{
                  fontSize: 26,
                  fontWeight: 600,
                  color:
                    real.won_by === "a" || real.won_by === "b" ? winColors[real.won_by] : pal.ink,
                  marginTop: 10,
                }}
              >
                {real.verdict}
              </div>
            </div>
          </div>

          {real.note && (
            <div
              style={{
                fontSize: noted === undefined ? 24 : 30,
                lineHeight: 1.4,
                color: noted === undefined ? pal.inkSoft : pal.ink,
                marginTop: noted === undefined ? 22 : 34,
                opacity: result * (noted ?? 1),
              }}
            >
              {real.note}
            </div>
          )}
        </div>
      </div>
    </>
  );
};
