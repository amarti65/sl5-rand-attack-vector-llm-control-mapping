"""Part 1c: RAND 2024 vector text = description + examples. Pages cleaned of footnotes/headers first."""
import json, re
IN='inputs/'; OUT='out/'
raw=open(IN+'rand2024.txt').read()
pages=raw.split('\f')
clean=[]
for pg in pages:
    ls=pg.split('\n')
    # cut footnote block: first line that starts at col 0 with a 2-3 digit number followed by text
    cut=len(ls)
    for i,l in enumerate(ls):
        if re.match(r'^\d{2,3}\s{1,3}\S',l): cut=i; break
    ls=ls[:cut]
    ls=[l for l in ls if not re.match(r'^\s*\d{1,3}\s*$',l) and 'Securing AI Model Weights: Preventing Theft' not in l and l.strip()!='Detailed List of Attack Vectors']
    clean+=ls
def norm(x): return re.sub(r'[^a-z]','',x.lower())
old=json.load(open(OUT+'vectors_private.json'))
ALIAS={'Intentional ML supply chain compromise':'Intentional Machine Learning Supply Chain Compromise'}
CATS=['Running Unauthorized Code','Compromising Existing Credentials','Undermining the Access Control System Itself','Bypassing Primary Security System Altogether','AI-Specific Attack Vectors','Nontrivial Access to Data or Networks','Unauthorized Physical Access to Systems','Supply Chain Attacks','Human Intelligence']
start=next(i for i,l in enumerate(clean) if norm(l)==norm('Detailed List of Attack Vectors') or 'Exploiting Vulnerabilities for Which a Patch Exists' in l)
heads={}
for k,v in old.items():
    key=norm(ALIAS.get(v['name'],v['name']))[:28]
    for i in range(start-5,len(clean)):
        l=clean[i]
        if norm(l).startswith(key) and len(l.strip())<90 and not l.startswith('  '): heads[k]=i; break
catlines=[i for i,l in enumerate(clean) if i>=start and l.strip() in CATS and not l.startswith(' ')]
appx=[i for i,l in enumerate(clean) if i>start and re.match(r'^\s*APPENDIX B\s*$',l)]
print('appendix B line',appx[:2])
bounds=sorted(list(heads.values())+catlines+appx+[len(clean)])
def tidy(t): t=re.sub(r'([a-z])-\s+([a-z])',r'\1\2',t); t=re.sub(r'([A-Za-z”\)][.,]?)\d{2,3}(?=[\s;)]|$)',r'\1',t); return re.sub(r'\s+',' ',t).strip()
out={}
for k,i in heads.items():
    end=min(b for b in bounds if b>i)
    body=clean[i+1:end]
    j=0
    while j<len(body) and body[j].strip() and len(body[j].strip())<60 and not body[j].strip().endswith('.'): j+=1
    text='\n'.join(body[j:])
    m=re.search(r'Examples?:',text); b0=re.search(r'\n\s*•\s+',text)
    cutpos=min([x.start() for x in (m,b0) if x] or [len(text)])
    desc=tidy(text[:cutpos])
    exs=[]
    if m or b0:
        for b in re.split(r'\n\s*[•–]\s+',text[cutpos:])[1:]:
            b=tidy(b)
            if b: exs.append(b)
    out[k]={'id':k,'name':old[k]['name'],'definition':desc,'examples':exs}
json.dump(out,open(OUT+'vectors_v2_private.json','w'),indent=1)
print('found',len(heads),'of',len(old))
for k in sorted(out): 
    o=out[k]; flag='' if (len(o['definition'])>150 and o['examples']) else '  <-- CHECK'
    print(k,len(o['definition']),len(o['examples']),sum(map(len,o['examples'])),flag)
