import json,os,sys,urllib.request,urllib.error
ENV=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
def post(p,b):
    r=urllib.request.Request(ENV+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
    try:
        return json.load(urllib.request.urlopen(r,timeout=30))
    except urllib.error.HTTPError as e:
        if e.code==400: return json.loads(e.read())
        raise
F="abcdefgh"
NAMES=[F[(i&3)<<1|(i>>2&1)]+str((i>>2)+1) for i in range(32)]
EMPTY,BM,BK,WM,WK=0,1,2,3,4
COLO=(0,0,0,1,1)
ISK=(0,0,1,0,1)
MD={1:((1,1),(-1,1)),3:((1,-1),(-1,-1))}
AD=((1,1),(-1,1),(1,-1),(-1,-1))
def parse(pos):
    cells,side,_=pos.split()
    m={".":0,"b":1,"B":2,"w":3,"W":4}
    return [m[c] for c in cells],0 if side=="b" else 1
def fmt(mv):
    return "".join(NAMES[i] for i in mv)
def all_moves(b,side):
    caps=[]
    for i,p in enumerate(b):
        if p and COLO[p]==side:
            caps+=jc(b,i,p,side,[i],[i])
    if caps: return caps
    ms=[]
    for i,p in enumerate(b):
        if p and COLO[p]==side:
            r=i>>2; f=(i&3)<<1|(r&1)
            for df,dr in (AD if ISK[p] else MD[p]):
                nf=f+df; nr=r+dr
                if 0<=nf<8 and 0<=nr<8 and ((nf+nr)&1)==0:
                    j=nr*4+(nf>>1)
                    if b[j]==0: ms.append((i,j))
    return ms
def jc(b,i,p,side,path,land):
    res=[]
    r=i>>2; f=(i&3)<<1|(r&1)
    for df,dr in (AD if ISK[p] else MD[p]):
        nf=f+df; nr=r+dr
        if not(0<=nf<8 and 0<=nr<8) or ((nf+nr)&1): continue
        j=nr*4+(nf>>1)
        nf2=f+2*df; nr2=r+2*dr
        if not(0<=nf2<8 and 0<=nr2<8) or ((nf2+nr2)&1): continue
        k=nr2*4+(nf2>>1)
        q=b[j]
        if q and COLO[q]!=side and b[k]==0 and k not in land and j not in land[1:]:
            nb=b[:]; nb[i]=0; nb[j]=0
            np=p
            if not ISK[p] and ((side==0 and nr2==7) or (side==1 and nr2==0)): np=p+1
            nb[k]=np
            if not ISK[p] and ISK[np]:
                res.append(land+[k])
            else:
                sub=jc(nb,k,np,side,path+[j],land+[k])
                if sub: res+=sub
                else: res.append(land+[k])
    return res

def apply(b,side,mv):
    nb=list(b)
    i=mv[0]; k=mv[-1]
    p=nb[i]; nb[i]=0
    cap=len(mv)>2
    if cap:
        for a,c in zip(mv,mv[1:]):
            r0=a>>2; f0=(a&3)<<1|(r0&1)
            r1=c>>2; f1=(c&3)<<1|(r1&1)
            nb[(r0+r1)//2*4+(((f0+f1)//2)>>1)]=0
    else:
        r0=i>>2; f0=(i&3)<<1|(r0&1)
        r1=k>>2; f1=(k&3)<<1|(r1&1)
        if abs(r1-r0)==2:
            nb[(r0+r1)//2*4+(((f0+f1)//2)>>1)]=0; cap=True
    nr=k>>2
    if not ISK[p] and ((side==0 and nr==7) or (side==1 and nr==0)): p=p+1
    nb[k]=p
    return nb,1-side,cap
VAL=(0,100,130,100,130)
def ev(b,side):
    s=0; n1=n2=0
    for i,p in enumerate(b):
        if not p: continue
        r=i>>2; f=(i&3)<<1|(r&1)
        v=VAL[p]
        adv=r if COLO[p]==0 else 7-r
        v+=3*adv
        if ISK[p]:
            v+=25
            if 2<=r<=5 and 2<=f<=5: v+=8
        else:
            if r==0 or r==7: v-=6
        if COLO[p]==side: s+=v; n1+=1
        else: s-=v; n2+=1
    if n2==0: return 99999
    if n1==0: return -99999
    return s

NODES=[0]
ABORT=[0]
ABRT=[False]
def negamax(b,side,depth,a,bt):
    NODES[0]+=1
    if NODES[0]>ABORT[0]:
        ABRT[0]=True
        return ev(b,side)
    ms=all_moves(b,side)
    if not ms: return -99999-depth
    if depth<=0:
        if len(ms[0])>2: depth=1
        else: return ev(b,side)
    best=-1e18
    for mv in ms:
        nb,s2,cap=apply(b,side,mv)
        d=depth-1
        v=-negamax(nb,s2,d,-bt,-a) if d>0 else -ev(nb,s2)
        if v>best: best=v
        if best>a: a=best
        if a>=bt: break
    return best

def choose(pos,depth):
    b,side=parse(pos)
    ms=all_moves(b,side)
    if not ms: return None
    if len(ms)==1: return fmt(ms[0])
    bestmv=fmt(ms[0])
    for d in range(2,depth+1):
        NODES[0]=0; ABORT[0]=400000; ABRT[0]=False
        best=None; bs=-1e18; a=-1e18
        for mv in ms:
            nb,s2,cap=apply(b,side,mv)
            v=-negamax(nb,s2,d-1,-1e18,-a)
            if v>bs: bs=v; best=mv
            if bs>a: a=bs
        if ABRT[0]: break
        bestmv=fmt(best)
    return bestmv

def main():
    depth=int(os.environ.get("TC_DEPTH","6"))
    g=post("/game",{})
    while g and g.get("status")!="done":
        if g.get("status")=="your_move":
            mv=choose(g["position"],depth)
            if mv is None: mv=(g.get("legal_moves") or [""])[0]
            g=post("/move",{"game":g["game"],"move":mv})
        else:
            g=post("/game",{})
    print("done",g.get("wins") if isinstance(g,dict) else None)
main()