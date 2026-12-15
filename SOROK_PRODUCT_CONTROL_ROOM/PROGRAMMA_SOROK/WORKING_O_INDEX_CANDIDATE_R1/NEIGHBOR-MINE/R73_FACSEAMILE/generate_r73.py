"""R73 exact R72-base extended historical life receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R72','R73').replace('r72','r73')
tail=rep(tail,'==1414','==1416')
tail=rep(tail,'(19965,26413,86664)','(19965,26478,87004)')
tail=rep(tail,'Private language becomes later operative means; scoped shared relation reconstitution and material afterlife with actual historical ancestry.','Longer historical life: retained product versus situated access, actual material custody and independently received meaning, finite intermediary versus operative LLM.')
tail=rep(tail,'R73 exact R71-base receiving; R22 attributed actual controlled native private-language, HA/HB composite source and extracted tests, preserved adverse; no organism execution or grade change.','R73 exact R72-base receiving; FAC36–38 attributed finite candidate history, R23 attributed native retention witness and HB extracted/source correspondence, no organism execution or grade change.')
prefix='"""R73 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="1087edbc33049b116664a616c17a01f4bbeff90dab9e5a88cb4448ebc877828d"\nDB="8cc4f1f5ad4990093c1ab084b18a0e9e5ada3bb4fb2276f6ff490f6d83e5375d"\nMODE="R72"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
