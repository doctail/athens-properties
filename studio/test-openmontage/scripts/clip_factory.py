"""Clip Factory run: uses OpenMontage tools (video_trimmer, face_tracker, auto_reframe, remotion_caption_burn, visual_qa)."""
import sys, json, time, copy
sys.path.insert(0, "/home/user/openmontageinc/openmontage")
from tools.video.video_trimmer import VideoTrimmer
from tools.analysis.face_tracker import FaceTracker
from tools.video.auto_reframe import AutoReframe
from tools.video.remotion_caption_burn import RemotionCaptionBurn
from tools.analysis.visual_qa import VisualQA
OUT = "/home/user/athens-properties/studio/test-openmontage/clips"; W = "/tmp/claude-0/s/384565725617/scratchpad/om/work"
import os; os.makedirs(W, exist_ok=True)
SRC = "/tmp/claude-0/s/384565725617/scratchpad/om/src/lecture14.mp4"
tr = json.load(open("/tmp/claude-0/s/384565725617/scratchpad/om/src/lecture14_transcript.json"))
plan = json.load(open("/home/user/athens-properties/studio/test-openmontage/artifacts/clip_factory_script.json"))
log = {}
for n, c in enumerate([c for c in plan["candidate_clips"] if c["selected"]], 1):
    t0 = time.time(); cid = f"clip{n}_{c['id']}"; r = {}
    cut = f"{W}/{cid}_cut.mp4"
    res = VideoTrimmer().execute({"operation": "cut", "input_path": SRC, "output_path": cut, "start_seconds": c["in"], "end_seconds": c["out"]})
    r["cut"] = [res.success, res.error]
    ft = f"{W}/{cid}_faces.json"
    res = FaceTracker().execute({"input_path": cut, "output_path": ft, "sample_fps": 5})
    r["faces"] = [res.success, res.error, (res.data or {}).get("faces_detected"), (res.data or {}).get("method")]
    vert = f"{W}/{cid}_9x16.mp4"
    res = AutoReframe().execute({"input_path": cut, "output_path": vert, "target_aspect": "portrait", "face_tracking_json": ft, "smoothing_window": 25})
    r["reframe"] = [res.success, res.error, {k: v for k, v in (res.data or {}).items() if k in ("method", "output_width", "output_height", "crop_width")}]
    segs = []
    for s in tr["segments"]:
        if s["end"] <= c["in"] or s["start"] >= c["out"]: continue
        s2 = copy.deepcopy(s); s2["words"] = [dict(w, start=round(w["start"] - c["in"], 3), end=round(w["end"] - c["in"], 3)) for w in s["words"] if c["in"] <= w["start"] < c["out"]]
        s2["start"] = s2["words"][0]["start"] if s2["words"] else 0; s2["end"] = s2["words"][-1]["end"] if s2["words"] else 0
        s2["text"] = " ".join(w["word"] for w in s2["words"]); segs.append(s2)
    final = f"{OUT}/{cid}.mp4"
    res = RemotionCaptionBurn().execute({"input_path": vert, "output_path": final, "segments": segs, "words_per_page": 3, "font_size": 78,
                                         "caption_props": {"bottomOffset": 480},
                                         "overlays": [{"type": "text_card", "in_seconds": 0, "out_seconds": 2.8, "position": "upper_third", "text": c["hook_card"]}],
                                         "corrections": {"Van": "Vannevar", "Ever": "", "Els": "Else"}})
    r["captions"] = [res.success, res.error, (res.data or {}).get("method")]
    res = VisualQA().execute({"operation": "probe", "input_path": final})
    r["probe"] = [res.success, res.error, res.data]
    r["wall_s"] = round(time.time() - t0, 1); log[cid] = r
    print(cid, json.dumps(r, default=str)[:600], flush=True)
json.dump(log, open(f"{W}/clip_factory_log.json", "w"), indent=1, default=str)
