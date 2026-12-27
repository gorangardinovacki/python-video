"""Montaza 'Snezna kraljica'. python montaza.py kadrovi|pregled t1 t2 ...|zvuk|video     24 fps, 1080x1920.
Vremena su u gotovom videu: glas v4 + 1.4 s dodatne tisine posle 'plisani meda' (posle 36.6 s)."""
import concurrent.futures as cf, pathlib, subprocess, sys, wave, hashlib, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
H=pathlib.Path(__file__).resolve().parent; B=H/"build"/"kadrovi"; W,HH,FPS,SR=1080,1920,24,48000
KRAJ=69.5; REZ,TIS=36.6,1.4
def P(t): return t+(TIS if t>REZ else 0)          # vreme iz v4 -> vreme u videu
Z=(540,960,1.0)
# pocetak, klip, od sekunde, brzina, (cx,cy,zum) na pocetku i kraju, pretapanje pre pocetka
S=[(0,"k01",0,1,(540,1300,1.55),(540,1240,1.45),0),
   (1.17,"k01",1.17,1,Z,(540,930,1.06),0),
   (3.0,"k01",3.0,1,(553,560,1.6),(553,540,1.68),0),
   (4.6,"k02-b",0,.93,Z,(540,960,1.03),0),
   (9.9,"k03",0,1,Z,Z,0),
   (12.38,"k04",0,1,Z,Z,0),
   (14.48,"k04",2.1,1,(540,960,1.12),(540,960,1.12),0),
   (16.4,"k03",3.5,1,(480,900,1.3),(480,900,1.3),0),
   (17.95,"k05",0,1,Z,(480,960,1.12),0),
   (21.35,"k05",2.55,1,(370,1010,1.65),(370,1010,1.75),0),
   (23.78,"k06",0,1,Z,Z,0),
   (27.12,"k06",2.9,1,(731,505,1.9),(731,505,1.95),0),
   (27.98,"k07",2.6,1,(610,640,1.5),(610,620,1.6),0),
   (29.4,"k07",0,1,Z,Z,0),
   (33.0,"k07",4.0,1,(742,1320,1.6),(742,1320,1.6),0),
   (34.0,"k08",0,.75,Z,Z,0),
   (38.42,"k08",2.75,.55,(528,805,1.4),(528,760,1.55),0),
   (42.4,"k09",0,.8,(447,880,1.22),(503,880,1.28),.5),
   (46.34,"k09",3.1,.8,(604,900,1.6),(639,909,1.63),0),
   (48.7,"k10",0,.9,(740,660,1.44),Z,.5),
   (51.4,"k10",.3,.95,(490,730,1.6),(490,730,1.7),0),
   (54.34,"k10",0,1,(665,1118,1.3),(665,1118,1.4),0),
   (57.45,"k10",1.9,.95,(760,1080,1.7),(760,1080,1.82),0),
   (60.72,"k02-b",3.8,.44,(340,700,1.6),(340,700,1.68),.4),
   (63.0,"k06",0,.95,(400,1060,1.3),(430,1060,1.38),.4),
   (66.0,"k10",.4,.95,(540,960,1.12),Z,.6)]
