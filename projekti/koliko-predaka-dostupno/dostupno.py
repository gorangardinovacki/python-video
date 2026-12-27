"""Mehanizam stila Dostupno (docs/DOSTUPNO.md). Sve se zadaje u GLOBALNOM vremenu, a pokret se pecе kadar po kadar,
pa se film posle deli na kratke scene bez ikakvog vidljivog reza. Pozadina nikad ne ucestvuje u prelazima."""
import json,re,math,os,hashlib,random,difflib,wave,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R="../../"; F=R+"docs/skripte/fontovi/RobotoCondensed-Bold.ttf"; M=400; PF=ImageFont.truetype(F,M); CAP=.711; HY=16/9; FPS=30
BELA,NATPIS,LJUB,CRV="#F1EFF4","#C7D8E5","#5B1A78","#C1181A"
SH={"opacity":.55,"offset":.012,"softness":.02,"distance":.05}; SHO={"opacity":.5,"offset":.04,"softness":.045,"distance":.1}
rnd=random.Random(5); EL=[]; FX=[]; wid=lambda t:PF.getlength(t)/M; nn=lambda s:re.sub(r"\W+","",s.lower())
os.makedirs("img/g",exist_ok=True)
# ---- vreme reci
W=json.load(open("audio/naracija.words.json",encoding="utf8")); TX=open("naracija.txt",encoding="utf8").read().split(); T=[0.]*len(TX)
for op,a,b,c,d in difflib.SequenceMatcher(None,[nn(x) for x in TX],[nn(x["word"]) for x in W],autojunk=False).get_opcodes():
    for i in range(a,b):
        if b-a==d-c: T[i]=W[c+i-a]["start"]
        else: s,e=W[c]["start"],W[max(c,d-1)]["end"]; L=[len(x)+1 for x in TX[a:b]]; T[i]=s+(e-s)*sum(L[:i-a])/sum(L)
_w=wave.open("audio/naracija.wav"); _x=np.frombuffer(_w.readframes(_w.getnframes()),"<i2").astype(np.float32)/32768; _h=_w.getframerate()//50; _e=20*np.log10(np.sqrt((_x[:len(_x)//_h*_h].reshape(-1,_h)**2).mean(1))+1e-6)>-42
def popravi():
    for i,t in enumerate(T):
        k=int(t*50); lim=int((T[i+1] if i+1<len(T) else t+1)*50)-4
        if not _e[k:k+8].any():
            while k<lim and not _e[k:k+3].all(): k+=1
            T[i]=round(k/50,2)
P=[0]
def take(w):
    i=P[0]; assert nn(TX[i])==nn(w),(w,TX[i],i); P[0]+=1; return max(0,T[i]-.06)
# ---- krive
oc=lambda p:1-(1-p)**3
ic=lambda p:p**3
q5=lambda p:16*p**5 if p<.5 else 1-16*(1-p)**5
br=lambda p:.5*p+.5*(3*p*p-2*p**3)
broja=lambda p:1.09*p+.82*p*p-.91*p**3
cl=lambda x:min(1.,max(0.,x))
# ---- element: opis sloja + pokret m(t)->(dx,dy,razmera,rot,providnost)
class El:
    def __init__(s,spec,pos,t0,t1,m=None,lv=5): s.spec,s.pos,s.t0,s.t1,s.m,s.lv,s.n=spec,pos,t0,t1,m or (lambda t:(0,0,1,0,1)),lv,len(EL); EL.append(s)
