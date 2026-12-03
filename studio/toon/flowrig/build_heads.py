# Teste frontali dalla scheda C: toglie il colletto giallo, allinea il mento a head.png (A00) e rimette il suo collo dietro. Tutte 270x349, perno collo (135,325).
import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
ref=Image.open('rig2/head.png').convert('RGBA'); RA=np.asarray(ref)[...,3]>128; RW,RH=ref.size
def bbox_x(a,y0,y1):
    xs=np.nonzero(a[y0:y1].any(axis=0))[0]; return xs.min(),xs.max()
# collo e mento del riferimento: la riga dove la larghezza crolla sotto il 55% del massimo
wid=RA.sum(axis=1); mx=wid.max(); ymax=int(np.argmax(wid)); neck_y=next(y for y in range(ymax,RH) if wid[y]<mx*.55)
chin_y=neck_y  # il mento finisce dove inizia il collo
rx0,rx1=bbox_x(RA,int(RH*.2),int(RH*.5)); rcx=(rx0+rx1)/2; rw=rx1-rx0
NY=290
neck=Image.new('RGBA',(RW,RH-(NY-60)),(0,0,0,0))
strip=ref.crop((0,NY+2,RW,NY+3)).resize((RW,62)); neck.alpha_composite(strip,(0,0)); neck.alpha_composite(ref.crop((0,NY,RW,RH)),(0,60))
names={0:'smile',2:'closed',3:'shock',4:'sad',5:'shiver',8:'laugh'}
meta={}
for i,nm in names.items():
    im=Image.open(f'parts2/C{i:02d}.png').convert('RGBA'); a=np.array(im)
    R,G,B,A=[a[...,k].astype(int) for k in range(4)]
    must=(R>140)&(G>85)&(G<190)&(B<72)&(R-B>100)&(A>128)
    lab,n=ndi.label(must); rem=np.zeros_like(must)
    for k in range(1,n+1):
        m=lab==k
        if m.sum()>500: rem|=m
    halo=ndi.binary_dilation(rem,iterations=4)&~rem
    mx_=np.maximum(np.maximum(R,G),B)
    skin=(R>190)&(G>110)&(G<200)&(B>70)&(B<170)&(R-B>45)
    a[...,3][rem]=0
    a[...,3][halo&(mx_>=110)&~skin]=0
    al=a[...,3]>128; lab2,n2=ndi.label(al)
    if n2>1:
        sizes=ndi.sum(al,lab2,range(1,n2+1)); a[...,3][lab2!=1+int(np.argmax(sizes))]=0
    A2=a[...,3]>128; H=A2.shape[0]; W=A2.shape[1]
    x0,x1=bbox_x(A2,int(H*.2),int(H*.5)); cxs=int((x0+x1)/2)
    # taglio: fondo della banda scura (ombra mento) sulla colonna centrale, sotto la bocca
    col=A2[:,cxs]; dark=(mx_[:,cxs]<110)&col
    y=int(H*.78); cut=None
    while y<H-3:
        if dark[y] and dark[y+1] and dark[y+2]:
            while y<H and dark[y]: y+=1
            cut=y; break
        y+=1
    if cut is None: cut=int(H*.82)
    a[...,3][cut+1:]=0
    yy,xx=np.mgrid[0:H,0:W]; ycen=cut*.50; aa=(x1-x0)*.5*.80; bb=(cut-ycen)+3
    outside=((xx-cxs)/aa)**2+((yy-ycen)/bb)**2>1
    a[...,3][outside&(yy>cut*.74)]=0
    im=Image.fromarray(a,'RGBA'); s=rw/(x1-x0)
    im2=im.crop((0,0,W,cut+1)).resize((int(W*s),int((cut+1)*s)),Image.LANCZOS); cx2=(x0+x1)/2*s
    out=Image.new('RGBA',(RW,RH),(0,0,0,0)); out.alpha_composite(neck,(0,NY-60))
    out.alpha_composite(im2,(int(round(rcx-cx2)),int(round(NY+8-im2.height))))
    out.save(f'rig2/face_{nm}.png'); meta['face_'+nm]=dict(w=RW,h=RH,neck=[135,325])
json.dump(meta,open('faces.json','w'),indent=1); print('chin',chin_y,'neck_y',neck_y)
