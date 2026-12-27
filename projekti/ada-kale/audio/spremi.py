"""v8 + tisina posle vrhunca ('izbezumljene ptice') -> naracija.wav i naracija.words.json"""
import json,subprocess,wave,numpy as np
from faster_whisper import WhisperModel
R=24000;TIS=2.3
def dec(f,r): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ar",str(r),"-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
x=dec("v8.wav",R);m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=8)
W=[dict(word=w.word.strip(),start=float(w.start),end=float(w.end)) for s in m.transcribe(dec("v8.wav",16000),language="sr",word_timestamps=True)[0] for w in s.words]
i=max(k for k,w in enumerate(W) if w["word"].lower().startswith("ptic"));a,b=W[i]["end"],W[i+1]["start"]
h=R//50;e=[(x[k:k+h]**2).mean() for k in range(int(a*R),int(b*R),h)];c=a+(int(np.argmin(np.convolve(e,np.ones(5),"same")))+.5)/50
print("rez",round(a,2),round(c,2),round(b,2));k=int(c*R);y=np.r_[x[:k],np.zeros(int(TIS*R),np.float32),x[k:]]
w=wave.open("naracija.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes());w.close()
for q in W[i+1:]: q["start"]+=TIS;q["end"]+=TIS
for q in W: q["start"],q["end"]=round(q["start"],2),round(q["end"],2)
json.dump(W,open("naracija.words.json","w",encoding="utf8"),ensure_ascii=False);print(round(len(y)/R,2)," ".join(f"{q['word']}@{q['start']}" for q in W))
