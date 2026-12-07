# Credits

Everything in this test was made locally, in code, with free tools. No paid call, no generated image, no downloaded asset. Real cost: 0.

- **Pilot character**: own design, drawn as SVG Bezier paths in `src/character.py`, rasterised with CairoSVG (LGPL-3.0). Inspired by the owner's reference screenshot (flat outlined pilot in a hammock); the design itself is ours, not a copy.
- **3D world**: Blender 5.3 as the Python module `bpy` from PyPI (GPL-2.0-or-later), Cycles on CPU, scene built in `src/scene3d.py`.
- **Font**: Inter Display Black, by Rasmus Andersson (SIL Open Font License 1.1), system copy in `/usr/share/fonts/opentype/inter/`.
- **Sound**: synthesised in code. Whoosh, pops, ticks and the wind bed from `sound_kit.py` of the animation-director skill (used from the session scratchpad, not copied here); phone buzz, birds and hammock creaks from `src/sound.py`.
- **Method**: style prompts "12 Claude animation styles" by @momediax (style 4 Flat Vector + the uniform line of style 7 Cartoon); working loop from the skills animation-director and make-the-film (Apache-2.0), read, not copied.
- **Encoding**: FFmpeg (libx264, AAC).
