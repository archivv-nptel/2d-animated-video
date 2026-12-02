# Episode 4 — The Lighthouse That Remembered

Original English supernatural coastal mystery. Milo Vale, a young harbor mechanic, and Ivo Flint, an aging fisherman, investigate a lighthouse that begins signaling thirty years after a ship vanished. The Echo is the voice of the lost crew.

## Production

- Original procedural 2-D art, new character designs, eight settings and a ghost ship. No earlier episode assets are used.
- Eight chapters, 32 performances; runtime follows generated speech.
- Kokoro ONNX `am_onyx` for every line including narration. Role-specific speeds and audio filters distinguish characters.
- Layered figures, speech-energy mouth animation (not phoneme-accurate), blinking, gestures, camera motion, waves, rotating light, original synthesized score and effects.
- Design resolution 960×540, upscaled to 1920×1080, 24 fps, H.264 and 48 kHz stereo AAC.

## Render

The root workflow `.github/workflows/render-episode-4.yml` runs on pull requests changing this folder and on relevant pushes to main. Manual runs are available once the workflow is on main. GitHub Actions generates voices, previews every shot, renders four parallel groups, assembles and verifies the master. No paid API or secrets are needed.

Download `episode-04-lighthouse-1080p` from the successful workflow run's Artifacts and extract the MP4. The separate verification and shot preview artifacts are retained for 14 days.

## Source layout

- `story/episode04.json`: screenplay and voice settings.
- `pipeline/prepare.py`: verified Kokoro model downloads, voice synthesis and frame timing.
- `pipeline/art.py`: original character/background drawing and animation.
- `pipeline/render.py`: picture and stereo audio rendering.
- `pipeline/master.py`: mux, chapter markers and QA.

All generated output stays within this folder. For local Linux builds, install Python 3.12, FFmpeg, libsndfile, eSpeak NG and DejaVu fonts, then from this folder run `pip install -r requirements.txt`, `python pipeline/prepare.py`, `python pipeline/render.py 1 2 3 4 5 6 7 8`, and `python pipeline/master.py`. External dependencies and weights retain their upstream licenses.
