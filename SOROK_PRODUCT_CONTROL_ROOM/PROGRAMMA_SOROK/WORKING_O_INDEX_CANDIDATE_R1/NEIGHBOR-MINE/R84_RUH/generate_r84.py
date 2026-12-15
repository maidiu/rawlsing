"""R84 exact R83-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R83','R84').replace('r83','r84')
tail=rep(tail,'==1436','==1438')
tail=rep(tail,'(19965,27091,90534)','(19965,27122,90743)')
tail=rep(tail,'Distinct exercises of the same acquired power become ingredients of further acquisition, optional comparison and changed actual participation.','Acquired possible ends, independently consequential trials and culturally reconstituted powers become productive of further materially situated participation.')
tail=rep(tail,'R84 exact R82-base receiving; R34 attributed actual joined HB/R33 use, R82 independently executed exact recurrence and ingredient courts, source-specific comparison boundary; no organism execution or grade change.','R84 exact R83-base receiving; R35/R36 attributed actual detached, H486/H488 independently read native owner logs, HB70/HA80 direct source and extracted checks, M1 untested, FAC76 separate; no organism execution or grade change.')
prefix='"""R84 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="f3794ee8c3342337ac0091aae97d648b8f2675cae35411f87bb399b68f774c7a"\nDB="db022e23e8405b110abcb02f718736511bd51a109571a3d9d3686d114d48dd17"\nMODE="R83"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
