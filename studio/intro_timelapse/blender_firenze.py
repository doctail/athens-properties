"""Intro Timelapse Cities: Blender VERO (interfaccia) + render finale degli stessi fotogrammi, centro di Firenze -59 -> 2026.
Uso: vedi go_blender.sh. Dalla radice di city3d, branch con Firenze:
  W=cartella blender --factory-startup --python blender_firenze.py
Scrive W/fin/NNNN.jpg (render) e W/ui/NNNN.png (finestra di Blender). Riprende da dove si e' fermato."""
import bpy, json, math, os, subprocess, sys, time, traceback
W = os.environ['W']; ROOT = os.getcwd(); MODE = os.environ.get('MODE', 'fin')     # fin: render senza finestra (-b); ui: solo catture della finestra
sys.path[:0] = [os.environ.get('PYDEPS', ''), ROOT]
bpy.context.preferences.view.show_splash = False
N = 240
os.makedirs(W + '/fin', exist_ok=True); os.makedirs(W + '/ui', exist_ok=True); os.makedirs(W + '/uiout', exist_ok=True)
# regia: 10 s, anni -59 -> 2026, orbita lenta sul centro
sch = json.load(open(ROOT + '/schedule_firenze.json'))
keys = [[0, -59], [1, 200], [2, 1000], [3, 1300], [4.5, 1500], [6, 1800], [7.5, 1900], [9, 2026], [10, 2026]]
cam = []
for i in range(41):
    t = i / 4; u = t / 10; a = math.radians(-115 + 30 * u); r = 900 - 80 * u
    cam.append([t, [r * math.cos(a), r * math.sin(a), 650 - 40 * u], [0, 0, 30], 35.0])
json.dump({'duration': 10, 'lens': 35, 'years': keys, 'cam': cam, 'b_start': sch.get('b_start', 0)} if 'b_start' in sch else
          {'duration': 10, 'lens': 35, 'years': keys, 'cam': cam}, open(W + f'/sched_{MODE}.json', 'w'))

def viewport(win):
    for ar in win.screen.areas:
        if ar.type != 'VIEW_3D': continue
        s = ar.spaces.active; s.clip_end = 200000; s.clip_start = 2
        s.region_3d.view_perspective = 'CAMERA'; s.region_3d.view_camera_zoom = 42
        s.shading.type = 'SOLID'; s.shading.light = 'STUDIO'; s.shading.color_type = 'SINGLE'; s.shading.single_color = (.6, .6, .6)
        s.shading.show_shadows = False; s.shading.show_cavity = True; s.overlay.show_floor = False
        s.overlay.show_axis_x = s.overlay.show_axis_y = False

def hook(f, path):
    if MODE == 'fin':
        bpy.ops.render.render(write_still=True); return
    viewport(bpy.context.window_manager.windows[0])
    for o in bpy.context.scene.objects:      # build_render "nasconde" mandando sotto terra: nella finestra si nascondono davvero
        if o.type == 'MESH' and not o.name.startswith(('tree', 'wtree', 'vegproto')):
            o.hide_viewport = o.location.z < -4000
    bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=2)
    # bpy.ops.screen.screenshot esce nero con OpenGL software: si cattura lo schermo X
    subprocess.run(['import', '-window', 'root', f'{W}/ui/{f:04d}.tmp.png'], check=True)
    os.replace(f'{W}/ui/{f:04d}.tmp.png', f'{W}/ui/{f:04d}.png'); print('[intro] ui', f, flush=True)

def run():
    try:
        src = open(ROOT + '/build_render.py').read()
        for old, new in (
            ('bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene',
             '[bpy.data.objects.remove(o_) for o_ in list(bpy.data.objects)]; sc = bpy.context.scene'),
            ('_FRAMES = list(_ONLY or range(F0, F1 + 1, sc.frame_step))',
             '_FRAMES = [f_ for f_ in range(1, F1 + 1) if MODE != "ui" or not os.path.exists(f"{W}/ui/{f_:04d}.png")]'),
            ('sc.render.filepath = path; bpy.ops.render.render(write_still=True); done += 1',
             'sc.render.filepath = path; HOOK(f, path); done += 1')):
            assert src.count(old) == 1, old
            src = src.replace(old, new)
        sys.argv = ['blender', '--', 'data_firenze', W + ('/fin' if MODE == 'fin' else '/uiout'), '--frames', '1', str(N), '--res', '640', '720', '--samples', '8', '--denoiser', 'none',
                    '--device', 'CPU', '--schedule', W + f'/sched_{MODE}.json', '--city', 'city_firenze.json']
        g = {'__name__': '__main__', '__file__': ROOT + '/build_render.py', 'HOOK': hook, 'MODE': MODE, 'W': W}
        exec(compile(src, g['__file__'], 'exec'), g)
        print('[intro] FINITO', flush=True)
    except BaseException:
        traceback.print_exc(); print('[intro] FERMO', flush=True)
    bpy.ops.wm.quit_blender()

if bpy.app.background: run()
else: bpy.app.timers.register(run, first_interval=4)
