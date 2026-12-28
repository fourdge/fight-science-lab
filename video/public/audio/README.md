# Drop-in Narration Audio (`video/public/audio/`)

Place narration audio in this folder matching `narration_audio_filename` in `storyboard/scenes.yaml` (or regenerate automatically via `make narrate`):

- `pilot_scenes_1_2_narration.mp3` (full 85-second Scenes 1–2 voiceover track, frame-synced to every beat timestamp in `storyboard/scenes.yaml`)

After replacing audio (e.g., with a studio voiceover), run `make sync-assets` so `PilotScenes1And2` mounts the track automatically.
