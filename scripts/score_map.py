"""Score the two mapping runs: validity, quote/step checks, inter-run agreement, final labels, gaps, P4b."""
import json, re, collections, sys
ctrls={c['id']:c for c in json.load(open('out/sl5_controls.json'))}
task=json.load(open('tasks/mapping_task_v2.json')); pairs=[(c,g['vector']) for g in task['groups'] for c in g['controls']]
steps={v['id']:{s['sid'] for s in v['steps']} for v in task['vectors']}
W=lambda s:re.sub(r'\s+',' ',s or '').strip().lower()
L=['Direct','Conditional','Supporting','None','Insufficient']
def load(p):
    d={}; bad=0
    for l in open(p):
        if not l.strip(): continue
        r=json.loads(l); k=(r['control'],r['vector'])
        if k in d or k not in set(pairs) or r['label'] not in L: bad+=1; continue
        c=ctrls[r['control']]; q=W(r.get('evidence_quote',''))
        r['quote_ok']=(q in W(c['title']+' '+c['statement']+' '+c['sl5_guidance'])) if q else r['label'] in ('None','Insufficient')
        st=[x.strip() for x in (r.get('step') or '').split(',') if x.strip()]
        r['step_ok']=(bool(st) and all(x in steps[r['vector']] for x in st)) if r['label'] in L[:3] else True
        d[k]=r
    print(p,'rows',len(d),'missing',len(set(pairs)-set(d)),'bad',bad,'labels',dict(collections.Counter(r['label'] for r in d.values())),'quote fails',sum(not r['quote_ok'] for r in d.values()),'step fails',sum(not r['step_ok'] for r in d.values()),'conf',dict(collections.Counter(r['confidence'] for r in d.values())))
    return d
A=load('out/runA/map.jsonl'); B=load('out/runB/map.jsonl')
def kappa(x,y):
    n=len(x); po=sum(i==j for i,j in zip(x,y))/n; cs=set(x)|set(y); pe=sum(x.count(c)/n*y.count(c)/n for c in cs); return round(po,3),round((po-pe)/(1-pe),3) if pe<1 else None
ks=[k for k in pairs if k in A and k in B]
P={'Direct','Conditional'}; S=P|{'Supporting'}
print('inter-run 5-class',kappa([A[k]['label'] for k in ks],[B[k]['label'] for k in ks]),'binary primary',kappa([A[k]['label'] in P for k in ks],[B[k]['label'] in P for k in ks]),'binary sens',kappa([A[k]['label'] in S for k in ks],[B[k]['label'] in S for k in ks]))
final=[]
for k in ks:
    a,b=A[k]['label'],B[k]['label']
    stratum='agreed_pos' if a in P and b in P else 'agreed_neg' if a not in P and b not in P else 'contested'
    final.append({'control':k[0],'vector':k[1],'A':a,'B':b,'final':a if a==b else ('Direct/Conditional' if stratum=='agreed_pos' else 'contested' if stratum=='contested' else 'neg-mixed'),'stratum':stratum,'A_step':A[k].get('step',''),'B_step':B[k].get('step',''),'A_quote':A[k].get('evidence_quote',''),'B_quote':B[k].get('evidence_quote',''),'A_rat':A[k]['rationale'],'B_rat':B[k]['rationale'],'A_conf':A[k]['confidence'],'B_conf':B[k]['confidence']})
json.dump(final,open('out/map_final.json','w'),indent=1)
print('strata',dict(collections.Counter(f['stratum'] for f in final)))
print('label pair table',collections.Counter((f['A'],f['B']) for f in final).most_common())
for v in sorted(steps):
    fv=[f for f in final if f['vector']==v]
    print(v,'agreed_pos',[f['control'] for f in fv if f['stratum']=='agreed_pos'],'| contested',[f['control'] for f in fv if f['stratum']=='contested'],'| both>=Supporting',sum(f['A'] in S and f['B'] in S for f in fv))
# P4b-ii
none_all=[c for c in ctrls if all(A[(c,v)]['label']=='None' and B[(c,v)]['label']=='None' for v in steps)]
fam=collections.Counter(c.split('-')[0] for c in none_all); tot=collections.Counter(c.split('-')[0] for c in ctrls)
print('controls None to all 7 in both runs',len(none_all),{f:(fam[f],tot[f]) for f in tot})
noprim=[c for c in ctrls if all(f['stratum']=='agreed_neg' for f in final if f['control']==c)]
fam2=collections.Counter(c.split('-')[0] for c in noprim); print('controls with no primary positive in either run',len(noprim),{f:(fam2[f],tot[f]) for f in tot})
print('Insufficient A/B',sum(r['label']=='Insufficient' for r in A.values()),sum(r['label']=='Insufficient' for r in B.values()))
