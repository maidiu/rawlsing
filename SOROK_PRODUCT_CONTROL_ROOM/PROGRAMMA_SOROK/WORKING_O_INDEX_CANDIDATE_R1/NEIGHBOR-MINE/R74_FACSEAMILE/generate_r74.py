"""R74 exact R73-base affective, monetary and collective interconstitution receiving."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R73','R74').replace('r73','r74')
tail=rep(tail,'==1416','==1418')
tail=rep(tail,'(19965,26478,87004)','(19965,26557,87453)')
tail=rep(tail,'Longer historical life: retained product versus situated access, actual material custody and independently received meaning, finite intermediary versus operative LLM.','Recursive opposed affect, actual particular paid wage reservation and independent differentiated contribution, particular collective history in prospective election.')
tail=rep(tail,'R74 exact R72-base receiving; FAC36–38 attributed finite candidate history, R23 attributed native retention witness and HB extracted/source correspondence, no organism execution or grade change.','R74 exact R73-base receiving; raw detached H446/H450/H452 material witness, R24 attributed actual recursive affect, HA LXVIII source/extracted only, no organism execution or grade change.')
prefix='"""R74 native documentary receiving."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="28e7da76d1ac8d8c103a8619e121ced3532e664ac07b353a0f22a2eef5f4d4ab"\nDB="e9756e291de5d407eb2ccde0077b8c71107d72888d6e473f74774455a620f0ab"\nMODE="R73"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
