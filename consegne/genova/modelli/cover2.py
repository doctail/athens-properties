import json, math, random, sys, bpy, bmesh
from mathutils import Vector
from shapely.geometry import Polygon, Point, box as SBox
from shapely.ops import unary_union
from shapely.prepared import prep
import numpy as np
D0='/home/user/city3d/data_genova'; WT='/tmp/claude-0/s/247877088971/scratchpad/wt'
OUT=sys.argv[1]; W_=int(sys.argv[2]); S_=int(sys.argv[3]); VN=sys.argv[4]
SL=(-188.5,55.3); LN=(-2334.9,-281.9)
# nome: (bersaglio, direzione sguardo gradi (0=est), distanza, quota camera, quota bersaglio, lente, scala monumento)
VIEWS={'porto':(SL,8,460,235,45,40,1.9),'porto_alto':(SL,-8,640,380,30,42,2.1),'sudovest':(SL,42,470,270,40,40,1.9),
 'nordovest':(SL,-48,500,290,40,42,1.9),'colle':(SL,-70,600,330,30,50,2.0),'sud':(SL,62,520,300,40,45,2.0),
 'lant_tele':(LN,6,1150,330,120,62,3.0),'lant_nord':(LN,-38,900,400,110,48,3.0),'porto_basso':(SL,14,560,170,75,50,2.1),
 'A':(SL,16,520,190,62,56,2.2),'A2':(SL,-22,540,200,62,56,2.2),'m1':(SL,183,520,230,55,45,2.0),'m2':(SL,200,600,260,50,48,2.2),'m3':(SL,158,480,210,60,45,2.0),'m4':(SL,215,480,240,45,42,2.0),
 'B':(SL,197,600,285,28,55,2.3),'B1':(SL,190,560,230,120,42,2.0),'B2':(SL,197,620,250,125,45,2.2),'B3':(SL,180,600,240,115,45,2.1)}
TG,HD,DI,HZ,TZ,LENS,MS=VIEWS[VN]
random.seed(5)
z=np.load(D0+'/dem.npz'); D=z['D']; g0x,g0y,gc=float(z['x0']),float(z['y0']),float(z['cell'])
def dem(x,y):
    fx=min(max((x-g0x)/gc,0),D.shape[1]-1.001); fy=min(max((y-g0y)/gc,0),D.shape[0]-1.001); i,j=int(fx),int(fy); tx,ty=fx-i,fy-j
    return float(D[j,i]*(1-tx)*(1-ty)+D[j,i+1]*tx*(1-ty)+D[j+1,i]*(1-tx)*ty+D[j+1,i+1]*tx*ty)
land=unary_union([Polygon(p['ext'],p.get('holes',[])).buffer(0) for p in json.load(open(D0+'/land.json'))]); 
land=land.intersection(SBox(-8000,-6000,9000,10000)); pland=prep(land)
parks=prep(unary_union([Polygon(p).buffer(0) for p in json.load(open(D0+'/parks.json')) if len(p)>2]))
LX,LY=LN; SC=MS if TG==LN else 2.2
CS=MS if TG==SL else 1.4
ca,sa=math.cos(math.radians(-25)),math.sin(math.radians(-25))
def SLT(x,y): return (SL[0]+CS*(x*ca-y*sa), SL[1]+CS*(x*sa+y*ca))
CLEAR=prep(Polygon([SLT(a,b) for a,b in ((-55,-32),(52,-32),(52,32),(-55,32))]))
LMJ=json.load(open(D0+'/landmarks.json'))

bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h): return tuple((int(h[i:i+2],16)/255)**2.2 for i in (1,3,5))+(1,)
HAZE=lin('#b9c3cc'); mats={}
def mat(h,rough=.9,haze=True):
    k=(h,rough,haze)
    if k in mats: return mats[k]
    m=bpy.data.materials.new(h); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; out=nt.nodes['Material Output']
    bs.inputs['Base Color'].default_value=lin(h); bs.inputs['Roughness'].default_value=rough
    if haze:
        cd=nt.nodes.new('ShaderNodeCameraData'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.clamp=True
        nt.links.new(cd.outputs['View Distance'],mr.inputs['Value'])
        for a,v in (('From Min',1500),('From Max',11000),('To Min',0),('To Max',.6)): mr.inputs[a].default_value=v
        em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=HAZE; em.inputs['Strength'].default_value=.85
        mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(bs.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs['Surface'])
    mats[k]=m; return m
def emit(name,V,F,M,mi):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F)
    for h in M: me.materials.append(mat(h) if isinstance(h,str) else h)
    me.polygons.foreach_set('material_index',mi); me.update()
    sc.collection.objects.link(bpy.data.objects.new(name,me))
