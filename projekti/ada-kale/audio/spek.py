import subprocess,numpy as np,sys
from PIL import Image,ImageDraw
Z=[("uzor male.","kale/uzor.wav",1.1),("uzor Male","kale/uzor.wav",2.3),("v6 1","v6.wav",13.35),("v6 2","v6.wav",25.72)]
for k,a,b in [("a",1.2,14.1),("b",1.02,13.12),("c",1.16,14.5),("d",1.04,13.98),("e",.94,13.76),("f",1.22,13.85)]: Z+=[(k+" 1",f"kale/{k}.wav",a),(k+" 2",f"kale/{k}.wav",b)]
D=.8;W=440;H=230;S=Image.new("RGB",(4*W,4*(H+20)),"#222");d=ImageDraw.Draw(S)
for i,(n,f,t) in enumerate(Z):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-t",str(D+.03),"-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
    F=np.lib.stride_tricks.sliding_window_view(np.diff(x,prepend=0),320)[::40]*np.hanning(320);A=20*np.log10(np.abs(np.fft.rfft(F,1024))[:,:270]+1e-5).T[::-1]
    A=np.clip((A-A.max()+50)/50,0,1)*255;P=Image.fromarray(A.astype(np.uint8)).resize((W-10,H));X,Yy=i%4*W,i//4*(H+20);S.paste(P,(X,Yy+18));d.text((X+4,Yy+3),n,fill="yellow")
    for g in range(0,8): d.line([(X+g*(W-10)//8,Yy+18),(X+g*(W-10)//8,Yy+26)],fill="red")
S.save("../build/spek.png")
