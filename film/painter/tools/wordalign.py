import json,re,difflib
A=json.load(open("asr_mix.json")); L=json.load(open("lines.json"))
WIN,HOP=20,15
asr=[]
for wi,w in enumerate(A):
    lo=w["st"]+(0 if wi==0 else 2.5); hi=w["st"]+(WIN if wi==len(A)-1 else 17.5)
    cur=None
    for t in w["toks"]:
        k=t["tok"]
        if k.startswith(" ") or cur is None:
            if cur: asr.append(cur)
            cur={"w":k.strip(),"t":t["t"],"e":t["t"]+0.1}
        else: cur["w"]+=k; cur["e"]=t["t"]+0.1
    if cur: asr.append(cur)
asr=[a for a in asr if True]
def norm(x): return re.sub(r"[^a-z0-9]","",x.lower())
# keep only words in core region (by start time and window membership)
core=[]
for wi,w in enumerate(A):
    lo=w["st"]+(0 if wi==0 else 2.5); hi=w["st"]+(WIN if wi==len(A)-1 else 17.5)
    core+= [a for a in asr if lo<=a["t"]<hi and a.get("_w",wi)==wi]
# simpler: rebuild per window
core=[]
for wi,w in enumerate(A):
    lo=w["st"]+(0 if wi==0 else 2.5); hi=w["st"]+(WIN if wi==len(A)-1 else 17.5)
    cur=None; ws=[]
    for t in w["toks"]:
        k=t["tok"]
        if k.startswith(" ") or cur is None:
            if cur: ws.append(cur)
            cur={"w":k.strip(),"t":t["t"]}
        else: cur["w"]+=k
    if cur: ws.append(cur)
    core+=[x for x in ws if lo<=x["t"]<hi and norm(x["w"])]
core.sort(key=lambda x:x["t"])
# lyric words
LW=[]
for i,l in enumerate(L):
    for w in re.split(r"[\s—]+",l["text"]):
        if norm(w): LW.append({"line":i,"w":w})
n,m=len(LW),len(core)
def sim(a,b):
    a,b=norm(a),norm(b)
    if a==b: return 3
    r=difflib.SequenceMatcher(None,a,b).ratio()
    return 2 if r>0.75 else (0.5 if r>0.55 else -1.5)
G=-0.6
import numpy as np
D=np.zeros((n+1,m+1)); P=np.zeros((n+1,m+1),dtype=np.int8)
D[1:,0]=np.arange(1,n+1)*G; D[0,1:]=np.arange(1,m+1)*G*0.5
for i in range(1,n+1):
    for j in range(1,m+1):
        a=D[i-1,j-1]+sim(LW[i-1]["w"],core[j-1]["w"]); b=D[i-1,j]+G; c=D[i,j-1]+G*0.5
        if a>=b and a>=c: D[i,j]=a;P[i,j]=0
        elif b>=c: D[i,j]=b;P[i,j]=1
        else: D[i,j]=c;P[i,j]=2
i,j=n,m; match={}
while i>0 and j>0:
    if P[i,j]==0:
        if sim(LW[i-1]["w"],core[j-1]["w"])>0: match[i-1]=core[j-1]["t"]
        i-=1;j-=1
    elif P[i,j]==1: i-=1
    else: j-=1
print("matched",len(match),"of",n)
# interpolate times
ts=[match.get(k) for k in range(n)]
known=[k for k in range(n) if ts[k] is not None]
for k in range(n):
    if ts[k] is None:
        prev=max([q for q in known if q<k],default=None); nxt=min([q for q in known if q>k],default=None)
        if prev is not None and nxt is not None: ts[k]=ts[prev]+(ts[nxt]-ts[prev])*(k-prev)/(nxt-prev)
        elif prev is not None: ts[k]=ts[prev]+0.3*(k-prev)
        else: ts[k]=ts[nxt]-0.3*(nxt-k)
    LW[k]["t"]=round(ts[k],3); LW[k]["m"]=k in match
for i,l in enumerate(L):
    ws=[w for w in LW if w["line"]==i]
    l["words"]=[{"w":w["w"],"t":w["t"],"m":w["m"]} for w in ws]
    l["t"]=ws[0]["t"]
    mm=sum(w["m"] for w in ws)
    print(f"{l['t']:7.2f} {mm:2d}/{len(ws):2d} {l['sec']:7s} {l['text'][:55]}")
json.dump(L,open("timed.json","w"),indent=1)
