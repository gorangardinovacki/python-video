"""Paradoks lazljivca, ceo film u stilu Dostupno. python film.py -> scenario.json + audio/efekti.wav"""
from dostupno import *
import dostupno as D
PAUZA=1.3; END=107.2+PAUZA; D.USPORI=(64.85,65.2,PAUZA)   # tisina posle "umro"
i=TX.index("Hiljadu"); T[i:i+4]=[76.77,77.15,77.55,77.95]; popravi()
def pocetak(rec_,k=0): return [T[i] for i,x in enumerate(TX) if nn(x)==nn(rec_)][k]
# pozadina: nasa zelena mreza, stalno blago pluta
El({"src":R+"docs/slike-dostupno/mreza-zelena-2-blaze-linije.jpg","screen_height":round(2*HY*1.045,4),"shadow":False},(0,0),0,END+1,lambda t:(.016*math.sin(2*math.pi*t/4.7)+.006*math.sin(2*math.pi*t/2.9+1),.015*math.sin(2*math.pi*t/5.9+2)+.006*math.sin(2*math.pi*t/3.3),1,0,1),0)
def noc(a,b,op=.42): El({"color":"#04100B","screen_width":2.4,"screen_height":3.8,"shadow":False},(0,0),a,b,lambda t:(0,0,1,0,op*cl((t-a)/1.2)*(1-cl((t-b+1)/1))),1)
def papir(txt,x,y,w,at,out,par,f,c="#17131A",cps=20): kucaj(txt,x-wid(txt)*f/2,y,f,at,out,c,cps,par=par,sh=False)

# ===== 1 udica
o=Ob("covek-traka",2.95,0,.50,0,3.75,"stoji","dole",zum=.022)
x,y=o.uv(.5,.262); krug(x,y,.40,.24,.55,1.42,3.3,o)
kaz("OVOM ČOVEKU SU / ^ZALEPILI USTA",g=.33); kaz("ZBOG JEDNE / #REČENICE.",f=.24,g=.33)
# ===== 2 cetiri reci na papiru
o=Ob("ruka-papir",2.36,0,.46,3.25,9.55,"dole","levo",dout=1.1); y0=o.uv(.5,0)[1]
kaz("IMA SAMO / #ČETIRI REČI:",f=.24,g=.36,out=7.3)
a=take("Ova"); b_=take("izjava"); c_=take("je"); d_=take("lažna.")
for red,ts,yy in (("„OVA IZJAVA",(a,b_),y0-.46),("JE LAŽNA.“",(c_,d_),y0-.86)):
    f=.31; X=-wid(red)*f/2; w1,w2=red.split(); kucaj(w1,X,yy,f,ts[0],9.6,"#17131A",20,par=o,sh=False); kucaj(w2,X+f*wid(w1+" "),yy,f,ts[1],9.6,"#17131A",20,par=o,sh=False)
kaz("DELUJE / ^BEZAZLENO.",f=.24,g=.36)
# ===== 3 da li je istina
o=Ob("zena-misli",2.75,0,.42,8.45,12.35,"desno","dole",din=1.1)
kaz("ALI PROBAJ / DA ODGOVORIŠ:",f=.25,out=10.1); kaz("DA LI JE TO / =ISTINA?",f=.24,g=.46)
# ===== 4 i 5 vaga
o=Ob("vaga",1.70,0,.02,11.85,24.45,"dole","levo",dout=1.1,zum=.003); L=o.uv(.18,.57); N=o.uv(.82,.57)
z1=pocetak("jeste"); disk("ISTINA",.28,"#F4F1F3",CRV,*L,z1,24.5,o)
kaz("RECIMO / ^DA JESTE.",f=.24,g=.40); kaz("ONDA JE TAČNO / ^ONO ŠTO KAŽE.",f=.24,g=.32); kaz("A KAŽE DA JE / #LAŽNA.",f=.24,g=.40); kaz("ZNAČI, / =NIJE ISTINA.",f=.24,g=.36)
iks(*L,.22,pocetak("nije")+.15,24.5,o)
z2=[T[i] for i,x in enumerate(TX) if nn(x)=="lažna"][2]; disk("LAŽ",.28,"#F4F1F3",CRV,*N,z2,24.5,o,f=.21)
kaz("DOBRO. RECIMO / ^DA JE LAŽNA.",f=.24,g=.36); kaz("ALI ONA BAŠ TO / ^I TVRDI.",f=.24,g=.40); kaz("ZNAČI, / =ISTINA JE.",f=.24,g=.40)
iks(*N,.22,23.35,24.5,o)
# ===== 6 u krug
rt=lambda t:-(28*(t-23.4)+16*max(0,t-23.4)**2*.5)
o=Ob("uroboros",1.92,0,.38,23.35,29.05,"desno","dole",din=1.1,rot=rt,zum=0)
kaz("AKO JE ISTINA, / ^LAŽ JE.",f=.25,g=.42); kaz("AKO JE LAŽ, / ^ISTINA JE.",f=.25,g=.42)
R1=[(24.8,"ISTINA"),(25.36,"LAŽ"),(26.64,"LAŽ"),(27.3,"ISTINA")]
for k,(t,w) in enumerate(R1):
    e=R1[k+1][0] if k<3 else 28.1; sp,pos=tsl(w,-wid(w)*.15*(1 if w=="ISTINA" else 1.35),o.y-.11,.30*(1 if w=="ISTINA" else 1.35),"#FFFDFF"); El(sp,pos,t,e,lambda t,t0=t:(0,0,.8+.2*oc(cl((t-t0)/.2)),0,1),6)
