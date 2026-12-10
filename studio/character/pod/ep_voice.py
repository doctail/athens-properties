"""LOCAL tool (not run on the pod): Piper voice + word times for an EPISODE. Free and offline.
  python ep_voice.py EPISODE_DIR PIPER_BIN VOICE_DIR PARAKEET_DIR
    EPISODE_DIR/voice.json : model, length_scale, lead_s, tail_s, chunks [[text, pause_after_s], ...]
    VOICE_DIR              : folder with <model>.onnx + <model>.onnx.json
  -> EPISODE_DIR/voice/voice.wav (22.05 kHz mono) + EPISODE_DIR/voice/words.json
Each chunk is synthesized alone (exact pauses between chunks), then Parakeet (sherpa-onnx) gives each spoken word's start;
script words and recognized words are matched by a monotonic alignment (numbers / hyphens / 'A.M.' never break it).
Needs a python with sherpa_onnx (run it with that interpreter)."""
import difflib, json, os, re, subprocess, sys, wave
import numpy as np
import sherpa_onnx

EP, PIPER, VDIR, PK = sys.argv[1:5]
CFG = json.load(open(os.path.join(EP, 'voice.json')))
VOICE = os.path.join(VDIR, CFG['model'] + '.onnx')
OUTD = os.path.join(EP, 'voice'); os.makedirs(OUTD, exist_ok=True)
REC = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=PK + '/encoder.int8.onnx', decoder=PK + '/decoder.int8.onnx',
                                                    joiner=PK + '/joiner.int8.onnx', tokens=PK + '/tokens.txt', model_type='nemo_transducer')


def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower().replace('-', ''))


def synth(text):
    tmp = os.path.join(OUTD, '_chunk.wav')
    subprocess.run([PIPER, '-m', VOICE, '-c', VOICE + '.json', '--length-scale', str(CFG.get('length_scale', 1.0)),
                    '--sentence-silence', '0.18', '-f', tmp], input=text.encode(), check=True, stderr=subprocess.DEVNULL)
    w = wave.open(tmp); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768; w.close()
    os.remove(tmp)
    nz = np.nonzero(np.abs(x) > 0.015)[0]                 # trim Piper's leading/trailing silence
    a, b = (max(0, nz[0] - int(0.02 * sr)), min(len(x), nz[-1] + int(0.06 * sr))) if len(nz) else (0, len(x))
    return x[a:b], sr


def asr(x, sr):
    s = REC.create_stream(); s.accept_waveform(sr, x); REC.decode_stream(s)
    words, cur = [], None
    for tok, tm in zip(s.result.tokens, s.result.timestamps):
        if tok.startswith(' ') or cur is None:
            cur = [tok.strip(), tm]; words.append(cur)
        else:
            cur[0] += tok
    return [(w, t) for w, t in words if w]


def align(script, rec, dur):
    """start time per script word: exact/fuzzy matches from difflib on normalized words, gaps interpolated"""
    a = [norm(w) for w in script]; b = [norm(w) for w, _ in rec]
    t = [None] * len(script)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): t[i1 + k] = rec[j1 + k][1]
        elif tag == 'replace':                              # e.g. 'twentyfour' vs 'twenty','four' / 'am' vs 'a','m'
            t[i1] = rec[j1][1]
    known = [(i, v) for i, v in enumerate(t) if v is not None]
    if not known: known = [(0, 0.0)]
    for i in range(len(t)):
        if t[i] is None:
            lo = max([k for k in known if k[0] < i], default=(-1, 0.0)); hi = min([k for k in known if k[0] > i], default=(len(t), dur))
            t[i] = lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / (hi[0] - lo[0])
    for i in range(1, len(t)): t[i] = max(t[i], t[i - 1] + 0.05)
    return t, sum(1 for o in sm.get_opcodes() if o[0] != 'equal')


sr0 = None; pieces = []; words = []; tcur = CFG.get('lead_s', 0.1); report = []
for ci, (text, pause) in enumerate(CFG['chunks']):
    x, sr = synth(text); sr0 = sr0 or sr
    script = text.split()
    rec = asr(x, sr); dur = len(x) / sr
    st, nfix = align(script, rec, dur)
    report.append(f'{ci:2d} {dur:5.2f}s {len(script)} parole / {len(rec)} riconosciute, {nfix} blocchi non identici: ' + ' '.join(w for w, _ in rec))
    for j, (wd, s) in enumerate(zip(script, st)):
        e = st[j + 1] if j + 1 < len(st) else dur
        words.append(dict(w=wd, t=round(tcur + s, 3), end=round(tcur + e, 3), chunk=ci))
    pieces.append(x); pieces.append(np.zeros(int(pause * sr), np.float32)); tcur += dur + pause
seen = {}
for w in words:
    k = norm(w['w']).replace("'", '') or 'x'; seen[k] = seen.get(k, 0) + 1
    w['key'] = k if seen[k] == 1 else f'{k}{seen[k]}'
sig = np.concatenate([np.zeros(int(CFG.get('lead_s', 0.1) * sr0), np.float32)] + pieces + [np.zeros(int(CFG.get('tail_s', 1.5) * sr0), np.float32)])
with wave.open(os.path.join(OUTD, 'voice.wav'), 'wb') as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr0); o.writeframes((np.clip(sig, -1, 1) * 32767).astype('<i2').tobytes())
speech_end = words[-1]['end']
json.dump(dict(text=' '.join(c[0] for c in CFG['chunks']), voice=CFG['model'], length_scale=CFG.get('length_scale'), lead_s=CFG.get('lead_s'),
               speech_end_s=round(speech_end, 3), duration_s=round(len(sig) / sr0, 3), n_words=len(words), words=words),
          open(os.path.join(OUTD, 'words.json'), 'w'), indent=1)
open(os.path.join(OUTD, 'align_report.txt'), 'w').write('\n'.join(report) + '\n')
print(f'voce {len(sig) / sr0:.2f} s (parlato fino a {speech_end:.2f} s), {len(words)} parole, {len(words) / speech_end:.2f} parole/s')
print('\n'.join(report))
