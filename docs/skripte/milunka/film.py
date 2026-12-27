"""Milunka Savic, ceo film. python film.py -> scenario.json + audio/efekti.wav. Crno-belo; samo je ordenje zlatno."""
import json,wave,numpy as np
from elementi import *
G=lambda t:t if t<89.05 else t+2.2         # posle "Nisam se dugo gledala" je umetnuta tisina
FX=[]; push=lambda d="left":{"type":"push","duration":.4,"dir":d}; fade=lambda d=.6:{"type":"crossfade","duration":d}; Z=[]; END=109.5; MED=("m1","m2","m3","m4")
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
    def pic(s,n,pos,h,at,d="left",rot=0,z=1.5,**k): return s.img(n,pos,h,z=z,at=at,rot_deg=rot,enter={"preset":"slide_from","dir":d,"duration":.55},**k)
    def tama(s,at,op=.6,dur=.8,z=-.3): s.add({"color":"#050304","pos":[0,0],"screen_width":3.6,"screen_height":5.4,"z":z,"opacity":op,"enter":{"preset":"fade","at":s.t(at),"duration":dur}})

def lik(s,n,h,at,x=0,y=0,d="down",**k):
    """Isecena fotografija, stoji na donjoj ivici kadra."""
    return s.img(n,(x,-1.84+h/2+y),h,at=at,enter={"preset":"slide_from","dir":d,"duration":.6},**k)
def med(s,n,x,y,h,at,out=None,rot=0,**k):
    l=s.img(n,(x,y),h,z=-.6,at=at,enter={"preset":"drop_in","duration":.35},rot_deg=rot,wiggle={"rot_deg":1.4,"hz":.35,"phase":x},**k); FX.append(("cin",at+.15,.8))
    if out: l["exit"]={"preset":"slide_to","dir":"down","at":s.t(out),"duration":.45}; FX.append(("sum",out,.7))
    return l
