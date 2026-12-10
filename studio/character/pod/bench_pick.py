"""Reads the benchmark (pod_bench.sh) and CHOOSES the render configuration: engine preset (reel_presets rank, as before:
EEVEE when it gets the NVIDIA GPU, else Cycles) and the HIGHEST world quality level q1..q4 (reel_world.py) whose predicted
PRODUCTION time fits the budget. Production = a launch with PRESET and WORLD already set (benchmark skipped):
install (venv ready) + scene build + first render (shader compile) + 240 frames / PAR gain + post tail + sound/mux/sheets.
Only measured numbers: seconds per rendered frame per level (median of 3 representative frames), build and compile time,
post seconds per frame on one core, GPU use sampled every second during each level's frames.
python bench_pick.py BENCH_DIR ELAPSED_S BUDGET_S QUICK JOBS COMMIT   -> BENCH_DIR/BENCH.txt, BENCH_DIR/CHOICE.env"""
import json, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'src'))
import reel_timeline as TL
from reel_presets import PRESETS

B, ELAPSED, BUDGET, QUICK, JOBS, COMMIT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4] == '1', int(sys.argv[5]), sys.argv[6]
INSTALL_S = 25.0          # production install with the venv already in /workspace (A40 run: 18 s) + camera check
TAIL_S = 50.0             # sound + loudness + mux + preview + sheet (A40 run: 46 s)
RENDER_MARGIN = 1.05      # render-phase uncertainty (A40 run: predicted 594 s, measured 580 s)
# PAR=2 (two Blender processes on one GPU) measured on the A40 with EEVEE at 13% GPU use: 0.70 s/frame alone ->
# (172 s - build - compile) / 240 = 0.58 s/frame of wall time = gain 1.2. Lower gain assumed when the GPU is busier.


def par_gain(gpu):
    if gpu is None: return 1, 1.0
    if gpu < 40: return 2, 1.2
    if gpu < 60: return 2, 1.1
    return 1, 1.0


gpu = []
if os.path.exists(os.path.join(B, 'gpu.csv')):
    for ln in open(os.path.join(B, 'gpu.csv')):
        p = [v.strip() for v in ln.split(',')]
        try: gpu.append((float(p[0]), float(p[1]), float(p[2])))
        except (ValueError, IndexError): pass
post_s = float(open(os.path.join(B, 'post_s.txt')).read().strip()) if os.path.exists(os.path.join(B, 'post_s.txt')) else 3.0

rows = {}
for d in sorted(os.listdir(B)):
    tj = os.path.join(B, d, 'timing.json')
    if not os.path.isfile(tj): continue
    T = json.load(open(tj)); fs = T['frame_s']
    util = [g[1] for g in gpu for (a, b) in T.get('wall', []) if a <= g[0] <= b]
    mem = [g[2] for g in gpu for (a, b) in T.get('wall', []) if a <= g[0] <= b]
    rows[(T['preset'], T.get('world', 2))] = dict(spf=statistics.median(fs), smax=max(fs), warm=T['warm_s'], build=T['build_s'], device=T['device'],
                                                  gpu=(sum(util) / len(util)) if util else None, mem=max(mem) if mem else None, samples=T['samples'])
if not rows:
    print('ERRORE: nessun preset misurato'); sys.exit(1)
# the first-render compile is timed once per engine (at the highest level): give it to every level of that engine
for (p_, w_), r in rows.items():
    r['warm'] = max(x['warm'] for (pp, _), x in rows.items() if pp == p_)


def predict(key):
    r = rows[key]; par, gain = par_gain(r['gpu']) if r['device'] not in ('CPU',) else (1, 1.0)
    nf = 12 if QUICK else TL.FRAMES
    render = (r['build'] + r['warm'] + nf * r['spf'] / gain) * RENDER_MARGIN
    post = nf * post_s / max(1, JOBS)
    phase = max(render, post) + 2 * post_s
    return par, render, INSTALL_S + phase + TAIL_S


order = sorted(rows, key=lambda k: (PRESETS[k[0]]['rank'], -k[1]))
choice = next((k for k in order if predict(k)[2] <= BUDGET), None)
warn = ''
if choice is None:
    choice = min(rows, key=lambda k: predict(k)[2]); warn = f'AVVISO: nessuna configurazione sta nei {BUDGET:.0f} s: scelta la piu\' veloce'
par, rend, tot = predict(choice)
elapsed = ELAPSED

L = [f'BENCHMARK reel Nico ({time.strftime("%F %T")}), commit {COMMIT}, tempo gia\' trascorso {elapsed:.0f} s (installazione + benchmark), '
     f'budget di produzione {BUDGET:.0f} s, post {post_s:.2f} s/fotogramma su 1 core x {JOBS} processi']
L.append('preset mondo | s/fotogramma (max) | campioni | compilazione | scena | GPU media % | VRAM MiB | PAR | produzione prevista')
for k in order:
    x = rows[k]; pp, rr, tt = predict(k)
    gp = f'{x["gpu"]:.0f}' if x.get('gpu') is not None else 'n/d'
    L.append(f'{k[0]:6s} q{k[1]} | {x["spf"]:.2f} ({x["smax"]:.2f}) | {x["samples"]} | {x["warm"]:.1f} s | {x["build"]:.1f} s | {gp} | '
             f'{x["mem"] if x.get("mem") is not None else "n/d"} | {pp} | {tt:.0f} s{"" if tt <= BUDGET else " (fuori budget)"}')
L.append(f'SCELTA: PRESET={choice[0]} ({PRESETS[choice[0]]["label"]}) WORLD=q{choice[1]} PAR={par}: render {rend:.0f} s, '
         f'produzione prevista {tot:.0f} s ({tot / TL.FRAMES:.2f} s per fotogramma finale); questo lancio col benchmark ~{tot + elapsed - INSTALL_S:.0f} s')
if warn: L.append(warn)
open(os.path.join(B, 'BENCH.txt'), 'w').write('\n'.join(L) + '\n')
open(os.path.join(B, 'CHOICE.env'), 'w').write(f'PRESET={choice[0]}\nWORLD=q{choice[1]}\nSPARSE=1\nPAR={par}\nPRED_TOTAL={tot:.0f}\n'
                                               f'PRED_SPF={rows[choice]["spf"]:.2f}\nCOMMIT={COMMIT}\n')
print('\n'.join('[build] bench: ' + x for x in L))
