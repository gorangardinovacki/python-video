"""Pise ti sin, ceo film. python film.py -> scenario.json + audio/efekti.wav.
Stvarnost je hladna i skoro siva (-h), scene citanja su polutople (-t), a puna boja postoji samo u pismima i na kraju."""
from elementi import *
import elementi as el
def ton(n,k):
    o=f"{n}-{k}"
    if not os.path.exists(f"img/{o}.png"):
        sat,tint,br={"h":(.20,(.93,1.0,1.10),1.08),"t":(.62,(1,1,1),1.05)}[k]; a=np.asarray(ImageEnhance.Color(Image.open(f"img/{n}.png").convert("RGB")).enhance(sat)).astype(np.float32); Image.fromarray(np.clip(a*np.array(tint)*br,0,255).astype(np.uint8)).save(f"img/{o}.png",compress_level=3)
    return o
h=lambda n:ton(n,"h"); t=lambda n:ton(n,"t")
if not os.path.exists("img/racun.png"):      # kovacki racun rukopisom preko praznog papira
    im=Image.open("img/papir.png").convert("RGB"); W0,H0=im.size; q=np.asarray(im).astype(np.float32); m=Image.new("L",im.size,0); d=ImageDraw.Draw(m); f=lambda z:ImageFont.truetype("C:/Windows/Fonts/segoescb.ttf",int(z*W0))
    for txt,x,y,z in(("Рачун",.36,.27,.10),("4  потковице",.15,.40,.092),("2  кутије ексера",.13,.485,.080),("1  поправка плуга",.14,.60,.064),("Станоје, ковач",.36,.78,.058)): d.text((x*W0,y*H0),txt,font=f(z),fill=235)
    for y in(.473,.560,.670): d.line([(.14*W0,y*H0),(.86*W0,(y-.004)*H0)],fill=110,width=3)
    m=np.asarray(m.rotate(1.2,Image.BICUBIC).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)[...,None]/255*.9; Image.fromarray(np.clip(q*(1-m)+q*np.array([.20,.16,.20])*m,0,255).astype(np.uint8)).save("img/racun.png")
if not os.path.exists("img/racuni.png"):      # isti rukopis na papirima na stolu
    im=Image.open("img/gomila.png").convert("RGB"); W0,H0=im.size; m=Image.new("L",im.size,0)
    for rows,u,v,rot,z in((("Рачун","4 потковице","2 кутије ексера"),.485,.60,17,.041),(("6 клинова",),.645,.468,-24,.028)):
        F1=ImageFont.truetype("C:/Windows/Fonts/segoescb.ttf",int(z*W0)); L=Image.new("L",(620,420),0); d=ImageDraw.Draw(L); [d.text((310,60+i*int(z*W0*1.7)),x,font=F1,fill=225,anchor="mm") for i,x in enumerate(rows)]; b=L.getbbox(); L=L.crop(b).rotate(rot,Image.BICUBIC,expand=True); m.paste(L,(int(u*W0-L.width/2),int(v*H0-L.height/2)),L)
    q=np.asarray(im).astype(np.float32); m=np.asarray(m.filter(ImageFilter.GaussianBlur(.9))).astype(np.float32)[...,None]/255*.85; Image.fromarray(np.clip(q*(1-m)+q*np.array([.22,.18,.22])*m,0,255).astype(np.uint8)).save("img/racuni.png")
for k in range(12):
    if not os.path.exists(f"img/e/bela{k}.png"):
        im=Image.open(f"img/e/latica{k}.png").convert("RGBA"); g=np.asarray(im.convert("L")).astype(np.float32); g=205+50*(g-g.min())/max(1,np.ptp(g)); Image.fromarray(np.dstack([g,g*.955,g*.95,np.asarray(im)[...,3]]).astype(np.uint8)).save(f"img/e/bela{k}.png")
