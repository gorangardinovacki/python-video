"""Doorway Effect, stil Dostupno. python audio/spoji.py && python film.py -> scenario.json + audio/efekti.wav. Sva vremena su iz naracije pre pauze."""
from dostupno import *
import dostupno as D
PAUZA=1.8; END=95.2; D.USPORI=(83.3,83.7,PAUZA); K=END-PAUZA; popravi(); T[next(i for i,w in enumerate(TX) if w=="praga,")+1]=45.3   # izmereno: pauza 44.8-45.3
def tm(w,k=0): return [T[i] for i,x in enumerate(TX) if nn(x)==nn(w)][k]
El({"src":R+"docs/slike-dostupno/mreza-zelena-2-blaze-linije.jpg","screen_height":round(2*HY*1.045,4),"shadow":False},(0,0),0,K+1,lambda t:(.016*math.sin(2*math.pi*t/4.7)+.006*math.sin(2*math.pi*t/2.9+1),.015*math.sin(2*math.pi*t/5.9+2)+.006*math.sin(2*math.pi*t/3.3),1,0,1),0)
def noc(a,b,op=.42,da=1.2,db=1.): El({"color":"#04100B","screen_width":2.4,"screen_height":3.8,"shadow":False},(0,0),a,b,lambda t:(0,0,1,0,op*cl((t-a)/da)*(1-cl((t-b+db)/db))),1)
def obrni(n):
    p=f"img/g/{n}-ob.png"
    if not os.path.exists(p): Image.open(f"img/c/{n}.png").transpose(Image.FLIP_LEFT_RIGHT).save(p)
    return p
def znak(txt,x,y,f,at,out,lj=1,c=CRV):
    sp,pos=tsl(txt,x,y,f,c); El(sp,pos,at,out,lambda t:(0,.02*math.sin(t*3+x*5),.4+.6*br(cl((t-at)/.35)),lj*9+3*math.sin(t*2.3+x*9),cl((t-at)/.12)*izb(t,out)),7); FX.append(("tup",at,.4))
def kartica(txt,bg,fg,w,h,r=26):
    p=kes(f"kart|{txt}|{bg}|{fg}|{w}|{h}")+".png"
    if not os.path.exists(p):
        i_=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(i_); d.rounded_rectangle((3,3,w-4,h-4),r,fill=bg); L=txt.split("|"); s=min(int(h/len(L)*.62),200)
        while max(ImageFont.truetype(F,s).getlength(q) for q in L)>w*.84: s-=2
        for k,q in enumerate(L): d.text((w/2,h*(k+.5)/len(L)+CAP*s/2),q,font=ImageFont.truetype(F,s),fill=fg,anchor="ms")
        i_.save(p)
    return p
# ===== 1 ulazis i stanes
v=Ob("vrata-otvorena",2.25,.10,.46,0,3.35,"stoji","dole",zum=.012); X=v.uv(.38,.5)[0]
Ob("zena-stoji",1.92,X,.10,.05,3.35,"desno","dole",din=1.15,zum=.012)
kaz("ULAZIŠ / ^U SOBU.",f=.26,g=.50); kaz("I / #STANEŠ.",f=.26,g=.46)
# ===== 2 po sta
Ob("zena-misli",1.92,0,.12,3.05,5.25,"dole","dole",din=.8,zum=.02)
kaz("PO ŠTA / ^ONO BEŠE?",f=.28,g=.46)
for k,(x,y,f) in enumerate(((-.74,.22,.55),(.80,.20,.58),(.84,-.46,.38))): znak("?",x-.12*f/.5,y,f,3.55+.28*k,5.2,(1,-1,1)[k])
# ===== 3 sto, police, plafon, nista
Ob("sto",1.18,0,-.56,5.1,6.95,"desno","levo",din=.8,zum=.02); kaz("GLEDAŠ U / ^STO.",f=.26,g=.56)
Ob("polica",2.25,0,.46,6.7,8.2,"desno","levo",din=.75,zum=.02); kaz("^U POLICE.",g=.50,top=1.32)
Ob("lampa",2.35,0,1.95,7.95,9.65,"gore","fade",din=.75,dout=.3,zum=.0,rot=lambda t:2.6*math.sin((t-8)*2.6)); kaz("^U PLAFON.",g=.50,top=-.72)
Ob("zena-sleze",1.34,0,-.42,9.4,10.75,"dole","dole",din=.6,zum=.02); kaz("=NIŠTA.",g=.62,top=1.32)
# ===== 4 do tebe ili do vrata
Ob("zena-misli",1.92,0,.12,10.5,16.35,"dole","levo",din=.8,dout=1.0,zum=.010,fajl=obrni("zena-misli"))
kaz("I ^POMISLIŠ:".replace("^",""),f=.32,top=1.30); kaz("ŠTA SE OVO / DEŠAVA / #SA MNOM?",f=.25,g=.40); kaz("MOŽDA NIJE / ^DO TEBE.",f=.26,g=.52)
o=Ob("vrata",2.24,0,.44,15.75,18.35,"desno","dole",din=1.0,zum=.014); kaz("MOŽDA JE / =DO VRATA.",f=.26,g=.44); x,y=o.uv(.82,.54); krug(x,y,.22,.22,.45,tm("vrata")+.2,18.4,o)
# ===== 5 Radvanski
Ob("univerzitet",1.34,0,-.38,18.0,24.1,"dole","levo",dout=1.1,zum=.010)
kaz("PSIHOLOG / ^GABRIJEL / ^RADVANSKI",f=.24,g=.38); kaz("SA UNIVERZITETA / #NOTR DAM",f=.24,g=.42); kaz("NAPRAVIO JE / =EKSPERIMENT.",f=.26,g=.38)
# ===== 6 eksperiment
yT=-1.17
for x,u in ((-.86,"dole"),(.86,"dole")): Ob("sto",.56,x,yT,23.8+.12*(x>0),34.9,u,"dole",zum=0,din=.8,fajl=obrni("sto") if x>0 else None)
def hod(n,a,b,x0,x1,top,h=1.30,lv=5):
    El({"src":f"img/c/{n}.png","screen_height":h,"shadow":SHO},(0,top-h/2),a,b,lambda t:(lambda p:(x0+(x1-x0)*p,.022*abs(math.sin((t-a)*7.5)),1,1.2*math.sin((t-a)*7.5),1))(cl((t-a)/(b-a))),lv)
