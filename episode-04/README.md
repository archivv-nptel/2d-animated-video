# Episode 4 — The Lighthouse That Remembered

Revised to use the original Midnight Deal production engine and its visual language, not the previous simplified Pillow cartoon. New coastal mystery, eight scenes, 32 lines, planned 5:15 runtime.

## Style and audio
- The same OpenBone skeletal runtime and native Canvas2D renderer; editable 3x rasterized SVG attachments, three-quarter/front/back views, expressive eyes and brows, separate mouth shapes, IK gestures and blinks.
- New Milo (rust mechanic's jacket, swept hair and facial details), Ivo (teal coat, sailor cap, beard), and Echo (spectral seafarer palette), derived from the original anatomical template and drawing conventions.
- Eight new high-resolution SVG coastal plates, original line weight, detailed grain, layered backgrounds, lighting, atmosphere and camera moves. Native 1920×1080 at 24 fps.
- Same Kokoro ONNX model, role filters, frame-accurate Rhubarb cues, exposure sheets and FFmpeg sidechained stereo score/Foley mix. All speakers use am_onyx with role-dependent speeds.

## Review first
PR runs produce two preview artifacts: **episode-04-style-preview** (nine real rendered frames, contact sheet and 18-second silent animation with temporary mouth poses) and **episode-04-voiced-preview** (chapter one with actual recorded dialogue, Rhubarb lips and mixed sound). The silent preview timing is intentionally synthetic and is never used for the movie. Full render runs when merged to main or manually dispatched with full_render enabled. The earlier episodes are not changed.

Source is in pipeline/ and script/. Build files are isolated in this folder. The internal legacy script filename is retained for compatibility with the original engine.
