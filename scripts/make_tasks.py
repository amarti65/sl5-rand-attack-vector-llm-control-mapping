"""Draw the calibration sample (seed 20261206, 50 pos / 50 neg) and write blinded task files."""
import json, random
ref=json.load(open('out/calib_reference_all.json'))
ctrls={c['id']:c for c in json.load(open('out/sl5_controls.json'))}
vec=json.load(open('out/vectors_private.json'))
rng=random.Random(20261206)
pos=[r for r in ref if r['rand_positive']]; neg=[r for r in ref if not r['rand_positive']]
samp=rng.sample(pos,50)+rng.sample(neg,50); rng.shuffle(samp)
json.dump(samp,open('out/calib_sample_WITH_LABELS.json','w'),indent=1)   # never given to a mapper
def ctx(cids): return [{k:ctrls[c][k] for k in ('id','title','statement','sl5_guidance')} for c in cids]
def vx(vids): return [{'id':v,'name':vec[v]['name'],'definition':vec[v]['definition']} for v in vids]
pairs=[{'control':r['control'],'vector':r['vector']} for r in samp]
json.dump({'pairs':pairs,'controls':ctx(sorted({p['control'] for p in pairs})),'vectors':vx(sorted({p['vector'] for p in pairs}))},open('tasks/calibration_task.json','w'),indent=1)
seven=['MWAV-10','MWAV-19','MWAV-22','MWAV-27','MWAV-28','MWAV-29','MWAV-30']
mp=[{'control':c,'vector':v} for c in ctrls for v in seven]
json.dump({'pairs':mp,'controls':ctx(list(ctrls)),'vectors':vx(seven)},open('tasks/mapping_task.json','w'),indent=1)
print('calib pairs',len(pairs),'controls',len({p['control'] for p in pairs}),'vectors',len({p['vector'] for p in pairs}))
print('mapping pairs',len(mp))
