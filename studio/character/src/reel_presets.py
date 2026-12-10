"""Render presets for the reel (budget: <= 2.5 s per final frame on the pod, everything included).
rank = beauty order used by the benchmark (1 = most beautiful). The benchmark keeps the best rank that fits the budget.
Nico, god rays (cheap screen-space shafts), dust, bloom, grain and captions are added in post (reel_post.py)."""

PRESETS = {
    # Cycles path tracing, denoised (OptiX on the pod), no volume: god rays come from post
    'cy64v': dict(rank=1, engine='CYCLES', samples=64, noise=0.03, volume=1, bounces=4, label='Cycles 64 spp + volume leggero'),
    'cy64':  dict(rank=2, engine='CYCLES', samples=64, noise=0.03, volume=0, bounces=4, label='Cycles 64 spp'),
    'ee':    dict(rank=3, engine='EEVEE', samples=32, volume=0, label='EEVEE (campioni TAA dal livello WORLD)'),
    'cy32':  dict(rank=4, engine='CYCLES', samples=32, noise=0.05, volume=0, bounces=3, label='Cycles 32 spp'),
    'cy16':  dict(rank=5, engine='CYCLES', samples=16, noise=0.08, volume=0, bounces=2, label='Cycles 16 spp (emergenza)'),
    # the old pod settings (74 s/frame on an A40): reference only, never chosen by the benchmark
    'legacy': dict(rank=99, engine='CYCLES', samples=768, noise=0.008, volume=2, bounces=6, label='vecchio (768 spp, volume pieno)'),
}
BENCH = ['cy64v', 'cy64', 'cy32', 'ee']     # what pod_bench.sh measures (cy16 is extrapolated from cy32)
