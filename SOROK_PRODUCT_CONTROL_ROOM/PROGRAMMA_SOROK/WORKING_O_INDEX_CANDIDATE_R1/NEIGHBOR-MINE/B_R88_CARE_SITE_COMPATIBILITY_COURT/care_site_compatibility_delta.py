from pathlib import Path
from hashlib import sha1,sha256
import sys
p=Path(sys.argv[1])/'um_sorok_organism'/'care_commitment_genesis.py'
b=p.read_bytes()
def git_id(b):return sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
if git_id(b)!='fb8eb7c9deb39a36774305e6482c41727f14b66c':raise ValueError('wrong input blob')
s=b.decode()
for old,new,n in [('def _qualified_care_sources(actor,row):','def _qualified_care_sources(actor,row,site):',1),('source=_qualified_care_sources(actor,row)','source=_qualified_care_sources(actor,row,received[\'location\'])',1),('sources=_qualified_care_sources(actor,row)','sources=_qualified_care_sources(actor,row,site)',1),('if not _qualified_care_sources(actor,row):continue','if not _qualified_care_sources(actor,row,site):continue',1),('qualified by the caller; historical contribution locations are conserved.','qualified by the caller; historical contribution locations are conserved.\n    The retained site argument denotes the later encounter, not an origin filter.',1)]:
    if s.count(old)!=n:raise ValueError((old,s.count(old)))
    s=s.replace(old,new)
p.write_bytes(s.encode());print(git_id(s.encode()),sha256(s.encode()).hexdigest())