hod("covek-kutija",24.15,28.45,-1.55,1.62,.12,1.62)
kaz("LJUDI SU NOSILI / ^PREDMETE",f=.23,g=.44); kaz("OD STOLA / #DO STOLA.",f=.25,g=.42); kaz("NEKAD KROZ / ^ISTU SOBU.",f=.25,g=.46)
o=Ob("vrata-otvorena",2.02,.10,.24,28.15,34.9,"gore","dole",din=.75,zum=0); Ob("vrata-otvorena",2.02,.10,.24,28.15,34.9,"gore","dole",din=.75,zum=0,lv=6,sh=False,fajl="img/g/vrata-krilo.png"); hod("covek-kutija",28.75,31.9,-1.55,1.62,-.12,1.56)
kaz("NEKAD KROZ / #VRATA.",f=.25,g=.46); kaz("PUT JE BIO / ^JEDNAKO DUG.",f=.25,g=.42)
u=np.linspace(-.84,.84,240); potez(np.c_[u,-1.735+.010*np.sin(u*9)],.7,tm("jednako"),34.7,8,None,(.016,.028),ime="put")
kaz("POSLE VRATA SU / =VIŠE GREŠILI.",f=.24,g=.38); iks(.80,-1.20,.20,tm("grešili")+.1,34.8)
# ===== 7 mozak, film, poglavlja
Ob("mozak",1.52,0,.0,34.75,37.45,"dole","levo",din=.8,dout=.9,zum=.016); kaz("=ZAŠTO?",g=.56,top=1.32); kaz("MOZAK NE PAMTI / ^DAN",f=.25,g=.56)
Ob("film",.97,0,-.52,37.0,39.55,"desno","levo",din=.8,dout=.9,zum=.02); kaz("KAO JEDAN / DUGAČAK / #FILM.",f=.26,g=.46)
o=Ob("knjiga-vrata",1.30,0,-.36,39.1,43.75,"desno","dole",din=.9,zum=.014); kaz("DELI GA NA / =POGLAVLJA.",f=.26,g=.42); kaz("A VRATA SU KRAJ / #POGLAVLJA.",f=.25,g=.42)
x,y=o.uv(.5,.35); krug(x,y,.40,.56,.55,tm("kraj")-.1,43.8,o)
# ===== 8 prag, tab, kuhinja, soba, makaze
Ob("noga",1.78,0,1.86,43.4,45.5,"gore","fade",din=.8,dout=.35,zum=.0); kaz("ZAKORAČIŠ / ^PREKO PRAGA,",f=.27,g=.44,top=-.42)
o=Ob("laptop",1.36,0,-.28,45.15,47.5,"dole","dole",din=.7,zum=.016); tz=tm("zatvori")+.15; W=1.36*Image.open("img/c/laptop.png").width/Image.open("img/c/laptop.png").height
for n,bg,fg,u0,za in (("KUHINJA",LJUB,"#FFFFFF",.32,True),("SOBA","#2F6B4F","#FFFFFF",.66,False)):
    x,y=o.uv(u0,.155); o.dete({"src":kartica(n,bg,fg,420,130),"screen_width":.31*W,"shadow":False},(x,y),45.15,47.5,(lambda t:(0,0,1-.999*ic(cl((t-tz)/.3)),0,1)) if za else (lambda t:(-.34*W*oc(cl((t-tz-.3)/.35)),0,1,0,1)))
