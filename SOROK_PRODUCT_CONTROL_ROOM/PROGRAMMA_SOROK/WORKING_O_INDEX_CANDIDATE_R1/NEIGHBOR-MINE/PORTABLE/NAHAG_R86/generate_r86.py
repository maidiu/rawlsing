"""R86 exact R85-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R85','R86').replace('r85','r86')
tail=rep(tail,'==1440','==1442')
tail=rep(tail,'(19965,27171,91028)','(19965,27220,91313)')
tail=rep(tail,'Differently constituted actual exercises and optional private comparison become productive of further activity without confusing recruited inhibition with a selected motor means.','Particular received care, historically reconstituted meanings and materially changed courses become further powers through actual situated activity, with standing distinct from current permission.')
tail=rep(tail,'R86 exact R84-base receiving; M1 independently executed mixed native, HB71/HA83 direct source and attributed component, R84 independent court; no grade or protected change.','R86 exact R85-base receiving; C37/R38/R39 owner actual, M1NEW and Nadia independent native diagnostic, HB74/HA85 source/components, H490/H498 raw owner logs, B83 controlled; no grade or protected change.')
prefix='"""R86 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="6026d246205f2653c8f33dfe5cd4c7e6a3a8c96c50021e3bd112f312ad02cd3d"\nDB="bc0a279d91bd982b400fc7154d625b66bc7fdbbe56c21d1b3b72ca8f6b2abbd1"\nMODE="R85"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
