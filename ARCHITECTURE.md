# The Midnight Deal

The edit runs from frame 0 to frame 24,239 inclusive at 24 fps. The English adaptation follows the supplied twelve-scene shooting brief. All drawn artwork, performances, sound effects and music are generated locally. The picture and sound share one frame clock. The character IDs and line IDs in the script are stable across the audio, exposure sheets and scene renderer.

## Tool decisions

| Component | Verified capability and production decision |
|---|---|
| [OpenBone](https://github.com/UXCentury/open-bone/tree/4e9dcda1837a6b86fdf262e1e89d9d5705832b11) 0.4.15 | Its CLI validated and rendered the upstream Walker rig on this host. The project has skeletal IK, state machines, particles, built-in lip-sync, an MCP server and headless PNG export. The production uses its skeleton, skin slots and Canvas2D renderer directly in Node, keeping its process warm for the full shot. Rhubarb supplies the mouth attachments. The studio GUI and MCP transport are optional. |
| [Synfig](https://github.com/synfig/synfig) | The standalone renderer accepts editable XML scenes and image sequence output. Its documented command is `synfig scene.sif -t png -o frame.png`. OpenBone already supported the complete character job here. [Syntax](https://wiki.synfig.org/Synfig_CLI_syntax) |
| [Tahoma2D](https://github.com/tahoma2d/tahoma2d) | A native Xsheet and TNZ scene workflow, a batch composer and Rhubarb integration are available. Authoring the same camera and puppet actions in a second native scene format would duplicate the rig. |
| [SyncToon](https://github.com/Automate-Animation/synctoon) | The project supports frame-level CSV editing and a headless Python image renderer. Its documented default speech and alignment services differ from this production's specified local cast and recognizer. |
| [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx) 0.6.1 | CPU inference with the full 82M float model, official model-files-v1.1 release containing kokoro-v1.0.onnx and voices-v1.0.bin. The five voice IDs were verified against the downloaded pack. It includes American male adam, echo, eric, fenrir, liam, michael, onyx, puck and santa, and British male daniel, fable, george and lewis. [Voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) |
| [Rhubarb](https://github.com/DanielSWolf/rhubarb-lip-sync/releases/tag/v1.14.0) 1.14.0 | Linux x86-64 release with its adjacent res directory. PocketSphinx uses each exact English transcript. The pilot was Ram's ledger line, 7.13 seconds of 24 kHz mono PCM. |
| [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html) | Role DSP, camera travel, atmosphere, color grade, dialogue ducking, scene transitions, stereo mix and H.264/AAC master. FFprobe and a full decode check the assembled file. |

## Direct tool commands

Run from the project directory after setup.

```sh
node_modules/.bin/openbone validate assets/rigs/R/R.obone
node_modules/.bin/openbone render assets/rigs/R/R.obone --animation idle --time 0.25 --out ram.png
.tools/tools/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb -q --threads 1 -r pocketSphinx -f json --extendedShapes GHX -d audio/transcripts/s01_02.txt -o lip_sync/s01_02.json audio/lines/s01_02.wav
ffprobe -v error -show_streams -show_format -of json output/the_midnight_deal_en_1080p.mp4
```

The standard offline build uses the open-source Python package API for speech and the same OpenBone runtime used by the command-line exporter. The bootstrap verifies the model's SHA-256 before use. No server credentials are required.

## Picture and performance

The stage is drawn in a 960 × 540 layout coordinate system at two physical pixels per unit. Scenery comes from the 2,560 × 1,440 source plates. OpenBone computes world transforms for every joint, including elbow bend and leg articulation. Its Canvas renderer draws the skin and slots. The small rectangular-region specialization in `pipeline/cast.mjs` draws each affine image quad in one call. Background plates, props and text have independent camera coordinates, so the opposite character view leaves shop signs and the letter readable.

The rig's idle, walk and pedal clips are also accessible through OpenBone's standard CLI. The MCP package provides `render_frame`, pose inspection and editing operations. Its documented transports are stdio through `openbone mcp` and local Streamable HTTP through `openbone mcp --http 7718` at `http://127.0.0.1:7718/mcp`. [Upstream MCP documentation](https://github.com/UXCentury/open-bone/tree/4e9dcda1837a6b86fdf262e1e89d9d5705832b11/packages/mcp)

The original 24 kHz voice takes pass through role-specific FFmpeg filters before scheduling. The caller receives a telephone bandwidth on his early call. The stranger receives a small downward pitch shift and a short, two-tap reflection at the haveli. The dialogue stem remains mono until the stereo bus. Timed telephone hiss sits on the Foley bus. One-frame mouth exposures sample the center of each displayed frame against the exact Rhubarb intervals. Speaking energy also drives small arm accents.

The full edit contains 791.68 seconds of voiced takes. The remaining time carries pauses, establishing shots, reactions, changes of speaker and the ending. The twelve scene windows use integer frames and the WAV files retain their actual sample counts. The resolution of the shop-clock discrepancy is a stuck minute hand. The real delivery reward consists of ten ₹500 notes.

FFmpeg composites the moving transparent mist, applies a light drizzle near the damp mansion, grades the color and adds a small continuous camera drift over the individual shot moves. A nine-frame dissolve into the next composition preserves each chapter boundary. The sound score, crickets, wind, machinery, rings and impacts are deterministic numerical synthesis. A separate sidechain reduces the score beneath the dialogue.

## Source and licensing

The story and time windows follow the supplied English production brief for Fog Toon's Hindi cartoon. The production has its own English script, drawings, score and voice recordings. The public reference informed the visual interpretation. [Reference film](https://www.youtube.com/watch?v=loA651JcoP8)

The original pipeline code and newly drawn project assets use the MIT license in this archive. The Kalam font includes its SIL Open Font License. OpenBone, Kokoro ONNX, Rhubarb, FFmpeg and their dependencies retain their respective upstream licenses. The full Kokoro weights and release binary for Rhubarb are fetched by the bootstrap. [OpenBone](https://github.com/UXCentury/open-bone) · [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx) · [Rhubarb](https://github.com/DanielSWolf/rhubarb-lip-sync) · [FFmpeg](https://ffmpeg.org/legal.html) · [Kalam](https://github.com/google/fonts/tree/main/ofl/kalam)
