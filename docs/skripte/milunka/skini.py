import urllib.request as u,urllib.parse as p,json,time,sys
from concurrent.futures import ThreadPoolExecutor
F={"kosa":"Milunka letting out her hair.jpg","orden":"Milunka with all her decorations, ca. 1930.jpg","puska":"Milunka with a rifle, World War I.jpg","u1917":"Milunka Savić in 1917.jpg","u1918":"Milunka Savić, 27 April 1918.jpg","bizerta":"Milunka in Bizerte, 1916-1917.jpg","solun":"Milunka on the Salonika Front.jpg","cetnik":"Chetnik Milunka Savić.jpg","zvezda":"Milunka with Karađorđe's Star and Obilić Medal.jpg","tri":"Milunka with three decorations.jpg","posle":"Milunka.jpg","dva":"Milunka in uniform with two decorations, 1917-1918.jpg"}
H={"User-Agent":"Mozilla/5.0 image-lookup"}
r=json.load(u.urlopen(u.Request("https://commons.wikimedia.org/w/api.php?format=json&action=query&prop=imageinfo&iiprop=url&iiurlwidth=1920&titles="+p.quote("|".join("File:"+x for x in F.values())),headers=H)))
U={x["title"][5:]:x["imageinfo"][0].get("thumburl") or x["imageinfo"][0]["url"] for x in r["query"]["pages"].values()}
def g(k):
    for i in range(4):
        try: open(f"izvor/{k}.jpg","wb").write(u.urlopen(u.Request(U[F[k]],headers=H),timeout=40).read()); return k,"ok"
        except Exception as e: time.sleep(3+4*i); x=str(e)
    return k,x
with ThreadPoolExecutor(2) as e: print(list(e.map(g,F)))
from PIL import Image,ImageDraw
S=Image.new("RGB",(6*330,2*480),"#222"); d=ImageDraw.Draw(S)
for i,k in enumerate(F):
    try: im=Image.open(f"izvor/{k}.jpg").convert("RGB"); z=im.size; im.thumbnail((320,450)); S.paste(im,(i%6*330,i//6*480)); d.text((i%6*330+4,i//6*480+454),f"{k} {z}",fill="white")
    except Exception as e: print(k,e)
S.save("build/foto.jpg")
