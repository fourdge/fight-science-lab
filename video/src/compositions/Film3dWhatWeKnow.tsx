import React from "react";
import { AbsoluteFill, Freeze, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import anotherNightAnchors from "../data/anchors/what_we_know_another_night.json";
import tableAnchors from "../data/anchors/what_we_know_the_judges.json";
import skyAnchors from "../data/anchors/what_we_know_second_night.json";
import supposeAnchors from "../data/anchors/what_we_know_suppose.json";
import fanAnchors from "../data/anchors/what_we_know_wrong_numbers.json";
import { BrandMark } from "../film/BrandMark";
import { find3dScene, nameA, nameB, ownerColor, ownerColorPaper, story } from "../film/cast";
import { anchorAt, Clip3d, type Anchors } from "../film/Clip3d";
import { FilmPlayer } from "../film/FilmPlayer";
import { MARKS } from "../film/marks";
import { MoveLabels } from "../film/MoveLabels";
import { Vignette } from "../film/Overlays";
import { Pinned } from "../film/Pinned";
import { SketchLabel } from "../film/SketchLabel";
import { At } from "../film/At";
import { go, lineAt, soundsIn } from "../film/timing";
import { theme } from "../theme";
import type { FilmBeat } from "../types";

const scene = find3dScene("what_we_know");
const PAL = theme.surfaces.carbon;
const PAPER = theme.surfaces.paper;
const usual = story.reading.usual_of_100;
const worlds = story.how_sure.each_world.length;

type Part = React.FC<{ beat: FilmBeat; t: number }>;

const mono: React.CSSProperties = {
  fontFamily: theme.fonts.mono,
  fontSize: 26,
  fontWeight: 600,
  letterSpacing: 1.4,
  textTransform: "uppercase",
  whiteSpace: "nowrap",
};
const numeral: React.CSSProperties = { fontFamily: theme.fonts.mono, fontWeight: 700, letterSpacing: -6, lineHeight: 1 };
const editorial: React.CSSProperties = { fontFamily: theme.fonts.editorial, fontWeight: 500 };

/** The words beside a moment in the film, read off the picture itself. */
const useCount = (anchors: unknown, seconds: number): number[] => {
  const { fps } = useVideoConfig();
  return (anchors as Anchors)[String(Math.round(seconds * fps))]?.count ?? [];
};

// --- The odds ---------------------------------------------------------------------------------------

const Odds: React.FC<{ x: number; count: number; who: "a" | "b"; opacity: number }> = ({ x, count, who, opacity }) => (
  <At x={x} y={330} opacity={opacity}>
    <div style={{ isolation: "isolate", position: "relative" }}>
      {/* Shade, so that the ropes behind don't run through the words. */}
      <div style={{ position: "absolute", inset: "-70px -110px", zIndex: -1, background: "radial-gradient(closest-side, rgba(17,19,21,0.94) 45%, rgba(17,19,21,0) 100%)" }} />
      <div style={{ ...editorial, fontSize: 46, color: PAL.ink }}>{who === "a" ? nameA : nameB}</div>
      <div style={{ ...numeral, fontSize: 230, color: ownerColor[who] }}>{count}</div>
      <div style={{ marginTop: 14, fontSize: 32, color: PAL.inkSoft }}>wins in 100 fights</div>
    </div>
  </At>
);

const WhoWins: Part = ({ beat, t }) => {
  const best = lineAt(beat, 1);
  const [b, a] = [best + 2.2, best + 4.6]; // as David gets to each number
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="carbon" />
      <Odds x={262} count={usual.b_win} who="b" opacity={go(t, b, b + 0.35)} />
      <Odds x={1658} count={usual.a_win} who="a" opacity={go(t, a, a + 0.35)} />
      <At x={960} y={148} opacity={go(t, a + 0.7, a + 1.1)}>
        <span style={{ ...mono, color: PAL.inkSoft }}>and {usual.draw} draws</span>
      </At>
      <AbsoluteFill style={{ backgroundColor: PAL.bg, opacity: 1 - go(t, 0, 0.6) }} />
    </>
  );
};

// --- Two nights we imagined ---------------------------------------------------------------------------

const Imagined: Part = ({ beat, t }) => (
  <>
    <Clip3d scene={scene} beat={beat} />
    <Vignette surface="carbon" />
    <MoveLabels beat={beat} t={t} />
  </>
);

