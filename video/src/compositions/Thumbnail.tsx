import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { nameA, nameB, story } from "../film/cast";
import { theme } from "../theme";

const FADE = "linear-gradient(90deg, transparent 13%, #000 21%), linear-gradient(180deg, transparent 0%, #000 12%)";
const MILLIONS = Math.round(story.twins.fights_searched / 1_000_000);

/**
 * The YouTube thumbnail and the page's film card (1280x720, still readable at 160x90 in a phone list).
 * The picture is the film's frozen punch, from The Scare, seen from its own angle (film3d/film.py --cover). The fight count comes from artifacts/story.json.
 */
export const Thumbnail: React.FC = () => {
  const pal = theme.surfaces.paper;
  return (
    <AbsoluteFill style={{ backgroundColor: pal.bg }}>
      {/* The frozen punch, fading into the paper on the left and at the top */}
      <Img
        src={staticFile("design/cover_frozen_punch.jpg")}
        style={{
          position: "absolute",
          left: 320,
          bottom: 0,
          width: 1096,
          height: 616.5,
          WebkitMaskImage: FADE,
          maskImage: FADE,
          WebkitMaskComposite: "source-in",
          maskComposite: "intersect",
        }}
      />
      <div style={{ position: "absolute", inset: 20, border: `1.5px solid ${pal.ink}`, opacity: 0.16 }} />

      {/* Left editorial typography — tested at 160px wide */}
      <div style={{ position: "absolute", left: 54, top: 64, width: 560 }}>
        <div
          style={{
            display: "inline-block",
            backgroundColor: pal.ink,
            color: pal.bg,
            fontFamily: theme.fonts.mono,
            fontSize: 24,
            fontWeight: 700,
            letterSpacing: 3,
            padding: "9px 18px",
            textTransform: "uppercase",
          }}
        >
          {nameA} vs {nameB}
        </div>

        <div
          style={{
            marginTop: 22,
            fontFamily: theme.fonts.editorial,
            fontSize: 146,
            fontWeight: 700,
            lineHeight: 0.9,
            letterSpacing: -4.5,
            color: pal.ink,
          }}
        >
          5 years
          <br />
          <span style={{ color: theme.fighters.a.paper }}>too late</span>
        </div>

        <div style={{ width: 470, height: 3, backgroundColor: pal.ink, marginTop: 32 }} />

        <div
          style={{
            marginTop: 22,
            fontFamily: theme.fonts.mono,
            fontSize: 32,
            fontWeight: 700,
            letterSpacing: 1.6,
            color: theme.fighters.b.paper,
            textTransform: "uppercase",
          }}
        >
          {MILLIONS} MILLION SIMULATIONS
        </div>
      </div>
    </AbsoluteFill>
  );
};