def sneg(s,n=34): s.prah(n,False,"prah",(.014,.045),.9,(5,10),(-3,5))
def iskre(s,n=26):
    for _ in range(n):
        x=rnd.uniform(-.25,.45); a=rnd.uniform(0,s.len-.5); T0=rnd.uniform(.7,1.5); dx=rnd.uniform(-.7,.7); s.add(src="img/e/sjaj-topli.png",pos=[round(x,3),-1.2],screen_height=round(rnd.uniform(.03,.07),3),z=round(rnd.uniform(0,4),2),enter={"preset":"cut","at":round(a,3)},exit={"preset":"fade","at":round(a+T0*.7,3),"duration":round(T0*.3,3)},keyframes=[{"t":round(a,3),"offset":[0,0],"ease":"linear"},{"t":round(a+T0,3),"offset":[round(dx,3),round(rnd.uniform(.6,1.7),3)],"ease":"outCubic"}])
def cvet(s,at=None):
    """Svet iz pisma se otvori kao svetlost."""
    a=s.a if at is None else at; s.add(src="img/e/sjaj-topli.png",pos=[0,-.2],screen_height=6,z=-1,opacity=.95,enter={"preset":"cut","at":s.t(a)},exit={"preset":"fade","at":s.t(a+.05),"duration":.9})
