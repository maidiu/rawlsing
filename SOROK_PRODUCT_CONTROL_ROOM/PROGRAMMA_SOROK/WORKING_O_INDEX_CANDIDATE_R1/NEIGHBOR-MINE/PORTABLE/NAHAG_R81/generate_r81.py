"""R81 exact R80-base receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R80','R81').replace('r80','r81')
tail=rep(tail,'==1430','==1432')
tail=rep(tail,'(19965,26936,89627)','(19965,26989,89938)')
tail=rep(tail,'Actually exercised powers of acquisition, qualified recurrent mediation, material time and symbolic appropriation.','Historically retained semantic substance of recursively exercised powers, materially constrained opportunities and qualified evidence coverage.')
tail=rep(tail,'R81 exact R79-base receiving; R30/R31 attributed actual method and symbolic life, M2 time obstruction named execution, M1 proposed recurrence, B/C adverse and HB component, IE140 named pass; no organism execution or grade change.','R81 exact R80-base receiving; R32/R33 attributed detached actual recursive exercised substance, HB69 exact source and extracted checks, HA bounded ports, R80 executed coverage adverse, M2 inherited named pass; no organism execution or grade change.')
prefix='"""R81 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="dd0b3efab9f05732187a4fd9224c810532a56e7c1bd1612ee2ebb3df31f44817"\nDB="d60d53adb053b14484cbe53ce6c56e326aae23040a631dbb1e7c259af85410d5"\nMODE="R80"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
