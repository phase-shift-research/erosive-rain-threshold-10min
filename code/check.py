# Independent recount: own parser, event segmentation, witness / negative-cycle certificate for every ambiguous event.
import sys,zipfile,json,pathlib,calendar,collections
data=pathlib.Path(sys.argv[1]); res=pathlib.Path(sys.argv[2])
picked=json.loads((data/'stations_picked.json').read_text())['picked']

def month(path,ym,N):
    g=[-1]*N                      # -1 = no record
    z=zipfile.ZipFile(path)
    for n in z.namelist():
        if not n.startswith('produkt'): continue
        for row in z.read(n).split(b'\n')[1:]:
            p=row.split(b';')
            if len(p)<5 or p[1][:6]!=ym: continue
            s=(int(p[1][6:8])-1)*1440+int(p[1][8:10])*60+int(p[1][10:])
            e=(int(p[2][6:8])-1)*1440+int(p[2][8:10])*60+int(p[2][10:]) if p[2][:6]==ym else N-1
            val=float(p[4]); g[s:e+1]=[-1 if val<0 else int(val*100+0.5)]*(e-s+1)
    return g

def bellman(x):
    """nodes = minute boundaries. returns ('witness', F) or ('cycle', weight)."""
    X=[0]
    for a in [0]+x+[0]: X.append(X[-1]+a)
    N=(len(X)-1)*10
    edges=[]                      # (u,v,w): F[v]-F[u] <= w
    for t in range(1,N+1): edges.append((t,t-1,0))
    for t in range(N-14): edges.append((t,t+15,635))
    for k,v in enumerate(X): edges.append((0,10*k,v)); edges.append((10*k,0,-v))
    out=collections.defaultdict(list)
    for u,v,w in edges: out[u].append((v,w))
    d=[0]*(N+1); par=[None]*(N+1); cnt=[0]*(N+1); q=collections.deque(range(N+1)); inq=[True]*(N+1)
    while q:
        u=q.popleft(); inq[u]=False
        for v,w in out[u]:
            if d[u]+w<d[v]:
                d[v]=d[u]+w; par[v]=(u,w); cnt[v]=cnt[u]+1
                if cnt[v]>N:                       # walk parents to extract the cycle
                    seen={}; c=v
                    while c not in seen: seen[c]=1; c=par[c][0]
                    tot=0; s=c
                    while True:
                        u2,w2=par[s]; tot+=w2; s=u2
                        if s==c: return ('cycle',tot)
                if not inq[v]: q.append(v); inq[v]=True
    return ('witness',[d[i]-d[0] for i in range(N+1)],X)

tally=collections.Counter(); certs=collections.Counter()
for s in picked:
    for y in range(2021,2026):
        for m in range(5,11):
            days=calendar.monthrange(y,m)[1]; f=data/'raw'/f'1minutenwerte_nieder_{s}_{y}{m:02d}01_{y}{m:02d}{days}_hist.zip'
            g=month(f,f'{y}{m:02d}'.encode(),days*1440)
            blocks=[g[i:i+10] for i in range(0,len(g),10)]
            tot=[sum(max(0,q) for q in b) for b in blocks]; bad=[-1 in b for b in blocks]
            n=len(blocks); dry=[0]*n; window=sum(tot[:36])
            for i in range(n-35):
                if i: window+=tot[i+35]-tot[i-1]
                if window<127:
                    for k in range(i,i+36): dry[k]=1
            groups=[]; cur=[]
            for i in range(n+1):
                if i<n and not dry[i]: cur.append(i)
                elif cur: groups.append(cur); cur=[]
            for gr in groups:
                wet=[i for i in gr if tot[i] or bad[i]]
                if not wet: continue
                a,b=wet[0],wet[-1]+1
                if any(bad[a:b]): tally['excluded']+=1; continue
                x=tot[a:b]; tally['events']+=1
                if sum(x)>1270: tally['total_gt']+=1; tally['eros_true']+=1; continue
                tally['small']+=1
                pre=[0]
                for q in g[10*a:10*b]: pre.append(pre[-1]+q)
                L=len(pre)-1
                tru=max(pre[min(L,t+15)]-pre[t] for t in range(L))>635
                P=any(sum(x[i:i+2])>847 for i in range(len(x)))
                if max(sum(x[i:i+3]) for i in range(len(x)))<=635: cls='conf_out'
                else:
                    r=bellman(x)
                    if r[0]=='cycle':
                        assert r[1]<0; cls='conf_in'; certs['cycle']+=1
                    else:
                        F,X=r[1],r[2]; alloc=[F[t+1]-F[t] for t in range(len(F)-1)]
                        assert min(alloc)>=0
                        assert all(sum(alloc[10*k:10*k+10])==X[k+1]-X[k] for k in range(len(X)-1))
                        assert max(sum(alloc[t:t+15]) for t in range(len(alloc)))<=635
                        cls='indet'; certs['witness']+=1
                tally[cls]+=1; tally['T_small']+=tru; tally['P_small']+=P; tally['eros_true']+=tru
                tally['ind_T']+=cls=='indet' and tru
                tally['miss_sure']+=cls=='conf_in' and not P
                tally['miss_actual']+=tru and not P
                tally['false_actual']+=P and not tru
mine=json.loads((res/'result.json').read_text(encoding='utf-8'))
want=dict(mine['total'],excluded=mine['excluded_missing'])
diff={k:(want[k],tally[k]) for k in want if want[k]!=tally[k]}
(res/'check.json').write_text(json.dumps({'diff':diff,'certificates':certs,'tally':tally},indent=1))
print('diff',diff,'certs',dict(certs))
