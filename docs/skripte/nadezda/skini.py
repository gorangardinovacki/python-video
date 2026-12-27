import urllib.request,urllib.parse,json,time,pathlib
from PIL import Image
U={"User-Agent":"python-client/1.0"}
N={"p1":"Pletilja (1906)","p2":"Predeo (1905)","p3":"Bois de Boulogne","p4":"Bogorodičina crkva u Parizu","p5":"Breze","p6":"Dergelije na Savi","p7":"Jezero u Bulonjskoj šumi","p8":"Kej na Seni","p9":"Most na Seni","p10":"Piazza, Milano","p11":"Na Dunavu","p12":"Proplanak sa brezama","p13":"Staro beogradsko groblje (1908)","p14":"Predeo sa kolibom","p15":"Šumski predeo","p16":"Zeleni predeo","p17":"Brdski predeo"}
q="|".join(f"File:Nadežda Petrović - {v}.jpg" for v in N.values())
r=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",formatversion=2,titles=q,prop="imageinfo",iiprop="url",iiurlwidth=1280)),headers=U)))
M={p["title"].split(" - ")[1][:-4]:p["imageinfo"][0] for p in r["query"]["pages"] if "imageinfo" in p}
for k,v in N.items():
    f=pathlib.Path(f"izvor/{k}.jpg")
    if v not in M: print("nema",v); continue
    if not f.exists():
        try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(M[v].get("thumburl") or M[v]["url"],headers=U),timeout=40).read()); time.sleep(.6)
        except Exception as e: print(k,e); continue
fs=[f for f in (pathlib.Path(f"izvor/{k}.jpg") for k in N) if f.exists()]
S=Image.new("RGB",(6*320,3*330))
for i,f in enumerate(fs):
    a=Image.open(f).convert("RGB"); a.thumbnail((315,325)); S.paste(a,(i%6*320,i//6*330))
S.save("build/slike.jpg"); print(len(fs))
