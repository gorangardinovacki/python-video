"""Koliko predaka, stil Dostupno. python film.py -> scenario.json + audio/efekti.wav + audio/muzika.wav"""
from dostupno import *
import dostupno as D, subprocess, sys
END=105.8; popravi(); i_=[nn(x) for x in TX].index("iako"); T[i_-1]=62.6; T[i_]=63.32; T[i_+1]=63.62   # izmereno: pauza posle "Eva" je 63.0-63.3
def tm(w,k=0): return [T[i] for i,x in enumerate(TX) if nn(x)==nn(w)][k]
def tacka(b): return f"{b:,}".replace(",",".")
El({"src":R+"docs/slike-dostupno/mreza-zelena-2-blaze-linije.jpg","screen_height":round(2*HY*1.045,4),"shadow":False},(0,0),0,END+1,lambda t:(.016*math.sin(2*math.pi*t/4.7)+.006*math.sin(2*math.pi*t/2.9+1),.015*math.sin(2*math.pi*t/5.9+2)+.006*math.sin(2*math.pi*t/3.3),1,0,1),0)
def noc(a,b,op=.42,da=1.2,db=1.): El({"color":"#04100B","screen_width":2.4,"screen_height":3.8,"shadow":False},(0,0),a,b,lambda t:(0,0,1,0,op*cl((t-a)/da)*(1-cl((t-b+db)/db))),1)
def broj(n,v0,v1,y,f,at,dur,out,suf="",fmt=None,kasni=.35):
    """n izgovorenih reci -> brojac na traci"""
    for _ in range(n): take(TX[P[0]])
    kraj_=fmt(v1) if fmt else str(v1); f=min(f,1.80/wid(kraj_+suf))
    traka(y,CAP*f+.8*f*.62,at+kasni,out); brojac(v0,v1,0,y-CAP*f/2,f,at,dur,out,suf=suf,fmt=fmt)
def obrni(n):
    p=f"img/g/{n}-ob.png"
    if not os.path.exists(p): Image.open(f"img/c/{n}.png").transpose(Image.FLIP_LEFT_RIGHT).save(p)
    return p
def srce(x,y,r,dur,at,out,par=None):
    a=np.linspace(0,2*math.pi,300); potez(np.c_[x+r*np.sin(a)**3,y+r*(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))/16],dur,at,out,8,par,(.016,.032),ime="srce")
def luk(p,q,vis,dur,at,out,par=None):
    u=np.linspace(0,1,160); X=p[0]+(q[0]-p[0])*u; Y=p[1]+(q[1]-p[1])*u+vis*4*u*(1-u); potez(np.c_[X,Y],dur,at,out,8,par,(.012,.022),ime="luk")
    an=math.atan2(Y[-1]-Y[-12],X[-1]-X[-12])
    for s in (-1,1): b=an+math.pi+s*.5; v=np.linspace(0,.09,40); potez(np.c_[X[-1]+v*math.cos(b),Y[-1]+v*math.sin(b)],.1,at+dur,out,8,par,(.012,.018),ime=f"vrh{s}")

