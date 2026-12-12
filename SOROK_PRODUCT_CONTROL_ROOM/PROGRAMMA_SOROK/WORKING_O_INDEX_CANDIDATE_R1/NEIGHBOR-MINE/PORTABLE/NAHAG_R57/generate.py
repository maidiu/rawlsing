import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
tail=tail.replace('R56','R57').replace('r56','r57').replace('==1376','==1378').replace('(19833,25490,81846)','(19833,25524,82075)')
start=tail.index("'scope':'R57 native candidate only;");end=tail.index("'};m[",start)
tail=tail[:start]+"'scope':'R57 native candidate only. H317/H341/H347 and C348 raw logs; FH2 R12-R14 attributed private owner evidence, not exported or rerun. No grade or selected pointer change."+tail[end:]
prefix='"""R57 conserving independent production, inquiry and actual historical continuation receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="4e023a704907478b0a68c5e53ec73d234911c415f91ee63b00de23bd4542fae9"\nDB="0a13d72fb456e6940e6687e56e8883910d0a5038988a7d09ef6710d512208f17"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
