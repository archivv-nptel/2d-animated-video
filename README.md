# The Midnight Deal

An English-language cut-out horror cartoon set between a small-town grocery and the old entrance to Kala Kankar. A wedding order at half past one promises double the price of the goods. The boy who agrees to deliver them has a much better reason to be awake.

| Edition | Specification |
|---|---|
| Running time | 16 minutes 50 seconds |
| Picture | 1,920 × 1,080, 24 progressive frames per second, H.264 |
| Sound | Five English voices, original ambient score and Foley, 48 kHz stereo |
| Edit | Twelve chapters, 84 timed performances, 2,445 spoken words |

## Render with GitHub Actions

Open **Actions → Render The Midnight Deal → Run workflow** on `main`. Pushing a change to the production inputs or workflow also starts a render. The finished run provides **the-midnight-deal-1080p** with the MP4 and **render-verification** with the audit and 24 frame captures. Both downloads are retained for 14 days.

The workflow checks the supplied recordings and mouth cues, rasterizes the artwork once, and assigns the twelve scenes to four runners by their frame counts. A repeated render can reuse validated picture reels and cached dependencies. The final job rebuilds the soundtrack and checks the assembled movie. To repaint the SVGs from the Python generators, select **Redraw the SVGs** when starting a manual run.

## Rebuild on Linux

The tested build uses x86-64 Linux, Python 3.12, Node.js 24, npm, FFmpeg 7.1.5 with libx264, and the DejaVu Sans and Serif fonts. The handwritten letter uses the included Kalam typeface. Install the system programs and fonts with your distribution's package manager. Allow roughly 4 GB of free space for a build with the master and twelve individual reels. The first command retrieves the pinned open-source packages and checks the model and recognizer downloads. Subsequent renders run locally.

```sh
python3.12 bootstrap.py
python3.12 build.py
```

The master is written to `output/the_midnight_deal_en_1080p.mp4`. Each numbered MP4 in `output/scenes/` includes that scene's picture and mixed sound. The master includes navigable chapters. It encodes the joined lossless audio once to preserve sample continuity at the cuts.

The production archive carries the recorded performances, transcripts and mouth tracks. A rebuild verifies the supplied recordings against their index. Editing the dialogue or cast triggers recording and scheduling. A private dry-voice cache lets subsequent edits reuse unchanged takes.

## Edit the film

| Path | Contents and edit point |
|---|---|
| `script/episodes_01_en.json` | Voice cast, scene boundaries and chronological shots. Each shot has a speaker, performance direction, gesture, camera move and exact spoken words. |
| `audio/lines/`, `audio/transcripts/` | One mono PCM WAV and one matching English transcript per line. |
| `audio/timing.json`, `audio/exposures.json` | Absolute start and end frames, sample counts, per-frame visemes, speech energy and seeded blink times. |
| `lip_sync/` | Rhubarb's original timed mouth cues for the 63 character lines. |
| `assets/rigs/` | Four directly editable OpenBone documents with separate SVG and PNG attachments, front and three-quarter faces, back views, upper and lower limbs, hands, brows and mouth shapes. Mirroring the skeleton supplies the opposite three-quarter view. |
| `assets/backgrounds/`, `assets/props/`, `assets/fx/` | Illustrated 2,560 × 1,440 scenery, independent jungle planes, vehicles and wheels, story objects and transparent atmosphere layers. |
| `assets/sfx/`, `audio/cues.json` | Original lossless Foley clips and the frame positions for effects and cargo drops. |
| `pipeline/stage.mjs`, `pipeline/cast.mjs` | Shot blocking, actor placement, inverse-kinematic reach targets, acting and camera travel. |
| `pipeline/sound.py`, `pipeline/render.mjs` | Local sound design and FFmpeg graphs for voice ducking, atmosphere, transitions and the picture grade. |
| `qa/` | Verification code produces the probe data, loudness reading, SHA-256 digest, 24 full-resolution frame captures and a contact sheet. |

To repaint a rig or background, edit its generator in `pipeline/rigs.py` or `pipeline/scenery.py`, then rebuild from the art stage. To change blocking or audio cues, the render stage refreshes the affected inputs. To use hand-edited SVGs directly, run the rasterizer before starting at render.

```sh
python3.12 build.py --from-stage art --jobs 3
node pipeline/raster.mjs
python3.12 build.py --from-stage render --jobs 3
```

`MIDNIGHT_TOOLS` selects an alternate dependency and render-cache directory. The default is `.tools` inside the project. `--jobs 1` keeps one scene in flight on a smaller machine. See `ARCHITECTURE.md` for the verified engine and command choices.

## Chapters

| Start | Scene |
|---|---|
| 00:00 | The last light |
| 00:24 | The midnight phone call |
| 02:24 | The boy with the pickup |
| 03:35 | The dispatch |
| 04:51 | A match for two rupees |
| 08:13 | The jungle road |
| 08:40 | The wrong entrance |
| 09:50 | The man beyond the gate |
| 11:26 | The haveli |
| 12:34 | A voice on the main road |
| 13:17 | Two bundles |
| 15:21 | The red letter |

## Episode 4 — The Lighthouse That Remembered

[Episode 4 source and render instructions](episode-04/README.md). A standalone original coastal mystery with new characters, scenery, and Kokoro Onyx narration and dialogue. Its dedicated GitHub Actions workflow renders the film independently of the earlier episodes.
