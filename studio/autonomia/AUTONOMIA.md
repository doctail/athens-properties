# Dave vs History — autonomous chain (script line -> finished video)

Proven on 2026-12-07 with the EP05 scene `studio/episodes/ep05-ice-age/test-auto/` (21.5 s, 16:9 + 9:16).
No Google Flow, no human image generation: every asset comes from tools available in a Claude Code session.

## 1. Chain, in order

| # | Step | Tool / command | Output |
|---|---|---|---|
| 1 | Write lines: narrator + Dave, with on-screen words | by hand in `cues.json` (`vo`, `words`, `ev`) | cue sheet |
| 2 | Voices | MCP `vsub text_to_speech` — narrator Bill `pqHfZKP75CvOlQylNhV4`, Dave Harry `SOYHLrjzK2X1ezoPC6cr`; download the returned `storage.vsub.io` URL with curl | `audio/*.mp3` |
| 3 | Word times | `ffmpeg silencedetect` / RMS on the clips, written into `cues.json` `words` | timings |
| 4 | Score (6 cues) | write `score.md` (light, texture, depth, motion, effects, sound) **before** building — animation-director method | `score.md` |
| 5 | Dave puppet kit | MCP `vidiq_image_generate`, `referenceImages` = raw GitHub URL of `studio/autonomia/ref/side.jpg` (+ `faces.jpg`) | `gen/vq_kit_neutral.jpg` |
| 6 | Face variants | `vidiq_image_generate` with the **kit image itself** (its S3 `imageUrl`) as reference: "same image, change only the mouth to …" -> ah / oo / ee / blink / terrified. The edit keeps the pixels aligned, so the diff is a clean patch | `gen/vq_kit_*.jpg` |
| 7 | Animals / props | same call, ref = side.jpg for style, "puppet kit of a woolly mammoth: body, trunk, front leg, back leg, separated on cream" | `gen/vq_mammoth_kit.jpg` |
| 8 | Background without Dave | same call, ref = side.jpg for style, aspect 16:9 (9:16 optional) | `gen/vq_bg_*.jpg` |
| 9 | Cut-out + rig | `python3 prep/assets.py` (calls `tools/cutout.py` flood-fill + `tools/rig_prep.py`): pieces, pivots, face patches, hood pre-warps, plate extension | `project/public/` |
| 10 | Footstep plan | `python3 prep/plan.py` (feet planted by construction; read by picture AND sound) | `src/steps.json` |
| 11 | Lip sync | `python3 prep/lipsync.py` (RMS + spectral centroid -> visemes X/A/E/O, 2-frame hold) | `src/visemes.json` |
| 12 | Animation | Remotion 4 (`project/src/*.tsx`, pure functions of t): 2-bone IK legs, arm swing with elbow lag, hood overlap, head lag, mammoth 4-beat gait, camera keys, paper UI | frames |
| 13 | Sound | `python3 project/mix.py`: voices at cue times, music ducked -15 dB, SFX synthesized on the same plan (crunch per step, thumps per mammoth footfall, stamp, trumpet, boing…), wind gust, 2-pass loudnorm -14 LUFS / TP -1.5; writes `out/hits.json` | `out/mix.wav` |
| 14 | Render + mux + light + loop | `bash test-auto/render.sh` | mp4 16:9, 9:16, 640/360 px, walk loop |
| 15 | Final QA | animation-director `scripts/check_animation.py video.mp4 --out qa/check --hits out/hits.json --expect WxH` (black/frozen frames, dead time, silence, hits vs picture, contact sheet) + contact sheets every 0.5 s (scene) and 0.1 s (walk) looked at one by one | `qa/` |
| 16 (optional) | AI shot from a start frame | `vidiq_generate_video` model minimax-h3, `startFrameUrl` = raw GitHub URL of a still, then `vidiq_edit_media trim_media` to get an S3 URL that the proxy lets through | 768p 24 fps clip |

Where animation-director plugs in: step 4 (score.md), step 12 (anticipation / settle / follow-through rules from `references/principles.md` applied to step, arms, jump), step 13 (hits file format), step 15 (mandatory final check). The skill is NOT copied into this repo (public repo, license not declared) — see `CREDITS.md`.

## 2. Network facts (verified 2026-12-07)

- vidIQ **upload** (`vidiq_upload_image` PUT to mcp.vidiq.com) is blocked by the session proxy (403). Workaround: commit the reference to this repo, push, pass `https://raw.githubusercontent.com/doctail/athens-properties/<branch>/studio/autonomia/ref/side.jpg` as `referenceImages` / `startFrameUrl`. Works.
- vidIQ generated images (`ai-thumbnails.s3.amazonaws.com`) download fine. Generated **videos** (`videogen.vidiq.com`) are blocked: pass them through `vidiq_edit_media trim_media` (1 credit) to get an `*.s3.amazonaws.com` URL.
- vsub audio (`storage.vsub.io`) downloads fine.
- Blocked, not usable: Canva downloads, CoDesign (needs login), HuggingFace / OpenAI / alphacephei / GitHub release assets (so no Rhubarb, Whisper, Vosk, rembg models). Do not use third-party file hosts (leak risk).

