"""Writes shots.json of grocery-100 (run from anywhere: python3 gen_shots.py). All set coordinates are relative to the set origin,
converted to world here for coins / panels / bars / texts. Times: seconds or word keys of voice/words.json."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
M, F, R = (-600.0, 0.0, 0.0), (600.0, 0.0, 0.0), (1400.0, 0.0, 0.0)
def W(O, p): return [round(O[0] + p[0], 4), round(O[1] + p[1], 4), round(p[2] if len(p) > 2 else 0.0, 4)]

S = []
def shot(name, scale, t0, set_, cam, chars=None, full=None, text=None):
    d = dict(name=name, scale=scale, t0=t0, set=set_, cam=cam)
    if chars: d['chars'] = chars
    if full: d['full'] = full
    if text: d['text'] = text
    S.append(d)
def mv(rel, p0, g0, l0, p1, g1, l1, r0=0, r1=0, fstop=4.0, follow=False, focus='tgt', ease='io'):
    c = dict(rel=rel, ease=ease, fstop=fstop, focus=focus, **{'from': dict(pos=p0, tgt=g0, lens=l0, roll=r0), 'to': dict(pos=p1, tgt=g1, lens=l1, roll=r1)})
    if follow: c['follow'] = True
    return c

# ------------------------------------------------------------------ panels (3D numbers in the world), bars, static signs
PANELS, TEXTS = [], {}
def panel(id_, O, at, text, sub='', size=0.2, t0=0, t1=99, fg='#FFD25A', bg='#2A1D17', count=None, type_=None, yaw=0, post=False, **kw):
    p = dict(id=id_, text=text, sub=sub, at=W(O, at), size=size, t0=t0, t1=t1, fg=fg, bg=bg, yaw=yaw, **kw)
    if count: p['count'] = count
    if type_: p['type'] = type_
    if post: p['post'] = True
    PANELS.append(p)
    w = max(len(text) * 0.66 * size, len(sub) * 0.66 * 0.42 * size) + size * 0.7; h = size * (1.25 + (0.75 if sub else 0))
    TEXTS[id_] = dict(c=W(O, at), half=[round(w / 2, 3), round(h / 2, 3)], **({'axis': 'x'} if abs(yaw) > 45 else {}))
def static_sign(id_, O, at, body, size):
    w = size * 0.66 * len(body) + size * 0.8; h = size * 1.6
    TEXTS[id_] = dict(c=W(O, at), half=[round(w / 2, 3), round(h / 2, 3)])
static_sign('grocery', M, (0, 1.3, 2.75), 'GROCERY', 0.36)
static_sign('farm', F, (4.2, 4.53, 2.0), 'FARM', 0.28)
static_sign('plant', R, (-4, 6.12, 2.75), 'FOOD PLANT', 0.32)
static_sign('warehouse', R, (5.5, 6.22, 2.3), 'WAREHOUSE', 0.42)
static_sign('store', R, (13.5, 6.15, 2.4), 'GROCERY', 0.38)
static_sign('diner', R, (22, 5.82, 2.05), 'DINER', 0.34)

panel('reg', M, (0.95, 0.585, 1.02), '$100.00', 'TOTAL', 0.06, 0, 6.4, fg='#7CFFB2', bg='#14261E', pop=False, emit=2.5)
panel('farm1890', F, (0.6, 1.0, 0.85), '$18.90', 'TO FARMS', 0.14, 'farms-0.3', 'thats-0.2', count=['get', 1.6])
panel('usda', F, (2.0, 1.3, 1.25), 'USDA ERS', 'FOOD DOLLAR 2025', 0.16, 11.4, 13.6, fg='#FBF7EE', bg='#2A9D8F', post=True)
panel('rest8110', F, (-1.25, 1.35, 0.62), '$81.10', 'AFTER THE FARM', 0.14, 15.6, 18.1, count=['other', 1.6])
panel('proc2660', R, (-3.0, 6.0, 1.95), '$26.60', 'PROCESSING, 2023', 0.16, 25.6, 28.0, count=['processing2', 1.6])
panel('barproc', R, (-6.35, 4.3, 1.68), '$26.60', 'PROCESSING', 0.13, 29.3, 31.2)
panel('barfarm', R, (-5.45, 4.3, 1.26), 'UNDER $19', 'FARMS', 0.1, 28.7, 31.2)
panel('bar2023', R, (-5.95, 4.3, 2.1), '2023', 'FOOD AT HOME', 0.1, 28.2, 31.2, fg='#FBF7EE', bg='#3F4660')
panel('diner750', R, (20.9, 4.6, 0.85), '$7.50', 'TO FARMS', 0.14, 39.2, 44.4, count=['just', 1.4])
panel('comment', R, (22.55, 4.35, 1.25), 'I guessed $50', 'COMMENT', 0.14, 46.4, 60, fg='#2A1D17', bg='#FBF7EE', subc='#F2645A',
      rim='#2A9D8F', type_=['comment', 1.4], yaw=-15, emit=0.2)
BARS = [dict(at=W(R, (-5.45, 4.3, 0.08)), w=0.34, d=0.34, h=0.925, color='#F2B630', t0=28.0, grow=[28.1, 0.6], t1=31.2),
        dict(at=W(R, (-6.35, 4.3, 0.08)), w=0.34, d=0.34, h=1.33, color='#F2645A', t0=28.0, grow=[28.5, 0.8], t1=31.2)]

# ------------------------------------------------------------------ coins: 100 x $1 (19 = $18.90 with the last at 0.9, 81 = the rest)
COINS = dict(n=100, r=0.045, thick=0.012, keys=[
    dict(t=0.0, snap=True, groups=[dict(ids=[0, 100], at=W(M, (-0.35, 0.47, 0.656)), layout='stacks', per=10, cols=5, dx=0.105)]),
    dict(t='leaves-0.4', dur=0.45, stagger=1.1, arc=0.22, groups=[dict(ids=[0, 100], at=W(M, (0.95, 0.42, 0.70)), layout='sink')]),
    dict(t=8.55, dur=0.75, stagger=1.3, arc=0.0, groups=[
        dict(ids=[0, 19], at=W(F, (0.6, 0.7, 0.45)), layout='stacks', per=10, cols=2, dx=0.105, last=0.9, **{'from': W(F, (0.6, 0.7, 3.2))}),
        dict(ids=[19, 100], at=W(F, (-1.25, 0.85, 0.12)), layout='stacks', per=9, cols=3, dx=0.105, **{'from': W(F, (-1.25, 0.85, 3.2))})]),
    dict(t=18.1, snap=True, groups=[dict(ids=[19, 100], rel='truck', at=[0.0, 0.0, 0.56], layout='stacks', per=9, cols=3, dx=0.105)]),
    dict(t=24.7, dur=0.6, stagger=1.4, arc=0.6, groups=[dict(ids=[19, 46], at=W(R, (-3.0, 6.1, 0.7)), layout='sink'),
                                                        dict(ids=[46, 100], rel='truck', at=[0.0, 0.0, 0.56], layout='stacks', per=9, cols=3, dx=0.105)]),
    dict(t=36.0, snap=True, groups=[dict(ids=[0, 100], at=W(R, (21.45, 4.72, 0.571)), layout='stacks', per=10, cols=5, dx=0.1)]),
    dict(t='seven-0.6', dur=0.5, stagger=1.6, arc=0.15, groups=[
        dict(ids=[0, 8], at=W(R, (20.95, 4.62, 0.571)), layout='stacks', per=8, cols=1, last=0.5),
        dict(ids=[8, 100], at=W(R, (19.9, 5.8, 0.9)), layout='sink')]),
])
TRUCK = dict(set='road', keys=[[18.1, -16.0, 2.75, 0], [20.3, -3.0, 2.75, 0], [31.3, -3.0, 2.75, 0], [34.8, 9.0, 2.75, 0]])

# ------------------------------------------------------------------ shots (28)
NI = lambda x, y, act, **k: dict(x=x, y=y, act=act, **k)
shot('S01 macro: 100 coins on the belt (hook)', 'macro', 0.0, 'market',
     mv([-0.35, 0.47, 0.66], [-0.32, -0.34, 0.17], [0.06, 0.05, 0.0], 40, [-0.13, -0.27, 0.10], [0.14, 0.05, 0.02], 44, -6, 2, fstop=2.8))
shot('S02 wide: the checkout, Nico pays, Rosa waves', 'wide', 1.55, 'market',
     mv([0.5, 0.3, 0], [-1.1, -2.7, 1.4], [0.3, 0.6, 0.8], 28, [-0.7, -2.4, 1.25], [0.3, 0.6, 0.82], 30, 3, -1, fstop=5.6, focus='nico'),
     chars=dict(nico=NI(0.45, -0.3, 'pay'), rosa=NI(1.9, 0.95, 'wave')), full=['nico'], text=['grocery', 'reg'])
shot('S03 CU: Nico, let\'s follow every dollar', 'cu', 3.0, 'market',
     mv('nico', [-0.36, -0.95, 0.78], [0, 0, 0.68], 40, [-0.26, -0.85, 0.74], [0, 0, 0.69], 42, -2, 3, fstop=2.8, focus='nico'),
     chars=dict(nico=NI(0.45, -0.3, 'cheer')))
shot('S04 macro: the register eats the coins, $100.00', 'macro', 4.55, 'market',
     mv([0.95, 0.5, 0.77], [-1.6, -1.2, 0.35], [-0.25, 0.1, 0.05], 26, [-1.3, -1.0, 0.3], [-0.2, 0.1, 0.07], 28, 5, -2, fstop=4.0),
     text=['reg'])
shot('S05 wide aerial: the farm (white flash)', 'wide', 6.4, 'farm',
     mv([0.5, 1.5, 0], [-1.6, -6.2, 3.3], [1.0, 3.5, 0.8], 22, [-0.9, -4.8, 1.9], [1.0, 3.5, 0.9], 24, -3, 1, fstop=8, focus=[1.0, 0.0, 0.8]),
     chars=dict(walt=NI(1.3, 0.95, 'wave')), text=['farm'])
shot('S06 medium: coins rain on the crate and the pallet', 'medium', 8.4, 'farm',
     mv([0.25, 0.8, 0], [-0.4, -3.4, 1.15], [0.0, 0.6, 0.5], 28, [-0.2, -2.9, 0.95], [0.0, 0.6, 0.52], 29, 2, -2, fstop=5.6, focus=[0.5, 0.0, 0.5]),
     chars=dict(walt=NI(0.95, 1.0, 'surprised')), full=['walt'], text=['farm1890'])
shot('S07 macro: 19 coins and the $18.90 sign', 'macro', 10.2, 'farm',
     mv([0.6, 0.7, 0.45], [-0.35, -1.15, 0.25], [0, 0.1, 0.22], 30, [-0.2, -1.0, 0.2], [0, 0.1, 0.25], 32, -4, 2, fstop=2.8),
     text=['farm1890'])
shot('S08 close: USDA sign, Walt waves', 'close', 11.7, 'farm',
     mv([2.3, 1.3, 0], [-0.95, -1.85, 1.05], [-0.15, 0, 0.95], 28, [-0.65, -1.65, 0.98], [-0.12, 0, 0.95], 30, 3, -1, fstop=4.0, focus=[0, 0, 1.0]),
     chars=dict(walt=NI(2.68, 1.35, 'wave')), text=['usda'])
shot('S09 wide: Nico walks to the big pallet', 'wide', 13.6, 'farm',
     mv('nico', [-1.0, -2.7, 1.3], [0.9, 0.6, 0.45], 24, [-0.55, -2.35, 1.0], [1.0, 0.6, 0.5], 26, -2, 1, follow=True, fstop=5.6, focus='nico'),
     chars=dict(nico=NI(-3.4, 0.35, 'walk')), full=['nico'])
shot('S10 CU: Nico thinks: where is the rest?', 'cu', 15.1, 'farm',
     mv('nico', [0.42, -0.95, 0.78], [0, 0, 0.68], 40, [0.3, -0.84, 0.74], [0, 0, 0.68], 42, 2, -3, fstop=2.8, focus='nico'),
     chars=dict(nico=NI(-2.2, 0.35, 'think')))
shot('S11 macro: 81 coins and the $81.10 sign', 'macro', 16.3, 'farm',
     mv([-1.25, 0.85, 0.12], [0.35, -1.2, 0.35], [0, 0.2, 0.3], 30, [0.22, -1.05, 0.3], [0, 0.2, 0.32], 32, 4, -2, fstop=2.8),
     text=['rest8110'])
shot('S12 wide: the truck with the coins drives in', 'wide', 18.1, 'road',
     mv([-8.0, 2.75, 0], [-3.5, -5.6, 2.1], [-3.0, 2.5, 0.8], 22, [2.5, -5.0, 1.7], [4.5, 2.5, 0.8], 24, 2, -1, fstop=8, focus=[0.5, 0, 0.8]),
     text=['plant'])
shot('S13 medium: FOOD PLANT (processing)', 'medium', 19.8, 'road',
     mv([-4.0, 6.1, 0], [1.3, -4.2, 1.2], [0, 0, 2.2], 28, [0.7, -3.7, 1.45], [0, 0, 2.35], 30, -3, 1, fstop=5.6),
     text=['plant'])
shot('S14 close: Dee the trucker (trucking)', 'close', 20.65, 'road',
     mv('dee', [-0.62, -1.45, 0.8], [0, 0, 0.68], 34, [-0.42, -1.28, 0.78], [0, 0, 0.7], 36, -2, 2, fstop=2.8, focus='dee'),
     chars=dict(dee=NI(-0.6, 1.55, 'wave')))
shot('S15 wide pan: warehouse, wholesale, the store', 'wide', 21.35, 'road',
     mv([9.5, 6.2, 0], [-4.4, -9.6, 2.7], [-4.0, 0, 2.2], 26, [3.6, -9.6, 2.7], [4.0, 0, 2.2], 26, 1, -1, fstop=8, focus=[0, 0, 1.5]),
     text=['warehouse', 'store'])
shot('S16 medium: 27 coins fly into the food plant', 'medium', 23.9, 'road',
     mv([-3.0, 4.2, 0], [-0.8, -4.0, 2.6], [0.1, 1.0, 0.6], 26, [-0.5, -3.6, 2.3], [0.1, 1.0, 0.65], 28, -2, 2, fstop=5.6),
     text=['plant'])
shot('S17 macro: the $26.60 sign (2023)', 'macro', 26.0, 'road',
     mv([-3.0, 6.0, 1.6], [0.7, -1.9, 0.1], [0, 0, 0.25], 32, [0.45, -1.65, 0.05], [0, 0, 0.3], 34, 4, -2, fstop=2.8),
     text=['proc2660'])
shot('S18 medium: two bars, processing taller than farms', 'medium', 28.0, 'road',
     mv([-5.95, 4.3, 0], [-1.2, -3.1, 1.45], [0, 0, 1.15], 28, [-0.85, -2.8, 1.35], [0, 0, 1.15], 29, -2, 2, fstop=5.6),
     text=['barproc', 'barfarm', 'bar2023'])
shot('S19 CU: Nico, more than the farm?', 'cu', 29.7, 'road',
     mv('nico', [-0.4, -0.95, 0.78], [0, 0, 0.68], 40, [-0.29, -0.85, 0.74], [0, 0, 0.69], 42, 3, -2, fstop=2.8, focus='nico'),
     chars=dict(nico=NI(-4.9, 3.95, 'surprised')))
shot('S20 wide aerial: the truck rolls on past warehouse and store', 'wide', 31.2, 'road',
     mv([1.5, 3.0, 0], [-4.5, -7.5, 4.6], [0, 2.0, 0.6], 22, [-2.4, -6.4, 3.4], [1.0, 2.0, 0.6], 24, -2, 2, fstop=8, focus=[0, 2, 0.6]),
     text=['warehouse', 'store', 'plant'])
shot('S21 close: Dee shrugs, every step takes a slice', 'close', 33.1, 'road',
     mv('dee', [0.6, -1.45, 0.82], [0, 0, 0.68], 34, [0.4, -1.3, 0.78], [0, 0, 0.7], 36, 2, -2, fstop=2.8, focus='dee'),
     chars=dict(dee=NI(4.2, 1.1, 'shrug')))
shot('S22 ECU: Nico, the twist (flash)', 'ecu', 34.8, 'road',
     mv('nico', [0.02, -0.62, 0.6], [0, 0, 0.56], 44, [-0.02, -0.55, 0.6], [0, 0, 0.56], 47, 0, -5, fstop=2.8, focus='nico'),
     chars=dict(nico=NI(21.95, 4.2, 'surprised')))
shot('S23 wide: the diner, 100 coins on the table', 'wide', 36.1, 'road',
     mv([21.4, 4.6, 0], [-1.3, -3.0, 1.45], [0.25, 1.0, 0.85], 26, [-0.9, -2.6, 1.2], [0.25, 1.0, 0.85], 28, -2, 2, fstop=5.6, focus='nico'),
     chars=dict(nico=NI(21.95, 4.2, 'happy')), full=['nico'], text=['diner'])
shot('S24 macro: 8 coins to farms, the rest to the kitchen', 'macro', 38.7, 'road',
     mv([21.1, 4.7, 0.66], [-0.2, -1.35, 0.22], [-0.05, 0, 0.05], 30, [-0.1, -1.15, 0.18], [-0.05, 0, 0.07], 32, 3, -2, fstop=2.8),
     text=['diner750'])
shot('S25 medium: Nico at the diner, cooking and serving', 'medium', 41.9, 'road',
     mv('nico', [-1.25, -1.95, 0.95], [0.1, 0.4, 0.68], 28, [-0.9, -1.75, 0.9], [0.1, 0.4, 0.7], 30, 2, -2, fstop=4.0, focus='nico'),
     chars=dict(nico=NI(21.95, 4.2, 'happy')), full=['nico'], text=['diner750', 'diner'])
shot('S26 CU: Nico points: how much did you think?', 'cu', 44.4, 'road',
     mv('nico', [-0.3, -0.95, 0.8], [0, 0, 0.7], 40, [-0.22, -0.85, 0.76], [0, 0, 0.7], 42, -3, 2, fstop=2.8, focus='nico'),
     chars=dict(nico=NI(21.95, 4.2, 'point')))
shot('S27 close: the comment box types the answer', 'close', 46.6, 'road',
     mv([22.4, 4.3, 0], [-0.55, -2.4, 1.3], [0.15, 0, 1.1], 30, [-0.4, -2.15, 1.25], [0.15, 0, 1.12], 32, 2, -1, fstop=4.0, focus=[0.15, 0, 1.2]),
     chars=dict(nico=NI(21.95, 4.2, 'point')), text=['comment'])
shot('S28 wide: crane up, Nico, the box, the diner (loop)', 'wide', 48.9, 'road',
     mv([22.2, 4.4, 0], [-0.45, -2.3, 1.05], [0.3, 0.2, 0.95], 28, [-0.75, -2.75, 1.6], [0.3, 0.3, 0.9], 30, -2, 2, fstop=5.6, focus='nico'),
     chars=dict(nico=NI(21.95, 4.2, 'cheer')), full=['nico'], text=['comment', 'diner'])

MERGE = [[["a", "hundred", "dollars"], "$100"], [["hundred", "dollars"], "$100"],
         [["eighteen", "dollars", "and", "ninety", "cents"], "$18.90"], [["eighty-one", "dollars", "and", "ten", "cents"], "$81.10"],
         [["twenty-six", "dollars", "and", "sixty", "cents"], "$26.60"], [["seven", "dollars", "and", "fifty", "cents"], "$7.50"]]
SPEC = dict(
    episode='grocery-100', title='Where Does $100 of Groceries Actually Go?', duration_s=51.0,
    rules=dict(shots=[24, 28], max_shot_s=3.3, min_char_h=0.22, need=['macro', 'ecu|cu', 'flash']),
    cast=['nico', 'rosa', 'walt', 'dee'],
    sets=dict(market=dict(kind='market', origin=list(M), fx=dict(godrays=0, fog=0.0)),
              farm=dict(kind='farm', origin=list(F), fx=dict(godrays=1, fog=0.7)),
              road=dict(kind='road', origin=list(R), fx=dict(godrays=1, fog=0.7))),
    anchors={}, texts=TEXTS, cap_merge=MERGE,
    accent=['hundred', 'groceries', 'dollar', 'farm', 'eighteen', 'usda', '2025', 'eightyone', 'processing', 'trucking', 'storage',
            'wholesale', 'store', '2023', 'twentysix', 'more', 'slice', 'twist', 'restaurant', 'seven', 'cooking', 'serving', 'guess', 'comment'],
    flashes=[dict(t=6.38), dict(t=34.98, color='#FFF3C8', amount=0.8)],
    whips=[dict(t=18.02, dur=0.22, px=55), dict(t=36.02, dur=0.22, px=50)],
    shakes=[dict(t=8.55, dur=0.8, amp=0.004)],
    coins=COINS, truck=TRUCK, panels=PANELS, bars=BARS,
    music=[[0, 'quirky'], [34.9, 'tense'], [39.3, 'sweet'], [44.3, 'party']],
    sfx=[[0.05, 'sparkle'], ['leaves-0.4', 'coins', 1.4], ['leaves+0.9', 'register'], [8.55, 'coins', 1.9], ['eighteen', 'tick_spin', 1.3],
         ['cents+0.3', 'ding'], [11.4, 'pop'], [15.6, 'pop'], ['eightyone', 'tick_spin', 1.4], [18.1, 'engine', 2.3], [19.6, 'horn'],
         [24.7, 'coins', 1.9], ['twentysix', 'tick_spin', 1.3], [28.25, 'swell', 0.6], [28.8, 'swell', 0.8], [31.3, 'engine', 3.2],
         [34.98, 'ding'], [36.0, 'pop'], ['seven-0.6', 'coins', 2.0], ['seven', 'tick_spin', 1.2], ['comment', 'type', 1.5], [49.2, 'chime']],
    bench_frames=[60, 500, 900],
    shots=S)
json.dump(SPEC, open(os.path.join(HERE, 'shots.json'), 'w'), indent=1)
print(f'shots.json: {len(S)} inquadrature, {len(PANELS)} pannelli, {len(TEXTS)} testi')
