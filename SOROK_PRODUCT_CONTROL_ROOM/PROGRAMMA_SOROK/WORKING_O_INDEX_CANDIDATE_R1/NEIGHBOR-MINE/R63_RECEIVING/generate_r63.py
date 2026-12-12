import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes());tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
tail=tail.replace('R62','R63').replace('r62','r63').replace('==1391','==1393').replace('(19937,25875,83770)','(19937,25919,84055)')
tail=tail.replace('Exact independent material reproduction, later personal evidence and optional meaning; reconcile separate food and meaning branches, conserve ordinary life.','First meal actual adverse and received repair, expressive first-reader qualification, reuse pre-cue history without duplicate slow K.')
tail=tail.replace('R63 R61 receiving; exact H373/H386/H397/H404 owner logs and source, food and public meaning separate; no current joined, grade or selected pointer change.','R63 R62 receiving; H407 raw adverse, current C repair source and HA/HB qualified design; no current joint or C5 execution, grade or selected pointer change.')
prefix='"""R63 native receiving: first meal opening, semantic first consumers, slow recurrence boundary."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="3fca8538bc17941be109dc1ba93fdbac736975bf6d0421751790156e8005ef90"\nDB="323fa18c95bc3b82de67c09094e2cf88bb926587dc35edd98115ce7404e76b3c"\nMODE="R62"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
