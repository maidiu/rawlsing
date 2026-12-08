"""Continue exact derived H10 afterlife: actual acquired end becomes recurrence."""
import hashlib,sys,tempfile,json
from pathlib import Path
base=Path(sys.argv[1]).read_bytes()
if hashlib.sha256(base).hexdigest()!='0622c665df511e40e67d983fefbc873217e3ddce63147bf7a41a62a39c4cf625':raise ValueError('BASE_SHA')
# Execute only the verified derivation (not its bottom-level comparison loop).
text=base.decode();stop=text.index('repaired=sys.argv[2]');ns={'__name__':'derive_h10'}
saved=sys.argv;sys.argv=[saved[0],saved[2]]
try:exec(compile(text[:stop],'<verified_h10_derivation>','exec'),ns)
finally:sys.argv=saved
s=ns['s']
def rep(old,new):
    global s
    if s.count(old)!=1:raise ValueError('ANCHOR '+old[:80])
    s=s.replace(old,new)
rep('course="single", repaired=False):','course="single", repaired=False, acquire_new=True):')
rep("                if stage=='train':", """                if stage=='new_train':
                    rows=[q for q in p.get('practical_options',[]) if q.get('operation')=='REST' and q.get('project_id')=='sustain_care']
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                if stage=='train':""")
rep("                    if acquire and offer['basis']['operation']=='REST' and offer['basis']['project_ref']==('care-capacity' if course=='second' else 'recovery'):","""                    if offer['basis']['operation']=='REST' and ((acquire and state['stage']=='train' and offer['basis']['project_ref']==('care-capacity' if course=='second' else 'recovery')) or (acquire_new and state['stage']=='new_train' and state['new_train_index']==2 and offer['basis']['project_ref']=='sustain_care')):""")
rep("                if offers and (nominate or forge):", "                if offers and (nominate or forge) and state['stage']=='resumed':")
rep("            return {'course':course,'prior':prior,'nominate':nominate,'recovered':effect['actual_rest_recovery_model'],'period_hours':effect['modeled_hours'],'offers':len(state['offers']),'formed':formed,'later_care':result['attempt'],'maintenance_options':len(state['options'][-1])}", """            if not formed:return {'course':course,'formed':False,'new_routine':False,'later_care':result['attempt']}
            old=next(q for p in rt.ledger.actor('mother')[1]['projects'] for q in p.get('recurrent_routines',[]))
            self.assertNotEqual(old['project_ref'],'sustain_care')
            self.assertEqual(rt.ledger.actor('mother')[1]['projects'][-1]['id'],'sustain_care')
            # No duplicate standing REST course: let original source expire.
            rt.background(old['through_clock']-rt.ledger.world()[1]['clock']+1,[])
            state['stage']='new_train'
            for i in range(3):
                state['new_train_index']=i
                x=rt.step('mother');self.assertEqual((x['attempt'],x['status']),('REST','PERFORMED'))
            actor=rt.ledger.actor('mother')[1];p=next(p for p in actor['projects'] if p['id']=='sustain_care')
            new=p.get('recurrent_routines',[]);self.assertEqual(len(new),int(acquire_new))
            if new:
                self.assertEqual(new[0]['project_ref'],'sustain_care')
                self.assertEqual(len({e['event_ref'] for e in new[0]['basis']['exercises']}),3)
                self.assertGreater(min(e['clock'] for e in new[0]['basis']['exercises']),old['through_clock'])
            state['stage']='quiet'
            while rt.ledger.actor('mother')[1]['body']['rest']>=.275:
                self.assertEqual(rt.step('mother',requested_action='WORK')['status'],'PERFORMED')
            rows,rests=m2_recovery.HistoricalRecovery().processes(rt,work_hours=8)
            # The expired old course may still be listed in the registry's
            # proposal inventory. Select only the present admitted source.
            rests=[q for q in rests if new and q['source_ref']==new[0]['id']]
            self.assertEqual(len(rests),int(acquire_new))
            prior_actor=rt.ledger.actor('mother')[1];rt.background(50,rows+rests)
            actor=rt.ledger.actor('mother')[1];alloc=rt.ledger.world()[1]['historical_time_allocations'][-1]
            self.assertEqual(actor['lived_genesis_episodes'],prior_actor['lived_genesis_episodes'])
            actual=alloc.get('rest_recovery_periods',[]);self.assertEqual(len(actual),int(acquire_new))
            if actual:
                self.assertEqual(actual[0]['source_ref'],new[0]['id']);self.assertEqual(actual[0]['modeled_hours'],200.)
            snapshot=(rt.ledger.world()[1],rt.ledger.actors());rt.close();rt=open_rt();self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snapshot)
            state['stage']='later';result=rt.step('mother');self.assertEqual(result['attempt'],'CARE' if acquire_new else 'WAIT')
            self.assertTrue(rt.verify()['valid'])
            return {'course':course,'formed':formed,'new_routine':bool(new),'later_care':result['attempt'],'recovery':actual[0]['actual_rest_recovery_model'] if actual else 0.,'hours':actual[0]['modeled_hours'] if actual else 0.,'before_later_care_rest':actor['body']['rest']}""")
ns={'__name__':'derived_acquired_end'};exec(compile(s,'<derived_acquired_end>','exec'),ns)
rows=[]
with tempfile.TemporaryDirectory() as d:
    for course,acquire_new,nominate in [('single',True,True),('plural',True,True),('plural',False,True),('plural',True,False)]:
        rows.append(ns['RecoveryFormation']().arm(Path(d)/str(len(rows)),course=course,repaired=True,acquire_new=acquire_new,nominate=nominate))
print(json.dumps(rows,sort_keys=True,indent=2))