def scrim(s,y,h=2.6,op=.95,z=-.4): s.add({"src":"img/zavesa-gore-crna.png","pos":[0,y],"screen_width":3.4,"z":z,"opacity":op})
def pun(s,n,h,x=0,y=0,z=5,**k): return s.img(n,(x,y),h,z=z,shadow=False,**k)
# 1 --- krada
s=Q("krada",0,7.8,z1=-9.3,bg="podloga-s",bz=8); lik(s,"orden",2.5,-.02)
for i,n in enumerate(MED): med(s,n,(i-1.5)*.46,-1.13,.86,.25+.22*i,out=3.75+.5*i,rot=[-3,2,-2,3][i])
s.say("„DAJ, BABA,",0,.5,1.30,.17,out=3.4); s.say("JA ĆU IH SVE LEPO",1.06,1.8,1.08,.17,out=3.4); s.hit("OČISTITI.“",2.12,.70,.27,out=3.4,snd=.6)
s.say("UZEO JE NJENO",3.62,4.2,1.28,.17,out=5.7); s.hit("ORDENJE.",4.32,.86,.30,col=OKER,tc=INK,out=5.7,snd=.6)
s.tama(5.75,.5,.8,z=-.7); s.say("I NIKAD SE",5.82,6.4,1.24,.2); s.hit("NIJE VRATIO.",6.46,.80,.30)
# 2 --- vojnik
s=Q("vojnik",7.8,11.75,tr=push(),punch=10.68); lik(s,"puska",2.32,7.9,x=.34); med(s,"m1",-.62,-.45,1.0,8.1,rot=-6)
s.say("TO ORDENJE JE",8.06,8.8,1.32,.15); s.hit("MILUNKA SAVIĆ",8.9,.98,.24); s.say("ZARADILA KAO VOJNIK.",9.76,10.7,.70,.15,maxw=1.5)
s=Q("prerusena",11.75,14.7,tr=push("up"),punch=12.8); lik(s,"dva",2.28,11.8,x=.42); s.pic("makaze",(-.42,-.55),.95,12.2,rot=-8,z=-.3)
s.say("U RAT JE OTIŠLA",11.98,12.7,1.26,.17); s.hit("PRERUŠENA",12.8,.88,.29); s.say("U MUŠKARCA.",13.38,13.9,.58,.17)
# 3 --- legenda o bratu
s=Q("brat",14.7,19.85,tr=push(),punch=18.7); s.pic("kapa",(-.38,-.30),.62,14.9,rot=-6,z=0)
s.say("DUGO SE PRIČALO",14.92,15.7,1.28,.17,out=17.6); s.say("DA JE OTIŠLA",15.82,16.2,1.05,.17,out=17.6); s.hit("UMESTO BRATA.",16.26,.66,.26,out=17.6)
s.say("ALI I NJEN BRAT",17.7,18.4,1.24,.18); s.hit("JE BIO VOJNIK.",18.48,.82,.26,col=OKER,tc=INK); s.img("kapa",(.38,-.98),.62,at=18.6,enter={"preset":"drop_in","duration":.35},rot_deg=5)
s=Q("odluka",19.85,25.6,z1=-8.6,tr=fade(.5)); pun(s,"f-tri",3.95,y=-.02); s.add({"src":"img/zavesa-gore-crna.png","pos":[0,-1.0],"screen_width":3.4,"z":-.3,"opacity":.9,"rot_deg":180})
s.say("MILUNKA NIJE",20.06,20.8,-.93,.2,out=22.4); s.say("NIKOGA MENJALA.",20.9,21.8,-1.2,.2,out=22.4); s.say("OTIŠLA JE JER JE",22.62,23.9,-.90,.17); s.hit("TAKO ODLUČILA.",24.06,-1.28,.26)
# 4 --- front
s=Q("rana",25.6,28.2,z1=-9.4,tr=push("up"),punch=27.14); s.pic("f-bizerta",(0,-.55),2.0,25.7,rot=-3)
s.say("OTKRILI SU JE TEK",25.9,26.9,1.28,.16); s.hit("KAD JE RANJENA.",27.0,.86,.24)
s=Q("front",28.2,33.65,z0=-10,z1=-9.0,bg="front",hh=3.95,bz=5,tr=fade(.4),punch=30.75); lik(s,"puska",2.12,28.3,x=.30)
s.say("VRATILA SE",28.44,28.9,1.26,.19,out=29.85); s.hit("NA FRONT.",28.94,.86,.31,out=29.85)
s.img("sjaj",(-.45,-.2),2.6,z=3,shadow=False,at=30.72,enter={"preset":"pop","duration":.12},out=31.1); s.img("sjaj",(.5,.25),2.0,z=3,shadow=False,at=31.0,enter={"preset":"pop","duration":.12},out=31.4); FX+=[("udar",30.72,1.3),("udar",31.0,1)]
s.say("BACALA JE",30.02,30.5,1.26,.19,out=31.5); s.hit("BOMBE.",30.72,.86,.32,out=31.5,snd=0)
s.say("ZAROBILA",31.64,31.9,1.30,.17); s.oval((0,.93),1.15,32.2); s.count(list(range(0,24,2))+[23],.81,.36,31.75,.6); s.hit("VOJNIKA.",32.5,.43,.2,rot=0,snd=.6)
s=Q("cetiri",33.65,36.3,bg="podloga-s",tr=push(),punch=34.94); lik(s,"zvezda",2.45,33.7,x=.42)
s.say("RANJENA JE NAJMANJE",33.96,34.8,1.28,.15); s.hit("ČETIRI PUTA.",34.94,.88,.27)
for i in range(4): s.add({"art":{"kind":"shape","shape":"rect","color":CRV,"seed":5+i,"texture":.25,"jitter":.5},"pos":[-.74+.21*i,-.35],"screen_width":.085,"screen_height":.85,"z":-.5,"rot_deg":[-7,4,-4,6][i],"shadow":SHB,"enter":{"preset":"drop_in","at":s.t(34.5+.24*i),"duration":.18}}); FX.append(("udar",34.6+.24*i,.6))
# 5 --- ordenje
s=Q("orden",36.3,39.9,tr=push("up")); med(s,"m1",-.42,-.62,1.75,36.95,rot=-4); med(s,"m2",.42,-.62,1.75,38.3,rot=4)
s.say("DOBILA JE",36.68,37.0,1.32,.15); s.hit("KARAĐORĐEVU ZVEZDU",37.12,1.0,.2,rot=-2,col=OKER,tc=INK,maxw=1.55); s.hit("I LEGIJU ČASTI.",38.4,.60,.22,rot=1.5)
s=Q("koliko",39.9,44.45,tr=push()); s.say("KOLIKO JE TAČNO",40.14,40.9,1.24,.17); s.say("ODLIKOVANJA IMALA,",40.96,41.8,1.0,.17)
s.oval((0,.18),1.6,41.0); s.count([7,8,9,10,11,12,9,11,8,12,10,"?"],-.01,.55,41.0,2.0); s.say("NI DANAS SE",42.5,43.0,-.72,.18); s.hit("IZVORI NE SLAŽU.",43.12,-1.12,.23)
for x,n,r in((-.72,"m3",-8),(.72,"m4",8)): med(s,n,x,-.42 if 0 else .15,.62,40.3+.2*(x>0),rot=r)
s=Q("balkan",44.45,48.5,z1=-9.1,tr=push("up"),punch=45.7); lik(s,"orden",2.15,44.5)
for i,n in enumerate(MED): med(s,n,(i-1.5)*.46,-1.08,.80,44.9+.3*i,rot=[-4,2,-2,4][i])
s.say("ALI BILA JE JEDNA OD",44.72,45.6,1.32,.14); s.hit("NAJODLIKOVANIJIH",45.7,1.0,.22,col=OKER,tc=INK,maxw=1.55); s.say("ŽENA BALKANA.",47.02,47.7,.66,.2)
# 6 --- Francuska, banka, molba
s=Q("francuska",48.5,53.0,z1=-9.4,tr=push()); s.pic("f-solun",(0,-.42),1.25,48.6,rot=-3)
s.say("FRANCUSKA JU JE ZVALA",48.88,50.0,1.28,.15,out=51.4); s.say("DA ŽIVI TAMO.",50.04,50.7,1.02,.2,out=51.4); s.tama(51.4,.45,.4); s.hit("ONA JE OSTALA.",51.6,.96,.27)
s=Q("banka",53.0,57.55,z1=-9.3,bg="banka",hh=3.95,bz=2,tr=fade(.6))
s.say("I ČISTILA KANCELARIJE",53.26,54.2,1.30,.15,out=55.55); s.hit("U BANCI.",54.34,.92,.28,col=INK,tc=CREAM,out=55.55,snd=.6)
s.say("MOLILA JE",55.74,56.1,1.28,.17); s.say("ZA STALAN POSAO.",56.16,57.0,1.03,.19)
s=Q("molba",57.55,62.65,z0=-9.8,z1=-9.1,bg="banka",hh=4.2,bz=4,tr=fade(.5)); s.tama(57.5,.55,.1,z=2); s.pic("papir",(0,-.15),1.32,57.6,rot=-2,d="down",z=.3)
s.say("POTPISALA SE:",57.72,58.4,1.16,.18); s.type("NADNIČARKA,",.06,.25,58.62,.06,col=INK,maxw=1.45,)
s.say("VITEZ",60.26,60.6,-.24,.19,col="#6E1420"); s.say("KARAĐORĐEVE ZVEZDE.",61.0,61.9,-.50,.19,maxw=1.42,col="#6E1420"); med(s,"m1",.58,-1.0,.95,61.3,rot=5)
# 7 --- devojcica
s=Q("stanica",62.65,68.85,z0=-10,z1=-7.6,x1=-.28,y1=-.18,bg="stanica",hh=3.95,bz=0.0,tr=fade(.8)); s.pinned=[]
s.img("sjaj",(-.41,.02),1.5,z=-.02,shadow=False,at=63.2,enter={"preset":"fade","duration":1.6},opacity=.5,wiggle={"scale":.05,"hz":.4})
s.D=dict(cx=-.28,cy=-.18,dz=2.4)
def soft(s,t,a,b,y,f,out=None,**k):
    n=len(s.L); s.say(t,a,b,y,f,out=out,maxw=1.6,**k)
    for l in s.L[n:]: l["enter"].update(preset="fade",duration=.45); l["z"]=-.6; s.pinned.append(l)
