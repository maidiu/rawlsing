"""R87 exact R86-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R86','R87').replace('r86','r87')
tail=rep(tail,'==1442','==1444')
tail=rep(tail,'(19965,27220,91313)','(19965,27269,91598)')
tail=rep(tail,'Particular received care, historically reconstituted meanings and materially changed courses become further powers through actual situated activity, with standing distinct from current permission.','Reciprocal historically constituted powers through independent care, own solicitation and received relief or unfinished response, with distinct adult and child historical organization.')
tail=rep(tail,'R87 exact R85-base receiving; C37/R38/R39 owner actual, M1NEW and Nadia independent native diagnostic, HB74/HA85 source/components, H490/H498 raw owner logs, B83 controlled; no grade or protected change.','R87 exact R86-base receiving; H516/H518/H520 raw 91 each mode, B14/B15 independent, IE148/149/150 named steps, R40 owner attributed and HB secondary coverage reported; no grade or protected change.')
prefix='"""R87 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="d5a6c7ad12f80aea5e2aaffc58828660ec614e079d7b25f375159c04a68923e3"\nDB="7c1b76a39ea3919f53662912d8772ca397127ec3282d1f015ce05e1dc115d28c"\nMODE="R86"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
