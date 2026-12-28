# Drop-in Visual Plates & Micro-Motion Clips (`video/public/assets/`)

Place Nano Banana 3 stylized editorial plates (`.png`, `.jpg`, `.webp`) or Google Flow micro-motion clips (`.mp4`, `.webm`) in this folder matching the `asset_filename` values in `storyboard/scenes.yaml`:

- `scene01_beat01_title_plate.png` (or `.mp4`)
- `scene01_beat02_peak_timeline.png`
- `scene01_beat03_ring_telemetry.png`
- `scene01_beat04_crossover_plate.png`
- `scene02_beat01_hicks_law_plate.png`
- `scene02_beat02_philly_shell_plate.png`
- `scene02_beat03_tornado_plate.png`
- `scene02_beat04_end_slate.png`

After adding files, run `make sync-assets` (or `make simulate`) so `video/src/data/assetManifest.json` updates automatically. Missing assets seamlessly fall back to custom SVG editorial schematic plates.
