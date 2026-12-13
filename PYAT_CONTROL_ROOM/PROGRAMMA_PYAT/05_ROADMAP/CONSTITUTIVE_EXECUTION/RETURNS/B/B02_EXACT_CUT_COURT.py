"""Independent CEI-B source-replay court; no survey, native grant, or real checkout.
Run in detached directory with exact transported blobs and explicit replay bin/git, bin/gh.
Actual A/owner implementation files are unmodified; their external inputs are replayed.
"""
from pathlib import Path
import sys, json, subprocess, time, os, hashlib, statistics
from collections import Counter
from unittest.mock import patch
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'a_exact'))
import cei_slice as a
EXPECTED={'INDEX.jsonl':(782,68),'FUNCTION_PARITY.jsonl':(150,50),'COMPONENT_STATUS.jsonl':(62,49),'CURRENT_SEAM_STATES.jsonl':(82,32)}
R=ROOT/'resolver'; C=ROOT/'cuts'/a.CANDIDATE; G=ROOT/'cuts'
def read(c,f):return (G/c/f).read_bytes()
assert a.blob((ROOT/'a_exact/cei_slice.py').read_bytes())=='abde467c14119079ded277a4bdbddd7015e1df02'
assert a.blob((R/a.RESOLVER_PATH).read_bytes())==a.RESOLVER_BLOB
for f,(_,old,new) in a.TABLES.items():
 assert a.blob(read(a.BASE,f))==old and a.blob(read(a.CANDIDATE,f))==new

def replay(root,*args):
 assert len(args)==2 and args[0]=='show'; cut,path=args[1].split(':',1)
 return read(cut,Path(path).name)

def timed(fn,n=7):
 samples=[]; value=None
 for _ in range(n):
  t=time.perf_counter(); value=fn(); samples.append((time.perf_counter()-t)*1000)
 return value, round(statistics.median(samples),3)

# Verify complete cut using A's actual read_cut, then exact bytes for every row.
with patch.object(a,'git',replay):
 (base,_),bt=timed(lambda:a.read_cut(ROOT,a.BASE,0))
 (cand,_),ct=timed(lambda:a.read_cut(ROOT,a.CANDIDATE,1))
for f,(n,m) in EXPECTED.items():
 d=a.delta(base[f],cand[f]);assert d['rows']==[n,n] and len(d['changed'])==m and not d['added'] and not d['removed']
 for c,dct in [(a.BASE,base),(a.CANDIDATE,cand)]:assert b''.join(v[0] for v in dct[f].values())==read(c,f)
print('ALL_8_EXACT_BLOB_LOSSLESS_AND_COMPARE_PASS')

# 5 identities x 3 projections x 2 source cuts; required fields, no authority.
projections=0; omitted=[]
for c,dct in [(a.BASE,base),(a.CANDIDATE,cand)]:
 for id in a.SLICE:
  row=dct['CURRENT_SEAM_STATES.jsonl'][id]; native=row[1]
  for view in ('INTENT','STATE','BUILD'):
   result=a.project(row,view);assert result['id']==id and result['view']==view
   assert result['execution_authorized'] is False and result['production_certified'] is False
   if view=='INTENT':assert result['requiredness']==native['original_requiredness'] and result['predicate']==native['original_predicate']
   if view in ('STATE','BUILD'):assert result['actual']==native['actual']
   projections+=1
  if c==a.CANDIDATE:
   s=native['functional_succession_r3'];p=a.project(row,'BUILD')
   omitted.append({'id':id,'frontier_paths':len(s['frontier']),'project_has_frontier':'frontier' in p,'has_scope':'scope' in p,'has_receipts':'receipts' in p,'has_field_disposition':'field_authority_input_disposition' in p,'raw_bytes':len(row[0]),'build_projection_bytes':len(json.dumps(p,ensure_ascii=False).encode())})
