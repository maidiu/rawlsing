"""Actual R66/H18 childhood: renewed support does not settle a relation forever."""
import shutil, unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.co_regulation_history import possible_revision_after_nonresponse, sourcefree_revision_proposal
from um_sorok_organism.plural_care_paths import propose_one_reopening
import test_h18_m1_developmental_reconstitution as h18

OPEN='OPEN_AFTER_LIVED_CARE_NOT_SETTLED_TRUST'
UNRESOLVED='UNRESOLVED_AFTER_NONRESPONSE'

class RecurrentRelationalReconstitution(unittest.TestCase):
    def test_actual_reopened_relation_can_be_reconstituted_again(self):
        h18.DevelopmentalReconstitution().child_course(self.relation_course)

    def relation_course(self, base):
        ctl={'phase':'quiet','reply':'REFUSE','offers':[],'choices':[],'admit':True}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            aid=p['actor']['id']
            if task=='actor_attempt':
                if aid=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':ctl['reply']}
                if aid!='nadia':return {'task':task,'action':'REST'}
                if ctl['phase']=='acquire':return {'task':task,'action':'ORIENT'}
                rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request']['addressed_party_ref']=='mother']
                ctl['choices'].append(deepcopy(rows))
                return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            if aid!='nadia':return {'task':task,'candidates':[]}
            cs=[]
            if ctl['phase']=='acquire':
                row,=[q for q in p['historically_possible_plural_care'] if q['caregiver_ref']=='mother']
                self.assertTrue(row['high_resolution_care_refs'])
                cs=[{'kind':'ACQUIRE_CO_REGULATION_ORIENTATION','caregiver_ref':'mother','perceived_cue_ref':row['perceived_cue_ref'],'period_refs':[], 'lived_care_event_refs':row['high_resolution_care_refs']}]
            if ctl['phase']=='reopen':
                rows=[q for q in p['historically_possible_reopened_care'] if q['caregiver_ref']=='mother'];self.assertEqual(len(rows),1);cs=propose_one_reopening(rows)
            if ctl['phase'] in ('call','forge'):
                rows=deepcopy(p['historically_possible_co_regulation_revision']);ctl['offers'].append((rows,deepcopy(p['experience'])))
                if ctl['admit']:cs=sourcefree_revision_proposal(rows)
                if ctl['phase']=='forge':self.assertEqual(len(cs),1);cs[0]['latest_response_ref']=ctl['old_response']
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def runtime(db):return ConstitutiveRuntime(str(db),semantic=svc)
        def actor(rt):return rt.ledger.actor('nadia')[1]
        def orientation(rt):
            row,=[q for q in actor(rt)['co_regulation_orientations'] if q['caregiver_ref']=='mother'];return row
        def call(rt):
            ctl.update(phase='call',reply='REFUSE');x=rt.step('nadia');self.assertEqual((x['attempt'],x['status'],x['coactor']),('SIGNAL','PARTIAL','REFUSE'))
        rt=runtime(base)
        try:
            projects=[q['id'] for q in actor(rt)['projects']];forms=deepcopy(actor(rt)['forms'])
            self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            self.assertFalse([q for q in actor(rt)['co_regulation_orientations'] if q['caregiver_ref']=='mother'])
            ctl['phase']='acquire';self.assertEqual(rt.step('nadia')['attempt'],'ORIENT');first=deepcopy(orientation(rt));self.assertTrue(first['source_lived_care_event_refs'])
            call(rt);self.assertEqual(ctl['offers'][-1][0],[]);call(rt);self.assertEqual(len(ctl['offers'][-1][0]),1)
            self.assertEqual(orientation(rt)['interpretation_phase'],UNRESOLVED)
            old_responses=deepcopy(orientation(rt)['response_history']);old_history=deepcopy(orientation(rt)['interpretation_history'])
            ctl['phase']='quiet';self.assertEqual(rt.step('nadia')['attempt'],'WAIT');self.assertEqual(ctl['choices'][-1],[])
            # Requested signal, but independent actual maternal FEED, not a claimed autonomous child choice.
            ctl.update(phase='reopen',reply='FEED');old=actor(rt)['body']['nutrition'];x=rt.step('nadia',requested_action='SIGNAL',target='mother')
            self.assertEqual((x['status'],x['coactor']),('PERFORMED','FEED'));self.assertGreater(actor(rt)['body']['nutrition'],old)
            self.assertEqual(orientation(rt)['interpretation_phase'],OPEN)
            reopened=deepcopy(orientation(rt));self.assertEqual(reopened['response_history'],old_responses)
            call(rt);self.assertEqual(ctl['offers'][-1][0],[]);self.assertEqual(orientation(rt)['interpretation_phase'],OPEN);self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        for mode in ('suspend','abstain','forge'):
            with self.subTest(mode=mode):
                db=Path(base).with_name('h23-'+mode+'.db');shutil.copyfile(base,db);rt=runtime(db)
                ctl.update(admit=mode!='abstain',phase='call',reply='REFUSE',old_response=old_responses[-1]['id'])
                try:
                    if mode=='forge':
                        ctl['phase']='forge';snap=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                        with self.assertRaisesRegex(InvalidDevelopment,'COREGULATION_REVISE_NO_CURRENT_LIVED_RESPONSE'):rt.step('nadia')
                        self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),snap);continue
                    call(rt);rows,exp=ctl['offers'][-1];row,=rows
                    self.assertEqual(row['reopened_from_lived_care_ref'],reopened['interpretation_history'][-1]['personally_lived_care_ref'])
                    o=orientation(rt);fresh=[q['id'] for q in o['response_history'][len(old_responses):]]
                    self.assertEqual(row['contradicting_lived_response_refs'],fresh);self.assertEqual(o['response_history'][:len(old_responses)],old_responses);self.assertEqual(o['interpretation_history'][:len(old_history)],old_history)
                    state=deepcopy(actor(rt));r=next(q for q in state['co_regulation_orientations'] if q['id']==first['id']);r['interpretation_phase']=OPEN;r['interpretation_history']=deepcopy(reopened['interpretation_history']);event=r['response_history'][-1]['event_ref']
                    self.assertEqual(possible_revision_after_nonresponse(state,exp,event),rows)
                    sever=deepcopy(state);sever['experienced_care_events']=[q for q in sever['experienced_care_events'] if q['id']!=row['reopened_from_lived_care_ref']];self.assertEqual(possible_revision_after_nonresponse(sever,exp,event),[])
                    sever=deepcopy(state);prior=r['response_history'][-2]['event_ref'];sever['evidence_paths']=[q for q in sever['evidence_paths'] if q['event']!=prior];self.assertEqual(possible_revision_after_nonresponse(sever,exp,event),[])
                    self.assertEqual(o['interpretation_phase'],UNRESOLVED if mode=='suspend' else OPEN)
                    snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=runtime(db);self.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap)
                    ctl['phase']='quiet';later=rt.step('nadia');self.assertEqual(later['attempt'],'WAIT' if mode=='suspend' else 'SIGNAL')
                    self.assertEqual([q['id'] for q in actor(rt)['projects']],projects);self.assertEqual(actor(rt)['forms'],forms);self.assertTrue(rt.verify()['valid'])
                    print('H23 relationship',mode,'fresh nonresponses',len(fresh),'history',len(o['interpretation_history']),'later',later['attempt'],flush=True)
                finally:rt.close()

if __name__=='__main__':unittest.main()
