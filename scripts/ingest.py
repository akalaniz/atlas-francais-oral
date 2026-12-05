"""Repeatable source ingestion. Nothing in this module rewrites an input workbook."""
import argparse, hashlib, json, re, unicodedata
from collections import defaultdict, Counter
from difflib import SequenceMatcher
from pathlib import Path
import openpyxl

ROOT=Path(__file__).resolve().parents[1]
FIELDS='id french english italian spanish portuguese core_chunk semantic_cluster_ids communicative_intent register pragmatic_meaning emotional_tone social_context example_sentence example_translation learning_tier source_type review_status related_expression_ids'.split()
def norm(s):
    return re.sub(r'[^\w]+',' ',unicodedata.normalize('NFKC',str(s or '')).casefold().replace('’',"'")).strip()
def uid(prefix,text):return prefix+'-'+hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]
def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
def inventory(path,selected=None):
    w=openpyxl.load_workbook(path,read_only=True,data_only=True)
    sheets={}
    try:
        for s in w:
            if selected and s.title not in selected:continue
            rows=[list(r) for r in s.values]
            while rows and not any(v is not None for v in rows[-1]):rows.pop()
            header_index=2 if s.title=='Your 5 Examples' else 0
            sheets[s.title]={'rows':len(rows),'columns':max((len(r) for r in rows),default=0),'nonempty_rows':sum(any(v is not None for v in r) for r in rows),'headers':rows[header_index] if len(rows)>header_index else [],'values':rows}
    finally:
        w.close()
    return sheets