# ============ 1  udica
s=Q("udica",3.55,t("citanje"),(0,-.1,-9.4),(0,-.42,-7.4)); s.sjaj(.49,.64,1.0,.6); s.prah(10); s.zavesa(.4); s.kaz("LAGAO JE / SVOJU ŽENU, / *DA BI JE SPASAO.",f=.19,g=.27)
s=Q("zima",6.95,h("selo-b"),(.1,0,-10),(-.06,-.2,-8.7)); s.sjaj(.22,.69,.8,.5,hz=.8); sneg(s,46); s.zavesa(.3); s.kaz("ZIMA, / *1917.",f=.22,g=.50); FX.append(("vetar",3.4,3.6))
s=Q("porodica",10.75,t("porodica"),(0,-.05,-9.8),(.04,-.4,-7.9)); s.sjaj(.35,.655,.8); s.prah(10); s.zavesa(.4); s.kaz("KOVAČ STANOJE I RUŽA / IMAJU SAMO / *JEDNOG SINA.",f=.17,g=.32)
s=Q("odlazak",12.65,h("odlazak"),(-.06,0,-10),(.10,-.28,-8.4)); sneg(s); s.zavesa(.3); s.kaz("MILAN / *JE U RATU.",f=.22,g=.34)
s=Q("stolica",15.2,h("stolica"),(.06,-.05,-9.7),(-.14,-.42,-7.7),tr=.8); s.sjaj(.526,.62,.7,.5,out=14.4); s.prah(10); s.zavesa(.3); s.kaz("MESECIMA OD NJEGA / *NEMA GLASA.",f=.19,g=.29,tiho=True)
# ============ 2  Ruza
s=Q("krevet",18.5,h("krevet-b"),(-.05,0,-9.9),(.08,-.4,-8.0)); s.sjaj(.367,.47,.5); s.zavesa(.3); s.kaz("RUŽA VIŠE / *NE JEDE.",f=.21,g=.38,tiho=True); s.kaz("*NE USTAJE.",g=.32,tiho=True)
s=Q("pita",21.35,h("pita"),(0,-.1,-9.7),(.02,-.30,-8.3),tr=.5); s.sjaj(.10,.54,.6); s.zavesa(.3); s.kaz("SAMO PITA:",f=.20,tiho=True); s.kaz("*„IMA LI ŠTA?“",g=.32,tiho=True)
# ============ 3  kapa
s=Q("neznanac",23.95,h("neznanac2"),(0,0,-10),(.0,-.32,-8.0),tr=.7); sneg(s,46); s.zavesa(.3); s.kaz("JEDNOG JUTRA, / *NEZNANAC NA PUTU",f=.20,g=.27,tiho=True,end=23.7); FX.append(("vetar",21.2,4.6))
s=Q("kapa",26.0,h("kapa-ruke"),(0,-.05,-9.8),(0,-.45,-7.9),tr=.5); sneg(s,24); s.zavesa(.4); s.kaz("ĆUTKE MU PRUŽA / *MILANOVU KAPU.",f=.19,g=.28,tiho=True); FX.append(("zvono",24.7,.6))
s=Q("nakovanj",28.65,h("nakovanj"),(-.05,-.05,-9.7),(.0,-.12,-7.9),tr=.7); s.sjaj(.90,.65,1.2,.6,hz=.6); s.sjaj(.405,.555,.4); s.zavesa(.3); s.kaz("STANOJE JE SAKRIJE / *IZA NAKOVNJA.",f=.18,g=.29,tiho=True)
s=Q("vrata",30.15,h("vrata"),(0,0,-10),(0,-.15,-8.8),tr=.5); sneg(s,16); s.zavesa(.5); s.kaz("I UĐE / *U KUĆU.",f=.22,g=.36,tiho=True)
s=Q("pita2",31.65,h("pita"),(.02,-.35,-8.2),(.02,-.42,-7.5),tr=.35); s.sjaj(.10,.54,.6); s.zavesa(.4); s.kaz("*„IMA LI ŠTA?“",g=.32,tiho=True)
s=Q("cuti",33.45,h("cuti"),(0,-.05,-9.8),(-.03,-.22,-8.6),tr=.4); s.zavesa(.4); s.kaz("ON DUGO / *ĆUTI.",f=.22,g=.44,tiho=True)
s=Q("dzep",36.4,h("dzep"),(0,-.05,-9.8),(.06,-.30,-8.2),tr=.5); s.sjaj(.68,.62,1.2,.35,hz=.3,at=35.0); s.zavesa(.2); s.kaz("PA IZ DŽEPA IZVADI / *PRESAVIJEN PAPIR.",f=.18,g=.26,tiho=True)
# ============ 4  prva laz: boja se vraca
s=Q("prva",38.85,h("cita-lice"),(0,-.1,-9.8),(.04,-.36,-8.3),tr=.5); s.pun("cita-lice",37.3,1.3); s.sjaj(.925,.82,1.0,.6,at=37.3); s.zavesa(.4); s.kaz("„IMA.",f=.30,tiho=True); s.kaz("*PISAO JE.“",g=.42,tiho=True)
s=Q("jede",41.8,"osmeh",(0,-.1,-9.7),(0,-.3,-8.5),tr=.7); s.sjaj(.13,.535,.6); s.pun("jede",40.05,.7); s.sjaj(.51,.65,.9,at=40.2); s.zavesa(.4); s.kaz("TE VEČERI, RUŽA JE / *PRVI PUT JELA.",f=.19,g=.29,tiho=True)
s=Q("morala",44.7,t("cita-lice"),(.03,-.05,-9.6),(-.02,-.12,-8.7),tr=.6); s.sjaj(.925,.82,1.0,.6); s.zavesa(.6); s.kaz("ZATO SU PISMA / *MORALA DA STIŽU.",f=.21,g=.30)
s=Q("kuje",46.4,t("kuje"),(0,0,-10),(-.03,-.10,-8.7),tr=.4); s.pun(t("kuje-b"),45.6,.25); s.sjaj(.45,.90,1.6,.5,hz=.9); iskre(s,34); s.zavesa(.3); s.kaz("DANJU JE / *KOVAO.",f=.22,g=.46); FX+=[("cekic",45.0,1),("cekic",45.72,1)]
s=Q("noc",48.85,t("noc"),(0,-.05,-9.8),(-.04,-.40,-7.9),tr=.7); s.sjaj(.34,.775,.9); s.prah(14); s.zavesa(.3); s.kaz("NOĆU JE IZMIŠLJAO / *SINA.",f=.19,g=.50,tiho=True)
# ============ 5  svet iz pisama
s=Q("more",50.4,"s-more",(-.05,.10,-9.8),(.05,.16,-8.7),tr=.35); cvet(s); s.prah(18,c="sjaj-topli",size=(.03,.08)); s.kaz("#DA JE VIDEO MORE.",g=.24); FX.append(("more",48.7,2.6))
s=Q("pomorandza",52.45,"s-pomorandza",(.03,.1,-9.4),(-.02,.42,-7.3),tr=.4); s.prah(18,c="sjaj-topli",size=(.03,.08)); s.kaz("#DA JE PROBAO / #POMORANDŽU.",g=.24,top=-.52)
s=Q("pogaca",54.95,"s-pogaca",(0,.12,-9.8),(.02,.10,-8.9),tr=.5); s.prah(10,c="sjaj-topli",size=(.03,.08)); 
for k in range(12): s.prah(1,False,f"bela{k}",(.05,.09),.95,(5,8),(-3,4))
s.kaz("#DA SANJA / #MAJČINU POGAČU.",g=.22,top=1.36)
s=Q("tajna",59.3,"tajna",(0,0,-9.8),(.02,-.06,-8.8),tr=.7); s.sjaj(.113,.845,1.0); s.prah(10); s.zavesa(.3); s.kaz("„STIŽU / *TAJNO“,",f=.22,g=.42,tiho=True); s.kaz("GOVORIO JE.",f=.20,tiho=True); s.kaz("„NIKOME / *NI REČI.“",f=.22,g=.34,tiho=True)
s=Q("slusa",62.95,"slusa",(.05,-.05,-9.8),(-.08,-.35,-8.0)); s.sjaj(.053,.805,.9); s.pun("s-dom",61.35,.6); s.pun("slusa",62.35,.5); s.prah(12); s.zavesa(.35); s.kaz("RUŽA NIJE UMELA / *DA ČITA.",f=.19,g=.36,tiho=True); s.kaz("#SAMO JE SLUŠALA.",g=.24,top=1.40,tiho=True)
s=Q("kutija",65.5,"kutija",(-.04,0,-9.9),(.06,-.35,-8.2)); s.sjaj(.14,.40,.9); s.prah(10); s.kaz("I SVAKO PISMO ČUVALA / *U KUTIJI.",f=.17,g=.36,tiho=True)
# ============ 6  povratak
s=Q("vojnici",69.45,t("vojnici"),(-.06,0,-10),(.05,-.35,-8.1),tr=.6); s.prah(20); s.zavesa(.3); s.kaz("ONDA SE RAT / *ZAVRŠIO.",f=.21,g=.38); s.kaz("VOJNICI SU SE / *VRAĆALI.",f=.21,g=.38)
s=Q("trci",72.05,t("trci"),(0,0,-10),(0,-.40,-7.6),tr=.4); s.pun(t("trci-b"),70.9,.5); s.prah(16); s.zavesa(.3); s.kaz("CELO SELO / JE ISTRČALO / *NA PUT.",f=.20,g=.38)
s=Q("prozor",73.8,h("prozor"),(.0,0,-10),(.10,-.22,-8.7),tr=.35,ease="linear"); s.sjaj(.205,.695,.4); s.zavesa(.3); s.kaz("SAMO RUŽA / *NIJE.",f=.22,g=.48,tiho=True)
# ============ 7  istina
s=Q("kapa-sto",77.2,h("kapa-sto"),(0,-.05,-9.8),(.02,-.42,-7.9),tr=.8); s.sjaj(.15,.67,.9); s.zavesa(.3); s.kaz("TE NOĆI, STANOJE JE / SPUSTIO KAPU / *NA STO.",f=.18,g=.36,tiho=True)
s=Q("priznaje",81.6,h("priznaje"),(0,-.05,-9.8),(-.02,-.28,-8.2),tr=.6); s.sjaj(.106,.71,1.0); s.zavesa(.3); s.kaz("„NEMA GA, RUŽO. / *ODAVNO GA NEMA.",f=.22,g=.29,tiho=True); s.kaz("JA SAM...“",f=.26,tiho=True)
s=Q("zna",83.4,h("zna"),(0,-.15,-9.2),(0,-.28,-8.3),tr=.4); s.sjaj(.124,.835,1.0); s.zavesa(.3); s.kaz("*„ZNAM.“",g=.46,tiho=True)
s=Q("donela",84.75,h("gomila"),(0,.02,-10),(0,-.05,-9.2),tr=.5); s.sjaj(.84,.40,1.0); s.kaz("DONELA JE / *KUTIJU.",f=.20,g=.40,tiho=True)
s=Q("uci",89.55,h("uci"),(0,-.05,-9.8),(-.05,-.42,-7.8),tr=.6); s.pun("uci",85.8,2.2); s.sjaj(.90,.785,1.1); s.prah(12); s.zavesa(.3); s.kaz("„NAUČILA SAM / *DA ČITAM.",f=.20,g=.38,tiho=True); s.kaz("HTELA SAM SAMA / *DA MU ODGOVORIM.“",f=.19,g=.25,tiho=True)
s=Q("otvara",91.65,t("otvara"),(0,0,-10),(-.02,-.25,-8.6),tr=.6); s.sjaj(.09,.39,.9); s.kaz("OTVORILA JE / *PRVO PISMO.",f=.20,g=.33,tiho=True); FX.append(("papir",90.9,1))
s=Q("racun",95.35,"racun",(0,.05,-9.9),(0,-.12,-8.2),tr=.35); s.sjaj(.06,.05,1.2); s.zavesa(.75); s.kaz("#„ČETIRI POTKOVICE.",g=.24); s.kaz("#DVE KUTIJE EKSERA.“",g=.24)
s=Q("racuni",98.5,t("racuni"),(.05,-.02,-9.9),(-.05,-.30,-8.0),tr=.6); s.sjaj(.84,.40,1.0); s.zavesa(.3); s.kaz("BILI SU TO NJEGOVI / *KOVAČKI RAČUNI.",f=.18,g=.27,tiho=True)
s=Q("place",101.25,t("place"),(0,-.05,-9.7),(0,-.18,-8.5),tr=.5); s.sjaj(.10,.735,1.0); s.zavesa(.3); s.kaz("„PA ŠTO SI ME PUŠTALA / *DA ČITAM?“",f=.17,g=.33,tiho=True)
s=Q("odgovor",106.4,t("odgovor"),(0,-.1,-9.6),(.0,-.52,-7.0),tr=.6,ease="linear"); s.pun("odgovor",101.6,2.4); s.sjaj(.26,.87,1.1); s.zavesa(.4); s.kaz("„ZATO ŠTO SI SAMO TADA / *PRIČAO O NJEMU.“",f=.165,g=.27,tiho=True,end=104.4)
# ============ 8  kraj
s=Q("ruke",108.55,t("ruke"),(0,-.05,-9.8),(0,-.35,-8.2),tr=.9); s.sjaj(.145,.38,1.0); s.zavesa(.3); s.kaz("DUGO SU / *ĆUTALI.",f=.21,g=.42,tiho=True)
s=Q("pruza",110.6,"pruza2",(0,-.1,-9.6),(-.02,-.45,-7.8),tr=.6); s.sjaj(.456,.73,.9); s.zavesa(.3); s.kaz("A ONDA MU JE / *PRUŽILA PAPIR.",f=.20,g=.29,tiho=True)
s=Q("citaj",113.7,"osmeh",(.02,-.1,-9.7),(0,-.35,-8.1),tr=.6); s.sjaj(.13,.535,.6); s.zavesa(.4); s.kaz("„ČITAJ, / *STANOJE.",f=.24,g=.36,tiho=True); s.kaz("*ŠTA NAM PIŠE?“",g=.30,tiho=True)
s=Q("kraj1",117.25,h("kraj"),(0,-.05,-9.8),(.0,-.32,-8.5),tr=.7); s.pun("kraj",115.0,2.2); s.sjaj(.605,.68,1.0); s.sjaj(.80,.41,.6); s.prah(12); s.zavesa(.3); s.kaz("LAGAO JE SVOJU ŽENU, / *DA BI JE SPASAO.",f=.18,g=.27,tiho=True)
s=Q("kraj2",END,"kraj-b",(-.04,-.05,-9.8),(.10,-.50,-7.9),tr=.9); s.sjaj(.33,.71,1.0); s.sjaj(.80,.385,.6); s.sjaj(.64,.87,1.5,.13,hz=.25); s.prah(26,c="sjaj-topli",size=(.02,.05)); s.zavesa(.3); s.kaz("A ONA JE ĆUTALA, / *DA BI SPASLA NJEGA.",f=.20,g=.25,tiho=True)
assert P[0]==len(TX),(P,TX[P[0]:P[0]+5])
doc={"version":"1.0","output":{"width":1080,"height":1920,"fps":30,"path":"out/pise-ti-sin-sirovo.mp4"},"audio":{"tracks":[{"id":"vo","src":"audio/naracija.wav","role":"voiceover"},{"id":"fx","src":"audio/efekti.wav","gain_db":-6},{"id":"muz","src":"audio/muzika.wav","role":"music","gain_db":-15,"duck":{"under":"vo","amount_db":-9,"release":.8}}]},
 "style":{"grain":.03,"vignette":.2,"paper_edge":None,"background":"#060504"},"scenes":[z.build() for z in Z]}
