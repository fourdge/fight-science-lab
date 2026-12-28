// One still from the middle of every scene, so a scene that no longer draws fails the build.
// The filmed clips are too big for this repo. Where one is missing, a grey still stands in for it, and everything
// drawn on top of it (labels, charts, sources, captions) is still checked.
// Usage: node scripts/film-stills.mjs <output folder>
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.resolve(process.argv[2] ?? path.join(root, "out", "film_stills"));
const scenes = JSON.parse(fs.readFileSync(path.join(root, "src", "data", "film3dScenes.json"), "utf8"));
const remotion = (...args) => execFileSync("npx", ["remotion", ...args], { cwd: root, stdio: "inherit" });

const bundle = fs.mkdtempSync(path.join(os.tmpdir(), "film-stills-"));
fs.mkdirSync(out, { recursive: true });
try {
  remotion("bundle", "src/index.ts", "--out-dir", bundle, "--log=error");

  const clips = path.join(bundle, "public", "clips");
  fs.mkdirSync(clips, { recursive: true });
  const missing = scenes
    .flatMap((scene) => scene.shots.map((shot) => path.join(clips, `${scene.scene_id}_${shot}.mp4`)))
    .filter((clip) => !fs.existsSync(clip));
  if (missing.length > 0) {
    const cover = path.join(root, "public", "design", "cover_frozen_punch.jpg");
    const picture = ["-loop", "1", "-framerate", "30", "-t", "60", "-i", cover, "-vf", "scale=960:540,format=gray,format=yuv420p"];
    remotion("ffmpeg", "-v", "error", "-y", ...picture, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "40", missing[0]);
    missing.slice(1).forEach((clip) => fs.copyFileSync(missing[0], clip));
  }

  for (const { scene_id, duration_sec, fps } of scenes) {
    const id = `film3d-${scene_id.replaceAll("_", "-")}`;
    const frame = Math.floor((duration_sec * fps) / 2);
    remotion("still", bundle, id, path.join(out, `${scene_id}.png`), `--frame=${frame}`, "--scale=0.5", "--log=error");
  }
  console.log(`[film-stills] ${scenes.length} scenes drawn into ${out}. ${missing.length} clips were missing.`);
} finally {
  fs.rmSync(bundle, { recursive: true, force: true });
}
