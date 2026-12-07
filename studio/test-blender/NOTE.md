# COMING IN: test Blender + flat vector pilot (2026-12-07)

**Result:** `renders/coming_in_1080x1920.mp4` (11 s, 24 fps, 1080x1920, AAC) and `renders/coming_in_preview_540x960.mp4`.
Story: at sunset the camera drops from the sky onto a rooftop; a little pilot dozes in a hammock; his phone buzzes, he startles (the hammock jolts), "COMING IN", he smiles at the phone, blinks, wags a foot.
Rebuild: `bash render.sh` (one line; paths to the bpy venv and to sound_kit.py are in it).

## The character (the real problem)
- Route chosen: **SVG Bezier vectors** (`src/character.py`, CairoSVG), not 3D primitives and not Pillow ellipses.
  Why: after 8 rounds it matches the reference's look (flat fills, one ink line, one flat shadow per shape) and reads at 100 px; a Line Art / toon 3D model would need modelling time for a worse match to a 2D reference. The Grease Pencil route was not needed and not tried.
- Style: Flat Vector (style 4: one colour per shape, one flat shadow cut to the outline, confident silhouette, rounded limbs) + the uniform ink line of Cartoon (style 7), because the reference is outlined. 11 inks.
- Proportions: head radius 200 on a 1300-unit canvas (head ~ body height), egg torso reclining ~30 deg, tube legs drawn as ink stroke + fill stroke (bend smoothly), mitten glove with the thumb over the phone.
- Expressions: `closed` (sleep dashes + small o mouth), `half`, `wide` (brows + O mouth), `open` (smile, looks at phone), blink = 2.5 frames closed.
- Layers with pivots: `character/layers/{legs,pack,body,arm,head}.svg/.png`; head pivot = HEAD_C + (80, 190) (neck), body scales around (660, 600) for breathing, phone offset for the buzz, boot rotation for the foot wag.
- Rounds: `qa/rounds/r01..r08.png` (reference left, ours large / 300 px / 100 px, expressions, notes; r07-r08 also in the 3D scene) and r09 from the final file.

## The scene
- World in Blender 5.3 (`bpy` from PyPI), Cycles CPU, `src/scene3d.py`: tall building roof with tar seams, skylight, chimney pots, parapet; two poles; deep striped sling hammock that swings (+ a damped kick when the pilot startles); valley 14 m below with trees, cypresses, houses, hedgerows; 4 ridges + 6 transparent haze cards (layered aerial perspective); sky = warm gradient + 3-term sun halo (wide, mid, core) in the world shader; low sun behind-left (long shadows to camera), cool sky fill, small warm key casting the pilot's shadow on the far cloth, green phone light pulsing with the buzz; DOF f/2.2 focused on the pilot.
- The pilot is a camera-facing billboard (Damped Track) with an image-sequence texture (264 PNG from `src/char_frames.py`), emission + alpha, so it casts a real shadow and is cut by the hammock lip.
- Camera: one move, crane down from the sun (already moving on frame 1, lands at 4.6 s) overlapped by a push-in 3.6-11 s; arc, eased, never reverses.
- Captions: Inter Display Black, white, black stroke + hard drop shadow, one word at a time with overshoot (6.55 s, 6.95 s), at 65% height.
- Post (`src/post.py`): bloom from the sun, warm burnt vignette, grain.
- Sound (`src/sound.py`, same clock `src/timeline.py`): wind bed + whoosh + pops/ticks from sound_kit.py, own phone buzz (two bursts), birds, hammock creaks on the swing ends and the startle jolt; mastered to -14 LUFS.

## Measured times (date, this container, 4 CPU, no GPU)
TIMES_PLACEHOLDER

## Render strategy (measured, chosen)
- 1080x1920 at 16 spp: 40.3 s/frame -> 2 h 57 min for 264 frames: rejected.
- Chosen: world at 720x1280, 12 spp + OpenImageDenoise (~12 s/frame), upscaled with Lanczos (side by side with a native 1080 frame: only the pilot softened), plus a crisp **pilot layer** rendered at 1080x1920 with 4 spp (billboard + hammock as holdout, ~2 s/frame) composited on top.
- Workprint first: whole film at 270x480, 8 spp (2.4 s/frame, ~11 min) + sound -> it showed 3 s of dead sky at the start, the pilot too small, the bloom too hot; all fixed before the master.

## What is missing / limits
- The reference character's design is followed closely in spirit (aviator cap, goggles, white round head, blue suit, phone, hammock) but is our own drawing.
- No real volumetric haze (cards instead: Cycles volumes on CPU are too slow).
- Sound checked by measurement only (levels, timing), not by ear.
