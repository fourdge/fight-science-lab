import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import stoolAnchors from "../data/anchors/nine_rounds_gone_the_stools.json";
import { find3dScene, nameA, nameB, ownerColor, story } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { FilmPlayer } from "../film/FilmPlayer";
import { GONE, NineRounds } from "../film/NineRounds";
import { RoundStrip } from "../film/Overlays";
import { SketchLabel } from "../film/SketchLabel";
import { go, lineAt } from "../film/timing";
import { TitleCard } from "../film/TitleCard";
import { theme } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("nine_rounds_gone");
const anchors = stoolAnchors as Anchors;
const pal = theme.surfaces.carbon;

type Part = React.FC<{ beat: FilmBeat; t: number }>;

// --- Two stools ---------------------------------------------------------------------------------

const TheStools: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const at = (name: string) => anchorAt(anchors, name, beat.start_sec + t, fps);
  const both = lineAt(beat, 2); // by now the camera has come round, and both men are in the picture
  const named = go(t, both - 0.2, both + 0.3) * (1 - go(t, both + 2.4, both + 2.8));
  return (
    <>
      <NineRounds t={t} fill={lineAt(beat, 0) + 0.2} score={lineAt(beat, 1) + 0.1} gone={both - 0.9} />
      <SketchLabel at={at("head_b")} offset={[90, -70]} text={nameB} color={ownerColor.b} opacity={named} surface="carbon" size={40} />
      <SketchLabel at={at("head_a")} offset={[90, -40]} text={nameA} color={ownerColor.a} opacity={named} surface="carbon" size={40} />
      <AbsoluteFill style={{ backgroundColor: pal.bg, opacity: 1 - go(t, 0.8, 2.6) }} />
    </>
  );
};

// --- The sky ------------------------------------------------------------------------------------

const TheSky: Part = ({ beat, t }) => {
  const said = lineAt(beat, 1);
  const shown = go(t, said + 0.7, said + 1.3) * (1 - go(t, said + 4.2, said + 4.7));
  return (
    <div style={{ position: "absolute", left: 110, top: 560, opacity: shown, color: pal.ink }}>
      <div style={{ fontFamily: theme.fonts.editorial, fontSize: 168, fontWeight: 500, letterSpacing: -4, lineHeight: 1, textShadow: `0 0 60px ${pal.bg}, 0 0 30px ${pal.bg}` }}>
        {story.facts.fights}
      </div>
      <div style={{ marginTop: 14, fontFamily: theme.fonts.display, fontSize: 40, textShadow: `0 0 24px ${pal.bg}, 0 0 12px ${pal.bg}` }}>
        simulated fights
      </div>
    </div>
  );
};

// --- Four reasons -------------------------------------------------------------------------------

const { a_pace, b_pace, b_hit, each_round_late } = story.facts;
type Reason = { man: "a" | "b"; asks: string; big: string; small: string };

/** In the order they are spoken: his way to win, his way to lose, then the other man's. */
const REASONS: Reason[] = [
  { man: "a", asks: "could win", big: String(a_pace), small: `punches a round. ${nameB} throws ${b_pace}.` },
  { man: "a", asks: "could lose", big: "Gets read", small: "A little more with every round." },
  { man: "b", asks: "could win", big: `${b_hit} in 100`, small: "punches land on him." },
  { man: "b", asks: "could lose", big: "Too late", small: `For every extra round, ${nameA} wins ${each_round_late} more in a hundred.` },
];

const FourReasons: Part = ({ beat, t }) => {
  const asked = [0, 1, 2, 3].map((i) => lineAt(beat, i));
  const ends = beat.end_sec - beat.start_sec;
  return (
    <>
      {REASONS.map(({ man, asks, big, small }, i) => {
        // The second one leaves sooner, before he is knocked back to where it stands.
        const out = i < 3 ? asked[i + 1] - (i === 1 ? 2.35 : 1.7) : ends - 0.9;
        const shown = go(t, asked[i] + 0.1, asked[i] + 0.5) * (1 - go(t, out, out + 0.4));
        const answer = asked[i] + 1.9;
        // The last one has two halves: he might be slow, and then what each round costs.
        const cost = i === 3 ? lineAt(beat, 4) : answer + 0.3;
        if (shown < 0.01) return null;
        return (
          <div
            key={`${man}${asks}`}
            style={{
              position: "absolute",
              left: 1296,
              top: 300,
              width: 560,
              padding: "26px 14px 30px 28px",
              opacity: shown,
              backgroundColor: "rgba(17, 19, 21, 0.80)",
              borderLeft: `5px solid ${ownerColor[man]}`,
              color: pal.ink,
            }}
          >
            <div style={{ fontFamily: theme.fonts.display, fontSize: 34, color: pal.inkSoft }}>
              Why <span style={{ color: ownerColor[man], fontWeight: 600 }}>{man === "a" ? nameA : nameB}</span> {asks}
            </div>
            <div
              style={{
                marginTop: 14,
                fontFamily: theme.fonts.editorial,
                fontSize: 118,
                fontWeight: 500,
                letterSpacing: -2.5,
                lineHeight: 1.05,
                whiteSpace: "nowrap",
                opacity: go(t, answer, answer + 0.35),
              }}
            >
              {big}
            </div>
            <div style={{ marginTop: 10, fontFamily: theme.fonts.display, fontSize: 36, lineHeight: 1.3, opacity: go(t, cost, cost + 0.4) }}>{small}</div>
          </div>
        );
      })}
    </>
  );
};

// --- Back down ----------------------------------------------------------------------------------

const GoBack: Part = ({ beat, t }) => {
  const long = beat.end_sec - beat.start_sec;
  const from = 0.9;
  const to = 3.6; // the men are fresh again by now: film3d/shots/nine_rounds_gone.py
  const round = Math.max(1, Math.round(GONE - (GONE - 1) * go(t, from, to)));
  const strip = go(t, 0.5, 0.9) * (1 - go(t, to + 0.1, to + 0.5));
  return (
    <>
      <div style={{ position: "absolute", right: theme.layout.safeX, top: theme.layout.safeY, opacity: strip }}>
        <RoundStrip round={round} compact />
      </div>
      <TitleCard title={scene.title_card ?? ""} top={138} opacity={go(t, to + 0.1, to + 0.9) * (1 - go(t, long - 0.5, long - 0.05))} />
      <AbsoluteFill style={{ backgroundColor: pal.bg, opacity: go(t, long - 0.5, long - 0.03) }} />
    </>
  );
};

// ------------------------------------------------------------------------------------------------

const BEATS: Record<string, Part> = { the_stools: TheStools, the_sky: TheSky, four_reasons: FourReasons, go_back: GoBack };

export const nineRoundsGone3dScene = scene;

/** Scene 1 in 3D: one take, from two stools to a sky full of fights, and back to round one. */
export const Film3dNineRoundsGone: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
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
        </>
      );
    }}
  />
);
