"""R82 exact R81-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R81','R82').replace('r81','r82')
tail=rep(tail,'==1432','==1434')
tail=rep(tail,'(19965,26989,89938)','(19965,27042,90249)')
tail=rep(tail,'Historically retained semantic substance of recursively exercised powers, materially constrained opportunities and qualified evidence coverage.','Acquired ways of apprehending become productive of new ends and materially consequential further activity; recurring and payment relations retain qualified historical substance.')
tail=rep(tail,'R82 exact R80-base receiving; R32/R33 attributed detached actual recursive exercised substance, HB69 exact source and extracted checks, HA bounded ports, R80 executed coverage adverse, M2 inherited named pass; no organism execution or grade change.','R82 exact R81-base receiving; C30 attributed focused joined recurrence and actual owner uptake, H484 raw 62/mode, HA78 source/component, FAC71 separate attributed model, R81 court; no organism execution or grade change.')
prefix='"""R82 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="d1a640bb6ed259545c454e77b3bf4e7ed146d6cc4f24c957b41c714ac1ca000c"\nDB="41945fff8d32803a3205d382ffaa1a54f55dc8cc3b01ff89d78b95e6d51a27b3"\nMODE="R81"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