def vel(f): return Image.open(f).size
class Ob:
    """Isecak. top = gornja ivica, h = visina, x = sredina. ulaz: dole desno gore fade stoji; izlaz: dole levo fade."""
    def __init__(s,n,h,x,top,a,b,ulaz="dole",izlaz="dole",din=1.0,dout=.55,zum=.012,lv=5,rot=None,sh=True,op=1,ext=None,put=None,fajl=None):
        f=fajl or f"img/c/{n}.png"; w0,h0=vel(f); s.h,s.w,s.x,s.y=h,h*w0/h0,x,top-h/2; s.a,s.b=a,b; dist=top+HY+.12; ex=ext or (lambda t:(0,0))
        def m(t):
            dx=dy=0.; o=op; p=cl((t-a)/din) if ulaz!="stoji" else 1
            if ulaz=="dole": dy-=dist*(1-oc(p))
            elif ulaz=="gore": dy+=(HY-top+h+.1)*(1-oc(p))
            elif ulaz=="desno": dx+=2.7*(1-q5(p))
            elif ulaz=="fade": o*=p
            r=cl((t-(b-dout))/dout) if izlaz else 0
            if izlaz=="dole": dy-=dist*ic(r)
            elif izlaz=="levo": dx-=2.7*q5(r)
            elif izlaz=="fade": o*=1-r
            q=ex(t); return dx+q[0],dy+q[1],1+zum*(t-a),(rot(t) if rot else 0),o
        s.m=m; s.lv=lv; s.e=El({"src":f,"screen_height":round(h,4),"shadow":SHO if sh else False},(x,s.y),a,b,m,lv)
        if ulaz in("dole","desno","gore") and a>0: FX.append(("sus",a+.05,din))
    def uv(s,u,v): return s.x+(u-.5)*s.w,s.y+(.5-v)*s.h
    def dete(s,spec,pos,t0,t1,m=None,lv=None):
        """Element zalepljen za isecak: prati njegov pokret i uvecanje."""
        X,Y=pos[0]-s.x,pos[1]-s.y; mm=m or (lambda t:(0,0,1,0,1))
        def g(t): a,b,k,_,o=s.m(t); c=mm(t); return a+X*(k-1)+c[0],b+Y*(k-1)+c[1],k*c[2],c[3],o*c[4]
        return El(spec,pos,t0,min(t1,s.b),g,lv if lv is not None and lv<s.lv else s.lv)   # isti nivo: sledeci isecak ga pokrije
# ---- tekst
def tsl(w,x,y,f,c,sh=SH,op=1,font=F):
    """w pocinje na x, osnovna linija y, f = velicina fonta u jedinicama"""
    l,t,r,b=[q/M for q in PF.getbbox(w,anchor="ls")]
    return dict(text={"content":w,"font":F,"color":c},screen_height=round(f*(b-t+.12),4),shadow=sh),(x+f*(l+r)/2,y-f*(t+b)/2)
def izb(t,out,d=.2): return 1-cl((t-(out-d))/d)
def rec(w,x,y,f,at,out,c=BELA,lv=7,par=None,sh=SH):
    sp,pos=tsl(w,x,y,f,c,sh); m=lambda t:(lambda p:(0,-.09*(1-oc(p)),1,0,(.3+.7*p)*izb(t,out)))(cl((t-at)/.24)); (par.dete if par else El)(sp,pos,at,out,m,lv)
def kucaj(txt,x,y,f,at,out,c=BELA,cps=22,lv=7,par=None,sh=SH,zvuk=True):
    """Slovo po slovo, svako odmah na svom mestu."""
    for i,ch in enumerate(txt):
        if ch==" ": continue
        t=at+i/cps; sp,pos=tsl(ch,x+f*(PF.getlength(txt[:i+1])-PF.getlength(ch))/M,y,f,c,sh); m=lambda t:(0,0,1,0,izb(t,out)); (par.dete if par else El)(sp,pos,t,out,m,lv)
        if zvuk and i%2==0: FX.append(("kuc",t,1))
def niz(fajlovi,at,out,mesto,lv,par=None,step=1,m=None):
    """Sled gotovih slika, po jedna na `step` kadrova; poslednja ostaje do out."""
    f0=round(at*FPS); N=len(fajlovi)
    for i,(p,sz) in enumerate(fajlovi):
        t0=(f0+i*step)/FPS; t1=(f0+(i+1)*step)/FPS if i<N-1 else out; pos,wh=mesto(sz)
        mm=m or (lambda t:(0,0,1,0,izb(t,out))); (par.dete if par else El)({"src":p,"screen_height":round(wh[1],4),"shadow":False},pos,t0,t1,mm,lv)
