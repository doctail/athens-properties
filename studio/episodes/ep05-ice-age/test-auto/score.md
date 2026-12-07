# Score — test-auto (EP05 Ice Age, 21.5 s)

Six cues written before the build (animation-director method, @momediax). Each line = what the cue does and where in time.

| Cue | Decision |
|---|---|
| **Light** | Flat, cold overcast daylight from the AI plate (pale blue-grey sky, white snow). No light animation; a soft vignette and paper grain keep the collage look. Contact shadows under Dave and the mammoth (ellipses that shrink with jump height) anchor them to the snow. |
| **Texture** | Everything is "printed paper": AI pieces keep their ink outline and flat fills; Grain overlay (tex/grain) at low opacity on top; UI pieces are torn notes, typewriter slips and a red stamp (Ui.tsx), same kit as test-vox. |
| **Depth** | 3 layers: plate (far, moves with camera 1:1 but zoom pushes depth), characters on the ground line, snow flakes in 3 depths (far small slow, near big fast, near out of focus). Far limbs drawn darker (brightness 0.78) to read behind the body. |
| **Motion** | Walk on a footstep planner (feet planted by construction, 2-bone IK), arms opposite to legs with elbow lag (follow-through), hood from lagged hip speed (overlap), head lags torso. Anticipation: Dave stops and looks (11.35-11.5) before the line; the mammoth eases to a stop (11.9) before the trumpet. Hit: trumpet 16.7 -> scared face 16.85 -> anticipation squash -> jump 17.0 -> land 17.4 with squash and settle -> turn 17.6 -> run off. Camera: push-in on the title, follow during the walk, pull-out to reveal the herd (9-11.2), punch-in on the trumpet, hold on the run. |
| **Effects** | Snow puffs on every footfall and on the landing; snow flakes with a gust on "windy" (7.9); screen shake kicks on trumpet, stamp and landing; "!" pop over the head. No glows, no particles beyond snow. |
| **Sound** | Narrator (Bill) and Dave (Harry) from vsub TTS at cue times; music (Science Montage) ducked -15 dB under voices; synthesized SFX from the same plan the picture reads: snow crunch per footstep (steps.json), mammoth thumps (gait formula), typewriter on slips, marker/scribble on notes and checks, stamp, trumpet, boing on jump, crunch on landing, flap on turn; wind bed with gust. Master -14 LUFS, TP -1.5. Hits list in project/out/hits.json for check_animation.py. |
