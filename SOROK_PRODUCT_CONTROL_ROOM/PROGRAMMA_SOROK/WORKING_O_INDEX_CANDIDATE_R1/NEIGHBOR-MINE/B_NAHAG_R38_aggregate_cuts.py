"""Extend exact aggregate-origin witness with copied-source cuts; no ledger edits."""
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes();s=b.decode();assert hashlib.sha256(b).hexdigest()==sys.argv[3]
needle="            T.assertTrue(rt.verify()['valid']);snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=ConstitutiveRuntime(db,semantic=svc);T.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap)"
assert s.count(needle)==1
s=s.replace(needle,"""            if qualified:
                from um_sorok_organism.ordinary_course_formation import ordinary_typed_project_world_available
                root_ref=basis['source']['practice_ref'];root_period=basis['source']['period_ref'];native_ref=q['id'];rid=routines[0]['source_ref']
                T.assertTrue(ordinary_typed_project_world_available(w,a,project,'home',w['clock']))
                for cut in ('root_practice','root_period','root_allocation','root_registry','root_dose','root_episode','typed_end','takeup','current_anchor','unrelated_receipt'):
                    z=deepcopy(w);actor=deepcopy(a);pp=next(p for p in actor['projects'] if p['id']==project['id']);earlier=next(p for p in z['historical_periods'] if p['id']==root_period)
                    if cut=='root_practice':actor['practice_exposures']=[r for r in actor['practice_exposures'] if r['id']!=root_ref]
                    if cut=='root_period':z['historical_periods'].remove(earlier)
                    if cut=='root_allocation':z['historical_time_allocations']=[r for r in z['historical_time_allocations'] if r['id']!=earlier['qualified_material_time_allocation_ref']]
                    if cut=='root_registry':z['routine_source_registry'].pop(next(r for r in actor['practice_exposures'] if r['id']==root_ref)['source_ref'])
                    if cut=='root_dose':earlier['supported_practice_doses']=[]
                    if cut=='root_episode':actor['lived_genesis_episodes']=[e for e in actor['lived_genesis_episodes'] if e['id']!=basis['focal_episode_ref']]
                    if cut=='typed_end':actor['possible_ends']=[e for e in actor['possible_ends'] if e['id']!=end['id']]
                    if cut=='takeup':pp['takeup_evidence'].pop('ordinary_course_takeup_basis')
                    if cut=='current_anchor':actor['power_exercises']=[e for e in actor['power_exercises'] if e['id']!=q['project_exercise_ref']]
                    if cut=='unrelated_receipt':next(r for r in actor['practice_exposures'] if r['operation']=='SIGNAL')['modeled_practice_hours']=999
                    T.assertEqual(settled_aggregate_practice_witness(z,actor,native_ref) is not None,cut=='unrelated_receipt',cut)
                    if cut not in ('current_anchor','unrelated_receipt'):T.assertFalse(ordinary_own_course_options(z,actor,2),cut)
                T.assertEqual(a,fixture.child(rt));T.assertEqual(w,rt.ledger.world()[1])
            T.assertTrue(rt.verify()['valid']);snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=ConstitutiveRuntime(db,semantic=svc);T.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap)""")
sys.argv=[sys.argv[0],sys.argv[2]];exec(compile(s,'<aggregate-source-cuts>','exec'),{'__name__':'__main__'})