/** The last frame of the clip, and the paper it turns out to have been drawn on, coming in over it like light. */
const DontBet: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const before = scene.beats[scene.beats.indexOf(beat) - 1];
  const frames = Math.round((before.end_sec - before.start_sec) * fps);
  const swept = -26 + 130 * go(t, 0.1, 1.2); // how far across the soft edge is, in percent
  const mask = `linear-gradient(98deg, #000 ${swept}%, transparent ${swept + 24}%)`;
  return (
    <>
      {swept < 104 && (
        <Freeze frame={frames - 1}>
          <OffthreadVideo muted src={staticFile(`clips/${scene.scene_id}_${before.beat_id}.mp4`)} style={{ width: "100%", height: "100%" }} />
        </Freeze>
      )}
      <AbsoluteFill style={swept < 104 ? { maskImage: mask, WebkitMaskImage: mask } : undefined}>
        <Clip3d scene={scene} beat={beat} />
        <Vignette surface="paper" />
      </AbsoluteFill>
    </>
  );
};

// --- For real, twice ------------------------------------------------------------------------------------

const PER_ROW = 14; // bundles of five

/** One pencil stroke for every punch, four and then one across. */
const Tally: React.FC<{ count: number; color: string }> = ({ count, color }) => {
  const [wide, high] = [40, 44];
  const strokes = Array.from({ length: Math.ceil(count) }, (_, n) => {
    const bundle = Math.floor(n / 5);
    const [x, y] = [(bundle % PER_ROW) * wide, Math.floor(bundle / PER_ROW) * high];
    const k = n % 5;
    const wobble = 1.6 * Math.sin(n * 12.9);
    return k < 4 ? `M ${x + 4 + k * 7} ${y + 3 + wobble} l ${wobble} 30` : `M ${x - 1} ${y + 26 + wobble} L ${x + 31} ${y + 9 - wobble}`;
  });
  return (
    <svg width={PER_ROW * wide} height={high * 4} viewBox={`-3 0 ${PER_ROW * wide} ${high * 4}`}>
      <path d={strokes.join(" ")} fill="none" stroke={color} strokeWidth={3} strokeLinecap="round" />
    </svg>
  );
};

const day = (iso: string) => new Date(`${iso}T12:00:00Z`).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric", timeZone: "UTC" });

const TwoNights: Part = ({ beat, t }) => {
  const drawn = soundsIn(scene, beat, "pencil");
  const { man, nights } = story.nights.rematch;
  const opens = soundsIn(scene, beat, "punch_miss")[0];
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="paper" />
      {nights.map((night, n) => {
        const k = go(t, drawn[n], drawn[n] + (n ? 0.95 : 1.5));
        const shown = go(t, opens + 0.4 + 0.5 * n, opens + 0.8 + 0.5 * n);
        return (
          <div key={night.date} style={{ position: "absolute", left: [104, 1000][n], top: 738, opacity: shown, color: PAPER.ink }}>
            <div style={{ ...mono, letterSpacing: 0.4, color: PAPER.inkSoft }}>{day(night.date)}</div>
            <div style={{ display: "flex", gap: 26, marginTop: 8, opacity: go(t, drawn[n], drawn[n] + 0.3) }}>
              <div style={{ width: 226 }}>
                <div style={{ ...numeral, fontSize: 112 }}>{Math.round(night.landed * k)}</div>
                <div style={{ marginTop: 4, fontFamily: theme.fonts.display, fontSize: 28 }}><span style={{ textTransform: "capitalize" }}>{man}</span> landed</div>
              </div>
              <Tally count={night.landed * k} color={PAPER.ink} />
            </div>
          </div>
        );
      })}
    </>
  );
};

// --- Another night ------------------------------------------------------------------------------------------

