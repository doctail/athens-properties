"""LOCAL tool (not run on the pod): Piper voice + word times for the reel. Free, offline.
  python make_voice.py PIPER_BIN VOICE_ONNX PARAKEET_DIR  -> assets/voice.wav (22.05 kHz mono) + assets/words.json
Piper says the line; a pause is added after "Silence."; Parakeet (sherpa-onnx) gives each word's start time.
Needs a python with sherpa_onnx (run it with that interpreter)."""
import json, os, subprocess, sys, wave
import numpy as np
import sherpa_onnx

PIPER, VOICE, PK = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, 'assets'); os.makedirs(A, exist_ok=True)
TEXT = ("This button has one rule: do not press it. Nico pressed it. Silence. "
        "Then the whole park exploded in confetti. He's visitor number one million!")
WORDS = TEXT.replace(':', '').replace('.', '').replace('!', '').split()
LEAD, PAUSE_AFTER, PAUSE = 0.12, 'Silence', 0.30
tmp = os.path.join(A, '_raw.wav')
subprocess.run([PIPER, '-m', VOICE, '-c', VOICE + '.json', '--length-scale', '0.95', '--sentence-silence', '0.22', '-f', tmp],
               input=TEXT.encode(), check=True, stderr=subprocess.DEVNULL)
w = wave.open(tmp); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768; w.close()
os.remove(tmp)


def align(sig):
    r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=PK + '/encoder.int8.onnx', decoder=PK + '/decoder.int8.onnx',
                                                      joiner=PK + '/joiner.int8.onnx', tokens=PK + '/tokens.txt', model_type='nemo_transducer')
    s = r.create_stream(); s.accept_waveform(sr, sig); r.decode_stream(s)
    starts = [tm for tok, tm in zip(s.result.tokens, s.result.timestamps) if tok.startswith(' ')]
    return starts


st = align(x)
assert len(st) == len(WORDS), (len(st), len(WORDS))
# pause after "Silence": cut at the quietest 20 ms between its start and the next word
i = WORDS.index(PAUSE_AFTER)
a, b = int((st[i] + 0.35) * sr), int(st[i + 1] * sr)
hop = int(0.02 * sr)
en = [np.abs(x[k:k + hop]).mean() for k in range(a, b - hop, hop // 2)]
cut = a + int(np.argmin(en)) * (hop // 2) + hop // 2
x = np.concatenate([np.zeros(int(LEAD * sr)), x[:cut], np.zeros(int(PAUSE * sr)), x[cut:]]).astype(np.float32)
st = [s + LEAD + (PAUSE if s * sr > cut else 0) for s in st]
end = len(x) / sr
# word end = next start (last: end of speech energy)
nz = np.nonzero(np.abs(x) > 0.02)[0]; speech_end = nz[-1] / sr
keys, seen = [], {}
for wd in WORDS:
    k = wd.lower().strip(','); seen[k] = seen.get(k, 0) + 1
    keys.append(k if seen[k] == 1 else f'{k}{seen[k]}')
out = [dict(w=wd, key=k, t=round(s, 3), end=round(st[j + 1] if j + 1 < len(st) else speech_end, 3))
       for j, (wd, k, s) in enumerate(zip(WORDS, keys, st))]
with wave.open(os.path.join(A, 'voice.wav'), 'wb') as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
json.dump(dict(text=TEXT, voice=os.path.basename(VOICE), length_scale=0.95, lead_s=LEAD, duration_s=round(end, 3), words=out),
          open(os.path.join(A, 'words.json'), 'w'), indent=1)
print('voice', round(end, 2), 's;', ' '.join(f"{o['w']}@{o['t']}" for o in out))