class Mesh:
    def __init__(s): s.V=[];s.F=[];s.M=[];s.I=[]
    def face(s,pts,c):
        if c not in s.M: s.M.append(c)
        n=len(s.V); s.V+=pts; s.F.append(list(range(n,n+len(pts)))); s.I.append(s.M.index(c))
    def done(s,n): emit(n,s.V,s.F,s.M,s.I)

# terreno: celle da 30 m ritagliate sulla costa
G=Mesh(); ground=['#7d7260','#776c5b','#827763']; green=['#67744d','#5f6d48','#6f7a52']
step=30
for j in range(int((-4000-g0y)/step),int((9500-g0y)/step)):
    y0=g0y+j*step
    for i in range(int((-6500-g0x)/step),int((8500-g0x)/step)):
        x0=g0x+i*step; cell=SBox(x0,y0,x0+step,y0+step)
        if pland.contains(cell): polys=[[(x0,y0),(x0+step,y0),(x0+step,y0+step),(x0,y0+step)]]
        elif pland.intersects(cell):
            c=cell.intersection(land); polys=[list(p.exterior.coords)[:-1] for p in getattr(c,'geoms',[c]) if p.geom_type=='Polygon' and p.area>4]
        else: continue
        mid=Point(x0+15,y0+15); h=dem(mid.x,mid.y)
        col=random.choice(green) if (h>230 or parks.contains(mid)) else random.choice(ground)
        for r in polys:
            G.face([(a,b,dem(a,b)+.6) for a,b in r],col)
            for (a,b),(c_,d_) in zip(r,r[1:]+r[:1]):          # banchina: bordo fino al mare
                if not pland.contains(Point((a+c_)/2,(b+d_)/2).buffer(1)): G.face([(a,b,-2),(c_,d_,-2),(c_,d_,dem(c_,d_)+.6),(a,b,dem(a,b)+.6)],'#8a7f6e')
G.done('ground')
S=Mesh(); S.face([(-60000,-60000,-.4),(60000,-60000,-.4),(60000,60000,-.4),(-60000,60000,-.4)],'sea')
mats_sea=mat('#35606e',.28); emit('sea',S.V,S.F,[mats_sea],[0])