SS=720   # piksela po jedinici za crtane elemente
def kes(k): return "img/g/"+hashlib.md5(k.encode()).hexdigest()[:12]
def plocica(txt,f,rot,x,y,at,out,dur=.6,lv=7,par=None,c=LJUB,tc=BELA):
    """Otvara se od levog kraja duz svog nagiba; tekst stoji i otkriva se."""
    pad=.30*f; w=wid(txt)*f+2.4*pad; dia=.17*f if any(q in "ŠĐČĆŽ" for q in txt) else 0; h=CAP*f+2*pad+dia; b=kes(f"pl2|{txt}|{f:.4f}|{c}{tc}"); n=max(3,round(dur*FPS)); W0,H0=int(w*SS),int(h*SS); L=[]
    full=None
    for i in range(1,n+1):
        ww=max(4,int(W0*br(i/n))); p=f"{b}-{n}-{i}.png"
        if not os.path.exists(p):
            if full is None:
                full=Image.new("RGBA",(W0,H0),c); ImageDraw.Draw(full).text((1.2*pad*SS,H0-pad*SS),txt,font=ImageFont.truetype(F,round(f*SS)),fill=tc,anchor="ls")
            full.crop((0,0,ww,H0)).save(p)
        L.append((p,ww/SS))
    ca,sa=math.cos(math.radians(rot)),math.sin(math.radians(rot)); lx,ly=x-w/2*ca,y-w/2*sa
    def ms(ww): return (lx+ww/2*ca,ly+ww/2*sa),(ww,h)
    k=len(EL); niz(L,at,out,ms,lv,par); 
    for e in EL[k:]: e.spec["rot_deg"]=rot
    FX.append(("traka",at,dur)); return h