json.dump(doc,open("scenario.json","w",encoding="utf-8"),ensure_ascii=False)
# --- efekti: tihi, sinteticki
sr=24000; o=np.zeros(int((END+3)*sr)); r=np.random.default_rng(1)
def sum_(d,lo,hi):
    n=int(d*sr); X=np.fft.rfft(r.normal(0,1,n)); q=np.fft.rfftfreq(n,1/sr); X*=np.exp(-((np.log(np.maximum(q,1))-np.log((lo*hi)**.5))/np.log((hi/lo)**.5))**2); y=np.fft.irfft(X,n); return y/np.abs(y).max()
def fx(k,t,g):
    if k in("more","vetar"): d=g; u=np.arange(int(d*sr))/sr; y=sum_(d,*((150,900) if k=="more" else (250,700)))*(.6+.4*np.sin(2*np.pi*u/3.1))*np.minimum(1,np.minimum(u/.7,(d-u)/.7))*.13
    elif k=="zvono": u=np.arange(int(4*sr))/sr; y=sum(np.sin(2*np.pi*q*u)*a*np.exp(-u*c) for q,a,c in((220,.5,1),(441,.3,1.4),(587,.2,2)))*.15*g*np.minimum(1,u/.01)
    elif k=="cekic": u=np.arange(int(1.1*sr))/sr; y=sum(np.sin(2*np.pi*q*u)*a*np.exp(-u*c) for q,a,c in((1240,.4,7),(2310,.3,9),(3720,.2,12),(130,.6,22)))*.17*np.minimum(1,u/.002)
    elif k=="papir": u=np.arange(int(.7*sr))/sr; y=sum_(.7,1800,6000)*np.abs(np.sin(2*np.pi*u*3.1))**2*np.sin(np.pi*u/.7)*.07
    else: u=np.arange(int(.9*sr))/sr; y=np.sin(2*np.pi*52*u)*np.exp(-u*6)*.4
    i=int(t*sr); y=y[:len(o)-i]; o[i:i+len(y)]+=y
for q in FX: fx(*q)
f=wave.open("audio/efekti.wav","wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(o[:int(END*sr)],-1,1)*32000).astype(np.int16).tobytes())
print(END,"s",len(Z),"scena",sum(len(z.L) for z in Z),"slojeva",[i for i in range(len(T)-1) if T[i+1]<T[i]])
