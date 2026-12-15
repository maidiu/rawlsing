"""R89 exact R88-base native documentary receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R88','R89').replace('r88','r89')
tail=rep(tail,'==1446','==1448')
tail=rep(tail,'(19965,27318,91883)','(19965,27367,92168)')
tail=rep(tail,'Actual reciprocal acquisition entering later independently elected activity and new bodily receipt; temporal lapse, particular work-care and renewed solicitation.','Historical work-care and renewed solicitation entering actual subsequent care, further child-local recursive affect and independent further election; extend beyond the caregiving scene.')
tail=rep(tail,'R89 exact R87-base receiving; R87/R89 independent actual reciprocal acquisition and subsequent action, B19/20 independent, C child detached attributed plus exact source, HB78 component, H13 exact source; no grade or protected change.','R89 exact R88-base receiving; eight prior-work-care and six recursive child arms independently read in both modes, exact typed consumer source; no grade or protected change.')
prefix='"""R89 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="134dc24c1ca203239de4a2115609a16cab7112d1542edb807d46acbbdbf3c4fc"\nDB="ec8a1aff0d8fa78fe3c0771332507b07f560841b3d668a14f7f978ec9eac64f8"\nMODE="R88"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
