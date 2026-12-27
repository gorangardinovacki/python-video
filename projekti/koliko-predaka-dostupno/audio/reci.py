import subprocess,sys,json,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=4)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
    w=[dict(word=x.word.strip(),start=round(x.start,2),end=round(x.end,2)) for s in m.transcribe(a,language="sr",word_timestamps=True)[0] for x in s.words]
    json.dump(w,open(f[:-4]+".words.json","w",encoding="utf-8"),ensure_ascii=False); print(f,round(len(a)/16000,2)," ".join(f"{x['word']}@{x['start']}" for x in w))
