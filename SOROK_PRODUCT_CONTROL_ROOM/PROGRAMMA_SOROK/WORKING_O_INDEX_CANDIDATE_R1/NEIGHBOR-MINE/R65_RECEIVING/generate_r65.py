"""R65 source-qualified receiving, exact R2 base, inherited native transaction."""
import json,sys
from pathlib import Path
src,plan,out=map(Path,sys.argv[1:4]);j=json.loads(plan.read_bytes())
tail='def sha(b):'+src.read_text().split('def sha(b):',1)[1]
def rep(s,x,y):
    if x not in s:raise ValueError('INHERITED_GENERATOR_ANCHOR:'+x)
    return s.replace(x,y)
tail=tail.replace('R64','R65').replace('r64','r65')
tail=rep(tail,"==1395","==1400")
tail=rep(tail,"(19937,25954,84226)","(19965,26031,84533)")
tail=rep(tail,"'source_revision':'RUH_NATIVE_R1'","'source_revision':'RUH_NATIVE_R2'")
tail=rep(tail,"'later_28_proposals':'HELD'","'later_28_proposals':'RECEIVED_NAVIGATION_ONLY_UNSELECTED_R2'")
tail=rep(tail,"Direct-form operation idempotence, distinct historical origin and contextual offer identity; C5 remains distinct.","Actual H411 scoped positive, joined procurement/affect/self adverse; exact existing owner repairs, no synthetic closure.")
tail=rep(tail,"R65 R63 receiving; independently extracted direct-current court, HB/IE exact source and attributed controls; no native C or C5 execution, grade or selected pointer change.","R65 exact R2-base receiving; scoped H411 owner pass and actual joined C adverse separately conserved; no grade, protected or selected pointer change.")
prefix='"""R65 native receiving: bounded food positive, joined inquiry and affect adverse."""\nimport hashlib,json,sys,shutil,zipfile,copy,collections\nfrom pathlib import Path\nBASE="f056fa6e13bb6809bac8b4ef11e9c335f343dc3bc07349dc8ee10a3e430c79f0"\nDB="23a5ce473396ece12b1ded5fd8253e53a9a04a96066dc4aa965e0cbc9618fe24"\nMODE="RUH_NATIVE_R2"\nPLAN='+repr(j['PLAN'])+'\nEVIDENCE='+repr(j['EVIDENCE'])+'\n'
out.write_text(prefix+tail)
