"""R100 exact R92-base native documentary receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R92','R100').replace('r92','r100')
tail=rep(tail,'==1450','==1452')
tail=rep(tail,'(19965,27416,92453)','(19965,27465,92738)')
tail=rep(tail,'Actual broader material and collective life, historically differentiated work options, bodily exhaustion and conserved particular contradiction; recover after rest, qualify cultural activity.','Recovered material life, qualified cultural wage/care, actual deferred private language, and actual collective-cultural finite practice; continue beyond controlled semantic elections.')
tail=rep(tail,'R100 exact R89-base receiving; fourteen broader actual life arms and six typed-consumer arms read in both modes, retained adverse, no grade or protected change.','R100 exact R92-base receiving; recovered life, qualified wage-cultural, deferred private and collective-cultural native arms, retained adverses, no grade or protected change.')
prefix='"""R100 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="42f76e86b9782b4fa677d54291d992021a3e73bacc8de0d0bd751179328b22f2"\nDB="0bd425faf7975e2b2bc5ca715d05186d0cd7935b9c289b0929fd81b193fa9231"\nMODE="R92"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
