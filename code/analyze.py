import sys,zipfile,json,random,calendar,datetime,pathlib
data=pathlib.Path(sys.argv[1]); res=pathlib.Path(sys.argv[2]); res.mkdir(exist_ok=True)
T=635; P2=847; TOT=1270; DRY=127

def load(path,y,m):
    days=calendar.monthrange(y,m)[1]; N=days*1440; v=[None]*N
    z=zipfile.ZipFile(path); name=[x for x in z.namelist() if x.startswith('produkt')][0]
    def idx(s): return (int(s[6:8])-1)*1440+int(s[8:10])*60+int(s[10:12])
    for line in z.read(name).decode('latin1').splitlines()[1:]:
        c=line.split(';')
        if c[1][:6]!=f'{y}{m:02d}': continue
        a=idx(c[1]); b=idx(c[2]) if c[2][:6]==c[1][:6] else N-1
        r=float(c[4]); r=None if r<0 else round(r*100)
        for t in range(a,b+1): v[t]=r
    return v

def events(v):
    n=len(v)//10
    miss=[any(v[t] is None for t in range(10*i,10*i+10)) for i in range(n)]
    x=[sum(v[t] or 0 for t in range(10*i,10*i+10)) for i in range(n)]
    pre=[0]
    for a in x: pre.append(pre[-1]+a)
    brk=[False]*n
    for i in range(n-35):
        if pre[i+36]-pre[i]<DRY: brk[i:i+36]=[True]*36
    i=0
    while i<n:
        if brk[i]: i+=1; continue
        j=i
        while j<n and not brk[j]: j+=1
        a,b=i,j
        while a<b and x[a]==0 and not miss[a]: a+=1
        while b>a and x[b-1]==0 and not miss[b-1]: b-=1
        if b>a: yield a,b,x[a:b],any(miss[a:b])
        i=j

def feasible(x):
    """Is there a non-negative 1-minute allocation with block sums x and every 15-minute sum <= T?"""
    X=[0,0]
    for a in x+[0]: X.append(X[-1]+a)
    N=(len(X)-1)*10
    F=[0]*(N+1)
    for k,val in enumerate(X): F[10*k]=val
    while True:
        changed=False
        for t in range(1,N+1):
            if F[t-1]>F[t]:
                if t%10==0: return False
                F[t]=F[t-1]; changed=True
        for t in range(N-15,-1,-1):
            if F[t+15]-T>F[t]:
                if t%10==0: return False
                F[t]=F[t+15]-T; changed=True
        if not changed: return True

def run():
    picked=json.loads((data/'stations_picked.json').read_text())['picked']
    per={}; rows=[]; excluded=0
    for s in picked:
        c=dict(events=0,total_gt=0,small=0,T_small=0,P_small=0,conf_in=0,conf_out=0,indet=0,miss_sure=0,miss_actual=0,false_actual=0,eros_true=0,ind_T=0)
        for y in range(2021,2026):
            for m in range(5,11):
                f=data/'raw'/f'1minutenwerte_nieder_{s}_{y}{m:02d}01_{y}{m:02d}{calendar.monthrange(y,m)[1]}_hist.zip'
                if not f.exists(): continue
                v=load(f,y,m)
                for a,b,x,missing in events(v):
                    if missing: excluded+=1; continue
                    c['events']+=1; tot=sum(x)
                    if tot>TOT: c['total_gt']+=1; c['eros_true']+=1; continue
                    c['small']+=1
                    mins=v[10*a:10*b]; acc=best=0
                    for t,q in enumerate(mins):
                        acc+=q
                        if t>=15: acc-=mins[t-15]
                        best=max(best,acc)
                    tru=best>T
                    xx=[0,0]+x+[0,0]
                    U=max(xx[i]+xx[i+1]+xx[i+2] for i in range(len(xx)-2))
                    P=max(xx[i]+xx[i+1] for i in range(len(xx)-1))>P2
                    ci=U>T and not feasible(x); co=U<=T
                    assert not (ci and not tru) and not (co and tru) and not (P and co)
                    c['T_small']+=tru; c['P_small']+=P; c['eros_true']+=tru
                    c['conf_in']+=ci; c['conf_out']+=co; c['indet']+=not (ci or co)
                    c['ind_T']+=(not (ci or co)) and tru
                    c['miss_sure']+=ci and not P
                    c['miss_actual']+=tru and not P
                    c['false_actual']+=P and not tru
        per[s]=c; print(s,c,flush=True)
    tot={k:sum(c[k] for c in per.values()) for k in next(iter(per.values()))}
    ratio=lambda cs:(sum(c['miss_actual']+c['false_actual'] for c in cs)/max(1,sum(c['eros_true'] for c in cs)))
    rng=random.Random(20261229); keys=list(per); boot=sorted(ratio([per[rng.choice(keys)] for _ in keys]) for _ in range(10000))
    ci=[boot[249],boot[9749]]
    verdict='置換の影響は無視できない' if ci[0]>0.02 else '実務上ほぼ影響しない' if ci[1]<0.01 else '判定できない'
    out={'total':tot,'excluded_missing':excluded,'primary':ratio(per.values()),'ci95':ci,'verdict':verdict,'per_station':per}
    (res/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k!='per_station'},ensure_ascii=False))
run()