const AnotherNight: Part = ({ beat, t }) => {
  const [changed = 0] = useCount(anotherNightAnchors, beat.start_sec + t);
  const [gave, times] = [lineAt(beat, 0), lineAt(beat, 1)];
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="carbon" />
      <div style={{ position: "absolute", left: 1290, top: 300, width: 560, color: PAL.ink }}>
        <div style={{ ...editorial, fontSize: 48, lineHeight: 1.2, opacity: go(t, gave + 2.4, gave + 2.9) }}>
          The same 100 fights, each on a different night
        </div>
        <div style={{ marginTop: 34, opacity: go(t, times - 0.1, times + 0.2) }}>
          <div style={{ ...numeral, fontSize: 224, letterSpacing: -8 }}>{changed}</div>
          <div style={{ marginTop: 14, display: "flex", alignItems: "center", gap: 18, fontFamily: theme.fonts.display, fontSize: 38 }}>
            <span style={{ width: 30, height: 30, backgroundColor: "#E9DFC9" }} />
            changed result
          </div>
        </div>
      </div>
    </>
  );
};

// --- Two hundred answers --------------------------------------------------------------------------------------

const WrongNumbers: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const now = beat.start_sec + t;
  const [drawn = 0] = useCount(fanAnchors, now);
  const [, ranges, guess] = beat.lines.map((_, i) => lineAt(beat, i));
  const [tick] = soundsIn(scene, beat, "tick");
  const [low, , high] = story.how_sure.a_win_pct_p10_p50_p90;
  const at = (name: string) => anchorAt(fanAnchors as unknown as Anchors, name, now, fps);
  const leaves = 1 - go(t, guess + 0.3, guess + 0.7); // the last number needs a moment to be read
  const marks = [3.0, 3.9].map((at) => go(t, ranges + at, ranges + at + 0.3) * leaves); // as he says each one
  const ends = go(t, ranges - 0.6, ranges - 0.1) * leaves;
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="carbon" />
      <div style={{ position: "absolute", left: theme.layout.safeX, top: 300, width: 400, isolation: "isolate", color: PAL.ink, opacity: go(t, tick - 0.1, tick + 0.2) * (1 - go(t, guess - 0.9, guess - 0.5)) }}>
        <div style={{ position: "absolute", inset: "-50px -70px -50px -120px", zIndex: -1, background: "radial-gradient(closest-side, rgba(17,19,21,0.94) 50%, rgba(17,19,21,0) 100%)" }} />
        <div style={{ ...numeral, fontSize: 130 }}>{drawn}</div>
        <div style={{ marginTop: 10, fontFamily: theme.fonts.display, fontSize: 32, lineHeight: 1.3 }}>answers, each with our numbers a little different</div>
      </div>
      <SketchLabel at={at("none")} offset={[-14, 34]} text={`${nameA} wins none`} color={PAL.inkSoft} opacity={ends} surface="carbon" size={28} />
      <SketchLabel at={at("all")} offset={[14, 34]} text={`${nameA} wins them all`} color={PAL.inkSoft} opacity={ends} surface="carbon" size={28} />
      <SketchLabel at={at("low")} offset={[-6, -12]} text={`wins ${Math.round(low)}`} color={PAL.ink} opacity={marks[0]} surface="carbon" size={42} />
      <SketchLabel at={at("high")} offset={[6, -12]} text={`wins ${Math.round(high)}`} color={PAL.ink} opacity={marks[1]} surface="carbon" size={42} />
    </>
  );
};

// --- The table: three cards, then our own ------------------------------------------------------------------------

const CARD = { wide: 600, high: 840 };
const FORM = { wide: 1440, high: 801 };

const Card: React.FC<{ judge: number }> = ({ judge }) => (
  <div style={{ padding: "34px 40px", height: "100%", boxSizing: "border-box", color: PAPER.ink }}>
    <div style={{ ...editorial, fontSize: 54, textAlign: "center" }}>Judge {judge}</div>
    <div style={{ display: "flex", marginTop: 16, ...mono, fontSize: 36, letterSpacing: 0, textTransform: "none", borderBottom: `3px solid ${PAPER.ink}`, paddingBottom: 6 }}>
      <span style={{ width: 80 }} />
      <span style={{ flex: 1, textAlign: "center", color: ownerColorPaper.b }}>{nameB}</span>
      <span style={{ flex: 1, textAlign: "center", color: ownerColorPaper.a }}>{nameA}</span>
    </div>
    {Array.from({ length: 12 }, (_, n) => (
      <div key={n} style={{ display: "flex", height: 47, borderBottom: `2px solid ${PAPER.hairline}`, fontFamily: theme.fonts.mono, fontSize: 36, color: PAPER.inkSoft }}>
        <span style={{ width: 80 }}>{n + 1}</span>
        <span style={{ flex: 1, borderLeft: `2px solid ${PAPER.hairline}` }} />
        <span style={{ flex: 1, borderLeft: `2px solid ${PAPER.hairline}` }} />
      </div>
    ))}
  </div>
);