# ===== 1 svi preci
o=Ob("beba",2.2,0,.38,0,2.75,"stoji","dole",zum=.022,dout=.6)
kaz("DA BI TI / ^POSTOJAO,",f=.26,g=.46)
o=Ob("preci",1.86,0,-.02,2.25,9.6,"dole","levo",dout=1.1,zum=.012)
kaz("MORALI SU / DA PREŽIVE / #SVI TVOJI PRECI.",f=.23,g=.34); kaz("^NE NEKI.",g=.50,top=1.25); kaz("=SVI.",g=.62,top=1.32)
x,y=o.uv(.505,.09); krug(x,y,.17,.20,.4,tm("neki")-.05,6.3,o); x,y=o.uv(.5,.49); krug(x,y+.10,.95,.99,.6,tm("Svi",1)-.05,9.6,o)
kaz("KOLIKO IH / ^JE BILO?",f=.26,g=.48)
# ===== 2 dvoje, cetvoro, 1.024
o=Ob("roditelji",2.06,0,.22,8.5,13.75,"desno","dole",din=1.1,zum=.012)
kaz("TVOJI RODITELJI:",f=.24,top=1.38,out=10.95); broj(1,0,2,.86,.54,tm("dvoje")-.05,.3,10.95,kasni=0)
o=Ob("babe-dede",1.17,0,-.62,10.85,13.75,"dole","dole",zum=.012)
kaz("NJIHOVI RODITELJI:",f=.24,top=1.38,out=13.6); broj(1,2,4,.86,.54,tm("četvoro")-.05,.3,13.6,kasni=0)
o=Ob("drvo",1.98,0,.12,13.35,18.4,"dole","dole",zum=.016)
kaz("PRE DESET / GENERACIJA:",f=.22,top=1.42,out=18.15); broj(3,0,10,.62,.48,14.75,1.75,18.15,fmt=lambda v:tacka(2**v),kasni=.9)
# ===== 3 DNK, kockica, pola-pola
o=Ob("dnk",3.7,0,.50,17.95,20.95,"dole","dole",zum=.012,ext=lambda t:(.02*math.sin(t*1.6),0),rot=lambda t:1.3*math.sin(t*1.3))
kaz("ALI TI NE NOSIŠ / ^DNK",f=.24,g=.46,out=19.4); kaz("^SVIH / =NJIH.",g=.46,top=1.32)
def kocka(x,y,h,a,b,x0,okr,ob=False):
    def m(t):
        p=cl((t-a)/.95); q=oc(p); od=abs(math.cos(p*math.pi*2.5))*(1-p)**1.3; r=ic(cl((t-b+.5)/.5)); return (x0*(1-q),1.5*od-2.4*r,1+.012*(t-a),okr*(1-q)+4*math.sin(t*.9)*(p>=1)*.3,1)
    El({"src":obrni("kocka") if ob else "img/c/kocka.png","screen_height":h,"shadow":SHO},(x,y),a,b,m,5); [FX.append(("tup",a+.95*k,g)) for k,g in((.2,.8),(.6,.5),(.95,.25))]
kocka(-.42,-.55,.80,20.75,22.95,-1.6,-420); kocka(.44,-.88,.70,20.95,22.95,1.7,500,True)
kaz("GENI SE NASLEĐUJU / #NASUMIČNO,",f=.23,g=.40)
o=Ob("roditelji",2.06,0,.22,22.6,25.75,"dole","dole",zum=.012); tp=tm("pola")-.05
for k,(u,v) in enumerate(((.27,.80),(.76,.86))): x,y=o.uv(u,v); disk("50%",.27,"#F4F1F3" if k else LJUB,CRV if k else "#FFFFFF",x,y,tp+k*.25,25.8,o,f=.23)
kaz("U PROSEKU / ^PO POLA",f=.24,g=.48,out=23.96); kaz("OD SVAKOG / ^RODITELJA.",f=.25,g=.44)
# ===== 4 slagalica
im=np.array(Image.open("img/c/slagalica.png")); al=im[...,3]
from collections import deque
p_="img/g/deo.png"
if not os.path.exists(p_):
    ys,xs=np.where(al[int(.2*len(al)):int(.6*len(al)),int(.2*al.shape[1]):int(.6*al.shape[1])]<128); ys=ys+int(.2*len(al)); xs=xs+int(.2*al.shape[1]); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    m=np.zeros(al.shape,np.uint8); m[ys,xs]=255; m=Image.fromarray(m[y0:y1,x0:x1]).filter(ImageFilter.GaussianBlur(1)); w,h=m.size; t=Image.fromarray(im[y1+12:y1+12+h,x0:x1,:3]) if y1+12+h<len(al) else Image.new("RGB",(w,h),"#ECECEC")
    t=Image.new("RGB",(w,h),tuple(int(v) for v in np.median(im[al>250][:,:3],0))); r=t.convert("RGBA"); r.putalpha(m); r.save(p_); json.dump([(x0+x1)/2/al.shape[1],(y0+y1)/2/al.shape[0],(y1-y0)/al.shape[0]],open("img/g/deo.json","w"))
du,dv,dh=json.load(open("img/g/deo.json"))
o=Ob("slagalica",1.66,0,.16,25.35,31.75,"dole","levo",dout=1.1,zum=.012); x,y=o.uv(du,dv); pad=tm("nemaš")-.25
o.dete({"src":p_,"screen_height":round(dh*o.h,4),"shadow":SHO},(x,y),25.35,pad+1.0,lambda t:(.25*cl(t-pad),-2.6*ic(cl((t-pad)/.75))+.08*math.sin(math.pi*cl((t-pad)/.3)),1,-70*cl((t-pad)/.9)**1.5,1)); FX.append(("sus",pad,.6))
krug(x,y,.30,.29,.5,pad+.75,31.8,o)
kaz("POSLE SEDAM, OSAM / ^GENERACIJA,",f=.22,g=.40); kaz("MOŽE DA SE DESI / DA OD NEKOG / ^PRETKA",f=.23,g=.42); kaz("NEMAŠ / =NIJEDAN DEO / ^DNK.",f=.23,g=.36)
# ===== 5 milijarda
for k,(w,top,a) in enumerate(((2.3,-.02,33.0),(2.75,-.42,32.45),(3.5,-.86,31.85))):
    h=w/3.18; Ob("gomila",h if k<2 else 1.10,(0,.05,-.05)[k],top,a,36.6,"dole","levo" ,dout=1.0,zum=.014,lv=3+k,fajl=obrni("gomila") if k==1 else None)
