"""Nadezda Petrovic, ceo film. python film.py -> scenario.json + audio/efekti.wav"""
import json,wave,numpy as np
from elementi import *
import elementi as E
G=lambda t:t if t<67.25 else t+1.8          # posle "Poslednji put" je umetnuta tisina
FX=[]; PA=asp("img/portret.png"); push=lambda d="left":{"type":"push","duration":.4,"dir":d}; fade=lambda d=.6:{"type":"crossfade","duration":d}
Z=[]
class Q(S):
    def __init__(s,id,a,b,z0=-10,z1=-9.4,x0=0,x1=0,y1=0,tr=None,punch=None,bg="podloga",hh=4.3,bz=8):
        S.__init__(s,id,a,b,cam(b-a,(x0,0,z0),(x1,y1,z1),punch and punch-a),tr); s.L[0].update(src=f"img/{bg}.png",screen_height=hh,z=bz); Z.append(s)
    def say(s,t,a,b,y,f=.165,out=None,maxw=1.62,col=CREAM,**k):
        ws=t.split(); n=sum(len(w)+1 for w in ws); p=0; L=[]
        for w in ws: L.append((w,a+(b-a)*p/n)); p+=len(w)+1
        s.row(L,y,f,maxw=maxw,out=out,col=col,**k)
    def hit(s,t,a,y,f=.34,rot=-2.5,out=None,col=CRV,tc=WHITE,snd=1,maxw=1.42):
        s.chip([(t,a)],y,f,a,col=col,tc=tc,out=out,rot=rot,maxw=maxw)
        if snd: FX.append(("udar",a+.12,snd))
    def type(s,t,y,f,a,step=.05,**k):
        s.typed(t,y,f,a,step,**k); FX.extend(("tik",a+i*step,1) for i,c in enumerate(t) if c!=" ")
    def por(s,at,h=2.45,x=0,y=0,d="down",**k):
        return s.img("portret",(1.06-h*PA/2+x,-1.84+h/2+y),h,at=at,enter={"preset":"slide_from","dir":d,"duration":.6},**k)
    def pic(s,n,pos,h,at,d="left",rot=0,z=1.5,**k): return s.img(n,pos,h,z=z,at=at,rot_deg=rot,enter={"preset":"slide_from","dir":d,"duration":.55},**k)
    def tama(s,at,op=.6,dur=.8,z=-.3): s.add({"color":"#050304","pos":[0,0],"screen_width":3.6,"screen_height":5.4,"z":z,"opacity":op,"enter":{"preset":"fade","at":s.t(at),"duration":dur}})
