"""Isecanje njenih pravih fotografija (samo maska i kontrast, lice se ne menja)."""
import numpy as np,cv2,onnxruntime as o,os,sys
from PIL import Image,ImageFilter
s=o.InferenceSession(os.path.expanduser("~/.cache/isnet/isnet.onnx"),providers=["CPUExecutionProvider"])
for k in sys.argv[1:] or ("kosa","orden","puska","u1918","zvezda","posle","dva","cetnik"):
    i=Image.open(f"izvor/{k}.jpg").convert("L"); W,H=i.size
    x=np.asarray(i.convert("RGB").resize((1024,1024),2)).astype(np.float32)/255-.5
    m=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]; m=(m-m.min())/(m.max()-m.min())
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC); m=np.clip((m-.35)/.4,0,1)
    n,l,st,_=cv2.connectedComponentsWithStats((m>.5).astype(np.uint8)); b=1+st[1:,4].argmax(); keep=cv2.dilate((l==b).astype(np.uint8),np.ones((9,9)))
    m=cv2.GaussianBlur(cv2.erode(m*keep,np.ones((3,3))),(0,0),1)
    g=np.asarray(i).astype(np.float32); q=g[m>.8]; a,c=np.percentile(q,(1,99)); g=np.clip((g-a)/(c-a),0,1)*238+10
    im=Image.fromarray(np.dstack([g,g*.985,g*.96,m*255]).astype(np.uint8),"RGBA"); im=im.crop(im.getchannel("A").point(lambda v:255*(v>30)).getbbox()); im.save(f"img/{k}.png",compress_level=3); print(k,im.size)
