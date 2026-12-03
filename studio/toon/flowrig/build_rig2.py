# Costruisce i pezzi del pupazzo v2 (con gomito, ginocchio, vita) dai fogli di Flow.
# Taglia braccia e gambe intere a meta' e aggiunge un cappuccio rotondo (cap) col colore del pezzo, per avere giunti veri.
import numpy as np, json
from PIL import Image, ImageDraw
P=lambda n:Image.open(f'parts2/{n}.png').convert('RGBA')
def ink_color(im):
    a=np.asarray(im); al=a[...,3]>200; lum=a[...,:3].astype(float).mean(axis=2)
    m=al&(lum<95); 
    return tuple(int(v) for v in np.median(a[m][:,:3],axis=0)) if m.sum()>50 else (70,40,30)
def row_extent(im,y):
    al=np.asarray(im)[...,3]>128; xs=np.nonzero(al[y])[0]; return int(xs.min()),int(xs.max())
def sample(im,x,y,r=4):
    a=np.asarray(im)[max(0,y-r):y+r+1,max(0,int(x)-r):int(x)+r+1,:3].reshape(-1,3).astype(float); return tuple(int(v) for v in np.median(a,axis=0))
def capped(im,y0,y1,top=False,bottom=False,pad=8,lw=7):
    """ritaglia le righe y0..y1 e aggiunge cap rotondi. ritorna (img, top_pivot, bottom_pivot) in coordinate nuove"""
    ink=ink_color(im); body=im.crop((0,y0,im.width,y1))
    ex=[row_extent(im,min(y1-1,max(y0,y))) for y in (y0+3,y1-3)]
    W=im.width+2*pad; r_top=(ex[0][1]-ex[0][0])/2; r_bot=(ex[1][1]-ex[1][0])/2
    up=int(r_top)+pad if top else pad; dn=int(r_bot)+pad if bottom else pad
    H=body.height+up+dn; out=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(out)
    if top:
        cx=pad+(ex[0][0]+ex[0][1])/2; cy=up; fill=sample(im,(ex[0][0]+ex[0][1])/2,y0+10)
        d.ellipse([cx-r_top,cy-r_top,cx+r_top,cy+r_top],fill=fill+(255,),outline=ink+(255,),width=lw)
    if bottom:
        cx2=pad+(ex[1][0]+ex[1][1])/2; cy2=up+body.height; fill2=sample(im,(ex[1][0]+ex[1][1])/2,y1-10)
        d.ellipse([cx2-r_bot,cy2-r_bot,cx2+r_bot,cy2+r_bot],fill=fill2+(255,),outline=ink+(255,),width=lw)
    out.alpha_composite(body,(pad,up))
    tp=(pad+(ex[0][0]+ex[0][1])/2, up) if top else (pad+(ex[0][0]+ex[0][1])/2, up+4)
    bp=(pad+(ex[1][0]+ex[1][1])/2, up+body.height) if bottom else (pad+(ex[1][0]+ex[1][1])/2, up+body.height-4)
    return out,tp,bp
meta={}
def save(name,im,**k):
    im.save(f'rig2/{name}.png'); meta[name]=dict(w=im.width,h=im.height,**{a:[round(float(v),1) for v in b] if isinstance(b,(tuple,list)) else b for a,b in k.items()})
# testa/busto/bacino
save('head',P('A00')); save('chest',P('A01')); save('pelvis',P('A04'))
# braccia intere: A06 (sinistra schermo), A05 (destra schermo), taglio al gomito ~48%
for nm,src in (('L','A06'),('R','A05')):
    im=P(src); ye=int(im.height*.47)
    up,tp,bp=capped(im,0,ye+10,top=False,bottom=True); save('upper'+nm,up,top=tp,bot=bp)
    fo,tp2,bp2=capped(im,ye,im.height,top=True,bottom=False); save('fore'+nm,fo,top=tp2,bot=bp2)
# gambe: coscia = meta' alta del pezzo lungo senza scarpa; stinco = meta' bassa del pezzo con scarpa
for nm,thigh,shin in (('L','A08','A07'),('R','A09','A10')):
    a=P(thigh); yk=int(a.height*.50)
    th,tp,bp=capped(a,0,yk+10,top=False,bottom=True); save('thigh'+nm,th,top=tp,bot=bp)
    b=P(shin); ys=int(b.height*.40)
    sh,tp2,bp2=capped(b,ys,b.height,top=True,bottom=False); save('shin'+nm,sh,top=tp2,bot=bp2)
json.dump(meta,open('rig2.json','w'),indent=1)
for k,v in meta.items(): print(k,v)
# montaggio di controllo
names=list(meta); c=Image.new('RGB',(1800,760),(110,170,120)); x=10;y=10;rh=0
for n in names:
    im=Image.open(f'rig2/{n}.png'); s=.8; im=im.resize((int(im.width*s),int(im.height*s)))
    if x+im.width>1800: x=10;y+=rh+10;rh=0
    c.paste(im,(x,y),im); x+=im.width+14; rh=max(rh,im.height)
c.save('/tmp/claude-0/-home-user/bf929d80-1895-56ee-be89-b4d570e6e6f6/scratchpad/rig2parts.png')
