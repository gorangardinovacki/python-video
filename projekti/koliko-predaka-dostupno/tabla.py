import sys; from PIL import Image,ImageDraw; from kolaz import resolve,evaluate; from kolaz.render.gl import GlRenderer
tl=resolve("scenario.json",scale=.36); g=GlRenderer(tl); T=[float(x) for x in sys.argv[2:]]; I=[Image.fromarray(g.render(evaluate(tl,t=t))) for t in T]; w,h=I[0].size
n=6; S=Image.new("RGB",(w*n,h*-(-len(I)//n)))
for i,(a,t) in enumerate(zip(I,T)): ImageDraw.Draw(a).text((4,4),str(t),fill="yellow"); S.paste(a,(i%n*w,i//n*h))
S.save(sys.argv[1],quality=90)
