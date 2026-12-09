"""Extend exact joint-life witness: independently vary both formations and check actual settlement."""
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes()
if hashlib.sha256(b).hexdigest()!='b78717a710c071cac42fb014ad8796b9c9de324db9347514645101092173383e':raise ValueError('BASE_SCRIPT')
s=b.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:100])
 s=s.replace(old,new)
# In the dynamically derived fixture, extend the existing actual return to both cross-formation branches.
rep("                return {'mode':mode,'elect':elect,'aggregate_admit':admit,", """                else:
                    self.assertEqual(r.step('nadia',requested_action='MOVE',object_ref='garden')['status'],'PERFORMED')
                    stage['later']=False;stage['garden_later']=True
                    y=r.step('nadia');self.assertEqual(y['attempt'],'PRACTICE' if elect and admit else 'WAIT')
                self.assertEqual(y['status'],'PERFORMED');self.assertTrue(r.verify()['valid'])
                return {'mode':mode,'elect':elect,'aggregate_admit':admit,""")
rep("'actual_return':y['attempt'] if mode=='admit' else None,'ledger_valid'", "'actual_return':y['attempt'],'return_status':y['status'],'ledger_valid'")
# Strengthen the inherited workshop post-cold action check and explicitly return both action statuses.
rep("ns={'__name__':'derived_joint'};exec(compile(s,'<exact-derived-joint-life>','exec'),ns)", """rep(\"                self.assertEqual(r.step('nadia')['attempt'],'REST' if mode=='admit' else 'WAIT')\",\"                workshop_result=r.step('nadia');self.assertEqual((workshop_result['attempt'],workshop_result['status']),('REST' if mode=='admit' else 'WAIT','PERFORMED'))\")
rep(\"'return_status':y['status'],'ledger_valid'\",\"'return_status':y['status'],'workshop_action':workshop_result['attempt'],'workshop_status':workshop_result['status'],'ledger_valid'\")
ns={'__name__':'derived_joint'};exec(compile(s,'<exact-derived-joint-life>','exec'),ns)""")
rep("[('admit',True,True),('admit',True,False),('admit',False,False),('decline',True,True)]", "[(mode,elect,admit) for mode in ('admit','decline') for elect,admit in ((True,True),(True,False),(False,False))]")
sys.argv=[sys.argv[0],sys.argv[2]];exec(compile(s,'<joint-factorial-derivation>','exec'),{'__name__':'__main__'})
