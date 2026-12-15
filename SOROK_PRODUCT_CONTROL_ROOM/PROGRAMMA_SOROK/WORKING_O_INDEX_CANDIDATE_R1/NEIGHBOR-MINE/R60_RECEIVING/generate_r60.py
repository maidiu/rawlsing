import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);mode=sys.argv[4] if len(sys.argv)>4 else 'R59'
j=json.loads(plan.read_bytes());tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
if mode=='R59':
 base='c36196d5c682a58ff514c9455ce1c72188a0fc460083887f93cc2f713105ddc8';db='ec12126a17fc194fc2cef8553b108fef1bac2c00fae8bcb4d4fef2a851b11bc6';n='1387';counts='(19937,25760,83153)'
elif mode=='PREVIEW_R58':
 base='b1f02c0374d11c30d2595322ef7eba701edbbb3e895f0e17b5cec76817e61664';db='932beb74870cabc287334f792afa3457ab38332e45337ce4d8e0f6e642c1d970';n='1382';counts='(19833,25616,82627)'
else:raise ValueError('MODE')
tail=tail.replace('R58','R60').replace('r58','r60').replace('==1380','=='+n).replace('(19833,25575,82351)',counts).replace("'RECRUITS_EXISTING_TRANSFORMATION':'member'","'RECRUITS_EXISTING_TRANSFORMATION':'member','RUH_VERSIONED_NAVIGATION_NOT_CAUSAL':'member'")
tail=tail.replace('Earlier wording retained as historical context; all unaffected obligations remain operative; the specific narrowed adverse is not a new active absence: ','Conserved predecessor requirements; only named demonstrated scopes narrow. Any explicit new or reopened adverse above remains active: ')
tail=tail.replace('R60 native candidate only. H334 earlier actual raw court, detached repair source and HA/HB attributed extracted scope; no later repaired native court, grade or selected pointer change.','R60 '+mode+' receiving; authenticated R2t independent detached bank and exact current C source; no current joined, C5, grade or selected pointer change.')
tail=tail.replace("receipt={'round':'NAHAG_R60'", "strategic=[e['id'] for e in edges if e['id'].startswith('PROPOSAL:RUH:')];need((MODE=='PREVIEW_R58' or strategic),'RUH_CURRENT_NAVIGATION_REQUIRED');receipt={'ruh_strategy':{'source_revision':'RUH_NATIVE_R1' if MODE=='R59' else 'PREVIEW_BEFORE_RUH_TRANSFER','prior_route_versions_retained':True,'current_membership_successors':strategic,'strategic_hypothesis_edges':'NO_CHANGE','later_28_proposals':'HELD','next':'Qualified semantic ancestry before acquired offer; separate private history and Other-model; C5 owner coupling held.'},'round':'NAHAG_R60'")
prefix='"""R60 bounded FACSEAMILE pre-existent receiving; no grade promotion."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE='+repr(base)+'\nDB='+repr(db)+'\nMODE='+repr(mode)+'\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
