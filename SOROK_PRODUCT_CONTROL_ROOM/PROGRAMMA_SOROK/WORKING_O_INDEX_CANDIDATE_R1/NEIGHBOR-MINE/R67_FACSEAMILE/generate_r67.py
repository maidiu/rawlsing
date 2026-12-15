"""R67 FAC27–31 source-qualified receiving; reuse exact inherited transaction."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R66','R67').replace('r66','r67')
tail=rep(tail,'==1402','==1404')
tail=rep(tail,'(19965,26071,84768)','(19965,26120,85030)')
tail=rep(tail,'FACSEAMILE first: current solicitation, stable opportunity, actual action mapping and retained history.','FAC27–31: own significance, shared time, independent access, concrete objects, material consequence; actual C adverse preserved.')
tail=rep(tail,'R67 FACSEAMILE-focused exact R65 receiving; FAC26 independent trace audit and source-qualified current native pre-existents; no organism execution or grade change.','R67 exact R66-base receiving; FAC27–31 attributed hypothetical evidence, current exact C source and raw joined adverse; no organism execution or grade change.')
prefix='"""R67 native receiving, exact R66 candidate."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="f90ae2f5cb6218bafabda2f0a66cedc5d5903c86b74ef668cb7824c06c69ece3"\nDB="407cc19a8e1c261f81a87742a8d456be88f748d5eb875718c93b3077710df4d2"\nMODE="R66"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
