"""R88 exact R87-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R87','R88').replace('r87','r88')
# Native transformation object IDs are stable, not revision labels.
tail=rep(tail,'TRANSFORMATION:R88:','TRANSFORMATION:R87:')
tail=rep(tail,'==1444','==1446')
tail=rep(tail,'(19965,27269,91598)','(19965,27318,91883)')
tail=rep(tail,'Reciprocal historically constituted powers through independent care, own solicitation and received relief or unfinished response, with distinct adult and child historical organization.','Actual reciprocal acquisition entering later independently elected activity and new bodily receipt; temporal lapse, particular work-care and renewed solicitation.')
tail=rep(tail,'R88 exact R86-base receiving; H516/H518/H520 raw 91 each mode, B14/B15 independent, IE148/149/150 named steps, R40 owner attributed and HB secondary coverage reported; no grade or protected change.','R88 exact R87-base receiving; R87/R88 independent actual reciprocal acquisition and subsequent action, B19/20 independent, C child detached attributed plus exact source, HB78 component, H13 exact source; no grade or protected change.')
prefix='"""R88 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="06a1913a6719a582e5ce7ab5f0a59b702dbe80dba7a4571d006500292d50c50a"\nDB="cef8e417d9e61702bb4fc115ae2771414ecd0b61c6298da50f046a3b794e8a89"\nMODE="R87"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
