"""A guardian's actual release enables a particular independently acquired ensemble."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class ReleasedPluralPractice(unittest.TestCase):
    def test_independent_ensemble_and_actual_release(self):
        def model(task,p):
            if task=='actor_attempt':
                if p['actor']['id']=='mother' and not p.get('requesting_actor'):
                    for q in p.get('ensemble_options',[]):
                        if q['invited_actor_refs']==['father','friend']:return {'task':task,'practical_option_id':q['option_id']}
                if p.get('requesting_actor')=='mother':
                    for q in p['practical_options']:
                        if q['operation']=='SING' and q['project_id']=='song':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis'].get('coactivity_group'):return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':4.,'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Singing together.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode in ('both','reverse','no_support','no_partner','partner_overbooked'):
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]})
                    p.append(adult('friend','Friend','workshop'))
                    for a in p:
                        if a['id'] in ('father','friend','mother'):
                            a['location']='workshop';a['projects'].append({'id':'song','object':'sing together','means':['SING'],'status':'active'})
                        if a['id']=='neighbor':a['location']='home';a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p)
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'SING')
                    rows=[{**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for q in acquired_routine_processes(r.ledger.world()[1])];self.assertEqual(len(rows),3)
                    self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED');self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','MOVE',obj='workshop')['status'],'PERFORMED');_,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                    for q in rows:
                        if q['actor']=='mother':q['contingent_on_guardian_release']=True
                    if mode=='no_partner':rows=[q for q in rows if q['actor']!='friend']
                    start=r.ledger.world()[1]['clock']
                    for a,h in [('mother',16),('neighbor',4)]:
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified care'})
                        if a=='neighbor' and mode=='no_support':continue
                        rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
                    if mode=='partner_overbooked':
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_OTHER_OBLIGATION','actor':'father','location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':16,'description':'independent other occupation'})
                        rows.append({'kind':'QUALIFIED_OTHER_OBLIGATION','actor':'father','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':16.,'provisional_exposure_fraction':1.})
                    before=r.ledger.world()[1];r.background(2,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];uses=release_time_use_history(w)
                    self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
                    if mode in ('both','reverse'):
                        q=next(iter(uses.values()));self.assertEqual(q['explicit_course_hours'],8.);self.assertEqual({x['actor'] for x in alloc['supported_practice_doses']},{'mother','father','friend'});self.assertTrue(all(x['supported_hours']==8. and len(x['required_reserve_claim_refs'])==3 for x in alloc['supported_practice_doses']));self.assertEqual(alloc['actor_hour_claims_per_day']['father'],4.)
                        results[mode]=(q,{k:v['body'] for k,v in r.ledger.actors().items()})
                        bad=deepcopy(w);bad['historical_periods'][-1]['processes']=[x for x in bad['historical_periods'][-1]['processes'] if x['actor']!='friend']
                        with self.assertRaises(ValueError):release_time_use_history(bad)
                    else:self.assertFalse(uses);self.assertFalse(alloc['supported_practice_doses'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['both'],results['reverse'])
