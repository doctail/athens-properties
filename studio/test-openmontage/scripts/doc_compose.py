import sys, json, time
sys.path.insert(0, "/home/user/openmontageinc/openmontage")
from tools.video.video_compose import VideoCompose
D = "/tmp/claude-0/s/384565725617/scratchpad/om/doc"; L = f"{D}/loc"
shots = [  # (id, src, in, dur, reason)
 ("s1", "00694408", 30.0, 5.0, "hook: Market Street 1906 from the cable car"),
 ("s2a", "00694408", 140.0, 3.3, "cable car crossing, crowd"),
 ("s2b", "00694408", 290.0, 3.3, "Market Street traffic, Ferry Building"),
 ("s3", "00694426", 16.0, 5.0, "quake: collapsed gas works"),
 ("s4", "00694425", 124.0, 5.5, "fire: burning walls, smoke"),
 ("s5a", "00694433", 50.0, 2.5, "ruins, standing columns"),
 ("s5b", "00694433", 76.0, 2.4, "ruins, broken arches"),
 ("s6a", "00694429", 70.0, 2.8, "army mule train with supplies"),
 ("s6b", "00694433", 398.0, 2.8, "tent camp in a park"),
 ("s7", "00694426", 74.0, 6.3, "new steel frames rising over the ruins"),
 ("s8", "00694408", 470.0, 3.6, "end card background: Ferry Building")]
cuts=[]; t=0
for sid, src, a, d, why in shots:
    cuts.append({"id": sid, "source": f"{L}/{src}.mp4", "in_seconds": a, "out_seconds": a+d, "reason": why}); t+=d
ed = {"version": "1.0", "render_runtime": "ffmpeg", "renderer_family": "documentary-montage", "cuts": cuts,
      "metadata": {"compose_target": {"width": 1920, "height": 1080, "fps": 24, "fit": "cover"}}}
json.dump(ed, open("/home/user/athens-properties/studio/test-openmontage/artifacts/doc_edit_decisions.json", "w"), indent=1)
t0=time.time()
r = VideoCompose().execute({"operation": "compose", "edit_decisions": ed, "output_path": f"{D}/picture_compose.mp4", "audio_path": f"{D}/mix.wav", "crf": 20, "preset": "fast"})
print("total", round(t,2), r.success, (r.error or "")[:800], {k: v for k, v in (r.data or {}).items() if not isinstance(v,(list,dict))}, round(time.time()-t0,1))
