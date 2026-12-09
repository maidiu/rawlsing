"""R36 C71+AG104 join: actual H80 allocation vs actor-local aggregate basis."""
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!='baabb17e636a08f4e79247d4517442a937e5ca5f1354008c21a0c83a39aeb4c4':raise ValueError('H80 source mismatch')
s=raw.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('anchor '+old)
 s=s.replace(old,new)
rep('        results={}', '        results={};observations=[]')
rep('                    r.ledger.initialize(w,p);','                    w[\'sites\'][\'workshop\'][\'ordinary_lived_course\']=LIVED_COURSE_POLICY\n                    r.ledger.initialize(w,p);')
rep("                    self.assertTrue(r.verify()['valid'])", """                    actor=r.ledger.actor('mother')[1];period=w['historical_periods'][-1];pid=period['id']
                    routine=next(q for p in actor['projects'] for q in p.get('recurrent_routines',[]) if q['operation']=='EAT')
                    receipts=[q for q in routine.get('modeled_course_receipts',[]) if q['period_ref']==pid]
                    local=actor_local_period_basis(w,actor,pid);course=resolve_actor_period_course(w,pid,'mother')
                    self.assertEqual(local['qualified_personal_aggregate_receipt_refs'],[])
                    self.assertTrue(local['not_observed_daily_episodes_or_causal_recognition'])
                    self.assertEqual(course['individual_occurrences'],'UNKNOWN_NOT_RENDERED')
                    self.assertEqual(course['sensory_access_and_personal_appraisal'],'NOT_INFERRED')
                    meal_rows=[q for q in course['material_effects'] if q['role']=='OWN_MEAL']
                    self.assertEqual(len(meal_rows),int(mode not in ('no_support','no_choice')))
                    if receipts:
                        self.assertEqual(len(receipts),1);receipt=receipts[0]
                        self.assertEqual(_realized_course(actor,routine,receipt),mode not in ('no_support','no_choice'))
                    else:self.assertEqual(mode,'no_choice')
                    snap=(w,actor);r.close();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                    self.assertEqual((r.ledger.world()[1],r.ledger.actor('mother')[1]),snap)
                    observations.append({'mode':mode,'stock':stock,'consumed':receipts[0].get('own_self_meal_consumption_model') if receipts else None,'coverage':receipts[0]['coverage'] if receipts else None,'realized_course':_realized_course(actor,routine,receipts[0]) if receipts else None,'body_boundaries':local['own_modeled_bodily_boundaries'],'personal_refs':local['qualified_personal_aggregate_receipt_refs'],'analyst_meal_effect_count':len(meal_rows),'not_recollected':True})
                    self.assertTrue(r.verify()['valid'])""")
rep("            self.assertEqual(results['full'],results['reverse'])", "            self.assertEqual(results['full'],results['reverse'])\n        return observations")
ns={'__name__':'derived_h80','LIVED_COURSE_POLICY':None}
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY,actor_local_period_basis,resolve_actor_period_course
from um_sorok_organism.historical_routine_reorganization import _realized_course
ns.update(LIVED_COURSE_POLICY=LIVED_COURSE_POLICY,actor_local_period_basis=actor_local_period_basis,resolve_actor_period_course=resolve_actor_period_course,_realized_course=_realized_course)
exec(compile(s,'<H80 derived>', 'exec'),ns)
print(json.dumps(ns['ReleasedOwnMeal']().test_acquired_meal_requires_actual_time_and_food(),sort_keys=True,indent=2))