def zakaci(s):
    D=s.b-s.a
    for l in s.pinned:
        z=l["z"]; x,y=l["pos"]; ks=[]
        for i in range(41):
            u=i/40; q=.5-.5*np.cos(np.pi*u); cx,cy,cz=s.D["cx"]*q,s.D["cy"]*q,-10+s.D["dz"]*q; k=(z-cz)/(10+z); ks.append({"t":round(D*u,3),"scale":round(k,5),"offset":[round(x*(k-1)+cx*10/(10+z),5),round(y*(k-1)+cy*10/(10+z),5)],"ease":"linear"})
        l["keyframes"]=ks
s.pinned.append(s.add({"src":"img/zavesa-gore-crna.png","pos":[0,1.0],"screen_width":3.4,"z":-.55,"opacity":.8}))
soft(s,"A ONDA JE NA STANICI",63.02,64.4,1.28,.15,66.8); soft(s,"U STALAĆU NAŠLA",64.5,65.3,1.05,.17,66.8); soft(s,"ZABORAVLJENU DEVOJČICU.",65.36,66.4,.80,.17,66.8)
soft(s,"I ODVELA JE",67.0,67.7,1.20,.2); soft(s,"KUĆI.",67.82,68,.86,.34,col=OKER); zakaci(s)
s=Q("deca",68.85,75.65,z1=-9.4,tr=fade(.6))
for i,x in enumerate((-.58,0,.58)):
    s.img("lutka",(x,-.62),1.15,z=0,at=69.6+.25*i,enter={"preset":"swing","duration":.6},rot_deg=[-5,0,5][i],wiggle={"rot_deg":1.5,"hz":.4,"phase":x},out=73.9+.3*i); med(s,MED[i],x,-.62,1.2,74.0+.3*i,rot=[-5,0,5][i])
