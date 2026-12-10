"""Reads the benchmark (pod_bench.sh) and CHOOSES the render configuration: the most beautiful preset (reel_presets rank)
and the smallest sparse factor N whose predicted total pod time fits the budget, using only measured numbers:
seconds per rendered frame, first-render compile time, scene build, post seconds per frame, reprojection seconds and quality
(PSNR/SSIM of a rebuilt frame against the true render), GPU use sampled every second during each preset's frames.
python bench_pick.py BENCH_DIR ELAPSED_S BUDGET_S TOL_S QUICK JOBS   -> BENCH_DIR/BENCH.txt, BENCH_DIR/CHOICE.env"""
import json, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'src'))
import numpy as np
import reel_timeline as TL
import reel_warp as RW
from reel_presets import PRESETS, BENCH

B, ELAPSED, BUDGET, TOL, QUICK, JOBS = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5] == '1', int(sys.argv[6])
PSNR_MIN, SSIM_MIN = 33.0, 0.97          # below this the rebuilt frames are visibly worse: sparse rendering refused
TAIL_S = 30.0                             # sound + loudness + mux + sheets (measured locally: ~15-25 s)
t_bench0 = time.time()


def read_exr(path):
    import OpenEXR
    rgb = z = None
    for pt in OpenEXR.File(path).parts:
        for k, v in pt.channels.items():
            if k.endswith('Combined'): rgb = np.asarray(v.pixels)[..., :3].astype(np.float32)
            elif k.endswith('Z'): z = np.asarray(v.pixels).astype(np.float32)
    return rgb, np.minimum(z, RW.SKY_Z)


def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


gpu = []
if os.path.exists(os.path.join(B, 'gpu.csv')):
    for ln in open(os.path.join(B, 'gpu.csv')):
        p = [v.strip() for v in ln.split(',')]
        try: gpu.append((float(p[0]), float(p[1]), float(p[2])))
        except (ValueError, IndexError): pass

post_s = float(open(os.path.join(B, 'post_s.txt')).read().strip()) if os.path.exists(os.path.join(B, 'post_s.txt')) else 2.0
rows = {}
for name in BENCH + ['cy16']:
    tj = os.path.join(B, name, 'timing.json')
    if name == 'cy16' and 'cy32' in rows:                    # not rendered: extrapolated from cy32 (samples x0.5)
        r = dict(rows['cy32']); r.update(spf=rows['cy32']['spf'] * 0.6, smax=rows['cy32']['smax'] * 0.6, est=True, quality={}); rows[name] = r; continue
    if not os.path.exists(tj): continue
    T = json.load(open(tj)); fs = T['frame_s']
    util = [g[1] for g in gpu for (a, b) in T.get('wall', []) if a <= g[0] <= b]
    mem = [g[2] for g in gpu for (a, b) in T.get('wall', []) if a <= g[0] <= b]
    r = dict(spf=statistics.median(fs), smax=max(fs), warm=T['warm_s'], build=T['build_s'], device=T['device'],
             gpu=(sum(util) / len(util)) if util else None, mem=max(mem) if mem else None, est=False, quality={})
    d = os.path.join(B, name)
    try:      # reprojection quality and cost: N=2 rebuilds 39 from 38+40, N=3 rebuilds 39 and 40 from 38+41
        K = {f: read_exr(os.path.join(d, f'w_{f:04d}.exr')) for f in (38, 39, 40, 41)}
        for N, (a, b, mids) in {2: (38, 40, (39,)), 3: (38, 41, (39, 40))}.items():
            ps, ss = [], []
            for m in mids:
                t0 = time.time(); out, _ = RW.interpolate(K[a][0], K[a][1], a - 1, K[b][0], K[b][1], b - 1, m - 1); r['interp_s'] = time.time() - t0
                ps.append(RW.psnr(srgb(out), srgb(K[m][0]))); ss.append(RW.ssim(srgb(out), srgb(K[m][0])))
            r['quality'][N] = (min(ps), min(ss))
        r['quality'][1] = (RW.psnr(srgb(K[38][0]), srgb(K[39][0])), RW.ssim(srgb(K[38][0]), srgb(K[39][0])))   # 'repeat a frame' reference
    except Exception as ex:
        r['qerr'] = str(ex)
    rows[name] = r
