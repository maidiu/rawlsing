import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes());tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
tail=tail.replace('R61','R62').replace('r61','r62').replace('==1389','==1391').replace('(19937,25821,83413)','(19937,25875,83770)')
tail=tail.replace('Exact motif multiplicity and qualified recurrent coenactment; inherited goods and private afterlife, slow C5 still held.','Exact independent material reproduction, later personal evidence and optional meaning; reconcile separate food and meaning branches, conserve ordinary life.')
tail=tail.replace('R62 R60 receiving; authenticated R2u independent detached bank, current C source and HB scoped pre-existents/proposals; no current joined, C5, grade or selected pointer change.','R62 R61 receiving; exact H373/H386/H397/H404 owner logs and source, food and public meaning separate; no current joined, grade or selected pointer change.')
prefix='"""R62 native receiving: material interpool reproduction, public result and actual food circulation."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="a9318ab48301dbaddec0d4838db98c172b418066ec54aaeca30e4e270abb82e9"\nDB="239e4f38e41e1569ad3e70ae831d20f6924f5100a044ba46017c50d110b3aad7"\nMODE="R61"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
