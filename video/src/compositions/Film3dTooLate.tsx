import React from "react";
import { AbsoluteFill, Freeze, useCurrentFrame, useVideoConfig } from "remotion";
import yearAnchors from "../data/anchors/too_late_the_years_between.json";
import missedAnchors from "../data/anchors/too_late_the_one_they_missed.json";
import { find3dScene, nameA, nameB, ownerColorPaper } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { FilmPlayer } from "../film/FilmPlayer";
import { Box, Page, PICTURE, Print, TEXT, TurnBack } from "../film/Newspaper";
import { Vignette } from "../film/Overlays";
import { SketchLabel } from "../film/SketchLabel";
import { go, lineAt, soundsIn } from "../film/timing";
import { theme } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("too_late");
const pal = theme.surfaces.paper;
const { real_fight: real, timeline } = scene;

type Part = React.FC<{ beat: FilmBeat; t: number }>;

const inWords = (date: string) =>
  new Date(`${date}T00:00:00Z`).toLocaleDateString("en-US", { timeZone: "UTC", year: "numeric", month: "long", day: "numeric" });

/** Words beside a man, with no line to him: there is nobody else they could mean. */
const beside = (at: { x: number; y: number } | null, dx: number, dy: number) => at && { x: at.x + dx, y: at.y + dy };

/** Zoom about the one point that lets the picture on the page fill the screen exactly. */
const FILLS = 1920 / PICTURE.width;
const PIVOT = { x: (PICTURE.left * FILLS) / (FILLS - 1), y: (PICTURE.top * FILLS) / (FILLS - 1) };

// --- They did fight -----------------------------------------------------------------------------

/** The picture is still until the sound of a projector. Then it plays, on the page. */
const FrontPage: React.FC<{ beat: FilmBeat; t: number }> = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  if (!real) return null;
  const wakes = Math.round(soundsIn(scene, beat, "projector")[0] * fps);
  const cards = go(t, lineAt(beat, 1) + 0.2, lineAt(beat, 1) + 0.7);
  const quote = go(t, lineAt(beat, 2) - 0.2, lineAt(beat, 2) + 0.4);
  return (
    <Page date={real.date_label} right={real.moment ?? undefined} headline={real.verdict}>
      <Box>
        <div style={{ width: 1920, height: 1080, transformOrigin: "0 0", transform: `scale(${PICTURE.width / 1920})` }}>
          <Freeze frame={Math.max(frame, wakes)}>
            <Clip3d scene={scene} beat={beat} />
          </Freeze>
        </div>
      </Box>
      <div style={{ position: "absolute", left: TEXT.left, top: PICTURE.top - 6, width: TEXT.width }}>
        <div style={{ opacity: cards }}>
          <div style={{ fontFamily: theme.fonts.mono, fontSize: 24, fontWeight: 600, letterSpacing: 2, color: pal.inkSoft }}>OFFICIAL SCORECARDS</div>
          <div style={{ marginTop: 6, display: "flex", gap: 34, fontFamily: theme.fonts.mono, fontSize: 46, fontWeight: 700 }}>
            {real.cards.map((card, i) => (
              <span key={i}>{card.replace("-", "–")}</span>
            ))}
          </div>
        </div>
        <div style={{ opacity: quote, marginTop: 34, paddingTop: 26, borderTop: `1.5px solid ${pal.ink}` }}>
          <div style={{ fontFamily: theme.fonts.editorial, fontStyle: "italic", fontSize: 48, lineHeight: 1.24 }}>“{real.quote}”</div>
          <div style={{ marginTop: 12, fontFamily: theme.fonts.mono, fontSize: 24, letterSpacing: 1.4, color: pal.inkSoft }}>
            {real.quoted?.toUpperCase()}
          </div>
        </div>
        <div style={{ marginTop: 30, paddingTop: 20, borderTop: `1.5px solid ${pal.ink}`, fontSize: 25, lineHeight: 1.4, fontFamily: theme.fonts.display, color: pal.inkSoft, opacity: cards }}>
          {real.note}
        </div>
      </div>
      <Print left={TEXT.left} top={934} width={TEXT.width} lines={7} from={6} />
    </Page>
  );
};