def potez(tacke,dur,at,out,lv=8,par=None,deb=(.010,.030),c=CRV,ime=""):
    """Rukom crtana linija koja se iscrtava; tacke u jedinicama."""
    pts=np.array(tacke,float); mn=pts.min(0)-.06; mx=pts.max(0)+.06; S2=SS*2; n=max(4,round(dur*FPS)); b=kes(f"po|{ime}|{(pts-mn).round(4).tobytes()}|{deb}|{c}"); L=[]; N=len(pts)
    u=np.linspace(0,1,N); th=deb[0]+(deb[1]-deb[0])*np.sin(np.pi*np.clip(u,0,1))**.6*(.85+.15*np.sin(u*9+1)); im=None; k0=0
    for i in range(1,n+1):
        p=f"{b}-{n}-{i}.png"
        if not all(os.path.exists(f"{b}-{n}-{j}.png") for j in range(1,n+1)) or im:
            if im is None: im=Image.new("L",tuple(int(q*S2) for q in (mx-mn)),0); d=ImageDraw.Draw(im)
            k1=int((N-1)*(3*(i/n)**2-2*(i/n)**3)*.6+(N-1)*(i/n)*.4)
            for k in range(k0,k1+1): X,Y=(pts[k]-mn)*S2; Y=im.height-Y; r=th[k]*S2/2; d.ellipse((X-r,Y-r,X+r,Y+r),fill=255)
            k0=k1; a=im.resize((im.width//2,im.height//2),Image.LANCZOS); o=Image.new("RGBA",a.size,c); o.putalpha(a); o.save(p)
        L.append((p,0))
    niz(L,at,out,lambda _:(tuple((mn+mx)/2),tuple(mx-mn)),lv,par); FX.append(("pero",at,dur))
def krug(x,y,rx,ry,dur,at,out,par=None,lv=8):
    a=np.linspace(math.radians(140),math.radians(140+415),1500); s=np.linspace(1.03,.95,1500); potez(np.c_[x+rx*s*np.cos(a),y+ry*s*np.sin(a)],dur,at,out,lv,par,ime="krug")
def iks(x,y,r,at,out,par=None):
    for k,sg in enumerate((1,-1)): u=np.linspace(-1,1,120); potez(np.c_[x+sg*u*r,y-u*r*.95+.03*np.sin(u*2)],.2,at+k*.2,out,8,par,(.02,.05),ime=f"iks{sg}")
def disk(txt,r,c,tc,x,y,at,out,par=None,lv=6,f=None):
    p=kes(f"di|{txt}|{r}|{c}|{tc}|{f}")+".png"; f=f or min(.62*r,1.5*r/wid(txt))
    if not os.path.exists(p):
        n=int(2*r*SS*1.0); m=int(.14*n); q=Image.new("L",(n*2+4*m,)*2,0); ImageDraw.Draw(q).ellipse((2*m,2*m,2*m+2*n,2*m+2*n),fill=255); q=q.resize((n+2*m,)*2,Image.LANCZOS)
        g=np.linspace(1.03,.90,n+2*m)[:,None,None]; rgb=np.array([int(c[i:i+2],16) for i in (1,3,5)]); o=Image.fromarray(np.clip(np.ones((n+2*m,n+2*m,1))*rgb*g,0,255).astype(np.uint8)).convert("RGBA"); o.putalpha(q)
        s=Image.new("RGBA",o.size,(0,0,0,0)); s.putalpha(q.filter(ImageFilter.GaussianBlur(m*.3)).point(lambda v:int(v*.5))); z=Image.new("RGBA",o.size); z.alpha_composite(s.transform(s.size,Image.AFFINE,(1,0,-m*.25,0,1,-m*.35))); z.alpha_composite(o)
        ImageDraw.Draw(z).text(((n+2*m)/2,(n+2*m)/2+CAP*f*SS/2),txt,font=ImageFont.truetype(F,round(f*SS)),fill=tc,anchor="ms"); z.save(p)
    m=lambda t:(0,0,.86+.14*oc(cl((t-at)/.35)),0,cl((t-at)/.25)*izb(t,out)); (par.dete if par else El)({"src":p,"screen_height":round(2*r*1.28,4),"shadow":False},(x,y),at,out,m,lv); FX.append(("tup",at+.05,.6))
def traka(y,h,at,out,dur=.7,lv=6,c=LJUB):
    El({"color":c,"screen_width":2.3,"screen_height":round(h,4),"shadow":False},(0,y),at,out,lambda t:(-2.15*(1-br(cl((t-at)/dur))),0,1,0,izb(t,out,.25)),lv); FX.append(("traka",at,dur))
def brojac(v0,v1,x,y,f,at,dur,out,c="#FFFDFF",suf="",lv=7,fmt=None,par=None):
    fmt=fmt or (lambda v:f"{v:,}".replace(",",".")); a=round(at*FPS); N=round(dur*FPS); S=[fmt(round(v0+(v1-v0)*broja(i/N)))+suf for i in range(N+1)]; i=0
    while i<=N:
        j=i
        while j<N and S[j+1]==S[i]: j+=1
        t0=(a+i)/FPS; t1=(a+j+1)/FPS if j<N else out; sp,pos=tsl(S[i],x-wid(S[i])*f/2,y,f,c); (par.dete if par else El)(sp,pos,t0,t1,lambda t:(0,0,1,0,cl((t-at+.05)/.25)*izb(t,out)),lv); i=j+1
    FX.append(("broj",at,dur))
KZ=[]
def kaz(txt,top=1.40,f=.215,g=.34,out=None,maxw=1.74,raz=.085,od=0):
    """Redovi odvojeni sa / : obican red rec po rec; ~ sitniji plavosivi natpis; # plocica; = traka; ^ krupno; > kuca se slovo po slovo."""
    rows=[]
    for r in txt.split("/"):
        r=r.strip(); k=r[0] if r[0] in "#=^>~" else ""; rows.append((k,[(w,take(w)) for w in r.lstrip("#=^>~").split()]))
    rows=[(k,[(w,max(t,od)) for w,t in ws]) for k,ws in rows]; KZ.append([rows,top,f,g,out,maxw,raz])
def slozi(kraj):
    for i,(rows,top,f,g,out,maxw,raz) in enumerate(KZ):
        s1=KZ[i+1][0][0][1][0][1]-.06 if i+1<len(KZ) else kraj; out=min(out or s1,s1); y=top; prvi=True
        for k,ws in rows:
            tx=" ".join(w for w,_ in ws); q=min({"":f,"~":.8*f,">":f}.get(k,g),(maxw-(.2 if k=="#" else 0))/wid(tx)); dia=.17*q if any(c in "ŠĐČĆŽ" for c in tx) else 0; a=ws[0][1]
            if k=="#": h=CAP*q+.6*q+dia; plocica(tx,q,3.5,0,y-h/2-.05,a,out,dur=max(.45,min(.9,ws[-1][1]-a+.35))); y-=h+.05+raz; continue
            if k=="=": h=CAP*q+.8*q+dia; traka(y-h/2,h,a,out); yb=y-h+.4*q; X=-wid(tx)*q/2; pre=0; tt=0
            else: h=CAP*q+(0 if prvi else dia); yb=y-h; X=-wid(tx)*q/2
            prvi=False; pos=0
            for w,t in ws:
                xx=X+q*(PF.getlength(tx[:pos+len(w)])-PF.getlength(w))/M
                if k=="=":      # slovo se vidi tek kad ivica trake prodje preko njega
                    for j,ch in enumerate(w):
                        xc=xx+q*(PF.getlength(w[:j+1])-PF.getlength(ch))/M; te=next(u for u in np.linspace(0,1,61) if -2.15*(1-br(u))+1.15>=xc+q*wid(ch) or u==1)*.7
                        sp,ps=tsl(ch,xc,yb,q,BELA); El(sp,ps,max(t,a+te),out,lambda t,out=out:(0,0,1,0,izb(t,out,.25)),7)
                elif k==">": kucaj(w,xx,yb,q,t,out,cps=26)
                else: rec(w,xx,yb,q,t,out,c=NATPIS if k=="~" else BELA)
                pos+=len(w)+1
            y-=h+raz
# ---- pecenje u scene
# USPORI=(a,b,x): deo [a,b] traje x s duze (tisina na vrhuncu); sve posle toga se pomera za x
USPORI=None
def novo(t):
    if not USPORI: return t
    a,b,x=USPORI; return t if t<=a else a+(t-a)*(b-a+x)/(b-a) if t<b else t+x
def staro(t):
    if not USPORI: return t
    a,b,x=USPORI; return t if t<=a else a+(t-a)*(b-a)/(b-a+x) if t<b+x else t-x
def peci(e,a,b):
    fa,fb=round(a*FPS),round(b*FPS); f0,f1=max(fa,math.ceil(novo(e.t0)*FPS-.01)),min(fb,math.ceil(novo(e.t1)*FPS-.01))   # vidljiv na kadrovima f0..f1-1
    if f1<=f0: return None
    V=np.array([e.m(staro(f/FPS)) for f in range(f0,f1)],float)
    if (V[:,4]<=.002).all(): return None
    l={"edge":False,"shadow":False,"z":0,**e.spec,"pos":[round(e.pos[0],4),round(e.pos[1],4)]}; K=[0]; n=len(V)
    for i in range(1,n-1):
        j=K[-1]; p=(i-j)/(i+1-j)
        if i-j>=1 and (np.abs(V[j]+(V[i+1]-V[j])*np.linspace(0,1,i+2-j)[:,None]-V[j:i+2])>np.array([2e-4,2e-4,1e-4,.01,.004])).any(): K.append(i)
    if n>1: K.append(n-1)
    if n>1 and (np.abs(V-V[0])<1e-6).all(): K=[0]
    base=l.pop("rot_deg",0); l["keyframes"]=[{"t":round((f0-fa+i)/FPS,4),"offset":[round(float(V[i,0]),5),round(float(V[i,1]),5)],"scale":round(float(max(.001,V[i,2])),5),"rot_deg":round(float(V[i,3])+base,3),"opacity":round(float(V[i,4]),3),"ease":"linear"} for i in K]
    if f0>fa: l["enter"]={"preset":"cut","at":round((f0-fa-.5)/FPS,4)}
    if f1<fb: l["exit"]={"preset":"cut","at":round((f1-fa-.5)/FPS,4)}
    return l
def film(kraj,izlaz,audio,rez=3.0,stil=None):
    slozi(staro(kraj)); FX[:]=[(k,novo(t),g) for k,t,g in FX]; FX.sort(key=lambda q:q[1]); S=[]; c=[round(x*FPS)/FPS for x in np.arange(0,kraj-1,rez)]+[kraj]; EL.sort(key=lambda e:(e.lv,e.n))
    for i,(a,b) in enumerate(zip(c,c[1:])):
        L=[l for l in (peci(e,a,b) for e in EL) if l]
        for j,l in enumerate(L): l["id"]=f"l{j}"
        S.append({"id":f"s{i:02d}","end":round(b,4),"camera":{"dof":{"aperture":0},"keyframes":[{"t":0,"pos":[0,0,-10]}]},"layers":L,**({"transition_in":{"type":"cut","duration":0}} if i else {})})
    json.dump({"version":"1.0","output":{"width":1080,"height":1920,"fps":FPS,"path":izlaz},"audio":audio,"style":{"grain":.02,"vignette":.22,"paper_edge":None,"background":"#213E30",**(stil or {})},"scenes":S},open("scenario.json","w",encoding="utf8"),ensure_ascii=False)
    print(kraj,"s",len(S),"delova",sum(len(s["layers"]) for s in S),"slojeva; najvise",max(len(s["layers"]) for s in S))
def efekti(kraj,put):
    sr=24000; o=np.zeros(int((kraj+3)*sr)); r=np.random.default_rng(1); U=lambda d:np.arange(int(d*sr))/sr
    def sum_(d,lo,hi): n=int(d*sr); X=np.fft.rfft(r.normal(0,1,n)); q=np.fft.rfftfreq(n,1/sr); X*=np.exp(-((np.log(np.maximum(q,1))-np.log((lo*hi)**.5))/np.log((hi/lo)**.5))**2); y=np.fft.irfft(X,n); return y/np.abs(y).max()
    for k,t,g in FX:
        if k=="sus": d=.6; u=U(d); y=sum_(d,250,1500)*np.sin(np.pi*(u/d)**.6)**2*.13
        elif k=="traka": d=max(.35,g); u=U(d); y=sum_(d,900,4200)*np.sin(np.pi*u/d)*.09
        elif k=="kuc": u=U(.03); y=sum_(.03,1800,5000)*np.exp(-u*160)*.10
        elif k=="pero": d=g; u=U(d); y=sum_(d,2200,6500)*np.sin(np.pi*u/d)**.5*(.6+.4*np.sin(2*np.pi*u*11))*.085
        elif k=="tup": u=U(.35); y=(np.sin(2*np.pi*(70*u+.5*(1-np.exp(-u*30))))*np.exp(-u*13)+.2*sum_(.35,300,1400)*np.exp(-u*40))*.32*g
        elif k=="broj": d=g; u=U(d); y=sum_(d,2500,6000)*(np.maximum(0,np.sin(2*np.pi*u*15))**8)*.07*np.minimum(1,(d-u)/.2)
        elif k=="vetar": d=g; u=U(d); y=sum_(d,250,1100)*np.sin(np.pi*u/d)*(.7+.3*np.sin(2*np.pi*u*.9))*.22
        elif k=="gasi": d=.9; u=U(d); y=sum_(d,900,5000)*np.exp(-u*5)*.12
        else: raise KeyError(k)
        i=int(t*sr); y=y[:max(0,len(o)-i)]; o[i:i+len(y)]+=y
    f=wave.open(put,"wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(o[:int(kraj*sr)],-1,1)*32000).astype(np.int16).tobytes())
