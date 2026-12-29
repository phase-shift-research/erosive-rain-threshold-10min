# Exploratory, decided after the main result: (1) a better 10-min threshold, (2) erosivity carried by the missed events.
import sys,json,math,calendar,pathlib
src=(pathlib.Path(__file__).parent/'analyze.py').read_text(encoding='utf-8').rsplit('run()',1)[0]
exec(src)
picked=json.loads((data/'stations_picked.json').read_text())['picked']
ev=[]
for k,s in enumerate(picked):
    for y in range(2021,2026):
        for m in range(5,11):
            v=load(data/'raw'/f'1minutenwerte_nieder_{s}_{y}{m:02d}01_{y}{m:02d}{calendar.monthrange(y,m)[1]}_hist.zip',y,m)
            for a,b,x,missing in events(v):
                if missing: continue
                mins=v[10*a:10*b]; pre=[0]
                for q in mins: pre.append(pre[-1]+q)
                L=len(mins); win=lambda w:max(pre[min(L,t+w)]-pre[t] for t in range(L))
                tot=pre[-1]; small=tot<=TOT
                energy=sum(0.29*(1-0.72*math.exp(-0.05*q*0.6))*q/100 for q in mins if q)   # q/100 mm per minute -> q*0.6 mm/h
                xx=[0]+x+[0]
                ev.append(dict(st=k,small=small,T=win(15)>T,two=max(xx[i]+xx[i+1] for i in range(len(xx)-1)),
                               ei=energy*win(30)*2/100))
ero=[e for e in ev if not e['small'] or e['T']]
P=lambda e,th:e['two']>th
missed=[e for e in ero if e['small'] and not P(e,P2)]
allEI=sum(e['ei'] for e in ero)
out={'erosive':len(ero),'missed':len(missed),'EI_share_missed':sum(e['ei'] for e in missed)/allEI,
     'EI_share_small_erosive':sum(e['ei'] for e in ero if e['small'])/allEI,'count_share_missed':len(missed)/len(ero)}
def err(group,th):
    sm=[e for e in group if e['small']]
    return sum(e['T'] and not P(e,th) for e in sm), sum(P(e,th) and not e['T'] for e in sm)
half=lambda r:[e for e in ev if e['st']%2==r]
th=min(range(500,901),key=lambda t:(sum(err(half(0),t)),abs(t-P2)))
def rate(group,t):
    n=sum((not e['small']) or e['T'] for e in group); a,b=err(group,t)
    return dict(miss=a,false=b,erosive=n,ratio=(a+b)/n)
out['threshold']={'chosen_on_even_stations_mm':th/100,'test_odd_chosen':rate(half(1),th),'test_odd_847':rate(half(1),P2),'test_odd_635':rate(half(1),635)}
(res/'followup.json').write_text(json.dumps(out,indent=1),encoding='utf-8'); print(json.dumps(out))