kaz("PRE TRIDESET / ^GENERACIJA:",f=.24,g=.40,out=33.6); kaz("VIŠE OD",f=.24,top=1.40,out=36.2); broj(1,10,30,.88,.345,32.95+.75,1.35,36.2,fmt=lambda v:tacka(2**v),kasni=.0)
a=take("mesta"); b=take("za"); c=take("pretke."); q=1.62/wid("MESTA ZA PRETKE"); X=-wid("MESTA ZA PRETKE")*q/2; [rec(w,X+q*wid(pre),.48,q,t,36.2) for w,pre,t in (("MESTA","",a),("ZA","MESTA ",b),("PRETKE","MESTA ZA ",c))]
# ===== 6 planeta
o=Ob("globus",2.12,0,.30,35.75,41.5,"desno","levo",din=1.05,dout=1.1,zum=.016)
kaz("A TADA JE NA / ^CELOJ PLANETI",f=.24,g=.38,out=37.55); kaz("ŽIVELO OKO",f=.25,top=1.38,out=40.95); broj(3,0,400,.90,.36,tm("četiri",1)-.1,1.2,40.95,suf=" MILIONA",kasni=.3); a=take("ljudi."); rec("LJUDI",-wid("LJUDI")*.14,.45,.28,a,40.95)
# ===== 7 ponovili se u drvetu
o=Ob("drvo",1.98,0,.16,40.4,44.45,"desno","dole",din=1.1,zum=.012); p1,p2=o.uv(.29,.47),o.uv(.71,.47); tt=tm("ponovili")-.5
krug(*p1,.17,.16,.35,tt,44.5,o); krug(*p2,.17,.16,.35,tt+.3,44.5,o); luk((p1[0]+.08,p1[1]+.19),(p2[0]-.10,p2[1]+.20),.30,.5,tt+.6,44.5,o)
kaz("ZNAČI, MNOGI SU SE / U DRVETU / #PONOVILI.",f=.22,g=.42)
# ===== 8 majcina linija
o=Ob("tri-zene",2.26,0,.30,43.95,49.95,"dole","levo",dout=1.1,zum=.010)
kaz("SVI ŽIVI LJUDI NOSE / #MITOHONDRIJSKU / ^DNK,",f=.2,g=.34); kaz("KOJA SE PRENOSI / =SAMO SA MAJKE.",f=.24,g=.36)
a1,a2,a3=o.uv(.19,.09),o.uv(.53,.0),o.uv(.86,.15); tt=tm("prenosi"); luk((a1[0],a1[1]+.05),(a2[0]-.10,a2[1]-.02),.09,.4,tt,50,o); luk((a2[0]+.10,a2[1]-.02),(a3[0],a3[1]+.05),.09,.4,tt+.55,50,o)
o=Ob("pramajka",2.3,0,.16,48.9,56.1,"desno","dole",din=1.1,zum=.012)
kaz("TA LINIJA / VODI DO / #JEDNE ŽENE",f=.23,g=.44,out=51.2); kaz("KOJA JE VEROVATNO / ŽIVELA PRE",f=.22,top=1.42,out=55.6)
a=take("sto"); take("do"); b=take("dve"); take("stotine"); c=take("hiljada"); d=take("godina."); traka(.74,.36,a+.1,55.6); w="100.000–200.000"; q=1.72/wid(w); kucaj(w,-wid(w)*q/2,.74-CAP*q/2,q,a+.35,55.6,cps=14); rec("GODINA",-wid("GODINA")*.12,.33,.24,d,55.6)
# ===== 9 ocev Y
o=Ob("hromozom",1.95,0,.22,55.6,59.5,"dole","levo",dout=1.05,zum=.014,rot=lambda t:3*math.sin((t-55)*1.1))
kaz("SLIČNO TOME, / SVI MUŠKARCI NOSE / #Y-HROMOZOM",f=.22,g=.38); 
o=Ob("praotac",2.3,.02,.24,58.5,61.7,"desno","dole",din=1.05,zum=.012)
kaz("KOJI VODI / DO JEDNOG / #MUŠKARCA.",f=.24,g=.42)
# ===== 10 Adam i Eva
tj=tm("jedini")-.55
for k,(n,x,h,dt) in enumerate((("pramajka",-.80,1.32,.1),("praotac",-.22,1.40,.25),("pramajka",.26,1.30,.05),("praotac",.84,1.36,.3),("pramajka",.02,1.18,.45))): Ob(n,h,x,.24-.03*k,tj+dt,66.5,"dole","dole",zum=.01,din=.8,lv=4,fajl=obrni(n) if k in(2,3) else None,sh=True)
Ob("pramajka",1.98,-.52,.08,61.15,66.5,"dole","dole",zum=.01,fajl=obrni("pramajka")); Ob("praotac",2.02,.52,.12,61.3,66.5,"dole","dole",zum=.01)
Ob("jabuka",.82,0,-.92,61.95,66.5,"dole","dole",zum=.012)
kaz("POPULARNO IH ZOVU / =ADAM I EVA,",f=.23,g=.46); kaz("IAKO NISU BILI / ^JEDINI LJUDI / TOG DOBA.",f=.23,g=.38)
# ===== 11 prezime
o=Ob("knjiga",1.36,0,-.34,66.05,72.75,"dole","dole",zum=.012)
kaz("PRE NEKIH",f=.25,top=1.38,out=68.05); broj(1,0,200,.86,.48,tm("dvesta")-.1,.55,68.05,kasni=.05); a=take("godina,"); rec("GODINA",-wid("GODINA")*.13,.36,.26,a,68.05)
kaz("U MNOGIM KRAJEVIMA / ^BALKANA,",f=.22,g=.46,out=69.95); kaz("LJUDI NISU IMALI / STALNO / =PREZIME.",f=.23,g=.46)
x,y=o.uv(.265,.34); q=.125
for k,(w,t) in enumerate((("IME: MARKO",68.3),("PREZIME:",69.2))): kucaj(w,x-.36,y-.03-k*.24,q,t,72.8,"#2A2628",14,None,o,False)
potez(np.c_[np.linspace(x-.36,x+.36,90),y-.44+.012*np.sin(np.linspace(0,9,90))],.35,69.9,72.8,8,o,(.008,.014),c="#2A2628",ime="crta"); iks(x,y-.40,.13,tm("prezime")+.15,72.8,o)
o=Ob("seljak",2.24,0,.32,72.3,80.1,"dole","dole",zum=.010)
kaz("AKO SI PITAO / NEKOG PRETKA / #ZA PREZIME,",f=.23,g=.40); kaz("MOGAO JE DA TI KAŽE / ^IME OCA,",f=.2,g=.46); kaz("^ZANIMANJE",g=.46,top=1.25); kaz("ILI / #NADIMAK.",f=.24,g=.46)
Ob("nakovanj",.98,.42,-.78,76.75,80.1,"dole","dole",zum=.012,din=.8)
# ===== 12 bolest, rat, glad, zima
noc(79.7,94.3,.40,db=.9)
kaz("ALI SVAKI OD NJIH / MORAO JE / ^DA PREŽIVI",f=.23,g=.42)
o=Ob("preci",1.86,0,-.02,79.75,82.05,"dole","dole",zum=.02,fajl=obrni("preci"))
for n,h,top,a,b,tx in (("lekovi",1.46,-.28,81.6,83.0,"^BOLEST,"),("sablje",1.40,.06,82.6,83.95,"^RAT,"),("cinija",1.52,-.06,83.45,84.7,"^GLAD I"),("koliba",1.50,-.32,84.15,86.3,"^ZIMU.")):
    Ob(n,h,0,top,a,b,"dole","dole",zum=.03,din=.65,dout=.4); kaz(tx,g=.66,top=1.30)
