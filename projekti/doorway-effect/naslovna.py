"""Naslovne A (zena se cese po glavi) i B (zena u vratima). Naslov y >= 500 px, gore desno i dole levo bez teksta."""
s=open("../koliko-predaka-dostupno/naslovna.py",encoding="utf8").read(); exec(s[:s.index("for n in (0,1):")])
for n in (0,1):
    im=G.copy()
    if n==0: isecak(im,"zena-misli",1010,540,915); e=tekst(im,"ZAŠTO ZABORAVIŠ",515,900,maxh=125); tekst(im,"PO ŠTA SI DOŠAO?",e+95,900,plo="#5B1A78",rot=2.5,maxh=120)
    else: x,y,(w,h)=isecak(im,"vrata-otvorena",1120,570,880); isecak(im,"zena-stoji",960,x+int(.38*w),960); e=tekst(im,"MOŽDA JE",515,600,maxh=125); tekst(im,"DO VRATA.",e+92,760,plo="#5B1A78",rot=2.5,maxh=140)
    im=im.convert("RGB"); im.save(f"out/naslovna-{'ab'[n]}.png"); S.paste(im.crop((0,240,1080,1680)).resize((600,800)),(n*750,0)); S.paste(im.crop((0,240,1080,1680)).resize((130,173)),(n*750+10,815))
S.save("build/naslovna.jpg",quality=92)
