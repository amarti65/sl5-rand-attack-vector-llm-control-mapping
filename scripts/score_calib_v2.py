"""Score the calibration run against RAND SL3 labels. Evidence quotes checked as exact substrings
(whitespace-normalized) of the control's title/statement/guidance."""
import json, re, math, collections, sys
run=[json.loads(l) for l in open(sys.argv[1]) if l.strip()]
ref={(r['control'],r['vector']):r['rand_positive'] for r in json.load(open('/home/claude/sealed/calib_sample_WITH_LABELS.json'))}
ctrls={c['id']:c for c in json.load(open('out/sl5_controls.json'))}
W=lambda s:re.sub(r'\s+',' ',s or '').strip().lower()
def wilson(k,n,z=1.96):
    if n==0: return (float('nan'),)*2
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (c-h,c+h)
seen=set(); bad=[]; rows=[]
for r in run:
    key=(r['control'],r['vector'])
    if key not in ref or key in seen: bad.append(('unknown_or_dup',key)); continue
    seen.add(key); c=ctrls[r['control']]
    hay=W(c['title']+' '+c['statement']+' '+c['sl5_guidance']); q=W(r.get('evidence_quote',''))
    ok = (q in hay) if q else (r['label'] in ('None','Insufficient'))
    rows.append({**r,'rand':ref[key],'quote_ok':ok,'step_ok':bool(r.get('step')) or r['label'] in ('None','Insufficient')})
missing=set(ref)-seen
print('rows',len(rows),'missing',len(missing),'bad',len(bad))
print('labels',collections.Counter(r['label'] for r in rows))
print('quote check fails',sum(not r['quote_ok'] for r in rows))
for name,posset in [('primary D+C',{'Direct','Conditional'}),('sensitivity D+C+S',{'Direct','Conditional','Supporting'})]:
    tp=sum(r['label'] in posset and r['rand'] for r in rows); fp=sum(r['label'] in posset and not r['rand'] for r in rows)
    fn=sum(r['label'] not in posset and r['rand'] for r in rows); tn=sum(r['label'] not in posset and not r['rand'] for r in rows)
    n=tp+fp+fn+tn; acc=(tp+tn)/n; pe=((tp+fp)*(tp+fn)+(fn+tn)*(fp+tn))/n/n; kap=(acc-pe)/(1-pe)
    print(f"{name}: TP {tp} FP {fp} FN {fn} TN {tn} | acc {acc:.2f} {tuple(round(x,2) for x in wilson(tp+tn,n))} | kappa {kap:.2f} | precision {tp/(tp+fp) if tp+fp else float('nan'):.2f} {tuple(round(x,2) for x in wilson(tp,tp+fp))} | recall {tp/(tp+fn):.2f} {tuple(round(x,2) for x in wilson(tp,tp+fn))}")
print('label x RAND:',collections.Counter((r['label'],r['rand']) for r in rows))
print('conf:',collections.Counter(r['confidence'] for r in rows),'Insufficient',sum(r['label']=='Insufficient' for r in rows))
json.dump(rows,open('out/calib_v2_scored.json','w'),indent=1)
print('step missing on positive/supporting',sum(not r['step_ok'] for r in rows))