x,y=o.uv(.5,.46); o.dete({"src":kartica("„IDEM PO|MAKAZE“","#E4DFE8","#2A2628",900,420),"screen_width":.60*W,"shadow":False},(x,y),45.15,47.5,lambda t:(0,0,1-.999*ic(cl((t-tz-.05)/.3)),0,1))
FX.append(("tup",tz+.25,.7)); kaz("I MOZAK KAO DA / #ZATVORI TAB.",f=.24,g=.42)
o=Ob("sporet",1.86,0,.06,47.15,48.95,"dole","levo",din=.7,dout=.8,zum=.02); kaz("^KUHINJA / JE GOTOVA.",f=.26,g=.48); x,y=o.uv(.5,.52); iks(x,y,.46,tm("gotova"),49,o)
Ob("fotelja",1.78,0,-.0,48.55,50.15,"desno","levo",din=.7,dout=.8,zum=.02); kaz("POČINJE / #SOBA.",f=.27,g=.52)
Ob("makaze",2.12,0,.32,49.8,52.45,"desno","dole",din=.8,zum=.02,rot=lambda t:4*math.sin((t-50)*2)); kaz("A MISAO",f=.34,top=1.32); kaz("„IDEM PO / ^MAKAZE“",f=.28,g=.48)
o=Ob("sporet",1.72,0,-.10,52.15,54.3,"dole","dole",din=.7,zum=.014); x,y=o.uv(.52,.20); o.dete({"src":"img/c/makaze.png","screen_height":.80,"shadow":SHO},(x,y+.12),52.15,54.3,lambda t:(0,0,1,24+2*math.sin(t*3),1)); kaz("OSTALA JE / =U KUHINJI.",f=.25,g=.42)
krug(x,y+.12,.36,.42,.45,tm("kuhinji")+.05,54.4,o)
# ===== 9 vratis se
v=Ob("vrata-otvorena",2.25,-.10,.46,53.95,59.35,"dole","dole",din=.8,zum=.008,fajl=obrni("vrata-otvorena")); X=v.uv(.62,.5)[0]
o=Ob("zena-vraca",1.92,X,.08,54.15,59.35,"desno","dole",din=1.0,zum=-.012)
kaz("ONDA SE VRATIŠ, / ^DA SE SETIŠ.",f=.24,g=.42); kaz("U EKSPERIMENTU",f=.27,top=1.30,out=57.45); kaz("NI TO NIJE / =POMOGLO.",f=.26,g=.44); iks(X,-.85,.42,tm("pomoglo")+.1,59.3,o)
# ===== 10 obrt
Ob("vrata",1.95,0,.34,59.05,61.3,"dole","levo",din=.75,dout=.8,zum=0,rot=lambda t:-180*br(cl((t-tm("ima"))/.8))); FX.append(("sus",tm("ima")+.1,1)); kaz("ALI PRIČA IMA / =OBRT.",f=.25,g=.54)
Ob("pescanik",2.12,0,.36,60.95,62.6,"desno","levo",din=.7,dout=.8,zum=.02); kaz("DESET GODINA / ^KASNIJE,",f=.26,g=.50)
Ob("naucnici",1.38,0,-.38,62.15,65.2,"desno","dole",din=.8,zum=.016); kaz("DRUGI NAUČNICI SU / ^POKUŠALI / #PONOVO.",f=.22,g=.42)
ts=tm("skoro"); h=2.24; El({"src":"img/c/vrata.png","screen_height":h,"shadow":SHO},(0,-1.80),64.85,67.75,lambda t:(lambda k:(0,h/2*k-2.6*(1-oc(cl((t-64.85)/.75)))-2.4*ic(cl((t-67.3)/.45)),k,0,1))(1-.66*br(cl((t-ts)/.9))),5); FX.append(("sus",ts,.8))
kaz("I VRATA SKORO DA / =NISU SMETALA.",f=.23,g=.38)
# ===== 11 glava puna
o=Ob("zena-glava",2.34,0,.54,67.35,72.2,"dole","dole",din=.9,zum=.010,rot=lambda t:1.5*math.sin((t-67)*2.4))
kaz("OSIM U JEDNOM / #SLUČAJU.",f=.24,g=.38); kaz("KAD JE LJUDIMA GLAVA / VEĆ BILA / ^PUNA.",f=.20,g=.34)
tp=tm("previše")-.35
for k,(n,x,y,h,r) in enumerate((("kesa",-.52,-.42,1.12,-6),("sat",.50,-.30,1.02,8),("racuni",-.38,-1.36,.78,4),("kljucevi",.52,-1.28,.86,-10))):
    a=72.0+k*.33; El({"src":f"img/c/{n}.png","screen_height":h,"shadow":SHO},(x,y),a,75.0,lambda t,a=a,x=x,r=r:(0,1.9*(1-oc(cl((t-a)/.4)))-2.6*ic(cl((t-74.55)/.45)),1+.05*math.sin(math.pi*cl((t-a-.35)/.25)),r+3*math.sin(t*2+x*7),cl((t-a)/.1)),5); FX.append(("tup",a+.33,.6))
