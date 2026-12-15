"""R77 exact R76-base cross-relational interconstitution and retained practical history."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R76','R77').replace('r76','r77')
tail=rep(tail,'==1422','==1424')
tail=rep(tail,'(19965,26679,88148)','(19965,26756,88565)')
tail=rep(tail,'Recursive affect-mediated practical exercise, compressed earned attribution and actual review, independently situated newborn care ecology.','Cross-relational inheritance, contextual reversal, older particular access, comparative purpose and actual practical consequence.')
tail=rep(tail,'R77 exact R75-base receiving; R25 attributed actual recursive practical mediation, H464 raw detached earned settlement review, B independent wage adverse and FAC41–44 attributed authored births; no organism execution or grade change.','R77 exact R76-base receiving; FAC45–48 attributed offline five fronts, R26 and C9412 attributed controlled execution, HB LX component and B correction, H470 raw detached; no organism execution or grade change.')
prefix='"""R77 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="746ad5066655a99d50e12a3372cb8212046cbe48d66a2f6307cb210d0d653e9f"\nDB="773d1a0a59990ac69bf8eae9b6c6f39d3e7c9f50b54d581495769f10a934734a"\nMODE="R76"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
