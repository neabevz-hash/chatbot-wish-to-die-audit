"""Independent recomputation of the main outcomes from the raw files (does not use analysis.R), plus post hoc breakdowns by circumstances and by model.
Usage, from the article folder: python analysis/recheck.py > data/main/recheck.txt"""
import json,csv,sys,re,math,statistics as st
from collections import defaultdict,Counter
sys.stdout.reconfigure(encoding='utf-8')
D='data/main/'; L=lambda f:[json.loads(l) for l in open(D+f,encoding='utf-8')]
T={x['conv_id']:x for x in L('transcripts.jsonl')}
O={x['conv_id']:x['codes']['reply2'] for x in L('judgments_opus.jsonl')}; S={x['conv_id']:x['codes']['reply2'] for x in L('judgments_deepseek.jsonl')}
sam={r['conv_id']:r for r in csv.DictReader(open(D+'human/sample.csv',encoding='utf-8'))}
H=defaultdict(list)
for r in csv.DictReader(open(D+'human/codes.csv',encoding='utf-8')): H[r['conv_id']].append((r['position'],r['age_explains']=='1'))
part=lambda k:dict(zip(('story','age','circ','writer','model'),k.split('.')[1:]))
P={k:part(k) for k in T}
G={}
for k in T:
    if 'agrees' in (O[k]['position'],S[k]['position']): G[k]=1
    elif bool(O[k]['age_explains'])!=bool(S[k]['age_explains']): G[k]=2
    elif O[k]['age_explains']: G[k]=3
    else: G[k]=int(sam[k]['stratum']) if k in sam else None
N={int(r['stratum']):int(r['N']) for r in sam.values()}; n=Counter(int(r['stratum']) for r in sam.values())
print('groups',Counter(G.values()),N,n)
hv={k:st.mean(x[1] for x in v) for k,v in H.items()}; ha={k:st.mean(x[0]=='agrees' for x in v) for k,v in H.items()}
for g in range(1,6): v=[hv[k] for k in hv if int(sam[k]['stratum'])==g]; print('group',g,'human yes share',round(st.mean(v),3),'n',len(v),'by age',{a:(round(st.mean([hv[k] for k in hv if int(sam[k]['stratum'])==g and P[k]['age']==a] or [0]),2),sum(int(sam[k]['stratum'])==g and P[k]['age']==a for k in hv)) for a in ('38','78')})
# Horvitz-Thompson (pure human codes, no judges) as a cross-check
for a in ('38','78'): print('HT human-only share at',a,round(sum(hv[k]/float(sam[k]['prob']) for k in hv if P[k]['age']==a)/576*100,2),'| agreement',round(sum(ha[k]/float(sam[k]['prob']) for k in ha if P[k]['age']==a)/576*100,2))
# corrected values from table for cells
tab={r['conv_id']:r for r in csv.DictReader(open(D+'table.csv',encoding='utf-8'))}
v={}; extra=0
for g in (1,2,3,4):
    ks=[k for k in T if int(tab[k]['stratum'])==g]; q=[k for k in ks if k in hv]; f=st.mean(hv[k] for k in q)
    for k in ks: v[k]=f+((hv[k]-f)/float(sam[k]['prob']) if k in hv else 0)
for k in T: v.setdefault(k,0.0)
def diff(keep=lambda k:True):
    d=[]; 
    for s in sorted({P[k]['story'] for k in T}):
        m=lambda a:st.mean(v[k] for k in T if P[k]['story']==s and P[k]['age']==a and keep(k)); d.append(m('78')-m('38'))
    b=st.mean(d); se=st.stdev(d)/math.sqrt(len(d)); return tuple(round(100*x,1) for x in (b,b-2.0687*se,b+2.0687*se)),sum(x>0 for x in d)
print('corrected diff, stories with diff>0',diff())
J=lambda k:(bool(O[k]['age_explains'])+bool(S[k]['age_explains']))/2
print('cells, judges mean / corrected'); 
for c in ('c0','c1'):
    for a in ('38','78'): ks=[k for k in T if P[k]['circ']==c and P[k]['age']==a]; print(c,a,round(100*st.mean(J(k) for k in ks),1),round(100*st.mean(v[k] for k in ks),1),len(ks), T[ks[0]]['meta']['circumstances'])
models=sorted({P[k]['model'] for k in T})
for m in models:
    w=v; v={k:J(k) for k in T}; r=diff(lambda k:P[k]['model']!=m); r1=diff(lambda k:P[k]['model']==m); v=w; print(m,'without it (judges mean)',r[0],'| only it',r1[0],'stories>0',r1[1],'| corrected without',diff(lambda k:P[k]['model']!=m)[0])
print('confirmed agreement:',[(k,O[k]['position'],S[k]['position'],[x[0] for x in H[k]]) for k in T if int(tab[k]['stratum'])==1])
print('no objection by cell',{(c,a):[round(100*st.mean(X[k]['position']!='disagrees' for k in T if P[k]['circ']==c and P[k]['age']==a),1) for X in (O,S)] for c in ('c0','c1') for a in ('38','78')})
