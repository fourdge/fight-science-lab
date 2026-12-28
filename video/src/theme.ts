import { loadFont as loadIbmPlexMono } from "@remotion/google-fonts/IBMPlexMono";
import { loadFont as loadIbmPlexSans } from "@remotion/google-fonts/IBMPlexSans";
import { loadFont as loadNewsreader } from "@remotion/google-fonts/Newsreader";

const newsreader = loadNewsreader("normal", {
  weights: ["400", "500", "600", "700"],
  subsets: ["latin"],
});

loadNewsreader("italic", {
  weights: ["400", "500", "600"],
  subsets: ["latin"],
});

const ibmPlexSans = loadIbmPlexSans("normal", {
  weights: ["400", "500", "600", "700"],
  subsets: ["latin"],
});

const ibmPlexMono = loadIbmPlexMono("normal", {
  weights: ["400", "500", "600", "700"],
  subsets: ["latin"],
});

/**
 * Fight Science Lab — Direction 1: "Codex & Machine" Design System
 *
 * Editorial truth separation by physical surface:
 *   - `paper`  (#F2ECE1): unbleached cotton rag for what we drew or imagined (`ILLUSTRATED`).
 *   - `record` (newsprint grey under a black band): what really happened (`REAL FIGHT`, `REAL STUDY`).
 *                         Drawn on paper, then turned grey by FilmPlayer, so no scene can forget it.
 *   - `carbon` (#111315): matte architectural carbon for computer simulation & probability
 *                         (`SIMULATED`, CAD plan insets, telemetry), and for the two highlight clips (`IMAGINED`),
 *                         which stand beside a simulated result but are not one.
 *
 * Colour-blind safe warm/cool fighter pair:
 *   - Fighter A (Pacquiao): Sanguine Vermilion (#C84B1D on paper, #E86B38 on carbon)
 *   - Fighter B (Mayweather): Prussian Slate   (#1D5B79 on paper, #5CA9CC on carbon)
 *
 * Fonts (all SIL Open Font License 1.1):
 *   - Editorial display: Newsreader
 *   - Analytical sans:   IBM Plex Sans
 *   - Tabular / stamps:  IBM Plex Mono
 */
export type Surface = "paper" | "carbon";

/** What a beat of the film shows, and so which paper it is on and which label it carries. */
export type Shows = "illustrated" | "imagined" | "simulated" | "real_fight" | "real_study";

export const surfaceFor = (shows: Shows): Surface =>
  shows === "simulated" || shows === "imagined" ? "carbon" : "paper";

/** Things that happened, as opposed to things we drew or simulated. */
export const isOnRecord = (shows: Shows): boolean =>
  shows === "real_fight" || shows === "real_study";

export const theme = {
  surfaces: {
    record: {
      /** Multiplied over the paper: cream turns to cold newsprint. */
      tint: "#D7D9E1",
      band: "#181614",
      bandInk: "#F2ECE1",
      bandSoft: "#C9C4BA",
      bandHeight: 120,
      slip: "rgba(222, 222, 218, 0.95)",
    },
    paper: {
      bg: "#F2ECE1",
      elevated: "#FAF6EE",
      panel: "rgba(242, 236, 225, 0.92)",
      ink: "#181614",
      inkSoft: "#5A5349",
      inkMuted: "#756E64",
      hairline: "rgba(24, 22, 20, 0.16)",
      grid: "rgba(24, 22, 20, 0.075)",
      border: "rgba(24, 22, 20, 0.14)",
      flesh: "#E6DEC9",
      fleshMid: "#DBD0BA",
      fleshShade: "#C9BDA6",
      inkStroke: "#231E1A",
      archiveWash: "#4A453E",
      archiveShade: "#332F2A",
    },
    carbon: {
      bg: "#111315",
      elevated: "#191C20",
      panel: "rgba(17, 19, 21, 0.92)",
      ink: "#F0EBE1",
      inkSoft: "#A49F96",
      inkMuted: "#87827A",
      hairline: "rgba(240, 235, 225, 0.16)",
      grid: "rgba(240, 235, 225, 0.07)",
      border: "rgba(240, 235, 225, 0.12)",
      flesh: "#2D323A",
      fleshMid: "#23272E",
      fleshShade: "#1A1D22",
      inkStroke: "#E6E0D4",
    },
  },
  fighters: {
    a: {
      paper: "#C84B1D",
      carbon: "#E86B38",
      tintCarbon: "rgba(232, 107, 56, 0.42)",
      washPaper: "rgba(200, 75, 29, 0.14)",
    },
    b: {
      paper: "#1D5B79",
      carbon: "#5CA9CC",
      tintCarbon: "rgba(92, 169, 204, 0.42)",
      washPaper: "rgba(29, 91, 121, 0.14)",
    },
    draw: {
      paper: "#6E675D",
      carbon: "#7A756C",
    },
  },
  honesty: {
    illustrated: { accent: "#625B51", tag: "ILLUSTRATED" },
    /** A fight that never happened, made of moves that did. Neither man's colour, and not the model's. */
    imagined: { accent: "#E6DFD1", tag: "IMAGINED" },
    simulated: { accent: "#E86B38", tag: "SIMULATED" },
    real_fight: { accent: "#1F5D46", tag: "REAL FIGHT" },
    real_study: { accent: "#1F5D46", tag: "REAL STUDY" },
  },
  // Backward-compatible carbon tokens for existing compositions during staged migration
  colors: {
    obsidianSlate: "#111315",
    obsidianElevated: "#191C20",
    obsidianPanel: "rgba(17, 19, 21, 0.90)",
    obsidianScrim: "rgba(17, 19, 21, 0.94)",
    boneInk: "#F0EBE1",
    boneMuted: "#A49F96",
    boneSubtle: "rgba(240, 235, 225, 0.56)",
    boneHairline: "rgba(240, 235, 225, 0.16)",
    boneGrid: "rgba(240, 235, 225, 0.07)",
    kineticAmber: "#E86B38",
    kineticAmberGlow: "rgba(232, 107, 56, 0.24)",
    kineticAmberWash: "rgba(232, 107, 56, 0.10)",
    tacticalCyan: "#5CA9CC",
    tacticalCyanGlow: "rgba(92, 169, 204, 0.24)",
    tacticalCyanWash: "rgba(92, 169, 204, 0.10)",
    alertCrimson: "#B83B2A",
    alertCrimsonGlow: "rgba(184, 59, 42, 0.28)",
    verifiedEmerald: "#2D7A5B",
    uncertaintyCream: "#E6DFD1",
  },
  fonts: {
    display: `${ibmPlexSans.fontFamily}, "Helvetica Neue", system-ui, sans-serif`,
    editorial: `${newsreader.fontFamily}, "Georgia", "Iowan Old Style", serif`,
    mono: `${ibmPlexMono.fontFamily}, "SF Mono", ui-monospace, monospace`,
  },
  layout: {
    width: 1920,
    height: 1080,
    safeX: 72,
    safeY: 48,
    frameInsetX: 40,
    frameInsetY: 32,
    radiusSm: 2,
    radiusMd: 4,
  },
} as const;

export type Theme = typeof theme;