/** They stay on the table as the camera slides on to the form. */
const Cards: React.FC<{ frame: number }> = ({ frame }) => (
  <>
    {[1, 2, 3].map((judge) => (
      <Pinned key={judge} anchors={tableAnchors as unknown as Anchors} name={`card${judge - 1}`} frame={frame} {...CARD}>
        <Card judge={judge} />
      </Pinned>
    ))}
  </>
);

const TheJudges: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const frame = Math.round((beat.start_sec + t) * fps);
  const says = lineAt(beat, 0);
  const far = Math.round((worlds * story.how_sure.holds_in_pct_of_worlds.most_fights_go_the_distance) / 100);
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Cards frame={frame} />
      <Vignette surface="carbon" />
      <At x={960} y={136} opacity={go(t, says + 1.9, says + 2.3) * (1 - go(t, beat.end_sec - beat.start_sec - 0.35, beat.end_sec - beat.start_sec))}>
        <span style={{ ...editorial, fontSize: 50, color: PAL.ink }}>
          In <b style={{ fontWeight: 700 }}>{far}</b> of {worlds} re-runs, most fights went to the judges
        </span>
      </At>
    </>
  );
};

/** Done by hand, so that it is plain who marked it. */
const Tick: React.FC<{ met: boolean; drawn: number; size?: number }> = ({ met, drawn, size = 46 }) => (
  <svg width={size} height={size} viewBox="0 0 44 44" style={{ flex: "none", overflow: "visible" }}>
    <path
      d={met ? "M6 24 C 11 28, 15 33, 17 38 C 22 24, 31 11, 42 3" : "M8 8 C 18 18, 27 27, 37 37 M36 7 C 27 17, 17 27, 8 38"}
      fill="none"
      stroke={PAPER.ink}
      strokeWidth={5}
      strokeLinecap="round"
      pathLength={1}
      strokeDasharray={`${drawn} 1`}
      opacity={drawn > 0.01 ? 1 : 0}
    />
  </svg>
);

