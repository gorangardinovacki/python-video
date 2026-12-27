"""Pravi sve slike koje nedostaju, 12 odjednom, bez OpenAI dok nalog nema kredita."""
import slike as S,concurrent.futures as cf
S.SERVISI=[x for x in S.SERVISI if x[0]=='APIMaster']
with cf.ThreadPoolExecutor(12) as p:
    for j in cf.as_completed([p.submit(S.gen,x) for x in S.cfg['slike']]): print(*[str(q)[:110] for q in j.result()],flush=True)
