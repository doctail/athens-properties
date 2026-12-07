import sys, json, subprocess, os
sys.path.insert(0, "/home/user/openmontageinc/openmontage")
os.environ["PATH"] = "/tmp/claude-0/s/384565725617/scratchpad/om/venv/bin:" + os.environ["PATH"]
from tools.audio.piper_tts import PiperTTS
V = "/tmp/claude-0/s/384565725617/scratchpad/om/doc/vo"
M = "/tmp/claude-0/s/384565725617/scratchpad/om/models/vits-piper-en_US-ryan-high/en_US-ryan-high.onnx"
lines = json.load(open("/home/user/athens-properties/studio/test-openmontage/artifacts/doc_script.json"))["lines"]
for i, l in enumerate(lines):
    r = PiperTTS().execute({"text": l["text"], "model": M, "output_path": f"{V}/l{i:02d}.wav", "length_scale": 1.05, "sentence_silence": 0.25})
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{V}/l{i:02d}.wav"],capture_output=True,text=True).stdout or 0)
    print(i, r.success, r.error, round(d, 2), l["text"][:60])
