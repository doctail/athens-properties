"""Local STT (sherpa-onnx Parakeet TDT 0.6b int8) -> OpenMontage transcriber JSON format.
Chunks audio on 30 s windows with VAD-free fixed overlap-less cuts at low-energy points."""
import sys, json, wave, subprocess, numpy as np, sherpa_onnx, time
src, out = sys.argv[1], sys.argv[2]
M = "/tmp/claude-0/s/384565725617/scratchpad/om/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
t0 = time.time()
pcm = subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32)/32768
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx",
      joiner=f"{M}/joiner.int8.onnx", tokens=f"{M}/tokens.txt", model_type="nemo_transducer", num_threads=4)
sr=16000; win=25*sr; pos=0; words=[]; segs=[]
e = np.convolve(a**2, np.ones(1600)/1600, mode="same")
while pos < len(a):
    end = min(len(a), pos+win)
    if end < len(a):  # cut at quietest point in last 5 s
        lo = end-5*sr; end = lo + int(np.argmin(e[lo:end]))
    s = rec.create_stream(); s.accept_waveform(sr, a[pos:end]); rec.decode_stream(s); r = s.result
    off = pos/sr; cur=None
    for tok, ts in zip(r.tokens, r.timestamps):
        t = off + ts
        if tok.startswith(" ") or cur is None:
            if cur: words.append(cur)
            cur = {"word": tok.strip(), "start": round(t,3), "end": round(t+0.08,3), "probability": 1.0}
        else:
            cur["word"] += tok; cur["end"] = round(t+0.08,3)
    if cur: words.append(cur)
    pos = end
# fix word ends = next start (capped) ; split segments on pauses > 0.6 s or sentence end
for i,w in enumerate(words):
    nxt = words[i+1]["start"] if i+1 < len(words) else w["end"]+0.3
    w["end"] = round(min(nxt, w["start"]+0.9) if nxt > w["start"] else w["start"]+0.2, 3)
cur=[]
for i,w in enumerate(words):
    cur.append(w)
    gap = words[i+1]["start"]-w["end"] if i+1 < len(words) else 9
    if gap > 0.6 or w["word"].endswith((".", "?", "!")) or i+1==len(words):
        segs.append({"id":len(segs),"start":cur[0]["start"],"end":cur[-1]["end"],"text":" ".join(x["word"] for x in cur),"words":cur}); cur=[]
json.dump({"segments":segs,"word_timestamps":words,"language":"en","duration_seconds":round(len(a)/sr,3),
           "model_size":"parakeet-tdt-0.6b-v2-int8 (sherpa-onnx, local)","device":"cpu"}, open(out,"w"), indent=1)
print(f"words={len(words)} segs={len(segs)} audio={len(a)/sr:.0f}s wall={time.time()-t0:.0f}s")
