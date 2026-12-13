"""R76 exact R75-base recursive practical affect, compressed earned means and newborn ecology."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R75','R76').replace('r75','r76')
tail=rep(tail,'==1420','==1422')
tail=rep(tail,'(19965,26640,87883)','(19965,26679,88148)')
tail=rep(tail,'Particular reception and affective afterlife; independent empirical and material-world conditioning of fictional adult history.','Recursive affect-mediated practical exercise, compressed earned attribution and actual review, independently situated newborn care ecology.')
tail=rep(tail,'R76 exact R74-base receiving; FAC39–40 attributed conditional history, HB LIV–LV exact source and component scope, D03 dual conditioning source-static; no organism execution or grade change.','R76 exact R75-base receiving; R25 attributed actual recursive practical mediation, H464 raw detached earned settlement review, B independent wage adverse and FAC41–44 attributed authored births; no organism execution or grade change.')
prefix='"""R76 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="e2727a09540b60271e824bf904d0012164ed10073f4ed8fcf6f524680a90c8a7"\nDB="f5b5e89de54c7379ac62f70e37f59e222faecd328baeb0d06e6698fb88707988"\nMODE="R75"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
