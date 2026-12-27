"""Naslovne A (preci) i B (kolona sa fenjerom). Naslov y >= 500 px, gore desno i dole levo bez teksta."""
import re
s=open("../paradoks-lazljivca/naslovna.py",encoding="utf8").read(); pre=s[:s.index("for n,(a,b) in")].replace('Image.open("img/c/covek-traka.png").convert("RGBA")','None'); exec(pre)
def isecak(im,n,h,x,y):
    m=Image.open(f"img/c/{n}.png").convert("RGBA"); m=m.resize((int(h*m.width/m.height),h),Image.LANCZOS); x=x-m.width//2; s=Image.new("RGBA",m.size,(0,0,0,0)); s.putalpha(m.getchannel("A").filter(ImageFilter.GaussianBlur(24)).point(lambda q:int(q*.55)))
    for o,(dx,dy) in ((s,(20,18)),(m,(0,0))): X,Y=x+dx,y+dy; im.alpha_composite(o.crop((max(0,-X),0,max(0,-X)+W-max(0,X),min(o.height,H-Y))),(max(0,X),Y))
    return x,y,m.size
for n in (0,1):
    im=G.copy()
    if n==0:
        isecak(im,"preci",1130,540,890); e=tekst(im,"KOLIKO",500,560,maxh=125); tekst(im,"PREDAKA IMAŠ?",e+92,900,plo="#5B1A78",rot=2.5,maxh=125)
    else:
        im=Image.alpha_composite(im,Image.new("RGBA",(W,H),(4,16,11,110))); x,y,(w,h)=isecak(im,"kolona",1080,500,900); g=Image.open("img/g/sjaj.png").resize((620,620)); im.alpha_composite(g,(x+int(.462*w)-310,y+int(.665*h)-310))
        e=tekst(im,"NIJEDAN NIJE ZNAO",500,900,maxh=125); tekst(im,"ZA TEBE.",e+92,700,plo="#5B1A78",rot=2.5,maxh=140)
    im=im.convert("RGB"); im.save(f"out/naslovna-{'ab'[n]}.png"); S.paste(im.crop((0,240,1080,1680)).resize((600,800)),(n*750,0)); S.paste(im.crop((0,240,1080,1680)).resize((130,173)),(n*750+10,815))
S.save("build/naslovna.jpg",quality=92)