def ingest(path,namespace='primary',mapping=None,fr_tab=False):
    original_sheets=inventory(path,['Fr'] if fr_tab else None);sheets=original_sheets
    if fr_tab:
        if 'Fr' not in sheets:raise ValueError('Required worksheet Fr is missing')
        if sheets['Fr']['headers'][1:5]!=['Sp','Pt','It','En']:raise ValueError('Fr layout changed: expected B:E headers Sp, Pt, It, En')
    if mapping:
        sheets={}
        for source,spec in mapping.items():
            if source not in original_sheets:raise ValueError(f'Mapped worksheet missing: {source}')
            info=dict(original_sheets[source]);headers=[spec.get('columns',{}).get(h,h) for h in info['headers']]
            info['headers']=headers;info['values']=[headers]+info['values'][1:];sheets[spec['sheet']]=info
    if not fr_tab and not set(sheets)&{'1000 Phrases','250 Core Chunks','Semantic Clusters','OneNote Cards'}:raise ValueError('Unrecognized workbook: run --inspect-only, then provide --mapping; nothing imported.')
    cards=[]; clusters={}; prag=[]; rejected=[]; prior_order={}
    old_path=ROOT/'private_build/master.json'
    if old_path.exists():
        old=json.loads(old_path.read_text(encoding='utf-8'))
        prior_order={c['id']:i for i,c in enumerate(old['expressions'])}
        clusters={c['id']:c for c in old['clusters']}
    approvals_path=ROOT/'config/approvals.json'
    approvals=json.loads(approvals_path.read_text(encoding='utf-8')) if approvals_path.exists() else {}
    def cluster(label,axis='intent',key=None):
        if not label:return None
        cid=key or uid('c',axis+norm(label))
        clusters.setdefault(cid,{'id':cid,'name':label,'axis':axis})
        return cid
    def rows(sheet,required):
        if sheet not in sheets:return []
        info=sheets[sheet];headers=info['headers']
        missing=set(required)-set(headers)
        if missing:raise ValueError(f'{sheet}: missing columns {missing}; inspect and map this layout explicitly')
        return [(i+2,dict(zip(headers,row))) for i,row in enumerate(info['values'][1:]) if any(v is not None for v in row)]
    for _,r in rows('Coverage Map',['Cluster ID','Communicative intent']):cluster(r['Communicative intent'],key=r['Cluster ID'])
    for name in ['Prendre','Mettre','Faire','Tenir','Rendre','Passer','Avoir','Donner','En, y, ça','Other constructions']:cluster(name,'construction')
    def construction(chunk):
        n=norm(chunk)
        matches=[cluster(verb.title(),'construction') for verb in ['prendre','mettre','faire','tenir','rendre','passer','avoir','donner'] if verb in n.split()]
        return matches or [cluster('En, y, ça' if set(n.split())&{'en','y','ça'} else 'Other constructions','construction')]
    def add(sheet,row,r,key,fr,en,it=None,es=None,**kw):
        if not fr or not isinstance(fr,str):rejected.append({'sheet':sheet,'row':row,'reason':'Missing French'});return
        c={k:None for k in FIELDS};c.update(id=uid('e',namespace+'|'+sheet+'|'+str(key)),french=fr,english=en,italian=it,spanish=es,semantic_cluster_ids=[],related_expression_ids=[],source_type='generated',review_status='unreviewed')
        c.update(kw)
        c['semantic_cluster_ids']=[x for x in c['semantic_cluster_ids'] if x]
        if c['core_chunk']:c['semantic_cluster_ids'].extend(construction(c['core_chunk']))
        c['semantic_cluster_ids']=list(dict.fromkeys(c['semantic_cluster_ids']))
        fp=digest({k:v for k,v in c.items() if k not in ['id','review_status','related_expression_ids']})
        if approvals.get(c['id'])==fp:c['review_status']='reviewed'
        c['_fingerprint']=fp;c['_provenance']=[{'namespace':namespace,'file':path.name,'sheet':sheet,'row':row,'source_key':key,'original':r}]
        cards.append(c)
    if fr_tab:
        for row,values in enumerate(sheets['Fr']['values'][1:],2):
            if not any(v is not None for v in values):continue
            r=(values+[None]*6)[:6];fr,es,pt,it,en,note=r
            # No source IDs exist here. Content-derived keys survive reordering;
            # an edited source row is a new identity, never an invented ID column.
            key=digest(values)
            add('Fr',row,{'cells':values},key,fr,en,it,es,portuguese=pt,source_type='unknown',semantic_cluster_ids=[cluster('French verb notes','category')])
            if isinstance(fr,str):cards[-1]['_source_notes']=note
    for row,r in rows('1000 Phrases',['ID','French phrase','Natural English','Core chunk']):
        add('1000 Phrases',row,r,r['ID'],r['French phrase'],r['Natural English'],core_chunk=r['Core chunk'],register=r.get('Register'),learning_tier=r.get('Learning tier'),semantic_cluster_ids=[cluster(r.get('Category'),'category')])
    for row,r in rows('250 Core Chunks',['ID','Core chunk','Natural English']):
        add('250 Core Chunks',row,r,r['ID'],r['Core chunk'],r['Natural English'],core_chunk=r['Core chunk'],register=r.get('Register'),learning_tier=r.get('Learning tier'),example_sentence=r.get('Example'),example_translation=r.get('Example translation'),semantic_cluster_ids=[cluster(r.get('Category'),'category')])
    for row,r in rows('Semantic Clusters',['Card ID','French','English baseline','Cluster ID']):
        add('Semantic Clusters',row,r,r['Card ID'],r['French'],r['English baseline'],r.get('Italian'),r.get('Spanish'),register=r.get('Register'),pragmatic_meaning=r.get('Pragmatic force'),social_context=r.get('Social situation'),communicative_intent=r.get('Communicative intent'),semantic_cluster_ids=[cluster(r.get('Communicative intent'),key=r['Cluster ID'])])
    for row,r in rows('OneNote Cards',['Card ID','French','English','Review state']):
        add('OneNote Cards',row,r,r['Card ID'],r['French'],r['English'],r.get('Italian'),r.get('Spanish'),register=r.get('Register'),pragmatic_meaning=r.get('Pragmatics'),communicative_intent=r.get('Intent cluster'),semantic_cluster_ids=[cluster(r.get('Intent cluster'))],source_type='user_discovered',review_status='reviewed' if str(r['Review state']).startswith('Reviewed seed') else 'unreviewed')
    for row,r in rows('Pragmatics Lab',['French cue','English cue','Scenario','Likely force','Response / alternative']):
        key=uid('p',namespace+'|'+r['French cue']+'|'+r['Scenario'])
        add('Pragmatics Lab',row,r,key,r['French cue'],r['English cue'],social_context=r['Scenario'],pragmatic_meaning=r['Likely force'],review_status='reviewed')
        prag.append({'id':cards[-1]['id'],'french':r['French cue'],'english':r['English cue'],'scenario':r['Scenario'],'force':r['Likely force'],'alternative':r['Response / alternative'],'review_status':'reviewed'})
    # Keep each source before merging so updating one cannot retain stale fields
    # from an earlier merged duplicate, or discard another source's provenance.
    dump(ROOT/f'private_build/cards/{namespace}.json',{'expressions':cards,'pragmatics':prag})
    cards=[];prag=[]
    for file in sorted((ROOT/'private_build/cards').glob('*.json')):
        bundle=json.loads(file.read_text(encoding='utf-8'));cards+=bundle['expressions'];prag+=bundle['pragmatics']
    cards.sort(key=lambda c:prior_order.get(c['id'],10**9))
    # Exact duplicates merge only when linguistic AND pragmatic fields agree.
    exact={};merged=[];duplicates=[]
    for c in cards:
        key=tuple(norm(c.get(k)) for k in ['french','english','italian','spanish','portuguese','register','pragmatic_meaning','social_context','core_chunk','communicative_intent','emotional_tone','example_sentence','example_translation','learning_tier','_source_notes'])
        if key in exact:
            base=exact[key];base['_provenance']+=c['_provenance'];base['semantic_cluster_ids']=sorted(set(base['semantic_cluster_ids']+c['semantic_cluster_ids']));duplicates.append({'kept':base['id'],'alias':c['id']})
            if c['review_status']=='reviewed':base['review_status']='reviewed'
        else:exact[key]=c;merged.append(c)
    groups=defaultdict(list)
    for c in merged:groups[norm(c['french'])].append(c)
    conflicts=[]
    for group in groups.values():
        if len(group)>1:
            for c in group:c['related_expression_ids']=[x['id'] for x in group if x!=c]
            for lang in ['english','italian','spanish']:
                if len({norm(x[lang]) for x in group if x[lang]})>1:conflicts.append({'ids':[x['id'] for x in group],'language':lang,'status':'Review possible translation conflict or contextual variant; no automatic merge'})
    buckets=defaultdict(list)
    for c in merged:
        n=norm(c['french']);buckets[n[:4]].append(c)
    near=[]
    for bucket in buckets.values():
        for i,a in enumerate(bucket):
            for b in bucket[i+1:]:
                x,y=norm(a['french']),norm(b['french'])
                if x!=y and SequenceMatcher(None,x,y).ratio()>=.88:near.append([a['id'],b['id']])
    aliases={d['alias']:d['kept'] for d in duplicates}
    for p in prag:p['id']=aliases.get(p['id'],p['id'])
    prag=list({p['id']:p for p in prag}.values())
    model={'schema_version':1,'expressions':merged,'clusters':list(clusters.values()),'pragmatics':prag,'aliases':duplicates}
    report={'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'sheets':{k:{a:b for a,b in v.items() if a!='values'} for k,v in sheets.items()},'input_cards':len(cards),'canonical_cards':len(merged),'reviewed':sum(c['review_status']=='reviewed' for c in merged),'exact_duplicates':duplicates,'near_duplicates':near,'translation_review':conflicts,'rejected':rejected,'candidate_records':max(0,sheets.get('Candidate Index',{}).get('rows',1)-1),'raw_records':max(0,sheets.get('Raw OneNote',{}).get('rows',1)-1),'google_source':'Fr worksheet imported from authorized local export' if fr_tab else 'See source manifest'}
    dump(ROOT/'private_build/master.json',model)
    dump(ROOT/f'private_build/sources/{namespace}.json',original_sheets)
    manifest_path=ROOT/'private_build/source-manifest.json';manifest=json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {}
    manifest[namespace]={'path':str(path.resolve()),'sha256':report['source_sha256']}
    if fr_tab:manifest[namespace]['selected_sheets']=['Fr']
    dump(manifest_path,manifest)
    combined={}
    for key in manifest:
        source=json.loads((ROOT/f'private_build/sources/{key}.json').read_text(encoding='utf-8'))
        combined.update({name if key=='primary' else key+' / '+name:info for name,info in source.items()})
    dump(ROOT/'private_build/source-records.json',combined);dump(ROOT/'private_build/ingestion-report.json',report);dump(ROOT/f'private_build/reports/{namespace}.json',report)
    return model,report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('workbook',type=Path);p.add_argument('--namespace',default='primary');p.add_argument('--inspect-only',action='store_true');p.add_argument('--mapping',type=Path);p.add_argument('--fr-tab',action='store_true');a=p.parse_args()
    if not re.fullmatch(r'[a-z0-9_-]+',a.namespace):raise SystemExit('Namespace must use lowercase letters, digits, hyphens or underscores')
    if a.inspect_only:
        inv=inventory(a.workbook,['Fr'] if a.fr_tab else None);dump(ROOT/'private_build/inspection.json',{k:{x:y for x,y in v.items() if x!='values'} for k,v in inv.items()});print('Inspection saved; no corpus changed.')
    else:
        _,r=ingest(a.workbook,a.namespace,json.loads(a.mapping.read_text(encoding='utf-8')) if a.mapping else None,a.fr_tab);print(json.dumps({k:r[k] for k in ['input_cards','canonical_cards','reviewed','candidate_records','raw_records']}))