if not rows:
    print('ERRORE: nessun preset misurato'); sys.exit(1)

elapsed = ELAPSED + (time.time() - t_bench0)


def predict(name, N):
    r = rows[name]
    plan = list(range(1, TL.FRAMES + 1, 20)) if QUICK else TL.render_plan(N)
    n_r = len(plan); n_i = 0 if QUICK else TL.FRAMES - n_r
    render = r['build'] + r['warm'] + n_r * r['spf']
    post = (n_r * post_s + n_i * (post_s + r.get('interp_s', 2.0))) / max(1, JOBS)
    phase = max(render, post) + 2 * post_s
    return n_r, render, post, elapsed + phase + TAIL_S


def allowed(name, N):
    if N == 1 or QUICK: return N == 1
    q = rows[name]['quality'].get(N) or (rows.get('cy32', {}).get('quality', {}).get(N))
    return bool(q) and q[0] >= PSNR_MIN and q[1] >= SSIM_MIN


order = sorted(rows, key=lambda n: PRESETS[n]['rank'])
choice = None
for limit in (BUDGET, TOL):
    for name in order:
        for N in (1, 2, 3):
            if allowed(name, N) and predict(name, N)[3] <= limit:
                choice = (name, N, limit); break
        if choice: break
    if choice: break
warn = ''
if not choice:
    best = min(((predict(n, N)[3], n, N) for n in rows for N in (1, 2, 3) if allowed(n, N)))
    choice = (best[1], best[2], None); warn = f'AVVISO: nessun preset sta nei {TOL:.0f} s: scelto il piu\' veloce ({best[0]:.0f} s previsti)'
name, N, lim = choice
r = rows[name]
par = 2 if (r.get('gpu') is not None and r['gpu'] < 60 and not r['est'] and r['device'] not in ('CPU',)) else 1

L = [f'BENCHMARK reel Nico ({time.strftime("%F %T")}), tempo gia\' trascorso {elapsed:.0f} s, budget {BUDGET:.0f} s (tolleranza {TOL:.0f} s), '
     f'post {post_s:.2f} s/fotogramma su 1 core x {JOBS} processi']
L.append('preset  | s/fotogramma (max) | compilazione | scena | GPU media % | VRAM MiB | qualita\' N=2 / N=3 (PSNR dB, SSIM) | fotogrammi da rendere e totale previsto N=1 / N=2 / N=3')
for n in order:
    x = rows[n]; q = x['quality']
    qs = ' / '.join(f'{q[k][0]:.1f} {q[k][1]:.3f}' if k in q else 'n/d' for k in (2, 3))
    pr = ' / '.join(f'{predict(n, k)[0]} -> {predict(n, k)[3]:.0f} s' + ('' if allowed(n, k) else ' (no)') for k in (1, 2, 3))
    gp = f'{x["gpu"]:.0f}' if x.get('gpu') is not None else 'n/d'
    L.append(f'{n:7s} | {x["spf"]:.2f} ({x["smax"]:.2f}){" stima" if x["est"] else ""} | {x["warm"]:.1f} s | {x["build"]:.1f} s | {gp} | '
             f'{x["mem"] if x.get("mem") is not None else "n/d"} | {qs} | {pr}')
nr, rend, post, tot = predict(name, N)
L.append(f'SCELTA: PRESET={name} ({PRESETS[name]["label"]}) SPARSE={N} PAR={par}: {nr} fotogrammi resi su {TL.FRAMES}, '
         f'render {rend:.0f} s, post {post:.0f} s in parallelo, totale previsto {tot:.0f} s ({tot / TL.FRAMES:.2f} s per fotogramma finale)')
if warn: L.append(warn)
open(os.path.join(B, 'BENCH.txt'), 'w').write('\n'.join(L) + '\n')
open(os.path.join(B, 'CHOICE.env'), 'w').write(f'PRESET={name}\nSPARSE={N}\nPAR={par}\nPRED_TOTAL={tot:.0f}\nPRED_SPF={r["spf"]:.2f}\n')
print('\n'.join('[build] bench: ' + x for x in L))
