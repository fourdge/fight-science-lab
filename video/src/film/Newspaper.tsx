import React from "react";
import { AbsoluteFill } from "remotion";
import { theme } from "../theme";
import { go } from "./timing";

/**
 * Pages of a newspaper that never existed. There is no paper's name on them and nothing invented in the headlines: only
 * dates, results and a quoted line from the scene file. The rest is print nobody can read.
 */
const pal = theme.surfaces.paper;

/** Where the picture goes on every page, so that turning one page puts a new picture exactly over the last. */
export const PICTURE = { left: 110, top: 348, width: 1000, height: 562.5 };
export const TEXT = { left: 1160, width: 650 };

/** How long each line of print is, in hundredths of its column. */
const LONG = [98, 94, 99, 91, 97, 62, 95, 99, 92, 96, 98, 44];

export const Print: React.FC<{ left: number; top: number; width: number; lines: number; from?: number; pitch?: number }> = ({
  left,
  top,
  width,
  lines,
  from = 0,
  pitch = 25,
}) => (
  <>
    {new Array(lines).fill(0).map((_, i) => (
      <div
        key={i}
        style={{
          position: "absolute",
          left,
          top: top + i * pitch,
          width: (width * LONG[(i + from) % LONG.length]) / 100,
          height: 9,
          backgroundColor: pal.ink,
          opacity: 0.36,
        }}
      />
    ))}
  </>
);

/** The sheet, its headline, and the rules over and under it. */
export const Page: React.FC<{ date: string; right?: string; headline: string; children?: React.ReactNode }> = ({
  date,
  right,
  headline,
  children,
}) => (
  <AbsoluteFill style={{ backgroundColor: pal.bg, color: pal.ink }}>
    <div style={{ position: "absolute", left: 110, right: 110, top: 146, borderTop: `5px solid ${pal.ink}`, borderBottom: `1.5px solid ${pal.ink}`, height: 6 }} />
    <div
      style={{
        position: "absolute",
        left: 110,
        right: 110,
        top: 166,
        display: "flex",
        justifyContent: "space-between",
        fontFamily: theme.fonts.editorial,
        fontSize: 32,
        fontStyle: "italic",
      }}
    >
      <span>{date}</span>
      <span>{right}</span>
    </div>
    <div style={{ position: "absolute", left: 110, right: 110, top: 214, borderTop: `1.5px solid ${pal.ink}` }} />
    <div
      style={{
        position: "absolute",
        left: 106,
        right: 110,
        top: 222,
        fontFamily: theme.fonts.editorial,
        fontSize: 94,
        fontWeight: 600,
        letterSpacing: -2,
        lineHeight: 1.12,
        whiteSpace: "nowrap",
      }}
    >
      {headline}
    </div>
    <Print left={110} top={934} width={480} lines={7} from={3} />
    <Print left={630} top={934} width={480} lines={7} from={8} />
    {children}
  </AbsoluteFill>
);

/** A box ruled off for a picture, with four thin rules round it. */
export const Box: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "absolute", ...PICTURE, overflow: "hidden", backgroundColor: pal.bg }}>
    {children}
    {children
      ? <div style={{ position: "absolute", inset: 0, border: `3px solid ${pal.ink}` }} />
      : [0, 9, 18, 27].map((inset) => (
          <div key={inset} style={{ position: "absolute", inset, border: `${inset === 0 ? 4 : 2}px solid ${pal.ink}` }} />
        ))}
  </div>
);

/** One page swung over on its spine, from the left. `k` runs from 0, not there yet, to 1, lying flat. */
export const Turned: React.FC<{ k: number; children: React.ReactNode }> = ({ k, children }) => {
  if (k <= 0.001) return null;
  const angle = -98 * (1 - k);
  return (
    <AbsoluteFill style={{ perspective: 2600, perspectiveOrigin: "50% 46%" }}>
      <AbsoluteFill style={{ transformOrigin: "0% 50%", transform: `rotateY(${angle}deg)`, backfaceVisibility: "hidden" }}>
        {children}
        {k < 1 && (
          <AbsoluteFill
            style={{ background: `linear-gradient(90deg, rgba(24,22,20,${0.34 * (1 - k)}), rgba(24,22,20,${0.10 * (1 - k)}))` }}
          />
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** A year going past, too quickly to read more than its number. */
export const YearPage: React.FC<{ year: number }> = ({ year }) => (
  <AbsoluteFill style={{ backgroundColor: pal.bg, color: pal.ink }}>
    <div style={{ position: "absolute", left: 110, right: 110, top: 146, borderTop: `5px solid ${pal.ink}`, borderBottom: `1.5px solid ${pal.ink}`, height: 6 }} />
    <div
      style={{
        position: "absolute",
        left: 96,
        top: 130,
        fontFamily: theme.fonts.editorial,
        fontSize: 460,
        fontWeight: 600,
        letterSpacing: -14,
        lineHeight: 1.12,
        fontVariantNumeric: "lining-nums",
      }}
    >
      {year}
    </div>
    {[0, 1, 2].map((column) => (
      <Print key={column} left={110 + column * 580} top={690} width={540} lines={13} from={column * 5 + (year % 7)} />
    ))}
  </AbsoluteFill>
);

/** The pages turned back so far, at second `t` of the scene. The last one to land is `children`. */
export const TurnBack: React.FC<{ t: number; from: number; years: readonly number[]; children: React.ReactNode }> = ({
  t,
  from,
  years,
  children,
}) => {
  const each = 0.25;
  const k = (n: number) => go(t, from + n * each, from + n * each + 0.55);
  return (
    <>
      {years.map((year, n) => (
        <Turned key={year} k={k(n)}>
          <YearPage year={year} />
        </Turned>
      ))}
      <Turned k={k(years.length)}>{children}</Turned>
    </>
  );
};
