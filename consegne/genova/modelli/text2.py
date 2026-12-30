from PIL import Image, ImageDraw, ImageFont, ImageEnhance
P='/tmp/claude-0/s/247877088971/scratchpad/'
def font(s):
    f=ImageFont.truetype(P+'Oswald.ttf',s); f.set_variation_by_axes([700]); return f
for v in 'AB':
    im=Image.open(P+f'cover/f_{v}.png').convert('RGB').resize((1280,720),Image.LANCZOS)
    im=ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.03)).enhance(1.10)
    r,g,b=im.split(); im=Image.merge('RGB',(r.point(lambda x:min(255,int(x*1.04))),g,b.point(lambda x:int(x*.95))))
    sh=Image.new('L',(1,720),0)
    for y in range(720): sh.putpixel((0,y),int(max(0,1-y/180)*115+max(0,(y-500)/220)*120))
    im=Image.composite(Image.new('RGB',im.size,(10,12,18)),im,sh.resize(im.size))
    d=ImageDraw.Draw(im); white=(250,249,244); edge=(16,18,22); gold=(232,184,74)
    def put(x,y,t,s,w=7,a='mm'): d.text((x,y),t,font=font(s),fill=white,anchor=a,stroke_width=w,stroke_fill=edge)
    f=font(108); w1=f.getlength('500 BC'); w2=f.getlength('2026'); gap=250; x=(1280-w1-w2-gap)/2; Y=86
    put(x+w1/2,Y,'500 BC',108); put(x+w1+gap+w2/2,Y,'2026',108)
    a0,a1=x+w1+40,x+w1+gap-40; cy=Y+6
    d.polygon([(a0-3,cy-9),(a1-36,cy-9),(a1-36,cy-26),(a1+4,cy),(a1-36,cy+26),(a1-36,cy+9),(a0-3,cy+9)],fill=edge)
    d.polygon([(a0,cy-5),(a1-32,cy-5),(a1-32,cy-19),(a1-3,cy),(a1-32,cy+19),(a1-32,cy+5),(a0,cy+5)],fill=gold)
    f=font(165); t='GENOA'; sp=34; tw=sum(f.getlength(c) for c in t)+sp*(len(t)-1); cx=(1280-tw)/2
    for c in t: put(cx,622,c,165,9,'lm'); cx+=f.getlength(c)+sp
    im.save(f'/home/user/athens-properties/consegne/genova/genova_cover_{v}.jpg',quality=93)
