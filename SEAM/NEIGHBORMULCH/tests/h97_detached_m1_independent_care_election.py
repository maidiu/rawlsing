"""An actual independently acquired and elected provider course enables another's life."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref,guardian_care_release_history
from um_sorok_organism.prospective_course_selection import prospective_course_packet
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class IndependentCareElection(unittest.TestCase):
    def test_elected_provider_course_independently_releases_guardian_time(self):
        phase='acquire';calls=[]
        def model(task,p):
            if task=='actor_attempt':
                a=p['actor']['id'];op,project={'mother':('EAT','own-meals'),'neighbor':('CARE','nursery-care')}.get(a,('WAIT',None))
                for q in p['practical_options']:
                    if q['operation']==op and q['project_id']==project and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):
                        return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    op=q['basis']['operation']
                    if op in ('CARE','EAT'):return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':4. if op=='CARE' else 1.,'provisional_exposure_fraction':1.,**({'food_units_per_active_day':1.} if op=='EAT' else {})}]}
                return {'task':task,'candidates':[]}
            if task=='prospective_course_election':
                calls.append(deepcopy(p));a=p['actor']['id'];scope='ORDINARY_OWN' if a=='neighbor' else 'RELEASE'
                chosen=[] if a=='neighbor' and phase=='second' and mode=='abstain' else [q['option']['option_id'] for q in p['options'] if q['scope']==scope]
                return {'task':task,'selected_option_ids':chosen}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('supported','abstain'):
                phase='acquire';r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['holdings']['mother']['food']=5
                    w['dependent_care_programs']['nursery'].update(duration=30,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]})
                    program=w['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);program['supplemental_guardian_care']['statement_notice_ref']=ref
                    w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']}]
                    for a in p:
                        if a['id']=='mother':a['projects'].append({'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'})
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care for Nadia','means':['CARE'],'addressed_party_ref':'nadia','status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                    for _ in range(3):self.assertEqual(r.step('mother')['attempt'],'EAT')
                    for _ in range(3):
                        x=r.step('neighbor');self.assertEqual((x['attempt'],x['status']),('CARE','PERFORMED'))
                    w=r.ledger.world()[1];srcs={p['kind']:p for p in acquired_routine_processes(w)}
                    self.assertEqual(set(srcs),{'QUALIFIED_SELF_MEAL','QUALIFIED_REPRODUCTIVE_CARE'});care=srcs['QUALIFIED_REPRODUCTIVE_CARE'];self.assertEqual(care['actor'],'neighbor')
                    self.assertEqual(care['recipient'],'nadia');self.assertNotIn('coactivity_partner',care)
                    packet=prospective_course_packet(w,r.ledger.actor('neighbor')[1],2);q,=packet['options'];self.assertEqual(q['scope'],'ORDINARY_OWN');self.assertEqual(q['option']['source_ref'],care['source_ref'])
                    start=w['clock'];src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':16,'description':'qualified guardian demand'})
                    baseline=[{'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':16.,'provisional_exposure_fraction':1.}]
                    phase='first';out=r.background(2,baseline,electing_actor_ids=['neighbor']);w=r.ledger.world()[1];self.assertEqual(len(guardian_care_release_history(w)),1);self.assertEqual(len(out['period']['processes']),2)
                    self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED');w=r.ledger.world()[1]
                    phase='second';fake=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'neighbor','location':'workshop','start_clock':w['clock'],'end_clock':w['clock']+3,'max_hours_per_active_day':4,'description':'authored duplicate provider demand'})
                    w=r.ledger.world()[1];snap=r.ledger.world();duplicate={'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'neighbor','recipient':'nadia','location':'workshop','source_ref':fake['source_ref'],'hours_per_active_day':4.,'provisional_exposure_fraction':1.}
                    with self.assertRaisesRegex(ValueError,'BASELINE_DUPLICATES_ACQUIRED_CARE_SLOT'):r.background(2,baseline+[duplicate],electing_actor_ids=['mother','neighbor'])
                    self.assertEqual(r.ledger.world(),snap)
                    calls.clear();out=r.background(2,baseline,electing_actor_ids=['mother','neighbor']);after=r.ledger.world()[1]
                    self.assertEqual(after['public_history'],w['public_history']);self.assertEqual([x['actor']['id'] for x in calls],['mother','neighbor']);self.assertTrue(all('prior_own_statement' not in o['option'] for o in calls[1]['options']))
                    if mode=='supported':
                        use,=release_time_use_history(after).values();self.assertEqual(use['explicit_course_hours'],2.);meal,=after['material_self_meal_periods'];self.assertEqual(meal['consumed_food_units'],2.);self.assertEqual(after['holdings']['mother']['food'],0.)
                        self.assertEqual(len(guardian_care_release_history(after)),2)
                    else:
                        self.assertFalse(release_time_use_history(after));self.assertFalse(after.get('material_self_meal_periods'));self.assertEqual(after['holdings']['mother']['food'],2.);self.assertEqual(len(guardian_care_release_history(after)),1)
                        self.assertTrue(any(x['status']=='ELECTED_BUT_WITHHELD' for s in out['prospective_course_material_settlements'] if s['actor']=='mother' for x in s['outcomes']))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
