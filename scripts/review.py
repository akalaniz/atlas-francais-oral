"""Approve specific inspected cards, bound to their current content fingerprint."""
import argparse,json
from ingest import ROOT,dump
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('ids',nargs='+');p.add_argument('--reason',required=True);a=p.parse_args()
 m=json.loads((ROOT/'private_build/master.json').read_text(encoding='utf-8'));known={c['id']:c for c in m['expressions']}
 if set(a.ids)-known.keys():raise SystemExit('Unknown card ID; nothing approved')
 path=ROOT/'config/approvals.json';approvals=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
 for id in a.ids:approvals[id]=known[id]['_fingerprint']
 dump(path,approvals)
 log=ROOT/'private_build/review-log.json';history=json.loads(log.read_text(encoding='utf-8')) if log.exists() else []
 history.append({'ids':a.ids,'reason':a.reason});dump(log,history)
 print(f'Approved {len(a.ids)} current fingerprints. Re-run ingest and build.')