print('PROJECTIONS_PASS',projections)
print('BUILD_OMISSIONS',json.dumps(omitted))
# The same concrete question: exact original retained C11, issued I03 packet, scope and real reader.
# This is a direct lookup vs candidate full-slice preloading, not human cognitive speed.
ids=['S-C11','S-I03','S-BATCH']; raw=read(a.CANDIDATE,'CURRENT_SEAM_STATES.jsonl')
def manual():
 out={}
 for line in raw.splitlines():
  r=json.loads(line)
  if r['edge_id'] in ids:
   s=r['functional_succession_r3'];out[r['edge_id']]={k:s.get(k) for k in ('scope','frontier','compatibility','remaining','receipts','r4_successor','field_authority_input_disposition','current_work_disposition')}
 return out
m,mt=timed(manual)
assert set(m)==set(ids)
print('MEASURED_LOCAL',json.dumps({'total_source_bytes':sum(len(read(c,f)) for c in (a.BASE,a.CANDIDATE) for f in a.TABLES),'median_ms_7_a_base':bt,'median_ms_7_a_cand':ct,'median_ms_7_direct_candidate_seam_scan':mt,'manual_dossier_bytes':len(json.dumps(m,ensure_ascii=False).encode()),'note':'A in-process exact pinned read_cut replay; direct scan only one already-authenticated seam file; no live network/human/cold OS-cache claim'}))
# Native resolver full function CLI, exact code, replayed external pins only.
env=os.environ.copy();env.update(CEI_B_REPLAY_ROOT=str(ROOT),PATH=str(ROOT/'bin')+':'+env['PATH'])
rr=[]
for ident in ('ASTRA:IF:N3:N10E:2','S-C11','S-I03','S-I05','S-BATCH','S-F1F4','S-F6'):
 cmd=[sys.executable,str(R/a.RESOLVER_PATH),'--operation','functional-succession','--g4-root',str(C),'--seam',ident]
 t=time.perf_counter();p=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=30);v=json.loads(p.stdout)
 assert p.returncode==2 and v['status']=='HQ_CURRENTNESS_HOLD' and v['execution_authorized'] is False and v['holds']==['PROTECTED_BASELINE_DRIFT:'+a.BASE],(ident,p.returncode,v)
 rr.append({'seam':ident,'exit':p.returncode,'holds':v['holds'],'seconds':round(time.perf_counter()-t,3),'stdout_bytes':len(p.stdout.encode()),'stdout_sha256':hashlib.sha256(p.stdout.encode()).hexdigest()})
print('EXACT_OWNER_RESOLVER_REPLAY_7_PASS',json.dumps(rr))
# Adverse code behavior: authentic but malicious/unexpected JSON can contain duplicate fields.
raw=b'{"id":"first","id":"last","v":1}\n'; result=a.load(raw,'id',a.blob(raw));assert list(result)==['last']
print('ADVERSE_DUPLICATE_JSON_MEMBER_ACCEPTED: exact pinned current input not implicated; future authorized pin containing duplicate member can hide earlier identity')
# Existing fixture check: actual current inputs use no duplicate JSON members (nested too).
def no_dupes(pairs):
 r={}
 for k,v in pairs:
  if k in r:raise ValueError('duplicate member:'+k)
  r[k]=v
 return r
for c in (a.BASE,a.CANDIDATE):
 for f in a.TABLES:
  for l in read(c,f).splitlines():json.loads(l,object_pairs_hook=no_dupes)
print('ACTUAL_2152_ROWS_NO_DUPLICATE_JSON_MEMBER_PASS')
# semantic strictness: no true/different conflation for actual source rows; test prospective edge case.
r1=b'{"id":"a","v":true}\n';r2=b'{"id":"a","v":1}\n';assert a.delta(a.load(r1,'id',a.blob(r1)),a.load(r2,'id',a.blob(r2)))['changed']==[]
print('ADVERSE_BOOLEAN_INTEGER_EQUALITY: Python value equality collapses true vs 1; prospective strict type distinction')
# Check exact real changed count with strict structural canonical JSON equality.
for f,(_,n) in EXPECTED.items():
 d1,d2=base[f],cand[f];strict=sum(json.dumps(d1[k][1],sort_keys=True,ensure_ascii=False,separators=(',',':'))!=json.dumps(d2[k][1],sort_keys=True,ensure_ascii=False,separators=(',',':')) for k in d1.keys()&d2.keys());assert strict==n,(f,strict,n)
print('ACTUAL_199_CHANGES_UNAFFECTED_BY_PYTHON_EQUALITY_PASS')