for k in range(46):   # sneg
    x=rnd.uniform(-1,1); t0=84.5+rnd.uniform(-.2,1.1); d=rnd.uniform(1.6,2.8); f1=rnd.uniform(0,6); r_=rnd.uniform(.016,.042)
    El({"src":"img/g/pahulja.png","screen_height":round(r_,4),"shadow":False},(x,1.85),t0,min(86.4,t0+d),lambda t,t0=t0,d=d,f1=f1:(.08*math.sin(t*2+f1),-3.7*(t-t0)/d,1,0,.85*izb(t,86.4,.35)),6)
p="img/g/pahulja.png"
if not os.path.exists(p): yy,xx=np.mgrid[-1:1:64j,-1:1:64j]; a=np.full((64,64,4),255,np.uint8); a[...,3]=np.clip(1.6*(1-np.hypot(xx,yy)),0,1)*255; Image.fromarray(a).save(p)
o=Ob("ruke",.70,0,-.30,85.75,87.95,"dole","dole",zum=.014,din=.9)
srce(0,.10,.27,.7,tm("zavoli")-.05,88,o)
kaz("I DA NEKOGA / ^ZAVOLI.",f=.26,g=.52)
# ===== 13 kolona: tisina
o=Ob("kolona",2.62,-.02,.40,87.45,94.35,"dole","fade",din=1.2,dout=.6,zum=-.018); x,y=o.uv(.462,.665)
p="img/g/sjaj.png"
if not os.path.exists(p): yy,xx=np.mgrid[-1:1:300j,-1:1:300j]; a=np.zeros((300,300,4),np.uint8); a[...,:3]=(255,236,200); a[...,3]=np.clip(1-np.hypot(xx,yy),0,1)**2.2*190; Image.fromarray(a).save(p)
o.dete({"src":p,"screen_height":.95,"shadow":False},(x,y),87.45,94.4,lambda t:(0,0,1+.05*math.sin(t*9)+.03*math.sin(t*15.7),0,.55+.45*cl((t-90.5)/1.5)))
kaz("NIJEDAN NIJE ZNAO / ^ZA TEBE.",f=.22,g=.50); kaz("SVAKI JE / SAMO HTEO / ^DA ŽIVI.",f=.24,g=.52,out=92.4)
# ===== 14 a ti si tu
o=Ob("beba",1.92,0,.02,93.7,96.1,"dole","dole",zum=.03,din=.8)
kaz("^A TI / =SI TU.",g=.56,top=1.42)
# ===== 15 porodica
o=Ob("porodica",1.42,0,-.40,95.35,101.6,"dole","levo",dout=1.05,zum=.012)
kaz("POKRENI TEMU / SA SVOJOM / #PORODICOM,",f=.24,g=.42); kaz("ALI I / ^PRIJATELJIMA!",f=.25,g=.42); kaz("TO JE UVEK / ZANIMLJIVA / ^TEMA.",f=.25,g=.50)
Image.open("izvor/telefon.png").save("img/c/telefon.png")
o=Ob("telefon",2.95,.12,.44,100.6,END+2,"desno",None,din=1.05,zum=.010); x,y=o.uv(.367,.27); tz=tm("zaprati")
kaz("AKO ŽELIŠ JOŠ / ^OVAKVIH VIDEA,",f=.24,g=.36); kaz("=ZAPRATI NAS.",g=.44,top=1.28)
for w,c,a,b in (("ZAPRATI",LJUB,101.5,tz+.45),("PRATIM","#2F6B4F",tz+.45,END+2)):
    p=kes(f"dug|{w}|{c}")+".png"
    if not os.path.exists(p): i_=Image.new("RGBA",(760,260),(0,0,0,0)); d_=ImageDraw.Draw(i_); d_.rounded_rectangle((4,4,755,255),70,fill=c); d_.text((380,130+CAP*150/2),w,font=ImageFont.truetype(F,150),fill="#FFFFFF",anchor="ms"); i_.save(p)
    o.dete({"src":p,"screen_width":.56,"shadow":False},(x,y-.12),a,b,lambda t,w=w:(0,0,1-.10*math.sin(math.pi*cl((t-tz-.3)/.3)),0,cl((t-101.5)/.3)))
srce(x,y+.27,.17,.6,tz+.6,END+2,o)
# ---- muzika: tihi deo se poklapa sa tisinom, kraj sa krajem filma
# audio/muzika.wav = m2.wav od 2.3 s (povratak muzike na 94.1 = "A ti si tu"); ffmpeg -ss 2.3 -i audio/m2.wav -t 106.2
assert P[0]==len(TX),(P,TX[P[0]:P[0]+5])
film(END,"build/predaka-sirovo.mp4",{"tracks":[{"id":"vo","src":"audio/naracija.wav","role":"voiceover"},{"id":"fx","src":"audio/efekti.wav","role":"sfx","gain_db":-8},{"id":"muz","src":"audio/muzika.wav","role":"music","gain_db":-14.7,"fade_out":.4,"duck":{"under":"vo","amount_db":-9,"release":.8}}]})
efekti(END,"audio/efekti.wav")
