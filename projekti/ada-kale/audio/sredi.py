"""m1.wav -> muzika.wav (tihi delovi blago podignuti, tisina na vrhuncu ostaje), pa merenje na STVARNOM miksu. Iz foldera price."""
import copy,json,subprocess,wave,numpy as np
from kolaz import load_scenario
import importlib; M=importlib.import_module("kolaz.audio.mix")
SR=48000
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","audio/m1.wav","-ar",str(SR),"-ac","2","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
E=[(0,10),(1,10),(7,8),(9,2),(12,1),(19,1),(22,-1.5),(38,-1.5),(41,-3),(48,-3),(50,1),(53,1),(56,4),(65,4),(68,1),(86,1),(95,-1.5),(101.5,-1.5),(102.6,-3),(105.2,-3),(106.5,10),(113,9),(116,6),(125,6)]
t=np.arange(len(x))/SR; x*=(10**(np.interp(t,*zip(*E))/20))[:,None]; x/=max(1,np.abs(x).max()/.97)
w=wave.open("audio/muzika.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes()); w.close()
s=load_scenario("scenario.json"); s=getattr(s,"scenario",s)
from types import SimpleNamespace as N
D=123.6; I={"vo":N(path="audio/naracija.wav"),"fx":N(path="audio/efekti.wav"),"muz":N(path="audio/muzika.wav")}
def rd(f): z=wave.open(f); return np.frombuffer(z.readframes(z.getnframes()),"<i2").reshape(-1,2).astype(np.float32)/32768
def m(ids,f): r=M.mix(s,{k:I[k] for k in ids},D,f); return rd(f),r
a,ra=m(("vo","fx","muz"),"build/x-sve.wav"); v,_=m(("vo",),"build/x-vo.wav"); b,_=m(("vo","muz"),"build/x-vm.wav"); mu=b-v
h=SR//20; e=20*np.log10(np.sqrt((v[:len(v)//h*h].mean(1).reshape(-1,h)**2).mean(1))+1e-6); g=np.repeat(e>-42,h); db=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print("vrh",ra["peak_dbfs"],"glas iznad muzike ukupno",round(float(db(v[:len(g)][g])-db(mu[:len(g)][g])),1))
for p,q in((0,8),(8,20),(20,40),(40,49),(49,54),(54,68),(68,87),(87,96),(96,102),(105,114),(114,121)): i=slice(p*SR,q*SR); k=g[i]; print(f"  {p}-{q}: {db(v[i][k])-db(mu[i][k]):.1f}",end="")
print("\n  tisina 102.6-105: muzika",round(float(db(mu[int(102.6*SR):105*SR])),1),"dB, sve",round(float(db(a[int(102.6*SR):105*SR])),1))