def klip(c):
    r=subprocess.run(["ffmpeg","-v","error","-i",str(H/"klipovi"/(c+".mp4")),"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,HH,W,3)
def isecak(im,c):
    cx,cy,z=c; w,h=W/z,HH/z; x=np.clip(cx-w/2,0,W-w); y=np.clip(cy-h/2,0,HH-h)
    if z<1.001: return im
    M=np.float32([[z,0,-x*z],[0,z,-y*z]]); o=cv2.warpAffine(im,M,(W,HH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if z>1.25: o=cv2.addWeighted(o,1.35,cv2.GaussianBlur(o,(0,0),1.6),-.35,0)
    return o
def medju(a,b,u,kes):
    if u<.04: return a
    if u>.96: return b
    if "f" not in kes:
        g=[cv2.cvtColor(cv2.resize(x,(W//2,HH//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(a,b)]
        d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); kes["f"]=[cv2.resize(d.calc(*q,None),(W,HH))*2 for q in(g,g[::-1])]
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(HH,dtype=np.float32)); f,r=kes["f"]
    A=cv2.remap(a,X-u*f[...,0],Y-u*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); C=cv2.remap(b,X-(1-u)*r[...,0],Y-(1-u)*r[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(A,1-u,C,u,0)
def opseg(i):
    s=S[i]; e=S[i+1][0] if i+1<len(S) else KRAJ
    return round((s[0]-s[6])*FPS),round(s[0]*FPS),round(e*FPS)
def ime(i): return B/f"{i:02d}-{hashlib.md5(repr((S[i],opseg(i))).encode()).hexdigest()[:8]}.mkv"
def pisac(f,x): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{HH}","-r",str(FPS),"-i","-",*x,str(f)],stdin=subprocess.PIPE)
def kadar(i):
    cv2.setNumThreads(1); f=ime(i)
    if f.exists(): return i,"postoji"
    p0,_,e=opseg(i); _,c,od,br,c0,c1,_=S[i]; F=klip(c); n=e-p0; t=f.with_suffix(".tmp.mkv"); pr=pisac(t,["-c:v","libx264","-preset","ultrafast","-crf","8","-pix_fmt","yuv444p"]); kes={}; kk=-1; preko=0
    for j in range(n):
        q=od*FPS+j*br
        if q>len(F)-1: preko+=1; q=len(F)-1
        k=int(q); u=q-k
        if k!=kk: kes={}; kk=k
        im=F[k] if br==1 else medju(F[k],F[min(k+1,len(F)-1)],u,kes)
        a=j/max(1,n-1); pr.stdin.write(isecak(im,[x+(y-x)*a for x,y in zip(c0,c1)]).tobytes())
    pr.stdin.close(); pr.wait(); t.replace(f); return i,f"{c} {n} kadrova"+(f"  PREKO KRAJA KLIPA {preko}" if preko else "")
# ---------- natpisi ----------
BELA,ZLATO,LED,CRV=(255,255,255),(255,214,130),(176,226,255),(158,20,30)
# (kraj, [redovi]); red = [(rec, vreme iz v4)], stil posle |: z zlato, l led, r crvena traka, p plava traka
N=[(2.8,["KUD@0 GOD@.18 JE@.52 PROŠLA@.7","SNEŽNA|l@1.2 KRALJICA|l@1.64"]),
 (5.1,["SVE@2.86 SE@3.14 PRETVARALO@3.34","U@4.06 LED|p@4.26"]),
 (6.55,["OGRADE|l@5.2"]),(7.95,["KUĆE|l@6.66"]),(10.4,["SVETLA|z@8.06","U@8.58 PROZORIMA@8.84"]),
 (12.35,["BEŽALI@10.56 SU@10.98","SELJANI@11.18"]),(14.4,["BEŽALE@12.4 SU@12.68","ŽIVOTINJE@12.92"]),
 (17.85,["ČAK@14.52 JE@14.78 I@14.88 VETAR|l@15.02","BEŽAO@15.72 PRED@16.54 NJOM@16.8"]),
 (21.3,["SAMO@18.1 JEDAN@18.48 DEČAK@18.98","NIJE@19.56 POBEGAO|r@20.18"]),
 (23.0,["PRIŠAO@21.46 JOJ@21.94 JE@22.12","KROZ@22.26 SNEG|l@22.42"]),
 (27.05,["I@23.04 PRUŽIO@23.86 JOJ@24.44","NOVOGODIŠNJI@24.76","POKLON|r@25.7"]),
 (27.86,["„MENI?“|p@27.24"]),(29.45,["PROSIKTALA@27.88 JE@29.32"]),(32.95,["I@29.5 BESNO@30.44","POCEPALA|r@31.02 PAPIR@31.78"]),
 (34.05,["A@33.08 UNUTRA...@33.5"]),(36.9,["PLIŠANI|z@34.1","MEDA|z@35.5"]),
 (40.85,["NIKO@37.04 JOJ@37.46","NIKADA@37.76 NIŠTA@38.68","NIJE@39.14 POKLONIO@39.32"]),
 (42.75,["ZAGRLILA|z@41.02 GA@41.74 JE@41.92"]),(44.8,["PRVO@42.94 OPREZNO@43.32"]),(47.1,["A@44.96 ONDA@45.04 KAO@45.32","DETE|z@46.24"]),
 (49.95,["TE@47.31 NOĆI@47.88","U@48.62 LEDENOM|l@48.88 DVORCU|l@49.42"]),
 (52.9,["NAJSTRAŠNIJA@50.02","KRALJICA|l@51.66","NA@52.28 SVETU@52.42"]),
 (56.0,["NAPRAVILA@52.96 JE@54.14","KOLEVKU|z@54.32 OD@55.1 LEDA|l@55.4"]),(59.25,["I@56.1 USPAVALA@56.92","SVOG@57.66 MEDU|z@57.98"]),
 (61.0,["NEKAD@59.38 JE@59.72","NAJHLADNIJIMA|l@59.86"]),(62.68,["SAMO@61.06 POTREBNO@61.98"]),(66.6,["DA@62.72 IM@63.1 NEKO@63.22","PRIĐE|r@63.48"])]
FN=str(H.parent/"jefimija/assets/fonts/Roboto-Black.ttf"); DNO=1590
def slika(rec,stil,vel):
    f=ImageFont.truetype(FN,vel); l,t,r,b=f.getbbox(rec,anchor="ls"); w=f.getlength(rec); m=40
    im=Image.new("RGBA",(int(w)+2*m,int(vel*1.25)+2*m)); d=ImageDraw.Draw(im); y=m+vel; boja={"z":ZLATO,"l":LED}.get(stil,BELA)
    if stil in("r","p"):
        d.rectangle([m-22,y-vel*.86,m+w+22,y+vel*.16],fill=(CRV if stil=="r" else (24,84,140))+(255,)); d.text((m,y),rec,font=f,fill=BELA,anchor="ls"); im=im.rotate(2,Image.BICUBIC)
    else:
        s=Image.new("L",im.size); ImageDraw.Draw(s).text((m,y+3),rec,font=f,fill=255,anchor="ls"); s=Image.fromarray(cv2.GaussianBlur(np.array(s),(0,0),9)); A=np.clip(np.array(s).astype(float)*1.7,0,235).astype(np.uint8)
        im=Image.merge("RGBA",[Image.new("L",im.size,v) for v in(4,10,24)]+[Image.fromarray(A)]); ImageDraw.Draw(im).text((m,y),rec,font=f,fill=boja,anchor="ls")
    a=np.array(im).astype(np.float32); return a[...,2::-1].copy(),a[...,3]/255,w,m
def pripremi():
    E=[]
    for kr,redovi in N:
        R=[[(x.rsplit("@",1)[0].split("|")+[""])[:2]+[P(float(x.rsplit("@",1)[1]))] for x in r.split()] for r in redovi]
        vel=118
        while True:
            f=ImageFont.truetype(FN,vel); sp=vel*.26; sir=[sum(f.getlength(a)+(44 if s in"rp" and s else 0) for a,s,_ in r)+sp*(len(r)-1) for r in R]
            if max(sir)<=940: break
            vel-=2
        vis=vel*1.18; y=DNO-vis*(len(R)-1)
        for r,w in zip(R,sir):
            x=(W-w)/2
            for a,s,t in r:
                q=22 if s and s in"rp" else 0; im,al,ww,m=slika(a,s,vel); E.append((t,P(kr),im,al,int(x+q-m),int(y-vel-m))); x+=ww+2*q+sp
            y+=vis
    return E
yy=np.arange(HH); SENKA=(1-.42*np.clip((yy-1150)/330,0,1)*np.clip((1920-yy)/200,.6,1))[:,None,None].astype(np.float32)
def natpis(fr,t,E):
    A=[e for e in E if e[0]-.02<=t<e[1]]
    jac=max([min(1,(t-e[0]+.02)/.25,(e[1]-t)/.2+.4) for e in A] or [0])
    if jac>0: fr=np.clip(fr*(1-(1-SENKA)*jac),0,255)
    for t0,t1,im,al,x,y in A:
        u=min(1,(t-t0+.02)/.14); o=min(u,(t1-t)/.1 if t1-t<.1 else 1); dy=int(round(22*(1-u)**2)); y+=dy
        h,w=al.shape; x0,x1=max(0,x),min(W,x+w); a=(al*o)[:,x0-x:x1-x,None]; fr[y:y+h,x0:x1]=fr[y:y+h,x0:x1]*(1-a)+im[:,x0-x:x1-x]*a
    return fr
class Citac:
    def __init__(s,i): s.p=subprocess.Popen(["ffmpeg","-v","error","-i",str(ime(i)),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    def __call__(s): return np.frombuffer(s.p.stdout.read(W*HH*3),np.uint8).reshape(HH,W,3).astype(np.float32)
def video():
    E=pripremi(); (H/"out").mkdir(exist_ok=True); o=H/"out"/"snezna-kraljica.mp4"; n=round(KRAJ*FPS); O=[opseg(i) for i in range(len(S))]; C={}
    pr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{HH}","-r",str(FPS),"-i","-","-i",str(H/"audio/miks.wav"),"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","fast","-crf","17","-maxrate","16M","-bufsize","24M","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",str(o)],stdin=subprocess.PIPE)
    for k in range(n):
        fr=None
        for i,(p,s,e) in enumerate(O):
            if p<=k<e:
                if i not in C: C[i]=Citac(i)
                g=C[i](); fr=g if fr is None else fr*(1-(k-p+1)/(s-p+1))+g*((k-p+1)/(s-p+1))
        t=k/FPS; fr=natpis(fr,t,E)
        if t>KRAJ-.9: fr=fr*max(0,(KRAJ-t)/.9)
        pr.stdin.write(np.clip(fr+.5,0,255).astype(np.uint8).tobytes())
    pr.stdin.close(); pr.wait(); print(o,pr.returncode)
def pregled(T):
    E=pripremi(); L=[]
    for t in T:
        k=round(t*FPS); i=max(j for j in range(len(S)) if opseg(j)[1]<=k); c=cv2.VideoCapture(str(ime(i))); c.set(cv2.CAP_PROP_POS_FRAMES,k-opseg(i)[0]); ok,f=c.read()
        f=natpis(f.astype(np.float32),t,E).astype(np.uint8); cv2.putText(f,f"{t}",(20,60),0,1.8,(0,255,255),4); L.append(cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA))
    while len(L)%6: L.append(L[0]*0)
    cv2.imwrite(str(H/"build/pregled.jpg"),np.vstack([np.hstack(L[a:a+6]) for a in range(0,len(L),6)]),[1,90])
if __name__=="__main__":
    B.mkdir(parents=True,exist_ok=True); a=sys.argv[1]
    if a=="kadrovi":
        with cf.ProcessPoolExecutor(5) as p:
            for r in p.map(kadar,range(len(S))): print(*r,flush=True)
    if a=="pregled": pregled([float(x) for x in sys.argv[2:]])
    if a=="video": video()
