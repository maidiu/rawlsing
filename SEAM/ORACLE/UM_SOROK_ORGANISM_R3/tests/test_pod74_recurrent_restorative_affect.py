"""Actual preverbal orientation and independent later revision receipts."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import newborn,adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService,HeuristicSemanticProvider
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.preproject_agency import preproject_anticipation_standing

class RecurrentAggregateRecovery(unittest.TestCase):
    def test_recurrent_nonresponse_after_independent_care_can_form_distinct_recovery_affect(self):
        from um_sorok_organism.plural_care_paths import propose_one_reopening
        from um_sorok_organism.co_regulation_history import possible_revision_after_nonresponse,qualified_unfinished_call,sourcefree_revision_proposal,sourcefree_co_regulation_proposal
        from unittest.mock import patch
        from um_sorok_organism.expectation_afterlife import lived_affect_standing
        matched=[]
        for mode in ('revise','abstain'):
            phase={'value':'care'}
            def initial(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                if task=='actor_attempt':return {'task':task,'action':'REST' if p['actor']['id']=='nadia' else 'WAIT'}
                cs=[]
                if p['actor']['id']=='nadia' and phase['value']=='rest':
                    cue=next(c for c in p['experience']['perceived_cues'] if c.get('modality')=='present')
                    cs=[{'kind':'ACQUIRE_PREPROJECT_ANTICIPATION','perceived_cue_ref':cue['id'],'possible_operation':'REST','orientation_mode':'APPROACH'}]+sourcefree_co_regulation_proposal(p['historically_possible_co_regulation'])
                return {'task':task,'candidates':cs}
            with tempfile.TemporaryDirectory() as d:
                db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(initial)))
                try:
                    n=newborn('nadia','Nadia');n['body'].update(rest=.12,comfort=.32)
                    m=adult('mother','Mother');m['projects']=[{'id':'care','object':'Continuing situated care','means':['CARE','FEED'],'status':'active'}]
                    r.ledger.initialize(blank_world(),[n,m])
                    src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','location':'home','start_clock':0,'end_clock':4,'max_hours_per_active_day':1,'description':'Actual care'})
                    r.background(4,[{'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','recipient':'nadia','location':'home','source_ref':src['source_ref'],'hours_per_active_day':1,'provisional_exposure_fraction':1.0}])
                    phase['value']='rest';self.assertEqual(r.step('nadia')['attempt'],'REST')
                    a=r.ledger.actor('nadia')[1];original=deepcopy(a['undergone_care_periods']);rest=deepcopy(a['expectations'])
                    self.assertEqual(len(original),1);self.assertEqual(len(a['co_regulation_orientations']),1)
                    r.close();r=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(HeuristicSemanticProvider()))
                    orig=HeuristicSemanticProvider.propose
                    def native(provider,task,p):
                        if task=='actor_attempt' and p['actor']['id']=='mother':return {'task':task,'action':'WAIT'}
                        if task=='actor_attempt' and p['actor']['id']=='nadia' and phase['value']=='fresh_calls':
                            q,=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                            return {'task':task,'practical_option_id':q['option_id']}
                        if task=='development':
                            if p['actor']['id']=='nadia' and phase['value']=='reopen':return {'task':task,'candidates':propose_one_reopening(p['historically_possible_reopened_care'])}
                            if p['actor']['id']=='nadia' and phase['value'] in ('recovery','second_recovery') and mode=='revise':
                                q,=[q for q in p['historically_possible_lived_affects'] if q['source_kind']=='EXERCISED_PREPROJECT_RECOVERY']
                                self.assertEqual(len(q['preproject_recovery_exercise']['relational_suspensions']),1)
                                self.assertTrue(q['preproject_recovery_exercise']['relational_suspensions'][0]['original_aggregate_care_basis'])
                                return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'Rest amid unfinished calling','personal_sense':'A changed lived relation','course_orientation':'NO_DIRECT_TENDENCY'}]}
                            return {'task':task,'candidates':sourcefree_revision_proposal(p.get('historically_possible_co_regulation_revision',[])) if mode=='revise' and p['actor']['id']=='nadia' else []}
                        return orig(provider,task,p)
                    with patch.object(HeuristicSemanticProvider,'propose',native):
                        for _ in range(2):
                            x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('SIGNAL','PARTIAL'))
                        a=r.ledger.actor('nadia')[1];matched.append(deepcopy(a['body']));o,=a['co_regulation_orientations'];responses=deepcopy(o['response_history'])
                        self.assertEqual(len(responses),2);self.assertTrue(all(qualified_unfinished_call(a,o,q) for q in responses))
                        if mode=='revise':
                            self.assertEqual(o['interpretation_phase'],'UNRESOLVED_AFTER_NONRESPONSE')
                            self.assertEqual(o['interpretation_history'][0]['qualified_nonresponse_sources'],[qualified_unfinished_call(a,o,q) for q in responses])
                        else:
                            ev=responses[-1]['event_ref'];ex={'actor':'nadia'}
                            self.assertEqual(len(possible_revision_after_nonresponse(a,ex,ev)),1)
                            for field,key in [('evidence_paths','event'),('participation_history','event_ref'),('lived_genesis_episodes','event_ref')]:
                                bad=deepcopy(a);bad[field]=[q for q in bad[field] if q[key]!=responses[0]['event_ref']]
                                self.assertEqual(possible_revision_after_nonresponse(bad,ex,ev),[],field)
                        phase['value']='recovery';x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('REST','PERFORMED') if mode=='revise' else ('SIGNAL','PARTIAL'))
                    a=r.ledger.actor('nadia')[1];self.assertEqual(a['undergone_care_periods'],original);self.assertEqual(a['expectations'],rest)
                    self.assertEqual(a['co_regulation_orientations'][0]['response_history'][:2],responses)
                    self.assertEqual(a['projects'],[]);self.assertEqual(a['body']['language'],0);self.assertTrue(r.verify()['valid'])
                    if mode=='revise':
                        f,=[f for f in a['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='EXERCISED_PREPROJECT_RECOVERY']
                        self.assertTrue(lived_affect_standing(materialize(a,r.ledger.world()[1]),f))
                        bad=deepcopy(a);bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=responses[0]['event_ref']]
                        self.assertFalse(lived_affect_standing(materialize(bad,r.ledger.world()[1]),f))
                        cut=deepcopy(r.ledger.world()[1]);cut['historical_time_allocations']=[]
                        self.assertFalse(lived_affect_standing(materialize(a,cut),f))
                        phase['value']='reopen'
                        with patch.object(HeuristicSemanticProvider,'propose',native):self.assertEqual(r.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
                        a=r.ledger.actor('nadia')[1];self.assertEqual(a['co_regulation_orientations'][0]['interpretation_phase'],'OPEN_AFTER_LIVED_CARE_NOT_SETTLED_TRUST')
                        self.assertTrue(lived_affect_standing(materialize(a,r.ledger.world()[1]),f));self.assertTrue(r.verify()['valid'])
                        # Reopening has its own actual body receipt; old failed calls
                        # cannot be reused as the next lived contradiction.
                        phase['value']='fresh_calls'
                        with patch.object(HeuristicSemanticProvider,'propose',native):
                            self.assertEqual((r.step('nadia')['status']),'PARTIAL')
                            a=r.ledger.actor('nadia')[1];self.assertEqual(a['co_regulation_orientations'][0]['interpretation_phase'],'OPEN_AFTER_LIVED_CARE_NOT_SETTLED_TRUST')
                            self.assertEqual(r.step('nadia')['status'],'PARTIAL')
                            a=r.ledger.actor('nadia')[1];self.assertEqual(a['co_regulation_orientations'][0]['interpretation_phase'],'UNRESOLVED_AFTER_NONRESPONSE')
                            phase['value']='second_recovery';self.assertEqual(r.step('nadia')['attempt'],'REST')
                        a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                        second,=[q for q in a['forms'].values() if q.get('lived_affect',{}).get('basis',{}).get('source_kind')=='EXERCISED_PREPROJECT_RECOVERY' and q['id']!=f['id']]
                        b=second['lived_affect']['basis']['preproject_recovery_exercise']['relational_suspensions'][0]
                        self.assertEqual(len(b['prior_suspension_sources']),1);self.assertEqual(len(b['reopening_sources']),1)
                        self.assertEqual(len(b['nonresponse_sources']),2)
                        self.assertTrue(lived_affect_standing(materialize(a,w),f));self.assertTrue(lived_affect_standing(materialize(a,w),second))
                        cut=deepcopy(a);ev=b['nonresponse_sources'][0]['event_ref'];cut['participation_history']=[q for q in cut['participation_history'] if q['event_ref']!=ev]
                        self.assertTrue(lived_affect_standing(materialize(cut,w),f));self.assertFalse(lived_affect_standing(materialize(cut,w),second))
                        cut=deepcopy(a);ref=b['reopening_sources'][0]['care_ref'];care=next(q for q in cut['experienced_care_events'] if q['id']==ref);cut['participation_history']=[q for q in cut['participation_history'] if q['event_ref']!=care['event_ref']]
                        self.assertTrue(lived_affect_standing(materialize(cut,w),f));self.assertFalse(lived_affect_standing(materialize(cut,w),second))
                        phase['value']='reopen'
                        with patch.object(HeuristicSemanticProvider,'propose',native):self.assertEqual(r.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
                        a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1];self.assertTrue(lived_affect_standing(materialize(a,w),f));self.assertTrue(lived_affect_standing(materialize(a,w),second));self.assertTrue(r.verify()['valid'])
                    print('RELATIONAL_NONRESPONSE_MOVEMENT',mode,x['attempt'],x['status'],flush=True)
                finally:r.close()
        self.assertEqual(matched[0],matched[1])

