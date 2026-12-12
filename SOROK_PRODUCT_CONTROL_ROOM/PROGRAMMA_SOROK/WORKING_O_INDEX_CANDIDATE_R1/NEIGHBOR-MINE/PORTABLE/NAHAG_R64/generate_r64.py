import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes());tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def required_replace(s,old,new):
    if old not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+old)
    return s.replace(old,new)
tail=tail.replace('R63','R64').replace('r63','r64')
tail=required_replace(tail,'==1393','==1395')
tail=required_replace(tail,'(19937,25919,84055)','(19937,25954,84226)')
tail=required_replace(tail,'First meal actual adverse and received repair, expressive first-reader qualification, reuse pre-cue history without duplicate slow K.','Direct-form operation idempotence, distinct historical origin and contextual offer identity; C5 remains distinct.')
tail=required_replace(tail,'R64 R62 receiving; H407 raw adverse, current C repair source and HA/HB qualified design; no current joint or C5 execution, grade or selected pointer change.','R64 R63 receiving; independently extracted direct-current court, HB/IE exact source and attributed controls; no native C or C5 execution, grade or selected pointer change.')
prefix='"""R64 native receiving: direct operation multiplicity, qualified history and indexed contextual identity."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="c4dd58433a7e93093791b661c67a5948b0667023a8d3434d55662fe3afb2c72e"\nDB="7cb2053f5ff1897ce6e1091fd277f2e42427e93a4e340322c2d76b2faa40a113"\nMODE="R63"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
