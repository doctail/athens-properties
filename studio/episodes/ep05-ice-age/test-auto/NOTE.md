# test-auto — EP05 scene made with the autonomous chain (2026-12-07)

Files: `dave_auto_16x9.mp4`, `dave_auto_9x16.mp4` (21.5 s, -14 LUFS), light `dave_auto_light_640x360.mp4` / `_360x640.mp4`,
`dave_walk_cycle_loop.mp4/.gif`, `score.md`, `qa/` (contact sheets every 0.5 s, walk every 0.1 s, check_animation reports).
Rebuild: `bash render.sh`. Chain and costs: `studio/autonomia/AUTONOMIA.md`.

QA result: check_animation "nothing broken" on both formats (no black/frozen frames, no silence); feet planted by construction;
no text off-frame. Known weak points: walk stride short and knees slightly bent (shuffle), arm swing small; jump/land SFX
peak 10-12 frames from the hit mark (boing has a slow attack); puppet joints visible at close zoom on the first 2 s;
`gen/ai_clip_minimax_walk.mp4` is the AI start-frame test (identity kept), not used in the cut.
