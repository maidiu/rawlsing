"""R79 acquisition circumstances, recursive exercise and adverse semantic content."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R78','R79').replace('r78','r79')
tail=rep(tail,'==1426','==1428')
tail=rep(tail,'(19965,26819,88887)','(19965,26891,89315)')
tail=rep(tail,'Historically acquired attachment, portable significance, new recruitment topology and particular material response across lived time.','Historically constituted acquisition, actual exercised power, as-of semantic substance and independently changing material conditions.')
tail=rep(tail,'R79 exact R77-base receiving; FAC59 approved conditional draws and proposed attachment delta, C joined scoped attributed, HA/HB components, M1 untested topology, H476 raw detached and R27 attributed life; no organism execution or grade change.','R79 exact R78-base receiving; R28/R29 attributed actual detached lives, FAC62 authored conditional, HA77 source-inspected component, IE138 named step, B75 independent controlled reader, active C adverse; no organism execution or grade change.')
prefix='"""R79 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="876b6be690c2aa8e7b6894d0431bb08ae075e24c6a74946af5e513d1dc61949e"\nDB="30dfbcc14df62feb372e69e76f2f039d70833801f6b5d233da681344d9a42c06"\nMODE="R78"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