s.say("USVOJILA JE",69.12,69.6,1.24,.19,out=71.1); s.hit("TRI DEVOJČICE.",69.7,.82,.27,out=71.1)
s.say("A KAD UNUCI",71.3,71.9,1.30,.17,out=73.5); s.say("NISU IMALI IGRAČKE,",72.0,73.0,1.05,.17,out=73.5)
s.say("DAVALA IM JE",73.7,74.35,1.24,.19); s.hit("SVOJE ORDENJE.",74.4,.82,.27,col=OKER,tc=INK,snd=.5)
# 8 --- dvoriste
s=Q("dvoriste",75.65,82.95,z0=-10,z1=-9.3,bg="dvoriste",hh=3.95,bz=1,tr=fade(.9)); scrim(s,1.05,op=.8)
l=s.img("sjaj",(-.9,-.5),2.6,z=.5,shadow=False,at=76.2,enter={"preset":"fade","duration":1.5},opacity=.45); l["keyframes"]=[{"t":0,"offset":[0,0],"ease":"inOutSine"},{"t":7.3,"offset":[1.7,.25],"ease":"inOutSine"}]
s.say("U OSAMDESETOJ,",75.96,77.0,1.28,.18,out=79.0); s.say("SEDELA JE U DVORIŠTU,",77.28,78.5,1.03,.16,out=79.0); s.say("UMOTANA U ĆEBE,",79.22,80.2,1.24,.18); s.say("I POMERALA SE",80.74,81.6,1.03,.18); s.say("ZA SUNCEM.",81.68,82.2,.74,.24,col=OKER)
# 9 --- slika iz mladosti (tisina)
s=Q("slika",82.95,91.7,z0=-10,z1=-9.7,bg="zid",hh=3.95,bz=3,tr=fade(.9)); scrim(s,1.05,op=.75); s.tama(85.6,.62,1.5,z=2)
l=s.img("f-kosa",(0,-.45),1.35,z=.4,at=84.1,enter={"preset":"fade","duration":1.1}); l["keyframes"]=[{"t":0,"scale":1,"offset":[0,0],"ease":"linear"},{"t":s.t(85.6),"scale":1,"offset":[0,0],"ease":"inOutSine"},{"t":s.t(91.6),"scale":1.72,"offset":[0,-.03],"ease":"inOutSine"}]
def tiho(t,a,b,y,f,out):
    n=len(s.L); s.say(t,a,b,y,f,out=out)
    for l in s.L[n:]: l["enter"].update(preset="fade",duration=.45); l["exit"]["duration"]=.7
