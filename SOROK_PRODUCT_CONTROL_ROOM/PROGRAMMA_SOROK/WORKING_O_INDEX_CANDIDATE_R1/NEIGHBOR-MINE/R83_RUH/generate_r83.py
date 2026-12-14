"""R83 exact R82-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R82','R83').replace('r82','r83')
tail=rep(tail,'==1434','==1436')
tail=rep(tail,'(19965,27042,90249)','(19965,27091,90534)')
tail=rep(tail,'Acquired ways of apprehending become productive of new ends and materially consequential further activity; recurring and payment relations retain qualified historical substance.','Distinct exercises of the same acquired power become ingredients of further acquisition, optional comparison and changed actual participation.')
tail=rep(tail,'R83 exact R81-base receiving; C30 attributed focused joined recurrence and actual owner uptake, H484 raw 62/mode, HA78 source/component, FAC71 separate attributed model, R81 court; no organism execution or grade change.','R83 exact R82-base receiving; R34 attributed actual joined HB/R33 use, R82 independently executed exact recurrence and ingredient courts, source-specific comparison boundary; no organism execution or grade change.')
prefix='"""R83 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="3e55bab5fb9b721adc9701cd44ed0ba76c19de4f0e8b677d3d2a845c4e2396ed"\nDB="0e6c6958645215410f6f3619b73ed1febd9bcb2a9f148f4b39300082007175ff"\nMODE="R82"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