def wall(s,grey,times=None,skip=()):
    N=["p5","p9","p1","p4","p16","bozuri","p8","autoportret","p7","p2","p17","p15","p10","p13","p6"]; P=[]
    for i,n in enumerate(N):
        x,y=(i%3-1)*.70,1.40-(i//3)*.70; at=times[i] if times else None
        s.img(f"q-{n}"+("-s" if grey else ""),(x,y),.675,z=1,at=at,enter={"preset":"pop","duration":.3} if times else None,rot_deg=[-1.2,.8,-.5,1.1,-.9][i%5]) if times else s.img(f"q-{n}"+("-s" if grey else ""),(x,y),.675,z=1,rot_deg=[-1.2,.8,-.5,1.1,-.9][i%5])
        P.append((n,x,y))
    return P
# 1 ---- soba: udica
s=Q("udica",0,4.45,z1=-9.2,bg="soba",hh=3.9)
s.por(-.02); s.say("UMIRALA JE OD",.0,.9,1.24,out=2.2); s.hit("TIFUSA.",.90,.84,out=2.2)
s.say("A PRIČALA JE O",2.32,3.1,1.24); s.pic("autoportret",(-.50,-.55),1.5,3.0,rot=-6,z=1.5); s.hit("SLIKAMA.",3.12,.84,col=OKER,tc=INK)
# 2 ---- prva izlozba
s=Q("izlozba",4.45,10.2,tr=push(),punch=8.04)
s.por(4.7,2.3,y=-.05); s.oval((0,1.18),1.35,5.72,out=6.9); s.count(list(range(1915,1899,-1)),1.05,.38,4.62,1.1,out=6.9)
s.type("NADEŽDA PETROVIĆ",1.24,.21,6.95,.05,maxw=1.6); s.say("OTVARA SVOJU PRVU",7.26,8.4,1.0,.13); s.hit("IZLOŽBU",8.4,.66,.27)
s.pic("p2",(-.52,-.72),.95,7.4,rot=-5); 
# 3 ---- kritika
s=Q("kritika",10.2,15.4,z1=-9.3,tr=push("up"),punch=12.1)
s.type("NOVA ISKRA, 1900.",1.25,.15,10.5,.05,maxw=1.5); s.img("p5",(0,.12),1.18,z=1,at=10.3,enter={"preset":"swing","duration":.7},rot_deg=1.2)
s.img("p5-s",(0,.12),1.18,z=.9,at=12.1,enter={"preset":"fade","duration":1.0},rot_deg=1.2,shadow=False)
s.hit("„BEZ IKAKVA SMISLA",12.02,.02,.24,rot=-5,maxw=1.6); s.say("ŠARA BOJAMA",13.38,14.3,-.88,.22); s.say("PO PLATNU.“",14.36,14.9,-1.16,.22)
# 4 ---- nastavila je
s=Q("nastavila",15.4,20.35,tr=push(),punch=18.6)
s.por(15.5); s.say("ZABOLELO BI",15.82,16.6,1.24,out=18.0); s.hit("SVAKOGA.",16.6,.84,.32,out=18.0)
s.pic("p1",(-.55,.05),.92,18.2,rot=-6,z=2); s.pic("p16",(-.62,-.85),.85,18.6,rot=5,z=1.2)
s.say("ONA JE NASTAVILA",18.2,19.1,1.24); s.hit("DA SLIKA.",19.14,.84,.32,col=OKER,tc=INK)
# 5 ---- putovanja
s=Q("put",20.35,23.55,z1=-9.6,x0=-.12,x1=.12,tr=push("left"))
for w,p,a,y,d in(("PEŠKE,","p15",20.6,1.05,"left"),("NA KONJU,","p17",21.62,.0,"right"),("VOZOM.","p8",22.64,-1.05,"left")):
    s.pic(p,((-.12 if d=="left" else .12),y),1.02,a,d=d,rot=-2 if d=="left" else 2); s.hit(w,a+.15,y-.36,.24,rot=-2 if d=="left" else 2,col=INK,tc=CREAM,snd=.6)
s=Q("sesir",23.55,27.5,z1=-9.3,tr=push("up"))
s.img("p7",(0,0),4.3,z=5,at=23.5,enter={"preset":"fade","duration":.2},shadow=False); s.tama(25.5,.62,1.6,z=2)
s.img("sesir",(0,-.25),1.35,z=0,at=23.7,enter={"preset":"swing","duration":.9},wiggle={"rot_deg":1.6,"hz":.3})
s.say("SA VELIKIM SLAMNIM",23.68,24.8,1.18); s.say("ŠEŠIROM,",24.82,25.2,.93,.2); s.say("OD JUTRA",25.52,26.3,-1.0,.2); s.say("DO MRAKA.",26.44,27.0,-1.25,.2)
# 6 ---- Pariz da, Beograd ne
s=Q("pariz",27.5,31.0,tr=push(),punch=30.1)
s.pic("p4",(-.34,.0),1.55,27.5,rot=-3); s.pic("p9",(.40,-.72),.82,27.95,d="right",rot=4,z=.8)
s.say("PARIZ JU JE",27.88,28.4,1.24,out=29.5); s.hit("PRIMIO.",28.5,.90,.30,col=OKER,tc=INK,out=29.5)
s.tama(29.62,.72,.3); s.say("NJEN GRAD",29.64,30.0,1.24); s.hit("NIJE.",30.04,-.05,.50,rot=-6)
# 7 ---- roditelji
s=Q("roditelji",31.0,36.75,z1=-9.3,bg="podloga-s",tr=fade(.5))
for x,off,n in((-.36,33.2,"OCA"),(.36,33.95,"MAJKU")):
    s.img("sjaj",(x,-.02),2.0,z=2,shadow=False,out=off,opacity=.5,wiggle={"scale":.07,"hz":.9,"phase":x}); s.img("sveca-0",(x,-.75),1.9,z=0,shadow=False); s.img("sveca",(x,-.75),1.9,z=-.05,shadow=False,out=off)
s.say("ZA DVE GODINE",31.44,32.1,1.30,out=34.6); s.say("IZGUBILA JE",32.16,32.9,1.08,out=34.6); s.say("I OCA",32.88,33.4,.80,.22,out=34.6); s.say("I MAJKU.",33.5,34.0,.54,.22,out=34.6)
s.say("A ONDA JE POČEO",34.8,35.8,1.18); s.hit("RAT.",35.96,.66,.48,rot=-4)
# 8 ---- front
s=Q("front",36.75,41.15,tr=push())
s.img("bolnica",(-.28,-.12),1.25,z=2.5,at=36.8,rot_deg=-4,enter={"preset":"slide_from","dir":"left","duration":.6}); s.por(37.0,2.15,x=.06)
s.say("OTIŠLA JE NA FRONT KAO",37.18,38.3,1.26,.15,out=39.45); s.hit("BOLNIČARKA,",38.38,.90,.26,out=39.45)
s.say("DA NEGUJE",39.58,40.0,1.24,.19); s.say("TUĐE SINOVE.",40.04,40.7,.98,.24)
# 9 ---- Valjevo
s=Q("valjevo",41.15,48.4,z1=-9.2,tr=push("up"),punch=43.2)
s.type("VALJEVO",1.22,.26,41.64,.06); s.oval((0,.66),1.5,42.75); s.count(list(range(1900,1916)),.51,.42,42.2,.62)
s.say("TIFUS ODNOSI",44.62,45.5,.02,.18)
for w,a,y in(("VOJNIKE,",45.62,-.36),("LEKARE,",46.68,-.74),("BOLNIČARKE.",47.54,-1.12)): s.hit(w,a,y,.24,rot={-.36:-2,-.74:1.6,-1.12:-1.2}[y],col=INK,tc=CREAM,snd=.8)
# 10 --- ne odlazi, razboli se
s=Q("ostaje",48.4,54.1,z1=-9.1,tr=push())
s.img("podloga-s",(0,0),4.3,z=7.9,at=51.9,enter={"preset":"fade","duration":1.8},shadow=False); s.por(48.5)
s.say("NADEŽDA NE ODLAZI",48.86,49.8,1.24,out=51.25); s.hit("OD BOLESNIKA.",49.86,.88,.26,out=51.25)
s.say("KRAJEM MARTA",51.42,52.0,1.28,.15); s.say("RAZBOLI SE",52.2,53.3,1.02,.24); s.say("I ONA.",53.48,53.8,.76,.24)
# 11 --- soba: poslednji razgovor (bez traka, bez udaraca)
e=68.85; s=Q("soba",54.1,e,z1=-7.2,x1=.34,y1=-.10,bg="soba",hh=3.9,bz=0.0,tr=fade(.9))
tx,ty=.312,-.44; c=54.1
s.img("case",(tx-.01,ty+.105),.40,z=-.02,at=59.5,enter={"preset":"fade","duration":.9},shadow=False)
s.img("sjaj",(tx,ty+.15),1.5,z=-.01,at=61.3,enter={"preset":"fade","duration":2.5},shadow=False,opacity=.42,wiggle={"scale":.04,"hz":.25})
s.img("q-p5",(-.27,.04),.34,z=-.01,at=64.4,enter={"preset":"fade","duration":1.6},rot_deg=-2)
# tekst stoji mirno dok kamera prilazi: poseban sloj prati kameru
s.pinned=[s.add({"src":"img/zavesa-gore-crna.png","pos":[0,1.0],"screen_width":3.4,"z":-.55,"opacity":.95,"enter":{"preset":"fade","at":0,"duration":.5}})]
def soft(t,a,b,y,f,out):
    n=len(s.L); s.say(t,a,b,y,f,out=out,maxw=1.6)
    for l in s.L[n:]: l["enter"].update(preset="fade",duration=.45); l["z"]=-.6; s.pinned.append(l)
soft("TIH DANA DOLAZI JOJ",54.42,55.6,1.22,.15,57.1); soft("PRIJATELJ, SLIKAR.",55.66,56.8,.98,.18,57.1)
soft("DONOSI JOJ ONO",57.3,58.2,1.22,.15,59.4); soft("ŠTO JE POŽELELA:",58.3,58.9,.98,.18,59.4)
soft("LITAR ŠLJIVOVICE.",59.56,60.5,1.10,.18,61.3)
soft("I NJIH DVOJE,",61.44,62.2,1.30,.15,65.85); soft("USRED EPIDEMIJE,",62.46,63.5,1.08,.15,65.85); soft("PRIČAJU O SLIKARSTVU.",64.1,65.2,.83,.17,65.85)
soft("POSLEDNJI PUT.",66.1,66.8,1.27,.22,68.5)
D=e-54.1
for l in s.pinned:
    z=l["z"]; (x,y)=l["pos"]; ks=[]
    for i in range(41):
        u=i/40; q=.5-.5*np.cos(np.pi*u); cx,cy,cz=.34*q,-.10*q,-10+2.8*q; k=(z-cz)/(10+z); ks.append({"t":round(D*u,3),"scale":round(k,5),"offset":[round(x*(k-1)+cx*10/(10+z),5),round(y*(k-1)+cy*10/(10+z),5)],"ease":"linear"})
    l["keyframes"]=ks
s.add({"color":"#000000","pos":[0,0],"screen_width":5,"screen_height":7,"z":-.7,"opacity":1,"enter":{"preset":"fade","at":s.t(67.3),"duration":1.4}})
# 12 --- 41 godina, 280 slika: sve sivo
H=lambda t:69.0+t                          # vremena novog kraja (audio/k3.wav)
s=Q("slike",e,75.7,z0=-9.0,z1=-9.8,bg="podloga-s",tr=fade(.5))
s.say("IMALA JE",H(0),H(.4),.40,.18,out=H(2.9)); s.say("41 GODINU.",H(.66),H(1.6),.0,.36,out=H(2.9))
wall(s,True,[H(3.05)+.1*k for k in range(15)]); s.tama(H(3.0),.42,.5)
s.oval((0,.0),1.5,H(5.05)); s.count([0,35,70,105,140,170,195,215,232,246,257,266,273,278,280],-.13,.44,H(3.8),1.2); s.hit("SLIKA",H(5.32),-.66,.28,rot=0,col=INK,tc=CREAM,snd=.6)
# 13 --- priznanje stize kasno: ona nestaje iz kadra
s=Q("kasno",75.7,79.9,z1=-9.2,bg="podloga-s",tr=fade(.6))
s.L.append({**s.por(75.6),"id":"nestaje"}); s.L.pop(-2); s.L[-1]["enter"]={"preset":"fade","at":0,"duration":.4}; s.L[-1]["exit"]={"preset":"fade","at":s.t(H(9.1)),"duration":1.3}
s.say("PRIZNANJE JE STIGLO",H(7.28),H(8.4),1.28,.15); s.say("TEK KAD NJE VIŠE",H(8.42),H(9.7),1.05,.15); s.say("NIJE BILO.",H(9.78),H(10.3),.74,.24)
# 14 --- odgovor kriticaru: boja se vraca
s=Q("muzeji",79.9,85.1,z0=-8.6,z1=-9.8,tr=fade(.4))
wall(s,True); wall(s,False,[H(13.3)+.07*abs(k-7)+.03*(k%3) for k in range(15)])
s.hit("SLIKE",H(11.16),.46,.24,rot=0,out=H(13.8),col=INK,tc=CREAM,snd=0); s.hit("„BEZ IKAKVA SMISLA“",H(11.58),.0,.24,rot=-4,out=H(13.8),maxw=1.6)
for l in s.L[-2:]: l["exit"].update(preset="slide_to",dir="down",duration=.5)
s.tama(H(13.6),.58,.4,z=.2); s.say("DANAS ČUVAJU",H(13.7),H(14.8),.98,.2); s.hit("MUZEJI.",H(14.8),.52,.36,rot=0,col=OKER,tc=INK)
s.img("q-autoportret",(0,0),.675,z=-.5,at=H(13.7),enter={"preset":"fade","duration":.2},keyframes=[{"t":s.t(H(13.7)),"scale":1,"offset":[0,0],"ease":"linear"},{"t":s.t(H(14.8)),"scale":1.55,"offset":[0,-.14],"ease":"inOutSine"}])
# 15 --- skole, Cacak
s=Q("skole",85.1,87.35,tr=push()); s.por(85.2); s.pic("p9",(-.52,-.05),.82,H(16.5),rot=-6,z=2); s.pic("p1",(-.58,-.92),.86,H(17.1),rot=4,z=1.4)
s.say("ŠKOLE NOSE",H(16.24),H(16.9),1.24); s.hit("NJENO IME.",H(16.95),.84,.3,rot=-2)
s=Q("cacak",87.35,93.9,z0=-9.6,z1=-9.0,tr=push("up"))
s.img("resnik-v",(0,0),4.4,z=5,at=87.2,enter={"preset":"fade","duration":.1},shadow=False); s.tama(87.3,.52,.1,z=2)
s.say("A U NJENOM",H(18.5),H(18.9),1.26,.17); s.hit("ČAČKU",H(18.98),.83,.32,rot=-2)
s.say("SLIKARI SE VEĆ",H(19.6),H(21.0),.49,.17); s.oval((0,.06),1.3,H(21.6)); s.count(list(range(0,61,4)),-.08,.42,H(20.7),.85); s.say("GODINA OKUPLJAJU",H(21.58),H(22.7),-.58,.17); s.hit("NJOJ U ČAST.",H(22.85),-1.0,.27,rot=-2,col=OKER,tc=INK,snd=.7)
# 16 --- novcanica se okrece
def flip(s,name,pos,h,a,t,dur,out=None,**k):
    N=12; s.img(name+"0",pos,h,at=a,enter={"preset":"slide_from","dir":"down","duration":.6},**k)["exit"]={"preset":"cut","at":s.t((round(t*30)-.5)/30),"duration":.14}
    T=[(round((t+dur*(.5-np.cos(np.pi*i/N)/2 if 0 else i/N))*30)-.5)/30 for i in range(N+1)]
    for i in range(1,N+1): s.img(f"{name}{i}",pos,h,at=T[i-1],enter={"preset":"cut","duration":0},out=None if i==N else T[i],cutout=1,**k) if i<N else s.img(f"{name}{i}",pos,h,at=T[i-1],enter={"preset":"cut","duration":0},out=out,**k)
    FX.append(("udar",t+dur*.8,.6))
s=Q("novcanica",93.9,98.55,z1=-9.0,tr=push())
s.say("NJEN LIK JE NA NOVČANICI OD",H(25.1),H(26.8),1.28,.13); s.hit("200 DINARA.",H(26.92),.84,.29,rot=-2)
flip(s,"nov",(0,-.18),.86,94.1,H(28.75),.6,rot_deg=-2); s.hit("OKRENI JE.",H(28.64),-1.05,.26,rot=2,col=OKER,tc=INK,snd=0)
# 17 --- dve strane iste zene
s=Q("strane",98.55,103.75,z1=-8.9,tr=fade(.3)); flip(s,"karta",(0,-.42),2.1,98.4,H(31.8),.6,z=.5)
s.say("S JEDNE STRANE JE",H(29.82),H(30.7),1.26,.17,out=H(31.7)); s.hit("SLIKARKA.",H(30.72),.86,.30,col=OKER,tc=INK,out=H(31.7))
s.say("S DRUGE",H(31.85),H(32.4),1.26,.17); s.hit("BOLNIČARKA.",H(32.54),.86,.30)
# 18 --- kroz ruke
s=Q("ruke",103.75,106.75,z1=-9.6,tr=fade(.4)); s.tama(103.7,.35,.2,z=6)
for k,(y,d,n) in enumerate(((-.05,"left","nov0"),(-.62,"right","nov12"),(-1.18,"left","nov0"))):
    sg=1 if d=="left" else -1; l=s.img(n,(0,y),.72,z=1-k*.4,rot_deg=sg*-4); a=.05+.62*k
    l["keyframes"]=[{"t":0,"offset":[-2.6*sg,0],"ease":"linear"},{"t":a,"offset":[-2.6*sg,0],"ease":"outQuad"},{"t":a+.75,"offset":[-.12*sg,0],"ease":"linear"},{"t":a+1.5,"offset":[.12*sg,0],"ease":"inQuad"},{"t":a+2.15,"offset":[2.7*sg,0],"ease":"linear"}]
s.say("TOLIKO PUTA TI JE",H(35.1),H(36.2),1.24,.18); s.say("PROŠLA KROZ RUKE.",H(36.26),H(37.0),.92,.2)
# 19 --- sad znas ko je
END=111.0; s=Q("kraj",106.75,END,z0=-10,z1=-9.0,tr=fade(.5))
wall(s,False); s.tama(106.7,.72,.1,z=.6); p=s.por(106.8,2.45); p["enter"]={"preset":"fade","at":0,"duration":.6}
s.say("SAD ZNAŠ",H(38.1),H(38.9),1.22,.22); s.hit("KO JE.",H(38.98),.78,.36,rot=-2,snd=.7)
s.chip([("NADEŽDA PETROVIĆ",0)],-1.0,.19,H(39.75),col=INK,tc=OKER,rot=-1,maxw=1.5); s.chip([("1873 – 1915",0)],-1.28,.14,H(40.05),col=INK,tc=CREAM,rot=-1)
doc={"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"out/nadezda.mp4"},"audio":{"tracks":[{"id":"vo","src":"audio/naracija.wav","role":"voiceover"},{"id":"fx","src":"audio/efekti.wav","gain_db":-3},{"id":"muz","src":"audio/muzika.wav","role":"music","gain_db":-14,"duck":{"under":"vo","amount_db":-9,"release":0.8}}]},
 "style":{"grain":.035,"vignette":.26,"paper_edge":None,"background":"#12080A"},"scenes":[z.build() for z in Z]}
json.dump(doc,open("scenario.json","w",encoding="utf-8"),ensure_ascii=False)
# efekti: tup udarac papira i tih otkucaj
sr=24000; o=np.zeros(int(END*sr)+sr); r=np.random.default_rng(1); u=np.arange(int(.32*sr))/sr
hit=(np.sin(2*np.pi*(62*u+16*(1-np.exp(-u*30))/3))*np.exp(-u*15)+.35*np.convolve(r.normal(0,1,len(u)),np.ones(9)/9,"same")*np.exp(-u*45))*.42
v=np.arange(int(.03*sr))/sr; tik=np.convolve(r.normal(0,1,len(v)),[.25,.5,.25],"same")*np.exp(-v*260)*.16
for k,t,g in FX:
    w=(hit if k=="udar" else tik*r.uniform(.6,1))*g; i=int(t*sr); o[i:i+len(w)]+=w
f=wave.open("audio/efekti.wav","wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(o[:int(END*sr)],-1,1)*32000).astype(np.int16).tobytes())
print(round(END,2),"s",len(Z),"scena",sum(len(z.L) for z in Z),"slojeva")