tiho("ĆERKA JOJ JE POKAZALA",83.23,84.1,1.30,.14,85.7); tiho("SLIKU IZ MLADOSTI.",84.22,85.0,1.07,.17,85.7)
tiho("„DAJ DA VIDIM.",86.12,86.8,1.36,.17,89.3); tiho("NISAM SE DUGO GLEDALA.“",87.52,88.5,1.12,.17,89.3)
# 10 --- kraj zivota, priznanje
s=Q("umrla",91.7,G(92.75),bg="podloga-s",z1=-9.5,tr=fade(.9)); s.say("UMRLA JE",G(89.8),G(90.2),.62,.2); s.count([1973],.0,.62,G(90.4),0)
s=Q("aleja",G(92.75),G(98.0),z1=-9.3,bg="podloga-s",tr=fade(.6)); lik(s,"orden",2.05,G(92.8))
s.say("TEK",G(92.96),G(93.0),1.34,.15,out=G(95.2)); s.oval((0,.86),1.3,G(93.7),out=G(95.2)); s.count(list(range(0,41,4)),.72,.42,G(93.0),.7,out=G(95.2)); s.say("GODINA KASNIJE",G(93.6),G(94.5),.36,.19,out=G(95.2))
s.say("PRENELI SU JE U",G(95.46),G(96.2),1.26,.18); s.hit("ALEJU VELIKANA.",G(96.28),.86,.26,col=OKER,tc=INK)
# 11 --- drugi ne znaju
s=Q("drugi",G(98.0),G(101.9),z1=-8.9,tr=fade(.6)); pun(s,"f-u1917",3.95,x=-.12,y=-.10); s.add({"src":"img/zavesa-gore-crna.png","pos":[0,-1.0],"screen_width":3.4,"z":-.3,"opacity":.9,"rot_deg":180})
s.say("„DRUGI NE ZNAJU",G(98.3),G(99.0),-.84,.2); s.say("NI DA SAM ŽIVA.“",G(99.06),G(99.8),-1.13,.23,maxw=1.6)
# 12 --- zlato se vraca
s=Q("kraj",G(101.9),END,z0=-9.7,z1=-9.0,tr=fade(.6)); lik(s,"orden",2.4,G(101.9)-.05)["enter"].update(preset="fade")
for i,n in enumerate(MED): med(s,n,(i-1.5)*.46,-.93,.74,G(102.5)+.32*i,rot=[-3,2,-2,3][i])
s.say("TI SAD",G(102.18),G(102.5),1.28,.19,out=G(103.6)); s.hit("ZNAŠ.",G(102.56),.82,.36,out=G(103.6)); s.say("RECI JOŠ",G(103.76),G(104.2),1.28,.2); s.hit("NEKOME.",G(104.3),.84,.34)
s.chip([("MILUNKA SAVIĆ",0)],-1.45,.15,G(105.0),col=INK,tc=OKER,rot=-1)
doc={"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"out/milunka-sirovo.mp4"},"audio":{"tracks":[{"id":"vo","src":"audio/naracija.wav","role":"voiceover"},{"id":"fx","src":"audio/efekti.wav","gain_db":-3},{"id":"muz","src":"audio/muzika.wav","role":"music","gain_db":-14,"duck":{"under":"vo","amount_db":-9,"release":0.8}}]},
 "style":{"grain":.035,"vignette":.26,"paper_edge":None,"background":"#12080A"},"scenes":[z.build() for z in Z]}
json.dump(doc,open("scenario.json","w",encoding="utf-8"),ensure_ascii=False)
# efekti: tup udarac papira i tih otkucaj
sr=24000; o=np.zeros(int(END*sr)+sr); r=np.random.default_rng(1); u=np.arange(int(.32*sr))/sr
hit=(np.sin(2*np.pi*(62*u+16*(1-np.exp(-u*30))/3))*np.exp(-u*15)+.35*np.convolve(r.normal(0,1,len(u)),np.ones(9)/9,"same")*np.exp(-u*45))*.42
c=np.arange(int(.5*sr))/sr; cin=sum(np.sin(2*np.pi*f*c)*a for f,a in((2093,.5),(3322,.3),(4978,.2)))*np.exp(-c*11)*.10; w0=np.arange(int(.4*sr))/sr; sumi=np.convolve(r.normal(0,1,len(w0)),np.ones(5)/5,"same")*np.sin(np.pi*w0/.4)**2*.10
v=np.arange(int(.03*sr))/sr; tik=np.convolve(r.normal(0,1,len(v)),[.25,.5,.25],"same")*np.exp(-v*260)*.16
for k,t,g in FX:
    w={"udar":hit,"cin":cin,"sum":sumi}.get(k,tik)*g; i=int(t*sr); o[i:i+len(w)]+=w
f=wave.open("audio/efekti.wav","wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(o[:int(END*sr)],-1,1)*32000).astype(np.int16).tobytes())
print(round(END,2),"s",len(Z),"scena",sum(len(z.L) for z in Z),"slojeva")
