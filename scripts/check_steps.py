import json,re,sys
W=lambda s:re.sub(r'\s+',' ',s or '').strip().lower()
v={x['id']:x for x in json.load(open('tasks/steps_task.json'))}
d=json.load(open(sys.argv[1])); fails=0; inferred=0
print('vectors',len(d),'expected',len(v),'missing',set(v)-{x['id'] for x in d})
for x in d:
    hay=W(v[x['id']]['definition']+' '+' '.join(v[x['id']]['examples'])); n=len(x['steps'])
    if not 3<=n<=6: print('STEP COUNT',x['id'],n)
    for s in x['steps']:
        if s.get('inferred'): inferred+=1; continue
        if not s['source_phrase'] or W(s['source_phrase']) not in hay: fails+=1; print('FAIL',x['id'],s['sid'],s['source_phrase'][:80])
print('steps',sum(len(x['steps']) for x in d),'inferred',inferred,'phrase fails',fails)
