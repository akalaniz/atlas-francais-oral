"""Public build: reviewed quizzes plus explicitly authorized ORIGINAL source library."""
import argparse,json,shutil,csv
from pathlib import Path
from ingest import ROOT,FIELDS,dump
def build(workbook,publish_sources=True):
    m=json.loads((ROOT/'private_build/master.json').read_text(encoding='utf-8'))
    manifest=json.loads((ROOT/'private_build/source-manifest.json').read_text(encoding='utf-8'))
    public=[{k:c[k] for k in FIELDS} for c in m['expressions'] if c['review_status']=='reviewed']
    alternatives=json.loads((ROOT/'config/accepted-answers.json').read_text(encoding='utf-8'))
    master={c['id']:c for c in m['expressions']}
    for c in public:
        a=alternatives.get(c['id'])
        if a and a['fingerprint']==master[c['id']]['_fingerprint']:c['accepted_answers']=a['answers']
    ids={c['id'] for c in public}
    for c in public:c['related_expression_ids']=[i for i in c['related_expression_ids'] if i in ids]
    dump(ROOT/'docs/data/corpus.json',{'schema_version':1,'expressions':public,'aliases':m['aliases']})
    dump(ROOT/'docs/data/clusters.json',m['clusters']);dump(ROOT/'docs/data/pragmatics.json',m['pragmatics'])
    if not publish_sources and (ROOT/'docs/sources').exists():
        raise ValueError('Existing source library present. Build into a clean checkout or remove docs/sources explicitly before creating a source-free build.')
    if publish_sources:
        dest=ROOT/'docs/sources';dest.mkdir(parents=True,exist_ok=True)
        books=[]
        for key,info in manifest.items():
            source=Path(info['path']);folder=dest/key;folder.mkdir(exist_ok=True)
            if info.get('selected_sheets'):
                selected=json.loads((ROOT/f'private_build/sources/{key}.json').read_text(encoding='utf-8'))
                for sheet in info['selected_sheets']:
                    name=sheet+' - source values.csv'
                    with (folder/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(selected[sheet]['values'])
                    books.append({'name':name,'url':'./sources/'+key+'/'+name})
                continue
            if source.resolve()!=(folder/source.name).resolve():shutil.copy2(source,folder/source.name)
            books.append({'name':source.name,'url':'./sources/'+key+'/'+source.name})
        shutil.copy2(ROOT/'private_build/source-records.json',dest/'records.json')
        dump(dest/'index.json',{'publication':'Original sources published at the owner’s explicit request. Unverified material is reference only, not the quiz bank.','workbooks':books})
    dump(ROOT/'docs/data/build.json',{'reviewed':len(public),'unreviewed_cards':len(m['expressions'])-len(public),'google_source':'included' if 'google-fr' in manifest else 'pending','source_library':publish_sources,'policy':'Wording preserved; no censorship. Learning tiers are pedagogical, not measured frequencies.'})
    print(f'Built {len(public)} reviewed cards; source library={publish_sources}')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('workbook',type=Path);p.add_argument('--no-source-library',action='store_true');a=p.parse_args();build(a.workbook,not a.no_source_library)
