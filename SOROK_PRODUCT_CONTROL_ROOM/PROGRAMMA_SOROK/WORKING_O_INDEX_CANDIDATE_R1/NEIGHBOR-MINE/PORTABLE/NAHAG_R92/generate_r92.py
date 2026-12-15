"""R92 exact R89-base native documentary receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R89','R92').replace('r89','r92')
tail=rep(tail,'==1448','==1450')
tail=rep(tail,'(19965,27367,92168)','(19965,27416,92453)')
tail=rep(tail,'Historical work-care and renewed solicitation entering actual subsequent care, further child-local recursive affect and independent further election; extend beyond the caregiving scene.','Actual broader material and collective life, historically differentiated work options, bodily exhaustion and conserved particular contradiction; recover after rest, qualify cultural activity.')
tail=rep(tail,'R92 exact R88-base receiving; eight prior-work-care and six recursive child arms independently read in both modes, exact typed consumer source; no grade or protected change.','R92 exact R89-base receiving; fourteen broader actual life arms and six typed-consumer arms read in both modes, retained adverse, no grade or protected change.')
prefix='"""R92 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="09fbb960f17b6eb172ab6b7b4704694118c4e1743225047eaa1367b450278c63"\nDB="3ff1aa6846e1f9a1fcdfc7728336839b67b8d9d0343c83eca3d447f3c1bc652e"\nMODE="R89"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
