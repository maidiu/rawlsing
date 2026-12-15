"""R85 exact R84-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R84','R85').replace('r84','r85')
tail=rep(tail,'==1438','==1440')
tail=rep(tail,'(19965,27122,90743)','(19965,27171,91028)')
tail=rep(tail,'Acquired possible ends, independently consequential trials and culturally reconstituted powers become productive of further materially situated participation.','Differently constituted actual exercises and optional private comparison become productive of further activity without confusing recruited inhibition with a selected motor means.')
tail=rep(tail,'R85 exact R83-base receiving; R35/R36 attributed actual detached, H486/H488 independently read native owner logs, HB70/HA80 direct source and extracted checks, M1 untested, FAC76 separate; no organism execution or grade change.','R85 exact R84-base receiving; M1 independently executed mixed native, HB71/HA83 direct source and attributed component, R84 independent court; no grade or protected change.')
prefix='"""R85 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="de46abb0f7247ef1efa136c6d389b7d93815c2fc71efc94826009ef1af0b8294"\nDB="4174381dbfa60238090dd8f3448b560e86c6c2241778cf5e29f54a395a6b2e10"\nMODE="R84"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
