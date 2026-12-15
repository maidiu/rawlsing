"""Independent evidence rebase court, not a new B judgment or organism run."""
from pathlib import Path
import os,json,zipfile,tempfile,shutil
from neighbor_mine import conn,sha
from neighbor_mine_org import validate,current,participant_bindings
from neighbor_mine_actual import view
b=Path(__file__).resolve().parent;lock=sha((b/'r2_source_locks.json').read_bytes());m=validate(b,lock)
r=json.loads((b/'b13_receive_lock.json').read_text());p=Path(os.environ['NM_B13_EVIDENCE']);assert sha(p.read_bytes())==r['archive_sha256'];d=json.loads(zipfile.ZipFile(p).read('B13_delta.json'))
c=conn(b/'neighbor_mine.sqlite');assert all(current(c,i)['version']==v for i,v in d['expected_before_versions'].items());assert len(d['expected_before_versions'])==45
for t,rows in d['rows'].items():assert {tuple(x) for x in rows}<=set(c.execute('SELECT * FROM '+t)),t
print('B13 all 45 exact before pins and 50/50/50/145 original independent delta rows exact on enlarged current graph PASS')
for i in ['JUDGMENT:R87:B13:triadic_repeat','JUDGMENT:R87:B13:R24_existing']:assert current(c,i)['grade']=='INDEPENDENT_EXACT_SCOPE_EXECUTION_JUDGMENT'
for i in ['CORRESPONDENCE:R87:B13:NEIGHBOR-A:NEI-A-R024','CORRESPONDENCE:R87:B13:NEIGHBOR-A:NEI-A-R024.C01']:assert current(c,i,True)['payload']['judgment']=='UNASSESSED_TARGET_RELATION'
assert current(c,'ACTUAL-REL:R87:OTHER:triadic_later_recruitment_adverse')['grade']=='ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_ADVERSE'
assert any(x['id']=='ACTUAL-REL:R87:B13:cross_object_end_refunctioning' for x in view(c,'CO-B:B-CO-R037.03',limit=30)['focused_relations_and_correspondence'])
print('Independent judgments distinct; visitor-specific unassessed retained; actual source-to-spec query PASS')
c.close()
def red(msg):
 try:validate(b,lock)
 except ValueError as e:assert msg in str(e),(msg,str(e));print('REFUSED',msg)
 else:raise AssertionError('accepted '+msg)
with tempfile.TemporaryDirectory() as t:
    q=Path(t)/'wrong.zip';os.environ['NM_B13_EVIDENCE']=str(q);red('B13_EVIDENCE_ARCHIVE_REQUIRED');q.write_bytes(p.read_bytes()+b' ');red('B13_EVIDENCE_ARCHIVE_HASH')
os.environ['NM_B13_EVIDENCE']=str(p);validate(b,lock);print('B13 evidence restored; exact full derivation PASS')
