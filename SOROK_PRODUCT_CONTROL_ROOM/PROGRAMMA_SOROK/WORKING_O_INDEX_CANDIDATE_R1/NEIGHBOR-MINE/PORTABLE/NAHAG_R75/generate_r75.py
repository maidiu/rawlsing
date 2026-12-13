"""R75 exact R74-base particular reception, historical affection and dual conditioning."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R74','R75').replace('r74','r75')
tail=rep(tail,'==1418','==1420')
tail=rep(tail,'(19965,26557,87453)','(19965,26640,87883)')
tail=rep(tail,'Recursive opposed affect, actual particular paid wage reservation and independent differentiated contribution, particular collective history in prospective election.','Particular reception and affective afterlife; independent empirical and material-world conditioning of fictional adult history.')
tail=rep(tail,'R75 exact R73-base receiving; raw detached H446/H450/H452 material witness, R24 attributed actual recursive affect, HA LXVIII source/extracted only, no organism execution or grade change.','R75 exact R74-base receiving; FAC39–40 attributed conditional history, HB LIV–LV exact source and component scope, D03 dual conditioning source-static; no organism execution or grade change.')
prefix='"""R75 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="b589cc9dde9a5f9a25d86ab380e8bbdfc9015e6484cf20fa1618c1bc9004d978"\nDB="a550e3a4a768b43b97beec63dfb8db36491b0514fce64337bc1e78814f65bf0f"\nMODE="R74"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
