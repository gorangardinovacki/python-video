"""Kontaktni listovi svih slika, providno na sivom."""
import sys,glob,os
from PIL import Image,ImageDraw
fs=sorted(sys.argv[2:]) ; W,H,C=300,533,6; R=-(-len(fs)//C); o=Image.new("RGB",(W*C,(H+22)*R),(90,95,105)); d=ImageDraw.Draw(o)
for i,f in enumerate(fs):
    im=Image.open(f).convert("RGBA"); im.thumbnail((W-6,H)); x,y=i%C*W,i//C*(H+22); o.paste(im,(x+3,y+20),im); d.text((x+5,y+4),os.path.basename(f)[:-4],fill="white")
o.save(sys.argv[1],quality=88)
