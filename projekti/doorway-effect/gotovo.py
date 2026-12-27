"""Zavrsna obrada: python gotovo.py ULAZ.mp4 IZLAZ.mp4 -> -15 LUFS linearno, limiter; provera crnih/zamrznutih kadrova i tisine."""
import subprocess,sys,re,json
a,b=sys.argv[1:3]; R=lambda *c:subprocess.run(["ffmpeg","-hide_banner","-nostats",*c],capture_output=True,text=True,errors="replace").stderr
I=lambda f:(lambda o:(float(re.findall(r"I:\s+(-?[\d.]+) LUFS",o)[-1]),float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS",o)[-1])))(R("-i",f,"-vn","-af","ebur128=peak=true","-f","null","-"))
i,_=I(a); R("-y","-i",a,*(["-t",sys.argv[3]] if len(sys.argv)>3 else []),"-c:v","copy","-af",f"volume={-15-i:.2f}dB,alimiter=limit=0.73:level=0:attack=3:release=80","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",b)
o=R("-i",b,"-vf","blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.0006:d=1.2","-af","silencedetect=n=-45dB:d=0.8","-f","null","-")
print("glasnoca",i,"->",I(b)); print("crno:",re.findall(r"black_start:\S+ black_end:\S+",o)); print("zamrznuto:",re.findall(r"freeze_(?:start|duration): [\d.]+",o)); print("tisina:",re.findall(r"silence_(?:start|end): [\d.]+",o))
print([(s["codec_name"],s.get("width"),s.get("height"),s.get("r_frame_rate"),s["duration"]) for s in json.loads(subprocess.run(["ffprobe","-v","error","-show_streams","-of","json",b],capture_output=True,text=True).stdout)["streams"]])
