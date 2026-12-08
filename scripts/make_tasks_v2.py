"""Build v2 task files from frozen steps. Same sealed calibration sample (seed 20261206)."""
import json, collections
ctrls={c['id']:c for c in json.load(open('out/sl5_controls.json'))}
vec=json.load(open('out/vectors_v2_private.json'))
steps={s['id']:[{'sid':x['sid'],'step':x['step']} for x in s['steps']] for s in json.load(open('out/steps_frozen.json'))}
def ctx(cids): return [{k:ctrls[c][k] for k in ('id','title','statement','sl5_guidance')} for c in cids]
def vx(vids): return [{'id':v,'name':vec[v]['name'],'definition':vec[v]['definition'],'examples':vec[v]['examples'],'steps':steps[v]} for v in vids]
old=json.load(open('tasks/calibration_task.json'))['pairs']
g=collections.OrderedDict()
for p in old: g.setdefault(p['vector'],[]).append(p['control'])
g=collections.OrderedDict(sorted(g.items()))
json.dump({'groups':[{'vector':v,'controls':cs} for v,cs in g.items()],'controls':ctx(sorted({p['control'] for p in old})),'vectors':vx(list(g))},open('tasks/calibration_task_v2.json','w'),indent=1)
seven=['MWAV-10','MWAV-19','MWAV-22','MWAV-27','MWAV-28','MWAV-29','MWAV-30']
json.dump({'groups':[{'vector':v,'controls':list(ctrls)} for v in seven],'controls':ctx(list(ctrls)),'vectors':vx(seven)},open('tasks/mapping_task_v2.json','w'),indent=1)
secs=json.load(open('out/sl5_narrative_sections.json'))
json.dump({'groups':[{'vector':v,'sections':[s['id'] for s in secs]} for v in seven],'sections':secs,'vectors':vx(seven)},open('tasks/narrative_task.json','w'),indent=1)
print('calib pairs',sum(len(c) for c in g.values()),'vectors',len(g),'| mapping',7*len(ctrls),'| narrative',7*len(secs))