/** The page with nothing where the picture should be, and the argument struck out of it. */
const MissedPage: React.FC<{ struck: number; says: number }> = ({ struck, says }) => {
  if (!timeline) return null;
  const top = PICTURE.top + 4;
  return (
    <Page date={inWords(timeline.planned)} headline={inWords(timeline.planned)}>
      <Box />
      <Print left={TEXT.left} top={top} width={TEXT.width} lines={23} from={2} />
      <div
        style={{
          position: "absolute",
          left: TEXT.left - 14,
          top: top - 16,
          width: TEXT.width + 28,
          height: (23 * 25 + 14) * struck,
          backgroundColor: theme.surfaces.record.band,
          color: theme.surfaces.record.bandInk,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            height: 23 * 25 + 14,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            textAlign: "center",
            fontFamily: theme.fonts.editorial,
            fontSize: 80,
            fontWeight: 500,
            lineHeight: 1.15,
            opacity: says,
          }}
        >
          Left out,
          <br />
          on purpose
        </div>
      </div>
    </Page>
  );
};

/** Every year between the two pages, newest first. */
const between = () => {
  if (!timeline) return [];
  const [last, first] = [timeline.fought, timeline.planned].map((d) => Number(d.slice(0, 4)));
  return new Array(last - first - 1).fill(0).map((_, i) => last - 1 - i);
};
const TURNS = scene.sounds.filter((s) => s.sound === "press")[1].at + 0.1;

const TheyMet: Part = ({ beat, t }) => {
  const out = go(t, 0.7, 3.1);
  const scale = Math.exp(Math.log(FILLS) * (1 - out));
  const swing = Math.sin(Math.PI * out);
  return (
    <AbsoluteFill style={{ backgroundColor: pal.bg, perspective: 2600 }}>
      <AbsoluteFill
        style={{
          transformOrigin: `${PIVOT.x}px ${PIVOT.y}px`,
          transform: `scale(${scale * (1 + 0.012 * go(t, 3.1, 9))}) rotateX(${5 * swing}deg) rotateZ(${-1.6 * swing}deg)`,
        }}
      >
        <FrontPage beat={beat} t={t} />
      </AbsoluteFill>
      <TurnBack t={beat.start_sec + t} from={TURNS} years={between()}>
        <MissedPage struck={0} says={0} />
      </TurnBack>
    </AbsoluteFill>
  );
};

// --- The first date -----------------------------------------------------------------------------

const TheFirstDate: Part = ({ beat, t }) => {
  const [, argued, left] = beat.lines.map((_, i) => lineAt(beat, i));
  const long = beat.end_sec - beat.start_sec;
  const leans = go(t, argued - 0.5, argued + 0.9) * (1 - go(t, left + 1.6, long - 0.6));
  // Into the empty box, until there is nothing on the screen but paper.
  const into = Math.pow(go(t, left + 1.7, long + 0.35), 1.5);
  const box = { x: PICTURE.left + PICTURE.width / 2, y: PICTURE.top + PICTURE.height / 2 };
  const scale = (1 + 0.08 * leans) * Math.exp(Math.log(2.75) * into);
  const at = { x: 960 + (box.x - 960) * go(t, left + 1.4, left + 2.4), y: 380 + (box.y - 380) * go(t, left + 1.4, left + 2.4) };
  const centre = { x: (960 - at.x) * into, y: (560 - at.y) * into };
  return (
    <AbsoluteFill style={{ backgroundColor: pal.bg }}>
      <AbsoluteFill style={{ transform: `translate(${centre.x}px, ${centre.y}px)` }}>
        <AbsoluteFill style={{ transformOrigin: `${at.x}px ${at.y}px`, transform: `scale(${scale})` }}>
          <TurnBack t={beat.start_sec + t} from={TURNS} years={between()}>
            <MissedPage struck={go(t, left + 0.15, left + 1.0)} says={go(t, left + 0.75, left + 1.25)} />
          </TurnBack>
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// --- The years between ----------------------------------------------------------------------------

/** Whose fights these are, and how they add up. Counted from the same list the figures are placed by. */
const Tally: React.FC<{ who: "a" | "b"; count: string; opacity: number }> = ({ who, count, opacity }) => (
  <div
    style={{
      position: "absolute",
      right: 96,
      top: 172,
      padding: "14px 30px 18px",
      backgroundColor: pal.bg,
      borderLeft: `6px solid ${ownerColorPaper[who]}`,
      fontFamily: theme.fonts.editorial,
      color: pal.ink,
      opacity,
    }}
  >
    <div style={{ fontSize: 36, fontStyle: "italic", color: ownerColorPaper[who], fontWeight: 600 }}>{who === "a" ? nameA : nameB}</div>
    <div style={{ fontSize: 58, fontWeight: 600, lineHeight: 1.15 }}>{count}</div>
  </div>
);

const TheYears: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  if (!timeline) return null;
  const at = (name: string) => {
    const spot = anchorAt(yearAnchors as Anchors, name, beat.start_sec + t, fps);
    return spot && { x: spot.x, y: Math.max(spot.y, 176) };
  };
  const [first, after, once, other] = beat.lines.map((_, i) => lineAt(beat, i));
  const hits = soundsIn(scene, beat, "punch_head");
  const { planned } = timeline;
  const stoppage = (b: (typeof timeline.a.bouts)[number]) => b.result === "win" && b.how === "stoppage";
  const early = timeline.a.bouts.filter((b) => b.date < planned && stoppage(b));
  const later = timeline.a.bouts.filter((b) => b.date >= planned);
  const lost = later.find((b) => b.result === "loss" && b.how === "stoppage");
  const wins = timeline.b.bouts.filter((b) => b.result === "win").length;
  const down = hits[hits.length - 1];
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="paper" />
      <SketchLabel at={at("missed")} text="the date they missed" color={pal.ink} size={46} opacity={go(t, first - 0.4, first) * (1 - go(t, first + 0.7, first + 1.0))} />
      {early.map((bout, n) => (
        <SketchLabel
          key={bout.date}
          at={at(`stopped_${n}`)}
          text={bout.opponent}
          color={pal.ink}
          size={36}
          opacity={go(t, hits[n], hits[n] + 0.12) * (1 - go(t, after - 0.3, after + 0.2))}
        />
      ))}
      {lost && (
        <SketchLabel at={beside(at("knocked_out"), 420, 40)} text={`${lost.opponent}, ${lost.date.slice(0, 4)}`} color={pal.ink} size={40} opacity={go(t, down + 0.1, down + 0.3) * (1 - go(t, down + 1.1, down + 1.4))} />
      )}
      <Tally
        who="a"
        count={`${later.filter(stoppage).length} stoppage wins in ${later.length} fights`}
        opacity={go(t, after + 1.3, after + 1.8) * (1 - go(t, once + 0.8, once + 1.2))}
      />
      <Tally who="b" count={`${timeline.b.bouts.length} fights, ${wins} wins`} opacity={go(t, other + 0.7, other + 1.2)} />
    </>
  );
};

