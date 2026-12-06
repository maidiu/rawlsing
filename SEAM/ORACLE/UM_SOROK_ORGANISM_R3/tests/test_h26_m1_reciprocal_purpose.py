"""H26: actual H25 adult purpose -> child co-regulation -> new purpose -> Other.
Controlled sourcefree R65 child, not R66 long ontogenesis or live inference.
"""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.co_regulation_history import exercised_coregulation_sources
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.material_conjunction import admit_authored_structural_history
import test_h25_m1_affect_generativity as h25

class ReciprocalPurpose(unittest.TestCase):
    def test_adult_child_adult(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('formed','abstain','blocked','injected','independent','independent_injected','forge'):
                with self.subTest(mode=mode):
                    self.arm(Path(d)/(mode+'.db'), mode)

    def arm(self, db, mode):
        ctl={'phase':'acquire','offers':[],'adult_offers':[]}
        source=mode not in ('blocked','injected','independent_injected')
        formed=mode in ('formed','independent','independent_injected')
        def policy(task,p):
            phase=ctl['phase'];aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid=='worker' and p.get('requesting_actor')=='child':
                    return {'task':task,'action':'CARE'}
                if aid=='worker' and phase=='adult_later':
                    rows=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_PRACTICED_PARTICULAR_CARE' and q.get('practice_ref')==ctl['new_adult_practice']]
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid!='child':return {'task':task,'action':'REST'}
                if phase in ('acquire','receive'):return {'task':task,'action':'ORIENT'}
                if phase=='return':
                    # Same policy reads native recruited child organization, not
                    # arm label; independent adult chooses its own reply.
                    if 'return-to-contact' not in {x['id'] for x in p['situated']['recruited']}:
                        return {'task':task,'action':'WAIT'}
                if phase in ('call','return'):
                    rows=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION'
                          and q['world_request']['addressed_party_ref']=='worker']
                    self.assertEqual(len(rows),1)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if phase=='later':
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='return_to_contact' and q['operation']=='ORIENT']
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            cs=[]
            if aid=='child' and phase=='acquire':
                row,=[x for x in p['historically_possible_plural_care'] if x['caregiver_ref']=='worker']
                # cite exact actual H25 feeding, not a care period or all past care
                cs=[{'kind':'ACQUIRE_CO_REGULATION_ORIENTATION','caregiver_ref':'worker',
                     'perceived_cue_ref':row['perceived_cue_ref'],'period_refs':[],
                     'lived_care_event_refs':row['high_resolution_care_refs'][-1:]}]
            if aid=='child' and phase=='receive':
                rows=p.get('historically_exercised_coregulation_sources',[]);ctl['offers']=deepcopy(rows)
                self.assertEqual(bool(rows),source)
                if formed or mode=='forge':
                    exp=p['experience'];sign,=[q for q in exp['perceived_cues'] if q.get('kind')=='performed_orient' and q.get('source_actor')=='child']
                    presence,=[q for q in exp['perceived_cues'] if q.get('kind')=='coactor_present' and q.get('source_actor')=='worker']
                    basis={'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']],
                           'prior_episode_refs':[],'source_form_refs':[]}
                    if mode not in ('independent','independent_injected'):
                        basis.update(prior_episode_refs=[rows[0]['episode_ref']],exercised_coregulation_source_ref='invented' if mode=='forge' else rows[0]['id'])
                    cs=[{'kind':'ADD_FORM','formation_basis':basis,
                         'form':{'id':'return-to-contact','kind':'MEDIATOR','content':'A distinct orientation toward renewed contact.',
                                 'cues':['worker'],'enables':['ORIENT'],'scope':{'locations':['home'],'counterpart':'worker'}},
                         'new_undertaking':{'id':'return_to_contact','object':'Return to the shared encounter','motive':'A new occasion for contact','means':['ORIENT'],'priority':.9}}]
            if aid=='worker' and phase=='return':
                cs=p.get('historically_possible_care_practices',[]);ctl['adult_offers']=deepcopy(cs)
            return {'task':task,'candidates':cs}
        def continuation(rt,runtime):
            def child():return rt.ledger.actor('child')[1]
            def adult():return rt.ledger.actor('worker')[1]
            fed=child()['experienced_care_events'][-1]
            self.assertEqual(fed['giver_ref'],'worker');self.assertGreater(fed['actual_felt_body_change_model']['nutrition'],0)
            self.assertEqual(rt.step('child')['attempt'],'ORIENT')
            ori,=child()['co_regulation_orientations'];self.assertEqual(ori['source_lived_care_event_refs'],[child()['experienced_care_events'][-1]['id']])
            # Create actual bodily headroom without rewriting child body.
            ctl['phase']='quiet'
            for _ in range(4):rt.step('child',requested_action='WAIT')
            rt.step('worker',requested_action='REST');rt.step('worker',requested_action='REST')
            if mode=='blocked':
                v,w=rt.ledger.world();clock=w['clock'];ref='fiction:worker-child-care-denial'
                spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':ref,'positions':[{'id':ref+':closed','actor':'worker','field':ref,'value':'closed','source_ref':ref,'effective_from':clock,'effective_until':None}],
                      'rules':[{'id':ref,'operation':'CARE','location':'home','source_ref':ref,'target_recipient_ref':'child','effective_from':clock,'effective_until':None,'all_of':[{'kind':'RECORDED_POSITION','field':ref,'equals':'open'}]}]}
                rt.ledger.seal_source(ref,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
                v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
                rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_RECIPIENT_CONDITION',None,{'source_ref':ref,'not_actor_experience':True})
            ctl['phase']='call';before=child()['body']['comfort'];ncare=len(child()['experienced_care_events'])
            call=rt.step('child',requested_action='SIGNAL',target='worker') if mode in ('injected','independent_injected') else rt.step('child')
            self.assertEqual((call['attempt'],call['coactor'],call['status']),('SIGNAL','CARE','PARTIAL' if mode=='blocked' else 'PERFORMED'))
            self.assertEqual(len(child()['experienced_care_events']),ncare+int(mode!='blocked'))
            if mode!='blocked':self.assertGreater(child()['body']['comfort'],before)
            rows=exercised_coregulation_sources(child(),'home',rt.ledger.world()[1]['clock']+1)
            self.assertEqual(bool(rows),source)
            ctl['phase']='receive'
            if mode=='forge':
                snap=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                with self.assertRaisesRegex(InvalidDevelopment,'H01_FORMATION_UNQUALIFIED_EXERCISED_COREGULATION_SOURCE'):rt.step('child')
                self.assertEqual(snap,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
            self.assertEqual(rt.step('child')['attempt'],'ORIENT')
            state=child();self.assertEqual('return-to-contact' in state['forms'],formed)
            if formed:
                f=state['forms']['return-to-contact'];self.assertTrue(historical_form_standing(state,f))
                if mode=='formed':
                    b=f['historical_formation'];u=b['exercised_coregulation_use'];self.assertEqual(u,ctl['offers'][0])
                    for ev in (u['event_ref'],ori['origin_event'],b['event']):
                        sever=deepcopy(state);sever['evidence_paths']=[q for q in sever['evidence_paths'] if q['event']!=ev]
                        self.assertFalse(historical_form_standing(sever,f))
                    for field,pred in [('experienced_care_events',lambda q:q['id']==u['care_ref']),('experienced_care_events',lambda q:q['id'] in ori['source_lived_care_event_refs']),('participation_history',lambda q:q['event_ref']==u['event_ref']),('lived_genesis_episodes',lambda q:q['event_ref']==b['event'])]:
                        sever=deepcopy(state);sever[field]=[q for q in sever[field] if not pred(q)]
                        self.assertFalse(historical_form_standing(sever,f))
                    sever=deepcopy(state);sever['forms'][f['id']]['historical_formation'].pop('exercised_coregulation_use')
                    self.assertFalse(historical_form_standing(sever,sever['forms'][f['id']]))
                else:self.assertNotIn('exercised_coregulation_use',f['historical_formation'])
            cold=runtime()
            try:
                self.assertEqual(cold.ledger.actors(),rt.ledger.actors())
                ctl['phase']='later';later=cold.step('child');self.assertEqual(later['attempt'],'ORIENT' if formed else 'WAIT')
                self.assertTrue(cold.verify()['valid'])
            finally:cold.close()
            ctl['phase']='quiet';rt.step('worker',requested_action='REST');rt.step('child',requested_action='WAIT')
            n=len(adult()['care_contribution_episodes']);r0=adult()['body']['rest'];ctl['phase']='return';later=rt.step('child')
            self.assertEqual(later['attempt'],'SIGNAL' if formed else 'WAIT')
            if formed:
                self.assertEqual((later['coactor'],later['status']),('CARE','PERFORMED'))
                self.assertLess(adult()['body']['rest'],r0)
                self.assertEqual(len(adult()['care_contribution_episodes']),n+1)
                self.assertTrue(ctl['adult_offers'])
                q,=ctl['adult_offers'];ctl['new_adult_practice']=q['practice_ref']
                practice,=[x for x in adult()['care_practical_commitments'] if x['id']==q['practice_ref']]
                self.assertEqual(practice['source_contribution_refs'][-1],adult()['care_contribution_episodes'][-1]['id'])
                self.assertNotIn('return-to-contact',adult()['forms'])
            after=adult()['body']['rest']
            self.assertTrue(rt.verify()['valid'])
            if formed:
                ctl['phase']='adult_later';old=len(adult()['care_contribution_episodes']);self.assertEqual((rt.step('worker')['status']),'PERFORMED')
                self.assertEqual(len(adult()['care_contribution_episodes']),old+1)
                self.assertEqual(adult()['care_contribution_episodes'][-1]['operation'],'CARE')
                self.assertTrue(rt.verify()['valid'])
            print('H26',mode,'source',source,'formed',formed,'later',later['attempt'],'adult reserve',r0,after,'adult offers',len(ctl['adult_offers']),flush=True)
        h=h25.FurtherPurposeFromAffect();h.matched=None;h.arm(db,'formed',continuation,policy)

if __name__=='__main__':unittest.main()
