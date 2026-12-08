"""Score the reviewer's blind spot-check against the sealed key. Input: JSON list of 30 rows
[{n, label, confidence, step, notes}] read from the sheet (columns B, C, D, H)."""
import json, sys, collections
from scipy.stats import binomtest
key=json.load(open('/home/claude/sealed/spotcheck_KEY.json')); rows=json.load(open(sys.argv[1]))
flags={(x['control'],x['vector']):x for x in map(json.loads,open('out/critic/flags.jsonl'))}
P={'Direct','Conditional'}; N={'agreed_pos':67,'agreed_neg':335,'contested':18}
w=lambda k,n:tuple(round(float(x),2) for x in binomtest(k,n).proportion_ci(method='wilson')) if n else None
out=[]; missing=[r['n'] for r in rows if not r.get('label')]
print('rows',len(rows),'unlabelled',missing)
for r,k in zip(rows,key):
    if not r.get('label'): continue
    a=r['label'] in P; s=k['stratum']
    m = True if s=='agreed_pos' else False if s=='agreed_neg' else None
    out.append({**k,'A_label':r['label'],'A_conf':r.get('confidence'),'A_step':r.get('step'),'A_notes':r.get('notes'),'A_pos':a,'mapper_pos':m,'error':(a!=m) if m is not None else None,
                'direction':None if m is None or a==m else ('mapper over-credit' if m and not a else 'mapper under-credit'),'critic':flags.get((k['control'],k['vector']),{}).get('verdict','not reviewed'),'exact_A':r['label']==k['A'],'exact_B':r['label']==k['B']})
json.dump(out,open('out/spotcheck_scored.json','w'),indent=1)
tot=0;var=0
for s in ('agreed_pos','agreed_neg'):
    x=[o for o in out if o['stratum']==s]; e=sum(o['error'] for o in x); n=len(x)
    print(s,'errors',e,'of',n,'rate',round(e/n,2) if n else None,'CI',w(e,n),collections.Counter(o['direction'] for o in x if o['error']))
    if n: tot+=N[s]*e/n
c=[o for o in out if o['stratum']=='contested']; print('contested: A positive',sum(o['A_pos'] for o in c),'of',len(c),'| A matches run A',sum(o['exact_A'] for o in c),'run B',sum(o['exact_B'] for o in c))
print('reweighted error rate over the 402 agreed pairs:',round(tot/402,3),'(contested pairs have no mapper answer to score)')
print('A labels',collections.Counter(o['A_label'] for o in out),'| A confidence',collections.Counter(o['A_conf'] for o in out))
print('5-class exact match with run A',sum(o['exact_A'] for o in out),'run B',sum(o['exact_B'] for o in out),'of',len(out))
print('critic verdict vs A disagreement (agreed strata):',collections.Counter((o['critic'],o['error']) for o in out if o['error'] is not None))
print('by vector errors',collections.Counter(o['vector'] for o in out if o['error']))
