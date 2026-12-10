"""Timeline selector: EPISODE=<slug> -> ep_timeline.py (data from studio/episodes/<slug>/shots.json + voice/words.json);
no EPISODE -> tl_donotpress.py (the 10 s test reel "DO NOT PRESS"). Every module imports `reel_timeline as TL`, so the
whole pipeline (scene, post, captions, sound, checks, benchmark) follows the same choice without code changes.
Hooks every timeline provides: characters(f) [dict(name, x, y, pose, flip)], fx(f), flash_info(t), tint(t), whip(t),
aura(t, name), band_rig(f), FPS, FRAMES, SHOTS, SHOT_T, cam(f), project(f, p), captions(), caption_layout(), cues()."""
import importlib, math, os

EPISODE = os.environ.get('EPISODE', '')
_m = importlib.import_module('ep_timeline' if EPISODE else 'tl_donotpress')
globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')})

if not EPISODE:                       # hooks for the old single-character reel (behaviour unchanged)
    def characters(f):
        t = f / _m.FPS
        if not _m.nico_visible(t): return []
        return [dict(name='nico', x=_m.nico_x(f), y=0.0, pose=_m.pose(f), flip=False)]

    def fx(f): return dict(godrays=1, fog=1.0, sun=1)

    def flash_info(t): return _m.flash(t), (1.0, 0.98, 0.93), (0.35, 0.25)

    def tint(t): return 0.0, (1, 1, 1)

    def whip(t):
        u = (t - _m.T_BOOM) / 0.24
        return 60 * math.sin(math.pi * u) if (0 < u < 1 and _m.shot_of(t) == 6) else 0.0

    def aura(t, name): return None, 0.0

    def band_rig(f): return None
