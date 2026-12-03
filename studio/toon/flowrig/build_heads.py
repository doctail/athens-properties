# Teste frontali dalla scheda C: toglie il colletto (componente gialla grande), taglia al collo, cap del collo, scala come A00.
import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
def face_width(im):
    a=np.asarray(im)[...,3]>128; h=a.shape[0]; rows=a[int(h*.2):int(h*.5)]; xs=np.nonzero(rows.any(axis=0))[0]; return xs.max()-xs.min()
ref=Image.open('rig2/head.png').convert('RGBA'); refw=face_width(ref)
names={0:'smile',2:'closed',3:'shock',4:'sad',5:'shiver',8:'laugh'}
meta={}
for i,nm in names.items():
    im=Image.open(f'parts2/C{i:02d}.png').convert('RGBA'); a=np.array(im)
    R,G,B,A=[a[...,k].astype(int) for k in range(4)]; h=a.shape[0]
    must=(R>140)&(G>85)&(G<190)&(B<72)&(R-B>100)&(A>128)
    lab,n=ndi.label(must); big=np.zeros_like(must)
    for k in range(1,n+1):
        m=lab==k
        if m.sum()>500: big|=m
    big=ndi.binary_dilation(big,iterations=3)
    ytop=int(np.nonzero(big.any(axis=1))[0].min())
    a[...,3][big]=0
    al=a[...,3]>128; lab2,n2=ndi.label(al)
    if n2>1:
        sizes=ndi.sum(al,lab2,range(1,n2+1)); a[...,3][lab2!=1+int(np.argmax(sizes))]=0
    im=Image.fromarray(a,'RGBA'); yb=ytop-2
    row=np.asarray(im)[yb,:,3]>128; xs=np.nonzero(row)[0]
    # larghezza del collo = tratto centrale della riga
    cx=int((xs.min()+xs.max())/2); x0=cx; x1=cx
    while x0>0 and row[x0-1]: x0-=1
    while x1<im.width-1 and row[x1+1]: x1+=1
    r=(x1-x0)/2; skin=tuple(int(v) for v in np.asarray(im)[yb-10,cx,:3])
    crop=im.crop((0,0,im.width,yb)); out=Image.new('RGBA',(im.width,int(yb+r+6)),(0,0,0,0)); d=ImageDraw.Draw(out)
    d.ellipse([(x0+x1)/2-r,yb-r,(x0+x1)/2+r,yb+r],fill=skin+(255,),outline=(70,38,30,255),width=6)
    out.alpha_composite(crop,(0,0))
    s=refw/face_width(out); out=out.resize((int(out.width*s),int(out.height*s)),Image.LANCZOS)
    piv=((x0+x1)/2*s,(yb-4)*s)
    out.save(f'rig2/face_{nm}.png'); meta['face_'+nm]=dict(w=out.width,h=out.height,neck=[round(piv[0],1),round(piv[1],1)])
    print(nm,out.size,meta['face_'+nm]['neck'],'neckw',round(x1-x0))
json.dump(meta,open('faces.json','w'),indent=1)
