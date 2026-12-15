import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes());tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
tail=tail.replace('R65','R66').replace('r65','r66').replace('==1400','==1402').replace('(19965,26031,84533)','(19965,26071,84768)')
tail=tail.replace('Actual H411 scoped positive, joined procurement/affect/self adverse; exact existing owner repairs, no synthetic closure.','FACSEAMILE first: current solicitation, stable opportunity, actual action mapping and retained history.')
tail=tail.replace('R66 exact R2-base receiving; scoped H411 owner pass and actual joined C adverse separately conserved; no grade, protected or selected pointer change.','R66 FACSEAMILE-focused exact R65 receiving; FAC26 independent trace audit and source-qualified current native pre-existents; no organism execution or grade change.')
prefix='"""R66 FACSEAMILE-focused native receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="5b374af730dcd557e03c1a420470623ad140b9b8741cae74180f6d0ed56bc74f"\nDB="a8b4b5a8e95acd2eac0af36db0e83bbcfc4e05165d7b818215247f5db9058187"\nMODE="R65"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
