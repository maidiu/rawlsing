"""Both actual independent care histories enter one world-derived period roster."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.care_institution_entrance import public_terms
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref,guardian_care_release_history,active_grant
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.prospective_course_selection import lived_election_roster
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do

class DualCare(unittest.TestCase):
    def test_independent_arrangement_and_both_lived_elections(self):
        stage='notice';calls=[]
        def model(task,p):
            a=p['actor']['id'] if 'actor' in p else None
            if task=='actor_attempt':
                op={'notice':'INSPECT','offer':'OFFER_DEPENDENT_CARE','accept':'ACCEPT_DEPENDENT_CARE','care':'CARE','meal':'EAT'}[stage]
                for q in p['practical_options']:
                    if q['operation']!=op:continue
                    if stage in ('notice','offer','accept') and q.get('grounds_status') not in ('ACTOR_LOCAL_CARE_NOTICE_ENTRANCE','ACTOR_LOCAL_DEPENDENT_CARE_COURSE'):continue
                    if stage=='care' and q.get('project_id')!='care-'+a:continue
                    if stage=='meal' and (q.get('project_id')!='own-meals' or q.get('selected_self_meal_source') not in (None,'GIVER_HELD_FOOD')):continue
                    return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    op=q['basis']['operation']
                    if op in ('CARE','EAT'):return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':4. if op=='CARE' else 1.,'provisional_exposure_fraction':1.,**({'food_units_per_active_day':1.} if op=='EAT' else {})}]}
                return {'task':task,'candidates':[]}
            if task=='prospective_course_election':
                calls.append(a);chosen=[]
                for q in p['options']:
                    op=q['option']['operation'];scope=q['scope']
                    if op=='CARE' and scope=='ORDINARY_OWN' and not (stage=='second' and mode==a):chosen.append(q['option']['option_id'])
                    if op=='EAT' and a=='mother' and stage=='second' and scope=='RELEASE':chosen.append(q['option']['option_id'])
                return {'task':task,'selected_option_ids':chosen}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('both','neighbor','mother'):
                stage='notice';r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['holdings']['mother']['food']=5;prog=w['dependent_care_programs']['nursery'];prog.update(duration=30,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]});ref=care_time_notice_ref(prog);prog['supplemental_guardian_care']['statement_notice_ref']=ref
                    w['public_notices']=[{'id':'nursery-public','location':'workshop','public':True,'origin_rule_ref':prog['id'],'public_text':'Neighbor offers childcare subject to agreement.','public_terms':public_terms(prog,['neighbor'])},{'id':ref,'location':'workshop','public':True,'origin_rule_ref':prog['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry'],'effective_from':13}]
                    for a in p:
                        if a['id'] in ('mother','neighbor'):a['projects'].append({'id':'care-'+a['id'],'object':'care for Nadia','means':['CARE'],'addressed_party_ref':'nadia','status':'active'})
                        if a['id']=='mother':a['projects'].append({'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'})
                    r.ledger.initialize(w,p);self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                    for stage,a,op in [('notice','mother','INSPECT'),('offer','mother','OFFER_DEPENDENT_CARE'),('accept','neighbor','ACCEPT_DEPENDENT_CARE')]:
                        x=r.step(a);self.assertEqual((x['attempt'],x['status']),(op,'PERFORMED'))
                    self.assertIsNotNone(active_grant(r.ledger.world()[1],'neighbor','nadia'))
                    stage='care'
                    for a in ('mother','neighbor'):
                        for _ in range(3):self.assertEqual((r.step(a)['attempt']),'CARE')
                    stage='meal'
                    for _ in range(3):self.assertEqual(r.step('mother')['attempt'],'EAT')
                    self.assertEqual(do(r,"mother","REST")["status"],"PERFORMED")
                    w=r.ledger.world()[1];src=acquired_routine_processes(w);self.assertEqual(len(src),3);self.assertEqual(lived_election_roster(w,r.ledger.actors()),['mother','neighbor'])
                    stage='first';calls.clear();snap=r.ledger.world();fake=next(q for q in src if q['actor']=='neighbor')
                    with self.assertRaisesRegex(ValueError,'DUPLICATES_POLICY_DOMAIN'):r.background(2,[fake],electing_actor_ids='ALL_LIVED')
                    self.assertEqual(calls,[]);self.assertEqual(r.ledger.world(),snap)
                    out=r.background(2,[],electing_actor_ids='ALL_LIVED');self.assertEqual(calls,['mother','neighbor']);self.assertEqual(len(out['period']['processes']),2)
                    h=guardian_care_release_history(r.ledger.world()[1]);self.assertEqual(len(h),1);self.assertEqual(next(iter(h.values()))['released_guardian_hours_not_reallocated'],8.)
                    self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED')
                    stage='second';calls.clear();before=r.ledger.world()[1];out=r.background(2,[],electing_actor_ids='ALL_LIVED');w=r.ledger.world()[1];self.assertEqual(calls,['mother','neighbor']);self.assertEqual(w['public_history'],before['public_history'])
                    self.assertEqual(len(guardian_care_release_history(w)),2 if mode=='both' else 1)
                    if mode=='both':
                        use,=release_time_use_history(w).values();self.assertEqual(use['explicit_course_hours'],2.);self.assertEqual(w['material_self_meal_periods'][-1]['consumed_food_units'],2.)
                    else:self.assertFalse(release_time_use_history(w));self.assertFalse(w.get('material_self_meal_periods'))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
