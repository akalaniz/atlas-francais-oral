"""Validate public data, IDs, links, review boundaries and source publication policy."""
import json,re
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
def validate(root=ROOT):
 for schema_name,data_name in [('clusters','data/clusters'),('pragmatics','data/pragmatics'),('build','data/build'),('source-index','sources/index'),('source-records','sources/records')]:
  data_path=root/f'docs/{data_name}.json'
  if not data_path.exists() and data_name.startswith('sources/'):continue
  schema=json.loads((root/f'schemas/{schema_name}.schema.json').read_text(encoding='utf-8'));Draft202012Validator.check_schema(schema)
  Draft202012Validator(schema).validate(json.loads(data_path.read_text(encoding='utf-8')))
 schema=json.loads((root/'schemas/corpus.schema.json').read_text(encoding='utf-8'))
 Draft202012Validator.check_schema(schema)
 corpus=json.loads((root/'docs/data/corpus.json').read_text(encoding='utf-8'));Draft202012Validator(schema).validate(corpus)
 cards=corpus['expressions'];ids={c['id'] for c in cards};assert len(ids)==len(cards),'Duplicate IDs'
 clusters=json.loads((root/'docs/data/clusters.json').read_text(encoding='utf-8'));cids={c['id'] for c in clusters};assert len(cids)==len(clusters)
 for c in clusters:assert set(c)=={'id','name','axis'} and c['axis'] in ['intent','construction','category']
 for c in cards:
  assert c['review_status']=='reviewed';assert set(c['semantic_cluster_ids'])<=cids;assert set(c['related_expression_ids'])<=ids
  assert '_provenance' not in c and '_fingerprint' not in c
 prag=json.loads((root/'docs/data/pragmatics.json').read_text(encoding='utf-8'))
 for p in prag:assert p['id'] in ids and all(isinstance(p[k],str) and p[k] for k in ['french','english','scenario','force','alternative'])
 for file in (root/'docs').rglob('*'):
  if not file.is_file():continue
  assert file.suffix not in ['.env','.pem','.key','.ps1','.py'],f'Unexpected public file: {file}'
  assert file.name not in ['master.json','approvals.json','ingestion-report.json','atlas-progress.json']
  if file.suffix in ['.html','.js','.json','.css']:
   text=file.read_text(encoding='utf-8');assert not re.search(r'(?:ghp_|github_pat_|sk-proj-)[A-Za-z0-9_]{20,}',text),'Credential pattern detected'
 print(f'Validated {len(cards)} reviewed expressions, {len(clusters)} clusters, {len(prag)} pragmatic situations.')
if __name__=='__main__':validate()
