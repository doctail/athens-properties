import sys, json, time
sys.path.insert(0, "/home/user/openmontageinc/openmontage")
from tools.video.remotion_caption_burn import RemotionCaptionBurn
from tools.subtitle.subtitle_gen import SubtitleGen
D = "/tmp/claude-0/s/384565725617/scratchpad/om/doc"; OUT = "/home/user/athens-properties/studio/test-openmontage/documentary"
tr = json.load(open(f"{D}/vo_transcript.json"))
SubtitleGen().execute({"segments": tr["segments"], "format": "srt", "output_path": f"{OUT}/sf1906_en.srt"})
ov = [
 {"type": "text_card", "in_seconds": 0.3, "out_seconds": 4.6, "position": "upper_third", "text": "APRIL 18, 1906 · 5:12 AM", "backgroundColor": "#111111"},
 {"type": "text_card", "in_seconds": 5.6, "out_seconds": 10.8, "position": "upper_third", "text": "DAYS BEFORE · MARKET STREET", "backgroundColor": "#111111"},
 {"type": "stat_card", "in_seconds": 22.6, "out_seconds": 26.8, "position": "upper_third", "stat": "28,000", "subtitle": "buildings destroyed", "accentColor": "#E4572E"},
 {"type": "text_card", "in_seconds": 38.9, "out_seconds": 42.5, "position": "upper_third", "text": "1906 RUINS → 1915 WORLD'S FAIR", "backgroundColor": "#111111"},
]
t0 = time.time()
r = RemotionCaptionBurn().execute({"input_path": f"{D}/picture_compose.mp4", "output_path": f"{OUT}/sf1906_60seconds_16x9.mp4", "segments": tr["segments"],
     "words_per_page": 4, "font_size": 56, "caption_props": {"bottomOffset": 70}, "overlays": ov})
print(r.success, (r.error or "")[:600], (r.data or {}).get("method"), round(time.time()-t0, 1))