// --- The one they missed ----------------------------------------------------------------------------

const TheOneTheyMissed: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const at = (name: string) => {
    const spot = anchorAt(missedAnchors as Anchors, name, beat.start_sec + t, fps);
    return spot && { x: spot.x, y: Math.max(spot.y, 150) };
  };
  const [saw, missed] = beat.lines.map((_, i) => lineAt(beat, i));
  const [one, two] = soundsIn(scene, beat, "lights");
  const ends = beat.end_sec - beat.start_sec;
  // The house lights go down as the ring goes up. Then two banks of lamps come on.
  const dark = 0.66 * go(t, one - 1.9, one - 0.5) * (1 - 0.5 * go(t, one, one + 0.12)) * (1 - go(t, two, two + 0.14));
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <AbsoluteFill style={{ backgroundColor: theme.surfaces.record.band, opacity: dark }} />
      <Vignette surface="paper" />
      <SketchLabel at={beside(at("met"), 420, 40)} text="the fight they saw" color={pal.ink} size={46} opacity={go(t, saw + 0.1, saw + 0.5) * (1 - go(t, saw + 1.8, saw + 2.2))} />
      <SketchLabel at={at("missed")} text="the fight they missed" color={pal.ink} size={52} opacity={go(t, missed + 0.1, missed + 0.5) * (1 - go(t, one - 1.0, one - 0.5))} />
      <AbsoluteFill style={{ backgroundColor: pal.bg, opacity: go(t, ends - 1.0, ends - 0.1) }} />
    </>
  );
};

// ----------------------------------------------------------------------------------------------------

const BEATS: Record<string, Part> = {
  they_met: TheyMet,
  the_first_date: TheFirstDate,
  the_years_between: TheYears,
  the_one_they_missed: TheOneTheyMissed,
};

export const tooLate3dScene = scene;

/** Scene 2 in 3D: the fight that happened, on a front page, and the ring they never shared. `voice` picks the soundtrack. */
export const Film3dTooLate: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
  <FilmPlayer
    scene={voice ? { ...scene, audio_filename: scene.audio_filename.replace(".m4a", `_${voice}.m4a`) } : scene}
    showCaptions={showCaptions}
    codex
    draw={(beat, t) => {
      const Draw = BEATS[beat.beat_id];
      return Draw ? <Draw beat={beat} t={t} /> : null;
    }}
  />
);
