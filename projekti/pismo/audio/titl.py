"""Titl i vremena kadrova za naracija.wav (snimak v5 bez prvih 10,02 s). Pocetak i kraj govora su iz pauza u v5."""
import re, wave, math
O=10.02
w=wave.open("naracija.wav"); D=w.getnframes()/w.getframerate()
L=[(10.32,14.45,"Radila je u pošti. I jednog jutra pronašla je pismo za sebe."),(15.29,16.99,"Kasnilo je pet godina."),
(18.37,22.04,"Beograd, april 1946."),(22.95,28.64,"Iz džaka koji je preživeo rat, Vera vadi koverat i odmah prepoznaje rukopis."),
(29.05,29.48,"Pavle."),(30.45,33.85,"Student koji joj je pred rat svake subote donosio cveće."),(35.10,37.31,"A onda je nestao, bez reči."),
(38.79,41.08,"Pet godina je verovala da ju je ostavio."),(42.27,44.36,"Drhtavim rukama otvara koverat."),
(45.20,47.72,"„Čekam te u nedelju u podne, kod konja."),(48.37,50.80,"Ako dođeš, znaću da je odgovor da.“"),(51.93,52.54,"Gleda žig."),
(53.59,56.96,"Petak, četvrti april 1941."),(57.95,60.93,"A ta nedelja... bila je šesti april."),(62.12,64.28,"Tog jutra bombe su pale na Beograd."),
(65.28,66.87,"Pismo je ostalo pod ruševinama."),(68.15,69.55,"Nikada nije stiglo do nje."),(70.54,71.65,"Vera zna da je kasno."),
(72.53,75.60,"Ali u nedelju, u podne, ipak odlazi kod konja."),(77.01,77.55,"Nema nikoga."),(78.67,81.33,"Samo na postolju leži svež buketić cveća."),
(82.22,84.72,"A onda, iza nje, tih glas:"),(85.82,86.86,"„Čekao sam te do mraka."),(87.97,89.49,"Posle su me odveli u zarobljeništvo."),
(90.88,92.45,"Mislio sam da je odgovor bio ne.“"),(93.72,94.81,"Vera podiže koverat."),(95.81,97.56,"„Stiglo je tek sad“, kaže."),
(98.75,99.94,"„Odgovor je da.“"),(101.23,102.29,"Neka pisma ne kasne."),(103.36,O+D,"Samo čekaju da rat prođe.")]
def f(t): m=round(t*1000); return "00:%02d:%02d,%03d"%(m//60000,m//1000%60,m%1000)
open("naracija.srt","w",encoding="utf-8").write("\n".join(f"{i}\n{f(a-O)} --> {f(min(b-O+.15,D))}\n{t}\n" for i,(a,b,t) in enumerate(L,1)))
n=lambda s: re.sub(r"\W+"," ",s).split()
print("titl isti kao naracija:", n(open("../naracija.txt",encoding="utf-8").read())==n(" ".join(t for *_,t in L)))
# kadar pocinje 0,2 s pre recenice sa ovim rednim brojem
K=[0,1,2,3,4,6,7,8,9,11,13,14,15,17,18,19,20,21,22,23,24,25,27,28]
T=[0]+[round(L[k][0]-O-.2,1) for k in K[1:]]+[math.ceil((D+1.8)*2)/2]
P="../scenario.md"; R=open(P,encoding="utf-8").read().split("\n")
I=[i for i,l in enumerate(R) if re.match(r"\| \d+ \| [\d.]+ \|",l)]; assert len(I)==24
for k,i in enumerate(I):
    c=R[i].split("|"); c[2]=f" {T[k]:.1f} "; c[3]=f" {T[k+1]-T[k]:.1f} "; R[i]="|".join(c)
z=lambda x:f"{x:.1f}".replace(".",",")
s=re.sub(r"Vremena su iz stvarnog snimka.*",f"Vremena su iz stvarnog snimka (`audio/naracija.wav`, {z(D)} s). Video traje {z(T[-1])} s: poslednji kadar ostaje {z(T[-1]-D)} s posle govora.","\n".join(R))
open(P,"w",encoding="utf-8").write(s)
d=[b-a for a,b in zip(T,T[1:])]; print(f"glas {D:.2f} video {T[-1]} kadar {min(d):.1f}-{max(d):.1f} prosek {sum(d)/24:.2f}")
