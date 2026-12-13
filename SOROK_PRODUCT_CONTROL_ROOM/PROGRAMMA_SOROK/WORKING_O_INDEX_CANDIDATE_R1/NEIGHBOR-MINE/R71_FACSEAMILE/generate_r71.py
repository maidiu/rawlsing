"""R71 exact R70-base FAC35 and material access receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R70','R71').replace('r70','r71')
tail=rep(tail,'==1410','==1412')
tail=rep(tail,'(19965,26335,86226)','(19965,26371,86408)')
tail=rep(tail,'Developmental and collective capital: actual early differentiation, acquired means becoming further means, independent institutional consequence, retained cultural meaning.','FAC35 historical contradiction and actual independent material access, precomposition notice and retained subsequent receipt.')
tail=rep(tail,'R71 R69-base receiving; exact named baseline developmental/collective raw tests and detached M2/IE memory witnesses, bounded native documentary qualification only, no grade change.','R71 exact R70-base receiving; actual detached H435/H438/H442 scope and attributed FAC35 candidate methodology, no organism execution or grade change.')
prefix='"""R71 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="5819c85f848f4275efedf2f77626f4447d10998939a2ead2fa3a3abe1ad8fc31"\nDB="fa13320c4a5d6e44faa3be5f23a6fed035add9f3d54fc4637c380e57939a1f1f"\nMODE="R70"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
