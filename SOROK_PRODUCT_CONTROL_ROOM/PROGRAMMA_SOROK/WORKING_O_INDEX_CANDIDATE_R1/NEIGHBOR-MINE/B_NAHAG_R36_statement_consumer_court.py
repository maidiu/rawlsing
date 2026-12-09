"""Actual use followed by copied-state first-consumer checks; never edit the ledger."""
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!='a95c8666059b5f6766c66258567c92dc196493bfd121b1a72ce6ebd42af322be':raise ValueError('BASE_SCRIPT')
s=raw.decode();needle="            result=r.background(2,[rp]);a=r.ledger.actor('mother')[1];"
# The outer source contains this text within the inner derived fixture.
if s.count(needle)!=1:raise ValueError('ANCHOR')
s=s.replace(needle,"""            if expected:
                from um_sorok_organism.routine_sources import possible_routine_revisions,admit_routine_revision
                from um_sorok_organism.historical_routine_reorganization import method_standing,method_world_standing
                w=r.ledger.world()[1];e=r.ledger.latest_event()['envelope']['payload']['private_actor_experience_receipts']['mother'];event=rest_row['revisions'][-1]['event_ref'];revision=rest_row['revisions'][-1]
                original=deepcopy(a);target=next(q for p in original['projects'] for q in p.get('recurrent_routines',[]) if q['id']==rest_row['id']);target['revisions'].pop()
                form=original['forms'][revision['regulatory_method_ref']];source=revs[0]['basis']['own_course_statement_basis'];T.assertTrue(method_standing(original,form));T.assertTrue(method_world_standing(w,original,form))
                candidate={'kind':'REVISE_RECURRENT_ROUTINE','basis':revision['basis'],'mode':'RESIZE','dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.},'regulatory_method_ref':form['id']}
                def offers(b,z):return possible_routine_revisions(b,e,event,**({'world':z} if consumer_repaired else {}))
                def admit(b,z,c):return admit_routine_revision(b,e,event,c,**({'world':z} if consumer_repaired else {}))
                for mutation in ('intact','missing_world','missing_statement_cue','missing_world_occurrence','missing_world_revision','forged_delivery'):
                    z=deepcopy(w);b=deepcopy(original)
                    if mutation=='missing_world':z=None
                    if mutation=='missing_statement_cue':z['cues']=[q for q in z['cues'] if q['id']!=source['statement_cue_ref']]
                    if mutation=='missing_world_occurrence':z['public_history']=[q for q in z['public_history'] if q.get('primary_occurrence_cue_ref')!=source['statement_cue_ref']]
                    if mutation=='missing_world_revision':z['routine_source_registry'][rr]['revisions']=[]
                    if mutation=='forged_delivery':next(q for q in z['material_self_meal_periods'] if q['source_ref']==rr)['consumed_food_units']=99.
                    q=next(q for q in offers(b,z) if q['basis']==revision['basis']);visible=any(m['method_ref']==form['id'] for m in q.get('historically_available_regulatory_methods',[]));allowed=(mutation=='intact' or not consumer_repaired);T.assertEqual(visible,allowed,mutation)
                    T.assertTrue(method_standing(b,form));T.assertEqual(method_world_standing(z,b,form),mutation=='intact')
                    if allowed:admit(b,z,candidate)
                    else:
                        snap=deepcopy(b)
                        with T.assertRaisesRegex(ValueError,'LIVED_ROUTINE_REVISION_UNQUALIFIED_METHOD'):admit(b,z,candidate)
                        T.assertEqual(b,snap)
                        independent={k:v for k,v in candidate.items() if k!='regulatory_method_ref'};independent['interpretive_hypothesis']='Independent reconsideration.';admit(b,z,independent)
                    print('consumer',stock,mutation,visible,file=consumer_stderr)
                T.assertEqual(a,r.ledger.actor('mother')[1]);T.assertEqual(w,r.ledger.world()[1])
            result=r.background(2,[rp]);a=r.ledger.actor('mother')[1];""")
s=s.replace("ns={'__name__':'statement_afterlife','repaired':sys.argv[2]=='repaired'};","ns={'__name__':'statement_afterlife','repaired':True,'consumer_repaired':consumer_repaired,'consumer_stderr':sys.stderr};")
consumer_repaired=sys.argv[3]=='repaired';sys.argv=[sys.argv[0],sys.argv[2],'repaired']
exec(compile(s,'<statement_consumer>','exec'),{'__name__':'__main__','consumer_repaired':consumer_repaired})
