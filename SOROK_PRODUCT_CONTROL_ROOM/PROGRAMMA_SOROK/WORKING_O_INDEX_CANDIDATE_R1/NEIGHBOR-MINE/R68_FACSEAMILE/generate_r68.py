"""R68 actual successor receiving, exact R67 base."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R67','R68').replace('r67','r68')
tail=rep(tail,'==1404','==1406')
tail=rep(tail,'(19965,26120,85030)','(19965,26195,85457)')
tail=rep(tail,'FAC27–31: own significance, shared time, independent access, concrete objects, material consequence; actual C adverse preserved.','FAC31 native counterpart: independently changing access, retained means, nonwage stock afterlife, private shared-edge revision and exact joined repairs.')
tail=rep(tail,'R68 exact R66-base receiving; FAC27–31 attributed hypothetical evidence, current exact C source and raw joined adverse; no organism execution or grade change.','R68 R67-base receiving; independent B and HARMONIZER qualified source judgments, exact current C and detached candidates, no organism execution or grade change.')
prefix='"""R68 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="997d4630c3fa002b8bcffbfe7bfdbe51a3a6d9a70121bc26c03b22961028717b"\nDB="97d94939aeee5fff99eb9cfb67ac5503b7e2750ea4b5517805aa52ba21d7cd7d"\nMODE="R67"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
