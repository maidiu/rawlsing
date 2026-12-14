"""R80 exact R79-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R79','R80').replace('r79','r80')
tail=rep(tail,'==1428','==1430')
tail=rep(tail,'(19965,26891,89315)','(19965,26936,89627)')
tail=rep(tail,'Historically constituted acquisition, actual exercised power, as-of semantic substance and independently changing material conditions.','Actually exercised powers of acquisition, qualified recurrent mediation, material time and symbolic appropriation.')
tail=rep(tail,'R80 exact R78-base receiving; R28/R29 attributed actual detached lives, FAC62 authored conditional, HA77 source-inspected component, IE138 named step, B75 independent controlled reader, active C adverse; no organism execution or grade change.','R80 exact R79-base receiving; R30/R31 attributed actual method and symbolic life, M2 time obstruction named execution, M1 proposed recurrence, B/C adverse and HB component, IE140 named pass; no organism execution or grade change.')
prefix='"""R80 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="a726d50a42325959cb3db62d62adea4ce7d03c42a8f33dcdae4f0fa6e8dd59d3"\nDB="66618148939465b595036ae259d976e3561c33f2da3a59f901b3709c6eb6efae"\nMODE="R79"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
