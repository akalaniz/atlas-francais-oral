import sys,unittest,tempfile,json,hashlib
from pathlib import Path
import openpyxl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import ingest
class IngestionTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.old=ingest.ROOT;ingest.ROOT=self.root
 def tearDown(self):ingest.ROOT=self.old;self.temp.cleanup()
 def book(self,name='source.xlsx',reverse=False,changed=False):
  w=openpyxl.Workbook();s=w.active;s.title='OneNote Cards';s.append(['Card ID','French','English','Italian','Spanish','Review state','Intent cluster']);rows=[['A','Ça va ?','How are you?',None,'¿Qué tal?','Reviewed seed','Greeting'],['B','Ça va !','Enough!','Basta!',None,'Unverified','Boundary']]
  if changed:rows[0][1]='Ça va bien ?'
  for r in reversed(rows) if reverse else rows:s.append(r)
  c=w.create_sheet('Candidate Index');c.append(['Candidate ID','Original annotated record']);c.append(['Q','UNVERIFIED TEST SENTINEL']);w.save(self.root/name);return self.root/name
 def test_counts_and_original_unchanged(self):
  p=self.book();before=hashlib.sha256(p.read_bytes()).hexdigest();m,r=ingest.ingest(p);self.assertEqual(r['input_cards'],2);self.assertEqual(r['reviewed'],1);self.assertEqual(r['candidate_records'],1);self.assertIsNone(m['expressions'][0]['italian']);self.assertEqual(before,hashlib.sha256(p.read_bytes()).hexdigest());self.assertNotIn('SENTINEL',json.dumps(m))
 def test_reorder_stable_and_other_source_retained(self):
  a,_=ingest.ingest(self.book());ids={c['french']:c['id'] for c in a['expressions']};b,_=ingest.ingest(self.book(reverse=True));self.assertEqual(ids,{c['french']:c['id'] for c in b['expressions']});ingest.ingest(self.book('second.xlsx',changed=True),'second');c,_=ingest.ingest(self.book());self.assertTrue(any(p['namespace']=='second' for e in c['expressions'] for p in e['_provenance']))
 def test_approval_fingerprint_invalidates_changed_content(self):
  p=self.book();m,_=ingest.ingest(p);c=m['expressions'][1];ingest.dump(self.root/'config/approvals.json',{c['id']:c['_fingerprint']});m,_=ingest.ingest(p);self.assertEqual(m['expressions'][1]['review_status'],'reviewed');w=openpyxl.load_workbook(p);w['OneNote Cards']['C3']='A different meaning';w.save(p);m,_=ingest.ingest(p);self.assertEqual(m['expressions'][1]['review_status'],'unreviewed')
 def test_unknown_layout_fails_closed(self):
  w=openpyxl.Workbook();p=self.root/'unknown.xlsx';w.save(p)
  with self.assertRaises(ValueError):ingest.ingest(p)
 def test_fr_only_preserves_languages_notes_missing_values_and_ids(self):
  w=openpyxl.Workbook();s=w.active;s.title='Fr';s.append([6,'Sp','Pt','It','En',None]);s.append(['abaisser - baisser','bajar','baixar','abbassare','to lower','Original note']);s.append(['zigouiller',None,None,None,None,None]);w.create_sheet('Italian').append(['EXCLUDED SENTINEL']);p=self.root/'verbs.xlsx';w.save(p)
  before=hashlib.sha256(p.read_bytes()).hexdigest();m,r=ingest.ingest(p,'google-fr',fr_tab=True);ids={c['french']:c['id'] for c in m['expressions']};c=m['expressions'][0];self.assertEqual(c['portuguese'],'baixar');self.assertEqual(c['_source_notes'],'Original note');self.assertEqual(r['reviewed'],0);self.assertIsNone(m['expressions'][1]['english']);self.assertEqual(before,hashlib.sha256(p.read_bytes()).hexdigest());self.assertNotIn('EXCLUDED SENTINEL',(self.root/'private_build/source-records.json').read_text());self.assertEqual(set(r['sheets']),{'Fr'})
  s.delete_rows(2,2);s.append(['zigouiller',None,None,None,None,None]);s.append(['abaisser - baisser','bajar','baixar','abbassare','to lower','Original note']);w.save(p);n,_=ingest.ingest(p,'google-fr',fr_tab=True);self.assertEqual(ids,{c['french']:c['id'] for c in n['expressions']})
 def test_duplicate_merge_survives_reimport_and_divergence(self):
  a,_=ingest.ingest(self.book());original={c['french']:c['id'] for c in a['expressions']}
  b,r=ingest.ingest(self.book('second.xlsx'),'second');self.assertEqual(len(b['expressions']),2);self.assertEqual(len(r['exact_duplicates']),2)
  c,_=ingest.ingest(self.book());self.assertEqual(original,{x['french']:x['id'] for x in c['expressions']})
  d,_=ingest.ingest(self.book(changed=True));self.assertEqual(len(d['expressions']),3);self.assertEqual(len({x['id'] for x in d['expressions']}),3)
  self.assertTrue(any(x['french']=='Ça va ?' for x in d['expressions']));self.assertTrue(any(x['french']=='Ça va bien ?' for x in d['expressions']))
if __name__=='__main__':unittest.main()