kaz("KAD SU MISLILI NA / #PREVIŠE STVARI / ^ODJEDNOM.",f=.22,g=.38)
# ===== 12 ne ljuti se na sebe
noc(74.6,84.3,.44,db=.7)
Ob("zena-stoji",2.24,0,.36,74.7,78.35,"dole","levo",din=1.0,dout=1.0,zum=.012); kaz("ZATO, KAD SLEDEĆI PUT / ^STANEŠ / NASRED SOBE,",f=.21,g=.48)
o=Ob("zena-nosi",2.30,0,.42,77.75,84.2,"desno","dole",din=1.1,dout=.6,zum=.016)
El({"src":"img/g/sjaj.png","screen_height":3.4,"shadow":False},(0,-.55),79.6,84.2,lambda t:(0,0,1+.03*math.sin(t*1.3),0,.50*cl((t-79.6)/2)*(1-cl((t-83.7)/.5))),4)
kaz("NE LJUTI SE / #NA SEBE.",f=.26,g=.46); kaz("MOŽDA / ^NE ZABORAVLJAŠ.",f=.26,g=.40); kaz("MOŽDA SAMO / =NOSIŠ PREVIŠE.",f=.26,g=.36,out=83.45)
# ===== 13 posalji
Image.open("izvor/telefon.png").save("img/c/telefon.png")
o=Ob("telefon",2.80,.12,.34,83.72,87.5,"desno","dole",din=.95,zum=.010); x,y=o.uv(.367,.27)
for txt,bg,fg,dx,dy,at in (("PO ŠTA|SAM DOŠAO?",LJUB,"#FFFFFF",-.03,.30,84.6),("OVO SI TI :)","#2F6B4F","#FFFFFF",.03,-.05,85.7)): o.dete({"src":kartica(txt,bg,fg,640,250 if "|" in txt else 150,44),"screen_width":.52,"shadow":False},(x+dx,y+dy),at,87.5,lambda t,at=at:(0,-.05*(1-oc(cl((t-at)/.25))),1,0,cl((t-at)/.2))); FX.append(("tup",at,.35))
kaz("POŠALJI OVO NEKOME / KO STALNO ZABORAVI / #PO ŠTA JE DOŠAO.",f=.2,g=.32)
# ===== 14 sala
Ob("zena-misli",1.92,0,.12,87.1,90.55,"dole","dole",din=.8,dout=.45,zum=.012)
kaz("A JA SAM HTELA / DA KAŽEM / ^JOŠ NEŠTO.",f=.24,g=.42); kaz("^SAMO...",g=.50,top=1.32)
o=Ob("zena-sleze",1.34,0,-.42,90.5,K+2,"dole",None,din=.6,zum=.010); kaz("PO ŠTA SAM ONO / =DOŠLA?",f=.25,g=.52)
x,y=o.uv(.905,.44); tm_=91.75; h=.86
El({"src":"img/c/makaze.png","screen_height":h,"shadow":SHO},(x-.07,y+h/2-.07),tm_,K+2,lambda t:(lambda p:(0,2.4*(1-p*p)+(.10*abs(math.sin(math.pi*2*cl((t-tm_-.4)/.4)))*(1-cl((t-tm_-.4)/.4)) if p>=1 else 0),1,-150*(1-p)+4*math.sin((t-tm_)*5)*math.exp(-2*(t-tm_)),1))(cl((t-tm_)/.4)),6); FX+=[("tup",tm_+.4,1),("sus",tm_-.1,.7)]
assert P[0]==len(TX),(P,TX[P[0]:P[0]+5])
film(END,"build/doorway-sirovo.mp4",{"tracks":[{"id":"vo","src":"audio/naracija-film.wav","role":"voiceover"},{"id":"fx","src":"audio/efekti.wav","role":"sfx","gain_db":-8},{"id":"muz","src":"audio/muzika.wav","role":"music","gain_db":-14.7,"duck":{"under":"vo","amount_db":-9,"release":.8}}]})
efekti(END,"audio/efekti.wav")
