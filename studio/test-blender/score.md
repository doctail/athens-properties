# The Score: Rooftop nap, golden hour

**Story in one sentence:** at sunset the camera drifts down from the sky onto a rooftop where a little pilot dozes in a hammock; his phone buzzes, he opens his eyes: "COMING IN".
**Format:** 1080x1920 vertical, 11 s, 24 fps (264 frames)
**Route:** Blender (bpy 5.3 from PyPI, Cycles CPU; EEVEE runs only through software GL at ~50 s for a 320x180 frame, unusable)

## Inspiration

**Reference:** owner's screenshot (Shorts, "COMING IN"): 3D sunset valley + flat 2D character in a hammock.
**What we take:** low backlit sun, layered warm haze, shallow depth of field, rooftop with long shadows, flat outlined character, huge white caption with black outline.
**What we do not take:** the exact character design (ours: own pilot, own proportions), the channel, its framing 1:1.

## Palette

| Role | Colour | Where |
|---|---|---|
| Dominant | #F2A25E | sky, haze, far hills |
| Shadow | #4A2A3A | roof sides, pole shadows, near hills (warm-violet) |
| Light | #FFD9A0 | sun glow, rim on roof edge |
| Accent | #3E7FC1 | pilot's blue suit; phone glow #5CFF9A |

## The six cues

| Cue | The decision | How it is built here |
|---|---|---|
| LIGHT | sun 3-5 deg above the far ridge, in frame, behind the subject; orange key, long shadows toward camera; weak cold fill from the zenith | Sun lamp (orange, angle 2 deg), cold area fill, world shader: warm horizon gradient + glow around the sun direction |
| TEXTURE | roof tar/concrete with noise, wooden poles, striped cotton hammock, painted houses | procedural noise on colour and roughness; striped texture by UV; pilot is flat 2D with ink outline (on purpose) |
| DEPTH | fore: roof edge + chimney pots; subject: hammock; back: valley trees, houses, 4 hill ridges | distance haze in every material (exp fog to horizon colour), DOF f/2.8 on the hammock |
| MOTION | one shot: camera descends from sky to hammock in an eased arc (0-6.5 s), then slow push (never reverses); hammock swings; pilot breathes, phone buzzes, eyes open, blink, foot wag | per-frame keys from easing functions; hammock pivot sine swing |
| EFFECTS | warm haze, sun bloom, film grain, vignette | world glow + post bloom, grain and vignette in the compositing script (numpy) |
| SOUND | wind + birds + crickets bed; whoosh on the camera move, hammock creak on swing ends, phone buzz, pops on each caption word | sound_kit.py (whoosh, ticks, wind) + own synth (birds, crickets, creak, buzz); -14 LUFS |

## Shot list

| # | Frames | Shot size | What happens | Camera | Key still | Hits (frame: sound) |
|---|---|---|---|---|---|---|
| 1a | 0-60 | very wide, sky + sun | golden hour, "GOLDEN" "HOUR" | starts descending | f30 | f6 whoosh, f28/f40 pops |
| 1b | 60-156 | wide to medium | rooftop and hammock revealed, pilot asleep | eased arc down + push | f110 | creaks on swing ends |
| 1c | 156-264 | medium | phone buzz, eyes open, "COMING" "IN", blink, foot wag | slow push | f220 | f150 buzz, f168/f177 pops |

## Principles to show

slow in/slow out on the camera; anticipation (buzz before the eyes open); overshoot and settle on caption words; secondary action (breathing, swing, foot).

## Approved

- [x] the score (brief from the owner: "do this style")
- [ ] the stills, by the agent (owner does not review images)
- [ ] the final, reviewed every 0.5 s

## Not checked

The mix is not heard (only measured), real-time playback not watched.