# edifici veri (impronte, altezze)
walls=['#d4b27e','#e3d0a8','#c99478','#b87f68','#e8dcc0','#c2a580','#d9c19a','#bd8f72','#dcb99a','#c8b394']
roofs=['#97604c','#8a5645','#a36a54','#7c7a7b','#98705f','#6f7075','#a8765e']
B=Mesh(); water=0; n=0
for b in json.load(open(D0+'/buildings.json')):
    r=b['r']; cx=sum(p[0] for p in r)/len(r); cy=sum(p[1] for p in r)/len(r)
    if not (-6500<cx<8500 and -4000<cy<9500) or math.hypot(cx-LX,cy-LY)<36*SC or CLEAR.contains(Point(cx,cy)) or len(r)<3: continue
    if not pland.contains(Point(cx,cy)): water+=1; continue
    P=Polygon(r)
    if not P.is_valid or P.area<15: continue
    if not P.exterior.is_ccw: r=r[::-1]
    base=min(dem(*p) for p in r); h=max(3.5,b.get('h',9))*1.25; top=max(dem(*p) for p in r)*0+base+h
    wc=random.choice(walls); rc=random.choice(roofs); n+=1
    for p,q in zip(r,r[1:]+r[:1]): B.face([(p[0],p[1],base-3),(q[0],q[1],base-3),(q[0],q[1],top),(p[0],p[1],top)],wc)
    if math.hypot(cx-TG[0],cy-TG[1])<800:
        for p,q in zip(r,r[1:]+r[:1]):
            dx,dy=q[0]-p[0],q[1]-p[1]; L_=math.hypot(dx,dy)
            if L_<4: continue
            ux,uy=dx/L_,dy/L_; ox,oy=uy*.12,-ux*.12; nw=int((L_-1)//3.4); fl=int((top-base-1)//3.4)
            for i in range(nw):
                a=(L_-nw*3.4)/2+i*3.4+1.05
                for k_ in range(fl):
                    z0=base+1.4+k_*3.4
                    B.face([(p[0]+ux*a+ox,p[1]+uy*a+oy,z0),(p[0]+ux*(a+1.3)+ox,p[1]+uy*(a+1.3)+oy,z0),(p[0]+ux*(a+1.3)+ox,p[1]+uy*(a+1.3)+oy,z0+1.9),(p[0]+ux*a+ox,p[1]+uy*a+oy,z0+1.9)],'#3c3a38')
    if P.area<2500 and len(r)<=12 and P.area>.6*P.convex_hull.area:
        c=(cx,cy,top+min(4.5,.22*math.sqrt(P.area)))
        for p,q in zip(r,r[1:]+r[:1]): B.face([(p[0],p[1],top),(q[0],q[1],top),c],rc)
    else: B.face([(p[0],p[1],top) for p in r],rc)
B.done('buildings'); print('edifici',n,'scartati sull acqua',water,flush=True)

# alberi sulle colline
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); tm=bpy.data.meshes.new('t'); bm.to_mesh(tm); bm.free(); tm.materials.append(mat('#4c5c38'))
k=0
while k<26000:
    x=random.uniform(-6500,8500); y=random.uniform(-500,9500)
    if dem(x,y)<170 or not pland.contains(Point(x,y)): continue
    o=bpy.data.objects.new('tr',tm); s=random.uniform(9,18); o.location=(x,y,dem(x,y)+s*.45); o.scale=(s,s,s*.75); sc.collection.objects.link(o); k+=1

def solid(parts, T, name, haze=False, col=lambda c:c):
    M=Mesh()
    for p in parts:
        if p.get('d'): continue
        c=col(p['c']); t=p['t']
        if t in ('prism','wedge','hip'):
            r=p['r']
            if not Polygon(r).exterior.is_ccw: r=r[::-1]
            if t=='prism': zz=[p['z1']]*len(r)
            elif t=='hip': zz=[p['z0']]*len(r)
            else:
                ax,ay=p['ax']; n_=math.hypot(ax,ay); ss=[(x*ax+y*ay)/n_ for x,y in r]; s0,s1=min(ss),max(ss)
                zz=[p['za']+(p['zb']-p['za'])*(v-s0)/(s1-s0) for v in ss]
            vb=[T(x,y,p['z0']) for x,y in r]; vt=[T(x,y,z_) for (x,y),z_ in zip(r,zz)]
            if t=='hip':
                cx_=sum(x for x,y in r)/len(r); cy_=sum(y for x,y in r)/len(r); ap=T(cx_,cy_,p['z0']+p['rh'])
                for i in range(len(r)): M.face([vt[i],vt[(i+1)%len(r)],ap],c)
                continue
            M.face(vt,col(p['top']) if 'top' in p else c)
            for i in range(len(r)): M.face([vb[i],vb[(i+1)%len(r)],vt[(i+1)%len(r)],vt[i]],c)
        elif t in ('dome','cyl','cone'):
            cx_,cy_=p['cx'],p['cy']
            if t=='dome': prof=[(p['rad']*math.cos(k/6*1.55),p['z0']+p['hz']*math.sin(k/6*1.55)) for k in range(7)]
            else: prof=[(p.get('rad',p.get('r0')),p['z0']),(p.get('rad',p.get('r1')),p['z1'])]
            rings=[[T(cx_+rr*math.cos(i/20*6.2832),cy_+rr*math.sin(i/20*6.2832),z_) for i in range(20)] for rr,z_ in prof]
            for ra,rb in zip(rings,rings[1:]):
                for i in range(20): M.face([ra[i],ra[(i+1)%20],rb[(i+1)%20],rb[i]],c)
            if t!='dome': M.face(rings[-1],c)
        elif t=='beam':
            a_=Vector(T(*p['p0'])); b_=Vector(T(*p['p1'])); d_=(b_-a_).normalized(); u=d_.orthogonal().normalized(); v=d_.cross(u)
            w_=(T(p['w'],0,0)[0]-T(0,0,0)[0]); w_=math.hypot(T(p['w'],0,0)[0]-T(0,0,0)[0],T(p['w'],0,0)[1]-T(0,0,0)[1])/2
            ra=[tuple(a_+(u*su+v*sv)*w_) for su,sv in ((-1,-1),(1,-1),(1,1),(-1,1))]; rb=[tuple(Vector(q)+b_-a_) for q in ra]
            for i in range(4): M.face([ra[i],ra[(i+1)%4],rb[(i+1)%4],rb[i]],c)
    emit(name,M.V,M.F,[mat(h,.85,haze) for h in M.M],M.I)