const FinalTest: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const [kept, picked, failed, ideas] = beat.lines.map((_, i) => lineAt(beat, i));
  const [stamp] = soundsIn(scene, beat, "step_heavy");
  const { final_test: test } = story;
  const met = MARKS.filter(({ mark }) => test.met[mark]).length;
  const last = go(t, ideas, ideas + 0.6);
  const ink = go(t, 0.35, 0.9);
  const rule = `2px solid ${PAPER.hairline}`;
  const frame = Math.round((beat.start_sec + t) * fps);
  const heading: React.CSSProperties = { ...editorial, fontSize: 38, whiteSpace: "nowrap", paddingBottom: 10, borderBottom: `3px solid ${PAPER.ink}` };
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      {t < 1.5 && <Cards frame={frame} />}
      <Vignette surface="carbon" />
      <Pinned anchors={tableAnchors as unknown as Anchors} name="form" frame={frame} {...FORM}>
        <div style={{ position: "relative", height: "100%", fontFamily: theme.fonts.display, color: PAPER.ink, opacity: ink }}>
          <div style={{ position: "absolute", left: 60, top: 40, width: 620, opacity: 1 - 0.55 * last }}>
            <div style={{ ...heading, display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
              <span>Real fights we kept back</span>
              <span style={{ fontFamily: theme.fonts.display, fontSize: 28, opacity: go(t, picked, picked + 0.4) }}>wins in 100</span>
            </div>
            {test.fights.map(({ winner, opponent, year, gave_of_100 }, i) => (
              <div key={opponent} style={{ display: "flex", alignItems: "center", gap: 18, height: 98, borderBottom: rule, opacity: go(t, kept + 0.4 + i * 0.35, kept + 0.8 + i * 0.35) }}>
                <Tick met drawn={go(t, picked + 0.15 + i * 0.36, picked + 0.45 + i * 0.36)} />
                <div style={{ flex: 1, whiteSpace: "nowrap" }}>
                  <div style={{ fontSize: 31, lineHeight: 1.2, fontWeight: 600 }}>
                    <span style={{ color: ownerColorPaper[winner] }}>{winner === "a" ? nameA : nameB}</span> beat {opponent}
                  </div>
                  <div style={{ fontFamily: theme.fonts.mono, fontSize: 28, lineHeight: 1.2, color: PAPER.inkSoft }}>{year}</div>
                </div>
                <div style={{ ...numeral, fontSize: 54, letterSpacing: -2, opacity: go(t, picked + 0.15 + i * 0.36, picked + 0.5 + i * 0.36) }}>{gave_of_100}</div>
              </div>
            ))}
          </div>
          <div style={{ position: "absolute", left: 730, top: 40, width: 650 }}>
            <div style={{ ...heading, display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
              <span>Our pass marks</span>
              <span style={{ fontFamily: theme.fonts.mono, fontSize: 30, fontWeight: 700, opacity: go(t, stamp + 0.5, stamp + 0.8) }}>
                {met} of {MARKS.length} met
              </span>
            </div>
            {MARKS.map(({ mark, says }, i) => {
              const when = mark === "winners" ? picked + 1.6 : failed + 0.3 + 0.3 * i; // one at a time, then the stamp
              return (
                <div key={mark} style={{ display: "flex", alignItems: "center", gap: 20, height: 65, borderBottom: rule, fontSize: 32, opacity: go(t, kept + 2.2, kept + 2.8) * (mark === "levers" ? 1 : 1 - 0.55 * last), fontWeight: mark === "levers" && last > 0.5 ? 600 : 400 }}>
                  <Tick met={test.met[mark]} drawn={go(t, when, when + 0.25)} size={38} />
                  {says}
                </div>
              );
            })}
            <div style={{ marginTop: 20, fontSize: 30, lineHeight: 1.36, opacity: last }}>
              Error on who wins each round: <b>{test.round_error.ours.toFixed(3)}</b> with our {test.settings} ideas,{" "}
              <b>{test.round_error.without.toFixed(3)}</b> without them. Lower is better.
            </div>
          </div>
          {t >= stamp - 0.07 && (
            <div
              style={{
                position: "absolute",
                left: 112,
                top: 548,
                padding: "4px 40px 8px",
                border: `9px solid ${theme.colors.alertCrimson}`,
                borderRadius: 12,
                color: theme.colors.alertCrimson,
                fontFamily: theme.fonts.mono,
                fontSize: 122,
                fontWeight: 700,
                letterSpacing: 10,
                lineHeight: 1.1,
                mixBlendMode: "multiply",
                opacity: 0.92,
                transform: `rotate(-6deg) scale(${1 + 0.9 * (1 - go(t, stamp - 0.07, stamp))})`,
              }}
            >
              {test.status === "FAIL" ? "FAILED" : "PASSED"}
            </div>
          )}
        </div>
      </Pinned>
    </>
  );
};

// --- What we think, and what if ------------------------------------------------------------------------------------

const OurOpinion: Part = ({ beat, t }) => {
  const long = beat.end_sec - beat.start_sec;
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="paper" />
      <AbsoluteFill style={{ backgroundColor: PAL.bg, opacity: go(t, long - 0.35, long) }} />
    </>
  );
};

const Suppose: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const now = beat.start_sec + t;
  const [a, , b] = useCount(supposeAnchors, now);
  const [suppose] = beat.lines.map((_, i) => lineAt(beat, i));
  const [tick] = soundsIn(scene, beat, "tick");
  const [dive] = soundsIn(scene, beat, "time_starts").filter((s) => s > tick);
  const leaves = 1 - go(t, dive - 0.35, dive);
  const answer = (name: "usual" | "head", title: string, wins: { a: number; b: number }, says: number, shown: number) => {
    const [top, low] = [`${name}_top`, `${name}_low`].map((k) => anchorAt(supposeAnchors as unknown as Anchors, k, now, fps));
    if (!top || !low) return null;
    return (
      <At x={(top.x + low.x) / 2} y={132} opacity={says * leaves}>
        <div style={{ ...editorial, fontSize: 44, color: PAL.ink }}>{title}</div>
        <div style={{ display: "flex", justifyContent: "center", gap: 64, marginTop: 8, opacity: shown }}>
          {(["b", "a"] as const).map((who) => (
            <div key={who} style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
              <span style={{ ...numeral, fontSize: 92, letterSpacing: -3, color: ownerColor[who] }}>{wins[who]}</span>
              <span style={{ fontSize: 30, color: PAL.inkSoft }}>{who === "a" ? nameA : nameB}</span>
            </div>
          ))}
        </div>
      </At>
    );
  };
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="carbon" />
      {answer("usual", "With the drama left out", { a: usual.a_win, b: usual.b_win }, go(t, 0.2, 0.6), 1)}
      {answer("head", "If it was in his head", { a: a ?? 0, b: b ?? 0 }, go(t, suppose + 0.6, suppose + 1.1), go(t, tick - 0.2, tick + 0.1))}
      <AbsoluteFill style={{ backgroundColor: PAL.bg, opacity: 1 - go(t, 0, 0.35) }} />
    </>
  );
};

