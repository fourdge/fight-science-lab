# Data, Media & Upstream Licensing

Fight Science Lab separates **code**, **original datasets/scripts**, **upstream rendering software**, and **third-party media/records** so open-source licensing remains legally clean:

1. **Source Code (`engine/`, `tests/`, `video/src/`, `.github/`, `Makefile`):**
   Licensed under the **MIT License** — see [LICENSE](./LICENSE).

2. **Original Data Schemas, Models, Documentation & Storyboard Scripts (`data/`, `fighters/`, `matchups/`, `sports/`, `docs/`):**
   Licensed under **Creative Commons Attribution 4.0 International (CC-BY-4.0)** (`https://creativecommons.org/licenses/by/4.0/`).
   - *Third-party factual records notice:* Numerical punch counts, official athletic-commission scorecards, and bibliographic metadata cited from primary sources (BoxRec, NSAC/TDLR, CompuBox summaries, peer-reviewed journals) remain subject to their respective source copyrights and terms of use. Contributors must verify source reproduction rights before republishing complete third-party statistical tables.

3. **Remotion Upstream Framework (`video/`):**
   Remotion (`remotion`, `@remotion/cli`, `@remotion/media`) is licensed under the **Remotion License** (`https://github.com/remotion-dev/remotion/blob/main/LICENSE.md`), which is free for individuals and small teams (up to 3 people) and requires a commercial company license beyond that threshold. The MIT license of this repository applies only to our original source code and does not supersede Remotion's upstream terms.

4. **Generated Visual Plates & Narration Audio (`video/public/assets/`, `video/public/audio/`):**
   Heavy binary media assets are excluded from Git history (tracked via checksums in `video/public/media-manifest.json` and distributed via GitHub Releases or regenerated locally). Before commercial or public broadcast redistribution, verify usage terms for generated visual plates and any other voice.
   - *The narrator* is David, an AI voice from [ElevenLabs](https://elevenlabs.io/). His recordings are part of the finished film and are not shared here. [narrator.yaml](./film3d/narrator.yaml) says how they were made.
   - *The sound effects* were made with ElevenLabs too. Its terms allow them inside a film but not on their own, so only the list of what we asked for is here: [sounds.yaml](./film3d/sounds.yaml).
   - *The music* is by [Scott Buckley](https://www.scottbuckley.com.au/), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We cut each piece to length and mixed it under the film. Anyone who shares the film has to keep the credits in [music.yaml](./film3d/music.yaml).
   - *The fighters* start from Blender Studio's "Body Male - Realistic", which is CC0. The drawings, the clips made from them and the cover picture (`video/public/design/cover_frozen_punch.jpg`) are ours, CC BY 4.0.
   - *An earlier cover* (`video/public/design/scare_impact_plate.jpg`) was made with Google's image tool in Antigravity. It shows no real person's likeness. The film's look was modelled on it, but it is not in the film, on the page or in the thumbnail.
   - *The free voice for drafts* is [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (model and voices Apache 2.0), run by [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT). It needs espeak-ng and phonemizer (GPL 3.0). All of it is an optional install (`make voice-setup`), and none is shipped here.
