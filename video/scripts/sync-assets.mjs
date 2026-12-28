import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const videoRoot = path.resolve(__dirname, "..");

const assetsDir = path.join(videoRoot, "public", "assets");
const audioDir = path.join(videoRoot, "public", "audio");
const outputFile = path.join(videoRoot, "src", "data", "assetManifest.json");

const MEDIA_EXTS = new Set([".png", ".jpg", ".jpeg", ".webp", ".mp4", ".webm", ".mov"]);
const AUDIO_EXTS = new Set([".mp3", ".wav", ".m4a", ".aac", ".ogg"]);

function listFiles(dirPath, allowedExts) {
  if (!fs.existsSync(dirPath)) {
    return [];
  }
  return fs
    .readdirSync(dirPath)
    .filter((name) => {
      if (name.startsWith(".")) return false;
      const ext = path.extname(name).toLowerCase();
      return allowedExts.has(ext);
    })
    .sort();
}

const manifest = {
  assets: listFiles(assetsDir, MEDIA_EXTS),
  audio: listFiles(audioDir, AUDIO_EXTS),
};

fs.mkdirSync(path.dirname(outputFile), { recursive: true });
fs.writeFileSync(outputFile, JSON.stringify(manifest, null, 2) + "\n", "utf8");
console.log(
  `[sync-assets] Indexed ${manifest.assets.length} visual asset(s) and ${manifest.audio.length} audio file(s).`
);
