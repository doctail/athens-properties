"""Builds VO track (piper lines placed on the timeline), synthesized music bed and SFX, then mixes (-14 LUFS via ffmpeg loudnorm)."""
import numpy as np, subprocess, json, wave
D = "/tmp/claude-0/s/384565725617/scratchpad/om/doc"; SR = 48000; T = 42.5; N = int(T*SR)
starts = [0.6, 5.2, 12.4, 16.8, 22.3, 27.2, 32.9]
def load(p):
    pcm = subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(pcm,np.int16).astype(np.float32)/32768
vo = np.zeros(N, np.float32); spans=[]
for i,s in enumerate(starts):
    a = load(f"{D}/vo/l{i:02d}.wav"); k=int(s*SR); vo[k:k+len(a)] += a[:N-k]; spans.append((s, s+len(a)/SR))
json.dump(spans, open(f"{D}/vo_spans.json","w"))
t = np.arange(N)/SR; rng = np.random.default_rng(7)
def env(a,b,fi=0.5,fo=0.5):
    e=np.clip((t-a)/max(fi,1e-3),0,1)*np.clip((b-t)/max(fo,1e-3),0,1); return e
def lp(x, a):  # one-pole lowpass
    y=np.empty_like(x); acc=0.0
    import scipy.signal as ss
    return ss.lfilter([a],[1,a-1],x).astype(np.float32)
def note(f, a, b, amp, bright=0.3):
    ph=2*np.pi*f*t; v=np.sin(ph)+bright*np.sin(2*ph)+bright*0.5*np.sin(3*ph)+0.15*np.sin(ph*1.003)
    return amp*v*env(a,b,1.2,1.5)
mus = np.zeros(N, np.float32)
A,F,C,G,E,Dm = 220.0,174.61,261.63,196.0,164.81,146.83
def chord(root, third, fifth, a, b, amp=0.05):
    for f in (root/2, root, root*third, root*fifth): mus[:] += note(f, a, b, amp)
# act 1 (before): gentle minor-ish waltz pads + plucks
for k,(r,th,fi) in enumerate([(A,1.189,1.498),(F,1.26,1.498),(C,1.26,1.498),(G,1.26,1.498)]):
    chord(r,th,fi, k*2.9, k*2.9+3.4, 0.035)
for k in range(22):  # music-box plucks
    f=[880,1046.5,1318.5,1174.7,987.8,880][k%6]; s=0.3+k*0.5
    mus += 0.05*np.sin(2*np.pi*f*t)*np.exp(-np.clip(t-s,0,None)*5)*(t>=s)
# tension rise 9.5-11.6
mus += 0.06*np.sin(2*np.pi*(55+ (t-9.5)*20)*t)*env(9.5,11.7,1.5,0.05)
# act 2 (after the quake): low drone + dark pads, 14 - 32.6
mus += 0.07*np.sin(2*np.pi*55*t)*env(13.5,33,2,2) + 0.03*np.sin(2*np.pi*82.4*t)*env(13.5,33,2,2)
for k,(r,th,fi) in enumerate([(A,1.189,1.498),(Dm*2,1.189,1.498),(E,1.26,1.498),(A,1.189,1.498),(F,1.26,1.498),(E,1.26,1.498)]):
    chord(r,th,fi, 14.5+k*3.0, 14.5+k*3.0+3.6, 0.03)
# act 3 (rebuild): major lift C - G - A minor - F - C
for k,(r,th,fi) in enumerate([(C,1.26,1.498),(G,1.26,1.498),(A,1.189,1.498),(F,1.26,1.498),(C,1.26,1.498)]):
    chord(r,th,fi, 32.6+k*2.0, 32.6+k*2.0+2.6 if k<4 else 42.4, 0.04)
mus *= (1 - 0.0*t)
# SFX
sfx = np.zeros(N, np.float32)
brown = np.cumsum(rng.normal(0,1,N)).astype(np.float32); brown -= lp(brown, 0.0005); brown /= np.abs(brown).max()
rum = lp(brown, 0.02); rum /= np.abs(rum).max()
sfx += 0.9*rum*env(11.6,15.2,0.15,1.8)*(1+0.5*np.sin(2*np.pi*7*t))
for s in (11.6, 12.1, 13.0):  # cracks/thuds
    sfx += 0.8*np.sin(2*np.pi*48*t)*np.exp(-np.clip(t-s,0,None)*9)*(t>=s)
    sfx += 0.3*rng.normal(0,1,N)*np.exp(-np.clip(t-s,0,None)*30)*(t>=s)
# fire crackle 16.6-27
cr = np.zeros(N,np.float32); idx = rng.choice(np.arange(int(16.6*SR),int(27*SR)), 900, replace=False); cr[idx]=rng.uniform(-1,1,900)
cr = lp(cr,0.6); sfx += 0.9*cr*env(16.6,27,0.8,1.5) + 0.12*lp(rng.normal(0,1,N).astype(np.float32),0.05)*env(16.6,27,1,1.5)
# hooves 27.2-29.8
for k in range(14):
    s=27.3+k*0.18+(0.05 if k%2 else 0); sfx += 0.35*np.sin(2*np.pi*(380+40*(k%3))*t)*np.exp(-np.clip(t-s,0,None)*60)*(t>=s)
# projector clatter (24 Hz clicks) whole video, very low
clk = np.zeros(N,np.float32); clk[::SR//24]=1; sfx += 0.05*lp(clk,0.5)*env(0,T,0.5,1)
# whoosh into end card
sfx += 0.25*lp(rng.normal(0,1,N).astype(np.float32),0.08)*env(38.0,39.2,1.0,0.3)
# duck music under VO (-10 dB)
duck = np.ones(N,np.float32)
for a,b in spans: duck = np.minimum(duck, 1-0.68*env(a-0.2,b+0.2,0.25,0.4))
mix = vo*1.0 + mus*duck*0.9 + sfx*np.maximum(duck,0.55)*0.6
mix = np.tanh(mix*1.1)/1.1
def wr(p,x):
    x=np.clip(x,-1,1); w=wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
wr(f"{D}/vo_track.wav", vo); wr(f"{D}/mix_raw.wav", mix)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{D}/mix_raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-ac","2",f"{D}/mix.wav"],check=True)
print("ok", spans[-1])
