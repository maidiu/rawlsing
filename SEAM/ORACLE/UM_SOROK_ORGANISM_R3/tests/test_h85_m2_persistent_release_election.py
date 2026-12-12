"""An elected course retains its exact historical option basis through later periods."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref
from um_sorok_organism.release_course_election import release_course_options,resolve_release_course_election
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class PersistentReleaseElection(unittest.TestCase):
    def test_exact_historical_election_receipt_and_later_new_statement(self):
        def model(task,p):
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q['operation']=='EAT' and q['project_id']=='own-meals' and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']=='EAT':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode,stock in [('full',2),('reverse',2),('no_support',2),('no_choice',2)]:
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]});w['holdings']['mother']['food']=stock+3
                    program=w['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);program['supplemental_guardian_care']['statement_notice_ref']=ref
                    w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']}]
                    for a in p:
                        if a['id']=='mother':a['projects'].append({'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'})
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'EAT')
                    meal,=[q for q in acquired_routine_processes(r.ledger.world()[1]) if q['kind']=='QUALIFIED_SELF_MEAL'];self.assertEqual(r.ledger.world()[1]['holdings']['mother']['food'],stock)
                    start=r.ledger.world()[1]['clock'];rows=[]
                    for a,h in [('mother',16),('neighbor',4)]:
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified care'})
                        rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
                    self.assertFalse(release_course_options(r.ledger.world()[1],r.ledger.actor('mother')[1],2))
                    r.background(2,rows);self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED')
                    w=r.ledger.world()[1];mother=r.ledger.actor('mother')[1];fresh=release_course_options(w,mother,2)[0]
                    self.assertEqual(do(r,'mother','WAIT')['status'],'PERFORMED');w=r.ledger.world()[1];mother=r.ledger.actor('mother')[1]
                    options=release_course_options(w,mother,2);self.assertEqual(len(options),1)
                    from um_sorok_organism.constitution import actor_access
                    self.assertFalse(any('own_care_time_statement' in c for c in actor_access(mother,w).cues))
                    self.assertEqual(options[0]['prior_own_statement'],fresh['prior_own_statement']);self.assertNotEqual(options[0]['option_id'],fresh['option_id'])
                    self.assertEqual(options[0]['statement_basis_status'],'OWN_HISTORICAL_RECEIPT_NOT_PRESENT_PERCEPTION')
                    old=deepcopy(w);old['clock']+=31;self.assertFalse(release_course_options(old,mother,2))
                    bad=deepcopy(w);bad['public_history']=[e for e in bad['public_history'] if e.get('primary_occurrence_cue_ref')!=fresh['statement_cue_ref']];self.assertFalse(release_course_options(bad,mother,2))
                    bad=deepcopy(mother);bad['participation_history']=[];self.assertFalse(release_course_options(w,bad,2))
                    q=options[0];self.assertEqual(q['operation'],'EAT');self.assertFalse(release_course_options(w,r.ledger.actor('neighbor')[1],2))
                    severed=deepcopy(mother);severed['evidence_paths']=[];self.assertFalse(release_course_options(w,severed,2))
                    with self.assertRaisesRegex(ValueError,'UNAVAILABLE_OPTION'):resolve_release_course_election(w,mother,2,[fresh['option_id']])
                    with self.assertRaisesRegex(ValueError,'UNAVAILABLE_OPTION'):resolve_release_course_election(w,mother,2,['forged'])
                    with self.assertRaisesRegex(ValueError,'UNAVAILABLE_OPTION'):resolve_release_course_election(w,mother,1,[q['option_id']])
                    elected=resolve_release_course_election(w,mother,2,[] if mode=='no_choice' else [q['option_id']]);self.assertEqual(bool(elected),mode!='no_choice')
                    if elected:
                        bad=deepcopy(elected[0]);bad['hours_per_active_day']=2.;snap=r.ledger.world()
                        with self.assertRaisesRegex(ValueError,'PROCESS_DIVERGENCE'):r.background(2,rows+[bad])
                        self.assertEqual(r.ledger.world(),snap)
                    if mode=='no_support':rows=[q for q in rows if q['actor']!='neighbor']
                    rows+=elected
                    before=r.ledger.world()[1];r.background(2,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];uses={k:q for k,q in release_time_use_history(w).items() if q['start_clock']==before['clock']}
                    self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
                    if mode not in ('no_support','no_choice'):
                        u,=uses.values();q,=w['material_self_meal_periods'];self.assertEqual(u['release_course_option_ref'],elected[0]['release_course_option_ref']);self.assertEqual((u['explicit_course_hours'],u['unused_released_hours']),(2.,6.));self.assertEqual((q['requested_food_units'],q['consumed_food_units'],q['uncovered_food_units']),(2.,float(stock),2.-stock));self.assertEqual(w['holdings']['mother']['food'],0.);self.assertEqual(q['giver'],q['recipient']);self.assertEqual(bool(q['actual_recipient_nutrition_gain']),bool(stock))
                        from um_sorok_organism.types import digest
                        p=next(p for p in w['historical_periods'][-1]['processes'] if p.get('release_course_option_ref'))
                        basis=p['release_course_election_basis'];self.assertEqual(basis,options[0]);self.assertEqual(u['release_course_election_basis_digest'],digest(basis));self.assertEqual(release_time_use_history(w,r.ledger.actors())[u['id']],u)
                        bad=deepcopy(w);bad['cues']=[c for c in bad['cues'] if c['id']!=basis['statement_cue_ref']]
                        with self.assertRaisesRegex(ValueError,'HISTORICAL_BASIS_DIVERGENCE'):release_time_use_history(bad)
                        bad=deepcopy(w);bad['public_history']=[e for e in bad['public_history'] if e.get('primary_occurrence_cue_ref')!=basis['statement_cue_ref']]
                        with self.assertRaisesRegex(ValueError,'HISTORICAL_BASIS_DIVERGENCE'):release_time_use_history(bad)
                        bad=r.ledger.actors();bad['mother']['evidence_paths']=[]
                        with self.assertRaisesRegex(ValueError,'HISTORICAL_BASIS_DIVERGENCE'):release_time_use_history(w,bad)
                        bad=deepcopy(w);next(p for p in bad['historical_periods'][-1]['processes'] if p.get('release_course_option_ref'))['release_course_election_basis']['statement_event_ref']='false-event'
                        with self.assertRaisesRegex(ValueError,'TIME_USE_DIVERGENCE'):release_time_use_history(bad)
                        results[mode]=(u,q,r.ledger.actor('mother')[1]['body'])
                        self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED');w2=r.ledger.world()[1];mother2=r.ledger.actor('mother')[1];option2=release_course_options(w2,mother2,2)[0]
                        self.assertNotEqual(option2['statement_cue_ref'],basis['statement_cue_ref']);self.assertEqual(option2['prior_own_statement']['explicit_course_hours'],'2.00000')
                        later=resolve_release_course_election(w2,mother2,2,[option2['option_id']]);base=[p for p in rows if not p.get('release_course_option_ref')];r.background(2,base+later);w2=r.ledger.world()[1];all_uses=release_time_use_history(w2,r.ledger.actors());self.assertEqual(len(all_uses),2);self.assertEqual(all_uses[u['id']],u);self.assertEqual(w2['material_self_meal_periods'][-1]['consumed_food_units'],0.)
                        bad=deepcopy(w);bad['material_self_meal_periods'][0]['consumed_food_units']=99.
                        with self.assertRaisesRegex(ValueError,'ACTUAL_MEAL'):release_time_use_history(bad)
                    else:self.assertFalse(uses);self.assertFalse(w.get('material_self_meal_periods'));self.assertEqual(w['holdings']['mother']['food'],stock)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['full'],results['reverse'])
