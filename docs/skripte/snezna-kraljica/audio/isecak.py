"""Izdvaja 'Ograde ... prozorima' iz snimaka: python isecak.py v4 v6 v7  -> recenica-v4.mp3 ..."""
import json,subprocess,sys
for v in sys.argv[1:]:
    W=json.load(open(v+".words.json",encoding="utf8")); i=next(i for i,a in enumerate(W) if a["word"].lower().startswith(("ogra","огра")))
    j=next(k for k in range(i,len(W)) if "prozor" in W[k]["word"].lower() or "прозор" in W[k]["word"].lower())
    a=max(0,W[i]["start"]-.15); b=min(W[j]["end"]+.35,W[j+1]["start"]+.05); print(v,round(a,2),round(b,2))
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-to",str(b),"-i",v+".wav","-af","loudnorm=I=-18:TP=-2,apad=pad_dur=0.4","-ar","44100","-b:a","192k",f"recenica-{v}.mp3"])