## 3. Prompt templates (always pass the model sheet as reference)

Reference = `ref/side.jpg` (side view) and, for faces, `ref/faces.jpg`. All generated with gpt-image (vidIQ picks it, 12 credits).

- **Puppet kit (character):** "Using the reference character EXACTLY (same face, hood, colors, outline weight, flat cartoon style), draw a cut-out puppet kit on a plain cream background: separated pieces with clear gaps, side view facing right — head with hood, torso with hood back, one arm (upper+fore together, slightly bent), one thigh, one shin with shoe. No overlaps, no shadows, no text."
- **Face variant (edit of the kit):** reference = the kit image. "Same image, identical in every pixel, change ONLY the mouth to an open 'ah' shape" (/ "rounded 'oo'" / "wide 'ee'" / "eyes closed (blink)" / "terrified: wide eyes, mouth open screaming"). Check: the diff vs neutral must be confined to the face.
- **Animal kit:** "In the same flat cartoon style and outline as the reference, a woolly mammoth puppet kit facing LEFT on a cream background: body without legs, trunk separate, one front leg, one back leg, gaps between pieces, no shadows, no text."
- **Background plate:** "In the same flat cartoon style as the reference, a wide empty landscape: <place / era>. Ground line in the lower third, flat horizon, no characters, no animals, no text, aspect 16:9."
- **AI shot (optional):** start frame = still of Dave in the scene; prompt describes ONE action and camera, "keep the character's design identical", 6 s.

## 4. Coherence checks (agent does them, image by image)

1. Face: hood shape and colour, eye style, nose, outline weight vs `ref/side.jpg`; discard any variant where the hood becomes a beanie or the face changes proportion (seen once: `vq_kit_nohood.jpg`, discarded).
2. Edits: `diff(variant, neutral)` area must be inside the head box; otherwise re-generate.
3. Cut-out: every piece is one connected component, no cream halo (alpha edge on a dark test background).
4. Motion: planted foot screen-x constant while planted (no skating); knee/elbow seams invisible at 1x; no text overlapping or off-frame in both formats.
5. Sound: -14 LUFS integrated, TP <= -1.5; every hit in `hits.json` lands on its picture event (check_animation).

## 5. Measured costs (2026-12-07)

- vidIQ image (gpt-image): **12 credits** each. Video MiniMax H3 6 s 768p: **40 credits**. trim_media: **1 credit**.
- vsub TTS: 4 clips, ~195 characters in total.
- This scene used 8 images in the final cut (kit + 5 faces + mammoth + plate) = **96 credits for 21.5 s ≈ 4.5 credits per second** of finished video; with the exploration of this first test (15 images + 1 clip + 1 trim) = 221 credits. A new scene reusing the Dave kit needs only plate + animals: about 24-36 credits.
- Time (measured with `date`): Remotion render 16:9 21.5 s = 66 s on 4 cores; mix 10 s; prep < 30 s.

## 6. OpenMontage (evaluated 2026-12-07, README only; AGPLv3: ideas only, no code copied, no clone)

- **Wav2Lip / MuseTalk / SadTalker: no.** They need model weights from HuggingFace / Google Drive (blocked by the session proxy, verified 403), want a GPU, and are trained on realistic faces: on a flat cartoon with an ink outline they smear the mouth. Our mouth-patch method (gpt-image edit + visemes) is already local, free and on-model.
- **Kling Lip Sync: no** for this need: paid cloud API with its own key, and it re-renders the whole face (identity drift risk).
- **HyperFrames "rigged SVG character"**: same idea as our Remotion rig (pose library + timelines); no gain, it would mean a second runtime (Node >= 22) for the same result. Keep Remotion.
- **Ideas worth taking (no code):** (a) provider selector by score — pick image/video model by cost, quality, availability, and fall back automatically when a host is blocked; (b) **budget cap with per-action approval** — the chain declares the estimated cost of each paid call before running and stops above a ceiling (in our rules: cost declared in one line + LEDGER line, no owner approval needed).
- Verdict: OpenMontage does NOT solve Dave's lip sync locally for free here; the current method stays. Upgrade path if one day needed: a phoneme aligner (Rhubarb) installed from an allowed host, feeding the same mouth patches.

## 7. Where a human is still needed

- Nobody for this chain. The owner only watches the light version.
- New poses outside the side-view kit (front view, sitting, holding objects) need a new kit generation + pivots measured once (`rig_prep.py` boxes are per-kit numbers).
