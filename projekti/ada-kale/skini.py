# Fotografije Ade Kale sa Wikimedia Commons.
#   skini.py            spisak sa licencama (izvor/licence.json), male verzije i tabla build/foto*.jpg
#   skini.py 05 12 ...  pune verzije izabranih u izvor/
import urllib.request as u,urllib.parse as p,json,time,re,os,sys,warnings
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings("ignore")
H={"User-Agent":"Mozilla/5.0 image-lookup"};T0=time.time();LIM=75
def get(url,t=12): return u.urlopen(u.Request(url,headers=H),timeout=t).read()
def q(**k):
    for i in range(3):
        try:
            r=json.loads(get("https://commons.wikimedia.org/w/api.php?"+p.urlencode(dict(format="json",action="query",**k)),20))
            if "error" not in r: return r
        except Exception as e: print("api",e,flush=True)
        time.sleep(2+2*i)
    return {}
def spisak():
    M={}
    for c in ["Ada Kaleh","Ada Kaleh Mosque","Postcards of Ada Kaleh","Turkish Pacha residence in Ada Kaleh"]:
        r=q(generator="categorymembers",gcmtitle="Category:"+c,gcmtype="file",gcmlimit=100,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=330,iiextmetadatafilter="LicenseShortName|DateTimeOriginal|Artist|ImageDescription")
        for x in r.get("query",{}).get("pages",{}).values():
            i=x["imageinfo"][0];m=i.get("extmetadata",{});f=lambda k:re.sub(r"\s+"," ",re.sub("<[^>]+>","",m.get(k,{}).get("value",""))).strip()
            if x["title"].endswith(".pdf"): continue
            M[x["title"][5:]]=dict(w=i["width"],h=i["height"],mini=i.get("thumburl") or i["url"],url=i["url"],lic=f("LicenseShortName"),god=f("DateTimeOriginal")[:60],autor=f("Artist")[:80],opis=f("ImageDescription")[:200],strana=i["descriptionurl"])
    L=[dict(id=f"{n:02d}",naslov=t,**m) for n,(t,m) in enumerate(sorted(M.items()),1)]
    json.dump(L,open("izvor/licence.json","w",encoding="utf8"),ensure_ascii=False,indent=1);return L
def skini(url,fn,t):
    g=""
    for i in range(3):
        if os.path.exists(fn): return "ok"
        if time.time()-T0>LIM: return "vreme "+g
        try:
            d=get(url,t);open(fn+".tmp","wb").write(d);os.replace(fn+".tmp",fn);return "ok"
        except Exception as e: g=str(e);time.sleep(2+3*i)
    return g
J="izvor/licence.json"
L=json.load(open(J,encoding="utf8")) if os.path.exists(J) else spisak()
if sys.argv[1:]:
    # Wikimedia trazi standardne velicine i malo zahteva: jedna po jedna, 1920 px, stop na prvo 429 (pokreni kasnije ponovo)
    for m in [m for m in L if m["id"] in sys.argv[1:]]:
        fn=f"izvor/{m['id']}.jpg"
        if os.path.exists(fn): print(m["id"],"vec postoji");continue
        if time.time()-T0>50: print("vreme, pokreni ponovo za ostatak");break
        r=q(titles="File:"+m["naslov"],prop="imageinfo",iiprop="url",iiurlwidth=1920)
        i=next(iter(r["query"]["pages"].values()))["imageinfo"][0]
        try: d=get(i.get("thumburl") or i["url"],25);open(fn,"wb").write(d);print(m["id"],"ok",len(d))
        except Exception as e: print(m["id"],str(e)[:60]);break
        time.sleep(2)
    sys.exit()
with ThreadPoolExecutor(4) as e: R=list(e.map(lambda m:skini(m["mini"],f"build/mini/{m['id']}.jpg",12),L))
for m,r in zip(L,R): print(m["id"],m["naslov"][:75],"|",m["w"],m["h"],"|",m["lic"],"|",m["god"][:25],"|",m["autor"][:25],"|",r[:40])
from PIL import Image,ImageDraw
Z=[m for m,r in zip(L,R) if r=="ok"]
for s in range(0,len(Z),30):
    S=Image.new("RGB",(6*340,5*300),"#222");d=ImageDraw.Draw(S)
    for j,m in enumerate(Z[s:s+30]):
        im=Image.open(f"build/mini/{m['id']}.jpg").convert("RGB");im.thumbnail((330,270));S.paste(im,(j%6*340,j//6*300));d.text((j%6*340+4,j//6*300+275),m["id"]+" "+m["naslov"][:45],fill="white")
    S.save(f"build/foto{s//30}.jpg")
print("sekundi",round(time.time()-T0))