t=28.1; k=0
while t<28.62:
    w=("LAŽ","ISTINA")[k%2]; q=.30 if w=="ISTINA" else .405; sp,pos=tsl(w,-wid(w)*q/2,o.y-.11,q,"#FFFDFF"); El(sp,pos,t,min(28.62,t+.1334),None,6); t+=.1334; k+=1
o=Ob("hrcak",2.05,0,.34,28.35,31.75,"dole","dole",zum=.02,ext=lambda t:(.006*math.sin(t*31),.010*abs(math.sin(t*19))))
kaz("I TAKO / ^U KRUG,",f=.24,g=.44); kaz("=BEZ KRAJA.",g=.42,top=1.32)
# ===== 7 ime paradoksa
o=Ob("usta",1.22,0,.02,31.05,33.95,"dole","dole",zum=.03,lv=5)
kaz("OVO SE ZOVE / ^PARADOKS / =LAŽLJIVCA.",f=.21,g=.42,out=33.4)
o=Ob("hram",1.38,0,-.44,33.25,38.35,"dole","levo",dout=1.1,zum=.02,ext=None)
kaz("STAR JE VIŠE OD",f=.25,top=1.38,out=36.0); a=take("dve"); take("hiljade"); take("godina."); traka(.80,.52,a+.45,36.0); brojac(0,2000,0,.665,.44,a,1.0,36.0); rec("GODINA",-wid("GODINA")*.13,.29,.26,T[P[0]-1]-.06,36.0)
kaz("A NAJGORE JE / PROŠAO / #JEDAN PESNIK.",f=.24,g=.34)
# ===== 8 Filit
o=Ob("filit-stoji",4.7,.46,.50,37.25,42.05,"desno","dole",din=1.1,zum=.012)
kaz("ZVAO SE / #FILIT,",f=.24,g=.50,out=39.3); kaz("SA GRČKOG OSTRVA / ^KOSA.",f=.23,g=.46)
# ===== 9 ucitelj, retke reci
o=Ob("faraon",2.15,0,.38,41.4,44.75,"dole","levo",dout=1.1,zum=.015)
kaz("BIO JE UČITELJ / BUDUĆEG / #EGIPATSKOG KRALJA.",f=.24,g=.30)
o=Ob("svici",1.36,0,-.62,43.65,48.25,"desno","dole",din=1.1,zum=.012)
kaz("SKUPLJAO JE / ^RETKE REČI",f=.24,g=.38); kaz("I PAZIO DA SVAKA BUDE / #NA SVOM MESTU.",f=.2,g=.33)
G=["ΛΟΓΟΣ","ΜΥΘΟΣ","ΨΥΧΗ","ΝΥΞ","ΣΟΦΙΑ","ΑΙΩΝ"]; sm=pocetak("mestu")-.35
for k,w in enumerate(G):
    f=.155; W0=wid(w)*f+.11; p=kes("pap2|"+w)+".png"
    if not os.path.exists(p): im=Image.new("RGBA",(int(W0*SS),int(.24*SS)),"#F2EFEA"); ImageDraw.Draw(im).text((im.width/2,im.height/2+CAP*f*SS/2),w,font=ImageFont.truetype(F,round(f*SS)),fill="#17131A",anchor="ms"); im.save(p)
    gx,gy=(-.62,0,.62)[k%3],(.33,.03)[k//3]; r0=rnd.uniform(-22,22); X0,Y0=gx*.7+rnd.uniform(-.25,.25),gy-rnd.uniform(-.02,.2); a0=44.62+k*.1; f1,f2=rnd.uniform(0,6),rnd.uniform(0,6)
    def m(t,gx=gx,gy=gy,r0=r0,X0=X0,Y0=Y0,a0=a0,f1=f1,f2=f2):
        q=oc(cl((t-a0)/.8)); g=(lambda p:p*p*(3-2*p))(cl((t-sm)/.45)); lx,ly=X0+.03*math.sin(t*1.7+f1),Y0+.03*math.sin(t*1.4+f2); return (lx+(gx-lx)*g-gx,(-.9+(ly+.9)*q)+(gy-ly)*g-gy,.4+.6*q,(r0+3*math.sin(t+f1))*(1-g),min(1,q*3)*izb(t,48.0,.3))
    El({"src":p,"screen_height":.24,"shadow":SHO},(gx,gy),a0,48.0,m,5.5)
FX.append(("tup",sm+.4,.7))
# ===== 10 recenica pod lupom
o=Ob("lupa",3.25,-.10,.24,47.7,52.55,"dole","dole",zum=.012); x,y=o.uv(.605,.158); r=.365*o.w
p=kes("staklo3")+".png"
if not os.path.exists(p): im=Image.new("RGBA",(1200,1200),(0,0,0,0)); ImageDraw.Draw(im).ellipse((6,6,1194,1194),fill="#F2EFEA"); im.resize((600,600),Image.LANCZOS).save(p)
o.dete({"src":p,"screen_height":round(2*r*1.0,4),"shadow":False},(x,y),47.7,52.6,None,4.9)
for w,dy,f,t in (("OVA IZJAVA",.04,.15,48.9),("JE LAŽNA.",-.14,.165,49.35)): kucaj(w,x-wid(w)*f/2,y+dy,f,t,52.6,"#17131A",20,4.95,o,False)
kaz("A ONDA JE NAIŠAO / NA REČENICU",f=.23,out=49.4); kaz("KOJA NE MOŽE DA BUDE / ^NI ISTINA / =NI LAŽ.",f=.2,g=.36)
# ===== 11 besane noci
noc(52.1,74.2)
o=Ob("mesec",.62,-.42,.52,52.3,65.0,"fade","fade",din=1.5,dout=.8,zum=0,lv=3,sh=False,ext=lambda t:(.075*(t-52.3),.05*math.sin((t-52.3)/12.7*math.pi)-.02))
o=Ob("sto",1.62,0,-.22,52.0,56.6,"dole","levo",dout=1.0,zum=.012)
kaz("PRIČA SE DA JE NOĆIMA / ^SEDEO BUDAN",f=.21,g=.36,out=54.15); kaz("I TRAŽIO / #GREŠKU.",f=.25,g=.40)
o=Ob("sova",2.5,.0,.12,55.6,57.95,"desno","levo",din=1.0,dout=.95,zum=.02)
kaz("PRESTAO JE / ^DA SPAVA.",f=.25,g=.42)
o=Ob("tanjir",1.45,0,-.10,57.0,58.75,"desno","dole",din=.95,dout=.5,zum=.02)
kaz("PRESTAO JE / ^DA JEDE.",f=.25,g=.42)
# ===== 12 olovo i vetar
v0=pocetak("vetar")-.45
nagib=lambda t:-(5.5*oc(cl((t-v0)/.8))+1.0*math.sin(t*7)*cl((t-v0)/.5))*(1 if t>v0 else 0)
o=Ob("filit-stoji",2.22,.14,.46,58.3,64.3,"dole","dole",zum=.006,rot=nagib)
kaz("BIO JE TOLIKO / ^MRŠAV",f=.24,g=.44,out=59.75); kaz("DA JE, KAŽU, NOSIO / #OLOVO NA NOGAMA,",f=.22,g=.33); kaz("DA GA VETAR / ^NE ODUVA.",f=.25,g=.42)
ol=pocetak("olovo")
for (u,v),t in (((.12,.945),ol),((.68,.935),ol+.35)): x,y=o.uv(u,v); krug(x,y,.17,.15,.4,t,v0+.1,o)
p=kes("vetar")+".png"
if not os.path.exists(p): a=np.zeros((12,900,4),np.uint8); a[...,:3]=235; a[...,3]=(np.sin(np.linspace(0,np.pi,900))**2*np.sin(np.linspace(0,np.pi,12))[:,None]*150); Image.fromarray(a).save(p)
for k in range(16):
    yy=rnd.uniform(-1.5,.5); t0=v0+rnd.uniform(-.1,1.0); d=rnd.uniform(.5,.8); h=rnd.uniform(.008,.016); El({"src":p,"screen_width":round(rnd.uniform(.8,1.5),3),"shadow":False},(0,yy),t0,t0+d,lambda t,t0=t0,d=d:(-2.1+4.2*(t-t0)/d,.02*math.sin(t*5),1,0,1),rnd.choice([4,6]))
FX.append(("vetar",v0-.1,1.8))
# ===== 13 lampa se gasi
im=Image.open("img/c/lampa.png"); w,h=im.size; bx=(int(.84*w),0,int(.965*w),int(.435*h)); pl=im.crop(bx); pl.save("img/g/plamen.png"); a=np.array(im); a[bx[1]:bx[3],bx[0]:bx[2],3]=0; Image.fromarray(a).save("img/g/lampa0.png")
gs=pocetak("umro")+.25
o=Ob("lampa0",.86,-.02,-.30,63.55,65.75,"dole","dole",dout=.5,zum=.02,fajl="img/g/lampa0.png"); x,y=o.uv(.9025,.2175); ph=.435*.86
o.dete({"src":"img/g/plamen.png","screen_height":round(ph,4),"shadow":False},(x,y),63.55,gs+.4,lambda t:(0,-ph/2*(1-(k:=(1+.05*math.sin(t*23)+.03*math.sin(t*37))*(1-ic(cl((t-gs)/.35))))),max(.02,k),0,1))
FX.append(("gasi",gs,1)); dim=kes("dim")+".png"
if not os.path.exists(dim): yy,xx=np.mgrid[-1:1:200j,-1:1:200j]; a=np.zeros((200,200,4),np.uint8); a[...,:3]=205; a[...,3]=np.clip(1-np.hypot(xx,yy),0,1)**2*120; Image.fromarray(a).save(dim)
for k in range(9): t0=gs+.2+k*.035; o.dete({"src":dim,"screen_height":.24,"shadow":False},(x,y),t0,t0+1.1,lambda t,t0=t0,k=k:(.07*math.sin((t-t0)*5+k*.9)*(1+(t-t0)*2)*.6,.75*(t-t0)-ph*.42,.40+2.2*(t-t0),0,.75*(1-cl((t-t0)/1.1))),4)
kaz("I NA KRAJU / ^JE UMRO.",f=.26,g=.46)
# ===== 14 nadgrobni kamen
o=Ob("stela",3.02,0,.78,65.2,73.55,"dole","dole",din=1.3,dout=.6,zum=.004)
kaz("NA GROBU MU JE, KAŽU, / ^PISALO:",f=.2,g=.32)
yk=-.22
for red,f in (("„STRANČE,",.22),("JA SAM FILIT.",.22),("UBIO ME JE",.22),("LAŽLJIVAC.",.27),("I BESANE NOĆI.“",.185)):
    X=-wid(red)*f/2; pos=0
    for w in red.split():
        t=take(w); xx=X+f*(PF.getlength(red[:pos+len(w)])-PF.getlength(w))/M; m=lambda t_,t=t:(0,0,1,0,cl((t_-t)/.35))
        for cc,dx,dy,ll in (("#F6F3EE",.004,-.006,5.2),("#2A2628",0,0,5.3)): sp,ps=tsl(w,xx+dx,yk+dy,f,CRV if cc!="#F6F3EE" and red.startswith("LAŽ") else cc,False); o.dete(sp,ps,t,73.6,m,ll)
        FX.append(("tup",t+.03,.35)); pos+=len(w)+1
    yk-=.275 if not red.startswith('UBIO') else .30
# ===== 15 legenda?
o=Ob("covek-ledja",2.45,.05,.36,73.1,77.0,"dole","dole",zum=.012)
kaz("MOŽDA JE TO SAMO / ^LEGENDA.",f=.23,g=.44); kaz("ALI ZAGONETKA / =NIJE.",f=.25,g=.50,out=76.7)
# ===== 16 Gedel
o=Ob("knjige",2.1,0,.02,76.45,81.05,"dole","levo",dout=1.1,zum=.012)
a=take("Hiljadu"); [take(w) for w in ("devetsto","trideset","prve,")]; traka(1.02,.60,a+.35,80.5); brojac(1800,1931,0,.855,.50,a,1.45,80.5,fmt=str)
a=take("matematičar"); b_=take("Kurt"); c_=take("Gedel"); rec("MATEMATIČAR",-wid("MATEMATIČAR")*.12,.45,.24,a,80.5); plocica("KURT GEDEL",.32,3.5,0,.16,b_,80.5,.35,lv=8)
o=Ob("tabla",1.20,0,.36,79.95,84.55,"desno","dole",din=1.1,zum=.004); 
kaz("UZEO JE SLIČNU / ^REČENICU:",f=.24,g=.40,out=84.2,od=80.55)
Y=[o.uv(.5,.40)[1],o.uv(.5,.70)[1]]; kr=[]
for red,f,yy in (("„OVO SE NE MOŽE",.205,Y[0]),("DOKAZATI.“",.27,Y[1])):
    X=-wid(red)*f/2; pos=0
    for w in red.split():
        t=take(w); xx=X+f*(PF.getlength(red[:pos+len(w)])-PF.getlength(w))/M; kucaj(w,xx,yy,f,t,84.6,"#ECEAE6",24,None,o,False); kr+=[(t,xx,yy),(t+len(w)/24,xx+wid(w)*f,yy)]; pos+=len(w)+1
kt,kx,ky=zip(*kr)
hk=1.05; wk=hk*1411/1017
def mk(t):
    u=oc(cl((t-81.3)/.8)); r_=ic(cl((t-84.0)/.55)); return float(np.interp(t,kt,kx))+wk/2+.02,float(np.interp(t,kt,ky))+.07-hk/2+.17*hk+.018*math.sin(t*26)*(82.3<t<83.8)-1.9*(1-u)-1.9*r_,1,0,1
El({"src":"img/c/kreda.png","screen_height":hk,"shadow":SHO},(0,0),81.3,84.55,mk,5); FX.append(("pero",82.35,1.4))
o=Ob("masina",1.72,.03,-.02,84.0,89.65,"dole","dole",zum=.012,ext=lambda t:(.004*math.sin(t*40),.004*math.sin(t*33)))
kaz("I POKAZAO DA U / MATEMATICI POSTOJE / #ISTINE",f=.23,g=.46); kaz("KOJE NJENA PRAVILA / ^NIKADA NEĆE / =DOKAZATI.",f=.22,g=.36)
# ===== 17 Pinokio
o=Ob("prst-levo",.86,.28,.30,89.2,90.95,"desno","dole",din=.6,dout=.45,zum=.02)
kaz("^A SAD TI.",g=.56,top=1.25)
o=Ob("pinokio",2.6,-.42,.46,90.35,97.75,"dole","dole",din=.95,zum=.008); nx,ny=o.uv(.872,.3975)
src=Image.open("img/c/nos.png").convert("RGBA"); TH=.062; LM=.95; n=60; pw=int(LM*SS); full=src.resize((int(LM*SS),int(TH*SS)),Image.LANCZOS)
a=np.array(full).astype(float); zub=np.sin(np.linspace(0,np.pi,a.shape[0]))[:,None]; a[...,:3]=np.clip((a[...,:3].mean()*.55+a[...,:3]*.45)*(.62+.5*np.linspace(1,.15,a.shape[0])[:,None,None]),0,255)
def nos(k):
    p=f"img/g/nos-{k}.png"
    if not os.path.exists(p):
        w=max(int(TH*SS),int(k/n*pw)); m=Image.new("L",(w*3,a.shape[0]*3),0); ImageDraw.Draw(m).rounded_rectangle((-90,0,w*3-1,a.shape[0]*3-1),a.shape[0]*1.5,fill=255); q=a[:,-w:].copy(); im=Image.fromarray(q.astype(np.uint8)); im.putalpha(m.resize((w,a.shape[0]),Image.LANCZOS)); im.save(p)
    return p,vel(p)[0]/SS
g1=pocetak("raste")-.05; g2=pocetak("raste",1)-.1; sm_=lambda p:p*p*(3-2*p)
def duz(t):   # raste kad laze; na zagonetki ne zna da li da raste ili ne
    v=.42*sm_(cl((t-g1)/.9))-.42*sm_(cl((t-93.3)/.6))
    if t>g2: v+=.95*sm_(cl((t-g2)/.55))-.62*sm_(cl((t-g2-.6)/.3))+.5*sm_(cl((t-g2-.95)/.25))-.45*sm_(cl((t-g2-1.25)/.25))+.5*sm_(cl((t-g2-1.55)/.25))
    return max(0,min(1,v))
fr=[(f,round(n*duz(f/FPS))) for f in range(round(g1*FPS),round(97.75*FPS))]; i=0
while i<len(fr):
    j=i
    while j+1<len(fr) and fr[j+1][1]==fr[i][1]: j+=1
    if fr[i][1]>3: p,w=nos(fr[i][1]); o.dete({"src":p,"screen_height":TH,"shadow":False},(nx+w/2,ny),fr[i][0]/FPS,(fr[j][0]+1)/FPS,None,5.1)
    i=j+1
kaz("PINOKIJU / ^NOS RASTE",f=.26,g=.42,out=91.95); kaz("SAMO KAD / #LAŽE.",f=.26,g=.42)
kaz("ŠTA SE DESI / AKO KAŽE:",f=.27,out=95.0); kaz("=„NOS MI UPRAVO / =RASTE“?",g=.27,raz=-.01)
# ===== 18 devojcica
o=Ob("devojcica",2.72,-.12,.52,97.2,100.65,"dole","levo",dout=1.0,zum=.012)
kaz("OVO JE SMISLILA / ^DEVOJČICA",f=.24,g=.42,out=98.75); take("od"); a=take("jedanaest"); g_=take("godina."); traka(1.05,.60,a-.1,100.5); brojac(0,11,0,.885,.52,a-.1,.6,100.5,fmt=str); rec("GODINA",-wid("GODINA")*.14,.52,.28,g_,100.5,lv=8)
# ===== 19 komentar
o=Ob("telefon",3.0,.12,.46,99.75,103.7,"desno","dole",din=1.05,zum=.01); x,y=o.uv(.367,.27)
kaz("NAPIŠI ODGOVOR / #U KOMENTARU.",f=.25,g=.35)
disk("ISTINA?",.25,"#5B1A78","#FFFFFF",x,y+.30,100.95,103.7,o,f=.12); disk("LAŽ?",.25,CRV,"#FFFFFF",x,y-.28,101.3,103.7,o,f=.165)
kaz("ALI / ^PAZI.",f=.28,g=.56)
# ===== 20 kraj
noc(103.0,END+3,.45)
Ob("mesec",.62,.50,.24,103.4,END+2,"fade",None,din=1.2,zum=0,lv=3,sh=False,ext=lambda t:(-.03*(t-103.4),.012*(t-103.4)))
o=Ob("sova",2.6,-.06,.12,103.2,END+2,"dole",None,din=1.0,zum=.014)
kaz("JEDAN PESNIK, KAŽU, / ZBOG OVOGA / =NIJE SPAVAO.",f=.23,g=.42)
w=wave.open("audio/naracija.wav"); b=w.readframes(w.getnframes()); i=int(65.03*w.getframerate())*w.getsampwidth()*w.getnchannels(); o_=wave.open("audio/naracija-film.wav","wb"); o_.setparams(w.getparams()); o_.writeframes(b[:i]+bytes(int(PAUZA*w.getframerate())*w.getsampwidth()*w.getnchannels())+b[i:]); o_.close()
# muzika: na pauzi se drugi deo pomera za PAUZA, sa pretapanjem, pa zavrsni akord pada na kraj filma
import subprocess; x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","audio/m2.wav","-ar","48000","-ac","2","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2); c=int(65.0*48000); n=int(PAUZA*48000); u=np.linspace(0,np.pi/2,n)[:,None]
y=np.concatenate([x[:c],x[c:c+n]*np.cos(u),x[c:]]); y[c:c+n]+=x[c-n:c]*np.sin(u); f_=wave.open("audio/muzika.wav","wb"); f_.setnchannels(2); f_.setsampwidth(2); f_.setframerate(48000); f_.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes()); f_.close()
assert P[0]==len(TX),(P,TX[P[0]:P[0]+5])
film(END,"out/paradoks-sirovo.mp4",{"tracks":[{"id":"vo","src":"audio/naracija-film.wav","role":"voiceover"},{"id":"fx","src":"audio/efekti.wav","role":"sfx","gain_db":-8},{"id":"muz","src":"audio/muzika.wav","role":"music","gain_db":-14.7,"fade_out":.4,"duck":{"under":"vo","amount_db":-9,"release":.8}}]})
efekti(END,"audio/efekti.wav")
