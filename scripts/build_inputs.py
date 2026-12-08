"""Build mapper inputs from primary files: SL5 control texts, RAND 2024 vector descriptions,
and the RAND SL3 calibration reference. Reads files only."""
import json, re, sys, collections
IN='/home/claude/p4/inputs/'; OUT='/home/claude/p4/out/'
# --- vectors: RAND 2024 numbering = MWAV numbering (F17)
s=open(IN+'rand_sl3/sl3-controls-data.js').read(); j=json.loads(s[s.index('{'):s.rindex('}')+1])
mw={t['id']:t for t in j['threats_info']['threats']}
seven={'MWAV-10':'Intentional backdoors in algorithms, protocols, or products','MWAV-19':'Model extraction',
 'MWAV-22':'Side-channel attacks (including through leaked emanations; i.e., TEMPEST attacks)',
 'MWAV-27':'Evasion of physical access control systems','MWAV-28':'Penetration of physical hardware security',
 'MWAV-29':'Armed break-in','MWAV-30':'Military takeover'}
names={**{k:v['name'] for k,v in mw.items()},**seven}
lines=open(IN+'rand2024.txt').read().split('\n')
def norm(x): return re.sub(r'[^a-z]','',x.lower())
ALIAS={'Intentional ML supply chain compromise':'Intentional Machine Learning Supply Chain Compromise'}
def desc(name):
    key=norm(ALIAS.get(name,name))[:28]
    for i in range(2100,4400):
        if norm(lines[i]).startswith(key) and len(lines[i].strip())<90 and not lines[i].startswith('  '):
            out=[]; k=i+1
            # skip heading continuation lines
            while k<len(lines) and lines[k].strip() and len(lines[k].strip())<60 and not lines[k].strip().endswith('.'): k+=1
            for l in lines[k:k+60]:
                t=l.strip()
                if re.search(r'Examples?:',t): out.append(t.split('Example')[0]); break
                if re.match(r'^\d{2,3} ',t) or re.match(r'^\d+$',t) or 'Securing AI Model Weights:' in t or t=='Detailed List of Attack Vectors': continue
                if t.startswith('•'): break
                out.append(t)
            t=' '.join(out); t=re.sub(r'(\w)- ([a-z])',r'\1\2',t); return re.sub(r'\s+',' ',t).strip(), i+1
    return None,None
vec={}
for k in sorted(names):
    d,ln=desc(names[k]); vec[k]={'id':k,'name':names[k],'definition':d,'rand2024_txt_line':ln}
json.dump(vec,open(OUT+'vectors_private.json','w'),indent=1)
# --- SL5 controls
nist=json.load(open(IN+'nist_rev5_78650f02.json'))['catalog']
idx={}
def walk(cs):
    for c in cs:
        idx[c['id']]=c; walk(c.get('controls',[]))
for g in nist['groups']: walk(g.get('controls',[]))
prof=json.load(open(IN+'sl5-profile.json'))['profile']
ids=[i for imp in prof['imports'] for ic in imp['include-controls'] for i in ic['with-ids']]
setp={p['param-id']:'; '.join(p.get('values',[])) for p in prof['modify']['set-parameters']}
guid={a['control-id']:'\n'.join(pp['prose'] for ad in a['adds'] for pp in ad['parts']) for a in prof['modify']['alters']}
def ptext(c,pid):
    if pid in setp: return '['+setp[pid]+']'
    for p in c.get('params',[]):
        if p['id']==pid:
            if 'select' in p: return '[Selection: '+'; '.join(p['select'].get('choice',[]))+']'
            return '[Assignment: organization-defined '+p.get('label','')+']'
    for cc in idx.values():
        for p in cc.get('params',[]):
            if p['id']==pid: return '[Assignment: organization-defined '+p.get('label','')+']'
    return '[param '+pid+']'
def render(c,part):
    out=[]
    def rec(pt,depth):
        lab=next((p['value'] for p in pt.get('props',[]) if p['name']=='label'),'')
        pr=pt.get('prose','')
        for _ in range(4):  # params can nest inside Selection choices
            pr=re.sub(r'\{\{\s*insert:\s*param,\s*([^}\s]+)\s*\}\}',lambda m:ptext(c,m.group(1)),pr)
        if pr or lab: out.append(('  '*depth+(lab+' ' if lab else '')+pr).rstrip())
        for q in pt.get('parts',[]): rec(q,depth+1)
    rec(part,0); return '\n'.join(out).strip()
def cid(x):  # ac-2.13 -> AC-2(13)
    a,b=x.split('-'); n=b.split('.'); return a.upper()+'-'+n[0]+(f'({n[1]})' if len(n)>1 else '')
ctrls=[]
for i in ids:
    c=idx.get(i)
    if c:
        st=next((p for p in c.get('parts',[]) if p['name']=='statement'),None)
        title=c['title']; stmt=render(c,st) if st else ''
        src='NIST SP 800-53 Rev 5.2.0 OSCAL @78650f02'
    else:
        o=json.load(open(IN+'sr13_from_800-161.json')); title=o['title']; stmt=o['statement']; src=o['source']
    ctrls.append({'id':cid(i),'oscal_id':i,'family':i.split('-')[0].upper(),'title':title,'statement':stmt,'sl5_guidance':guid.get(i,''),'base_source':src})
json.dump(ctrls,open(OUT+'sl5_controls.json','w'),indent=1)
# --- calibration reference: SL5 controls ∩ RAND SL3 controls × 31 vectors
r={c['control_id'].replace(' ',''):set(c['applicable_threats']) for c in j['controls']}
ov=[c for c in ctrls if c['id'] in r]
ref=[{'control':c['id'],'vector':v,'rand_positive':v in r[c['id']]} for c in ov for v in sorted(mw)]
json.dump(ref,open(OUT+'calib_reference_all.json','w'),indent=1)
fam=collections.Counter(c['family'] for c in ctrls)
print('controls',len(ctrls),'with guidance',sum(bool(c['sl5_guidance']) for c in ctrls),'missing base',[c['id'] for c in ctrls if not c['statement']])
print('families',fam.most_common())
print('overlap',len(ov),'pairs',len(ref),'positive',sum(x['rand_positive'] for x in ref))
for k,v in vec.items(): print(k,v['rand2024_txt_line'],len(v['definition'] or ''),(v['definition'] or 'NONE')[:90])