// --- One light among a great many ------------------------------------------------------------------------------------

const HowLong: Part = ({ beat, t }) => {
  const { fps } = useVideoConfig();
  const now = beat.start_sec + t;
  const [ours, real, prove] = beat.lines.map((_, i) => lineAt(beat, i));
  const leaves = 1 - go(t, prove - 0.5, prove);
  const page = go(t, prove + 0.9, prove + 1.5);
  return (
    <>
      <Clip3d scene={scene} beat={beat} />
      <Vignette surface="carbon" />
      <SketchLabel
        at={anchorAt(skyAnchors as unknown as Anchors, "home", now, fps)}
        offset={[150, 120]}
        text="One night we imagined"
        color={PAL.ink}
        opacity={go(t, ours + 2.4, ours + 2.9) * leaves}
        surface="carbon"
        size={44}
      />
      <div style={{ position: "absolute", left: 130, top: 640, ...editorial, fontStyle: "italic", fontWeight: 600, fontSize: 44, color: PAL.ink, textShadow: `0 0 24px ${PAL.bg}, 0 0 12px ${PAL.bg}, 0 0 6px ${PAL.bg}`, opacity: go(t, real + 0.3, real + 0.8) * leaves }}>
        {story.facts.fights} we simulated
      </div>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 62% 40% at 50% 47%, rgba(17,19,21,0.92) 30%, rgba(17,19,21,0) 100%)", opacity: page }} />
      <At x={960} y={352} opacity={page}>
        <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 18 }}>
          <BrandMark size={44} surface="carbon" />
          <span style={{ ...mono, letterSpacing: 3, color: PAL.inkSoft }}>Fight Science Lab</span>
        </div>
        <div style={{ ...editorial, marginTop: 26, fontSize: 112, letterSpacing: -2, color: PAL.ink }}>{scene.page_address}</div>
        <div style={{ marginTop: 18, fontSize: 38, color: PAL.inkSoft }}>The numbers, the sources and all the code</div>
      </At>
    </>
  );
};

/** The film is over, labels and all. */
const TheEnd: React.FC = () => {
  const now = useCurrentFrame() / useVideoConfig().fps;
  return <AbsoluteFill style={{ backgroundColor: PAL.bg, opacity: go(now, scene.duration_sec - 0.75, scene.duration_sec - 0.08) }} />;
};

// ----------------------------------------------------------------------------------------------------------------------

const BEATS: Record<string, Part> = {
  who_wins: WhoWins,
  first_night: Imagined,
  dont_bet: DontBet,
  two_nights: TwoNights,
  another_night: AnotherNight,
  wrong_numbers: WrongNumbers,
  the_judges: TheJudges,
  final_test: FinalTest,
  our_opinion: OurOpinion,
  suppose: Suppose,
  second_night: Imagined,
  how_long: HowLong,
};

export const whatWeKnow3dScene = scene;

/** Scene 10 in 3D: the answer, two nights it could have been, and how wrong we may be. `voice` picks the soundtrack. */
export const Film3dWhatWeKnow: React.FC<{ readonly showCaptions: boolean; readonly voice?: string }> = ({ showCaptions, voice }) => (
  <>
    <FilmPlayer
      scene={voice ? { ...scene, audio_filename: scene.audio_filename.replace(".m4a", `_${voice}.m4a`) } : scene}
      showCaptions={showCaptions}
      codex
      draw={(beat, t) => {
        const Draw = BEATS[beat.beat_id];
        return Draw && <Draw beat={beat} t={t} />;
      }}
    />
    <TheEnd />
  </>
);
