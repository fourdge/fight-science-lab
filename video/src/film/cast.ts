import film3dScenesRaw from "../data/film3dScenes.json";
import simulationRaw from "../data/simulation.json";
import storyRaw from "../data/story.json";
import { theme } from "../theme";
import type { Film3dScene, SimulationData, StoryData } from "../types";

const { fighter_a, fighter_b } = (simulationRaw as unknown as SimulationData).fighters;
const titleCase = (name: string) => name.charAt(0) + name.slice(1).toLowerCase();

export const story = storyRaw as unknown as StoryData;
export const nameA = titleCase(fighter_a.short_name);
export const nameB = titleCase(fighter_b.short_name);
const era = ({ era_start_year, era_end_year }: typeof fighter_a) => `${era_start_year}–${era_end_year}`;
export const eraA = era(fighter_a);
export const eraB = era(fighter_b);

/** Who a fight, a round or a dot belongs to (Carbon surface). */
export const ownerColor = {
  a: theme.fighters.a.carbon,
  b: theme.fighters.b.carbon,
  draw: theme.fighters.draw.carbon,
  even: theme.fighters.draw.carbon,
} as const;

/** Who a fight, a round or a dot belongs to (Paper surface). */
export const ownerColorPaper = {
  a: theme.fighters.a.paper,
  b: theme.fighters.b.paper,
  draw: theme.fighters.draw.paper,
  even: theme.fighters.draw.paper,
} as const;

export const find3dScene = (id: string): Film3dScene =>
  (film3dScenesRaw as unknown as Film3dScene[]).find((s) => s.scene_id === id) as Film3dScene;
