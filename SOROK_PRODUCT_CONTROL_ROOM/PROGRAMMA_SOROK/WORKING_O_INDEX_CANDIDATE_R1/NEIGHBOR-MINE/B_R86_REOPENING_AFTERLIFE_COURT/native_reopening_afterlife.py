"""R86 C successor: renewed independent obstruction after optional relation revision.
Exact owner fixture derivative; no native source edits or external inference.
"""
import hashlib,json,tempfile
from pathlib import Path
p=Path(__file__).resolve().parent.parent/'source/tests/test_h13_m1_work_care.py'
b=p.read_bytes()
if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!='d3ac98e14e0c5c39274c4618a6ab13882f6c57f2':raise RuntimeError('fixture mismatch')
s=b.decode()
def subst(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError(('replacement count',s.count(old),old))
    s=s.replace(old,new)
subst("            if task!='development':raise AssertionError(task)\n            offers=p.get('historically_possible_recurrent_work_care_concerns',[])","            if task!='development':raise AssertionError(task)\n            if state.get('terminal_care'):return {'task':task,'candidates':[]}\n            offers=p.get('historically_possible_recurrent_work_care_concerns',[])")
subst("                            self.assertTrue(historical_form_standing(materialize(a,cut),f))\n            self.assertTrue(rt.verify()['valid'])", """                            self.assertTrue(historical_form_standing(materialize(a,cut),f))
                        from um_sorok_organism.types import digest
                        before=digest(world)
                        # Same independent later material history: recovery,
                        # delegated sanction, actual personally blocked work.
                        state['op']='REST'
                        for _ in range(3):self.assertEqual(rt.step('mother',requested_action='REST')['status'],'PERFORMED')
                        self.assertEqual(rt.step('father',requested_action='SUSPEND_WAGE_WORK',target='mother')['status'],'PERFORMED')
                        state['op']='WORK'
                        q=rt.step('mother');self.assertEqual((q['attempt'],q['status']),('WORK','BLOCKED'))
                        a=rt.ledger.actor('mother')[1];world=rt.ledger.world()[1]
                        sit=compose(materialize(a,world),actor_access(a,world))
                        refs={q['id'] for q in sit.recruited}
                        self.assertIn('interrupted-livelihood',refs)
                        self.assertEqual('recurrent-work-care' in refs,revised)
                        self.assertTrue(historical_form_standing(materialize(a,world),a['forms']['recurrent-work-care']))
                        blocked_world=digest(world)
                        currents=[q for q in sit.currents if q.get('ref') in ('recurrent-work-care','interrupted-livelihood')]
                        state.update(op='CARE',terminal_care=True)
                        after=rt.step('mother');self.assertEqual((after['attempt'],after['status']),('CARE','PERFORMED'))
                        final=rt.ledger.world()[1]
                        RESULTS.append({'mode':mode,'before':before,'blocked_world':blocked_world,'after':digest(final),'recruited':sorted(refs & {'recurrent-work-care','interrupted-livelihood'}),'currents':currents,'care_status':after['status']})
            self.assertTrue(rt.verify()['valid'])""")
ns={'__name__':'reopening_derivative','RESULTS':[]}
exec(compile(s,str(p),'exec'),ns)
for mode in ('obstruction_reopening','obstruction_reopening_decline'):
    with tempfile.TemporaryDirectory() as d:ns['WorkCareLife']().recurrent_arm(Path(d)/'life.db',mode)
a,b=ns['RESULTS']
for k in ('before','blocked_world','after'):
    if a[k]!=b[k]:raise RuntimeError(('material divergence',k,a[k],b[k]))
print(json.dumps(ns['RESULTS'],indent=2,sort_keys=True))