other=[p for p in LMJ['parts'] if p.get('name') not in ('Cathedral of San Lorenzo','Lanterna') and p.get('y',0)<=2026]
# il kit ha gia' quote assolute di massima: si appoggia ogni parte sul rilievo del suo monumento
bz={}
for p in other: bz.setdefault(p.get('name'), dem(*(p['gz'] if 'gz' in p else (p['r'][0] if 'r' in p else (p.get('cx',0),p.get('cy',0))))))
for nm in bz: solid([p for p in other if p.get('name')==nm], lambda x,y,z_,b0=bz[nm]:(x,y,b0+z_), 'kit', True, lambda c: '#a8715c' if int(c[1:3],16)>1.5*int(c[3:5],16) else '#%02x%02x%02x'%tuple(int(.6*int(c[i:i+2],16)+.4*(.3*int(c[1:3],16)+.55*int(c[3:5],16)+.15*int(c[5:7],16))) for i in (1,3,5)))
env={}; exec(open(WT+'/tools/monument_short/modelli/genova_lanterna.py').read(),env)
ang=math.radians(-12); lb=dem(LX,LY)
solid(env['parts'](1127,1128), lambda x,y,z_:(LX+SC*(x*math.cos(ang)-y*math.sin(ang)), LY+SC*(x*math.sin(ang)+y*math.cos(ang)), lb+SC*z_), 'lant', False,
      lambda c:{'#e6e1d6':'#fbfaf6','#857b6e':'#a59a88','#948a7b':'#b3a895'}.get(c,c))
env={}; exec(open(WT+'/tools/monument_short/modelli/genova_cathedral_of_san_lorenzo.py').read(),env)
cb=dem(*SL)
solid(env['parts'](1100,1118), lambda x,y,z_:SLT(x,y)+(cb+CS*z_,), 'cathedral')
base=dem(*TG)

# luce, cielo, camera (di giorno)
sun=bpy.data.lights.new('s','SUN'); sun.energy=4.2; sun.color=(1,.93,.82); sun.angle=.02
so=bpy.data.objects.new('s',sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(58),0,math.radians(-28))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0])
mr=nt.nodes.new('ShaderNodeMapRange'); mr.clamp=True; nt.links.new(sx.outputs['Z'],mr.inputs['Value']); mr.inputs['From Max'].default_value=.3
mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(mr.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=lin('#c3d2de'); mx.inputs[7].default_value=lin('#5f8dc0')
nt.links.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.85
cam=bpy.data.cameras.new('c'); cam.lens=LENS; cam.clip_end=90000; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
head=math.radians(HD)
co.location=(TG[0]-DI*math.cos(head), TG[1]-DI*math.sin(head), base+HZ)
tg=Vector((TG[0],TG[1],base+TZ)); co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
so.rotation_euler=(math.radians(55),0,math.radians(HD-90-40))
sc.render.engine='CYCLES'; sc.cycles.samples=S_; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.resolution_x, sc.render.resolution_y=W_, W_*9//16
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.25
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
