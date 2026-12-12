import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes());tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
tail=tail.replace('R60','R61').replace('r60','r61').replace('==1387','==1389').replace('(19937,25760,83153)','(19937,25821,83413)')
tail=tail.replace("'RUH_NATIVE_R1' if MODE=='R59' else 'PREVIEW_BEFORE_RUH_TRANSFER'","'RUH_NATIVE_R1'").replace("(MODE=='PREVIEW_R58' or strategic)","strategic")
tail=tail.replace('Qualified semantic ancestry before acquired offer; separate private history and Other-model; C5 owner coupling held.','Exact motif multiplicity and qualified recurrent coenactment; inherited goods and private afterlife, slow C5 still held.')
tail=tail.replace('R61 R59 receiving; authenticated R2t independent detached bank and exact current C source; no current joined, C5, grade or selected pointer change.','R61 R60 receiving; authenticated R2u independent detached bank, current C source and HB scoped pre-existents/proposals; no current joined, C5, grade or selected pointer change.')
prefix='"""R61 native receiving: recurrence cardinality, actual group genealogy and scoped FACSEAMILE pre-existents."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="4cfc2ce18ceb892810756845ba6c9be4ff39cea56fa1793d7954a7a498fbeabe"\nDB="a3ae4f5c15041af5ecbd7c46503959766c47ee7826667ef97e519cc6ba6823fc"\nMODE="R60"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
