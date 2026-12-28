import type { StoryData } from "../types";

type Mark = keyof StoryData["final_test"]["met"];

/** The six marks we set before the final test, in the words the film uses. */
export const MARKS: { mark: Mark; says: string }[] = [
  { mark: "winners", says: "Who wins each fight" },
  { mark: "rounds", says: "Who wins each round" },
  { mark: "landed", says: "The share of punches that land" },
  { mark: "thrown", says: "How many punches are thrown" },
  { mark: "worst_fight", says: "No fight badly wrong" },
  { mark: "levers", says: "Our ideas beat leaving them out" },
];
