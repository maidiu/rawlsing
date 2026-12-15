"""R72 exact R71-base private-language and cross-context/material afterlife."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R71','R72').replace('r71','r72')
tail=rep(tail,'==1412','==1414')
tail=rep(tail,'(19965,26371,86408)','(19965,26413,86664)')
tail=rep(tail,'FAC35 historical contradiction and actual independent material access, precomposition notice and retained subsequent receipt.','Private language becomes later operative means; scoped shared relation reconstitution and material afterlife with actual historical ancestry.')
tail=rep(tail,'R72 exact R70-base receiving; actual detached H435/H438/H442 scope and attributed FAC35 candidate methodology, no organism execution or grade change.','R72 exact R71-base receiving; R22 attributed actual controlled native private-language, HA/HB composite source and extracted tests, preserved adverse; no organism execution or grade change.')
prefix='"""R72 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="aedfe898190b18d3a91213d1b5e09f68f053155747605b8b4d792728dfc95603"\nDB="9e5e507fb42fbf085063588de77e9700ffe5bc2aab768711f892724296c51a21"\nMODE="R71"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
