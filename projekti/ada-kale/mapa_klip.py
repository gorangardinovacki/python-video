"""klipovi/mapa.mp4 (Goranov klip, 24 k/s, 10 s) -> img/map/000.jpg...: poslednjih 152 kadra, svaki tacno jednom na 30 k/s (bez trzanja)."""
import os,subprocess
os.makedirs("img/map",exist_ok=True)
subprocess.run(["ffmpeg","-v","error","-y","-i","klipovi/mapa.mp4","-an","-vf","select=gte(n\\,88),setpts=N/30/TB,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5","-r","30","-start_number","0","-q:v","2","img/map/%03d.jpg"],check=True); print(len(os.listdir("img/map")),"kadrova")
