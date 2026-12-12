import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
tail=tail.replace('R57','R58').replace('r57','r58').replace('==1378','==1380').replace('(19833,25524,82075)','(19833,25575,82351)')
old='R58 native candidate only. H317/H341/H347 and C348 raw logs; FH2 R12-R14 attributed private owner evidence, not exported or rerun. No grade or selected pointer change.'
assert old in tail
tail=tail.replace(old,'R58 native candidate only. H334 earlier actual raw court, detached repair source and HA/HB attributed extracted scope; no later repaired native court, grade or selected pointer change.')
prefix='"""R58 conserving earlier material circuit and bounded historical self/context repair receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="9dd6c62f38483d759a232d474f35eb1cd1dfa39f24dfc2a44f9ce0c9702708de"\nDB="282d8a97024f68fe84c79ee8882906d48751cf1fc2d7665c25dafa46d1780fca"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
