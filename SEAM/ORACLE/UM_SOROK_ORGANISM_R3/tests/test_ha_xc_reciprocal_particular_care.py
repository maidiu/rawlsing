"""Native R87 successor: separate received sign, formation and subsequent care.

The first mother response is independent. The later call is not answered in
its own event; the fresh sign can solicit a separate later adult activity.
Callback-conditioned contrasts, not empirical caregiving or live semantics.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world,stable_id,digest
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition

class ReciprocalParticularCare(unittest.TestCase):
    def arm(self,db,mode,later_child):
        ctl={'phase':'seed','root':None,'basis':None,'later_recruited':False}
        formed=mode!='decline';particular=mode=='particular'
        def policy(task,p):
            aid=p.get('actor',{}).get('id');phase=ctl['phase']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid=='mother' and p.get('requesting_actor'):
                    return {'task':task,'action':'CARE' if phase=='first_call' else 'WAIT'}
                if aid in ('nadia','other_child') and phase in ('first_call','later_call'):
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION'
                        and q['world_request']['addressed_party_ref']=='mother']
                    return {'task':task,'practical_option_id':q['option_id']}
                if aid=='mother' and phase=='later_care':
                    ctl['later_recruited']=ctl['root'] in {f['id'] for f in p['situated']['recruited']}
                    if not ctl['later_recruited']:return {'task':task,'action':'WAIT'}
                    # Current actually accessible signal identifies the possible
                    # recipient. The policy does not read the experimental arm.
                    sources={c['source_actor'] for c in p['accessible']['cues'] if c.get('kind')=='performed_signal'}
                    q,=[q for q in p['practical_options'] if q['operation']=='CARE'
                        and q.get('project_id') in ('care_nadia','care_other_child')
                        and q['world_request'].get('addressed_party_ref') in sources]
                    return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            if aid in ('nadia','other_child') and phase=='acquire':
                return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
            if aid=='mother' and phase=='first_call':
                ex=p['experience'];self.assertEqual((ex['own_action'],ex['status']),('CARE','PERFORMED'))
                signs={c['id'] for c in ex['perceived_cues'] if c.get('source_actor')=='nadia' and c['kind']=='performed_signal'}
                self.assertEqual(len(signs),1)
                offers=p.get('historically_possible_lived_affects',[])
                generic=[q for q in offers if q.get('source_kind')=='RECEIVED_SIGN' and q.get('current_cue_ref') in signs and q.get('object_affect_ref') is None]
                direct=[q for q in offers if q.get('source_kind')=='RECEIVED_PARTICULAR_OTHER_SIGN' and q.get('current_cue_ref') in signs]
                self.assertEqual(len(generic),1);self.assertEqual(len(direct),1)
                if not formed:return {'task':task,'candidates':[]}
                b=deepcopy((direct if particular else generic)[0]);ctl['basis']=b
                ctl['root']=stable_id('lived_form_affect',{'actor':'mother','basis':b})
                return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,
                    'affect_name':'solicitation','personal_sense':'This actual encounter becomes significant for my participation.',
                    'course_orientation':'APPROACH'}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        def person(r,aid):return r.ledger.actor(aid)[1]
        def world(r):return r.ledger.world()[1]
        r=reopen()
        try:
            m=adult('mother','Mother');m['body']['rest']=.99
            m['projects']=[{'id':'care_'+aid,'object':'care','means':['CARE'],
                            'addressed_party_ref':aid,'status':'active'} for aid in ('nadia','other_child')]
            children=[newborn(aid,aid) for aid in ('nadia','other_child')]
            for a in children:a['body']['comfort']=.1
            r.ledger.initialize(blank_world(),[m,*children])
            for aid in ('nadia','other_child'):
                ctl['phase']='seed';self.assertEqual(r.step('mother',requested_action='CARE',target=aid)['status'],'PERFORMED')
                ctl['phase']='acquire';self.assertEqual(r.step(aid,requested_action='ORIENT')['status'],'PERFORMED')
                ori,=person(r,aid)['co_regulation_orientations'];self.assertEqual(ori['caregiver_ref'],'mother')
            ctl['phase']='quiet';r.step('mother',requested_action='REST')
            ctl['phase']='first_call';x=r.step('nadia')
            self.assertEqual((x['attempt'],x['coactor'],x['status']),('SIGNAL','CARE','PERFORMED'))
            m=person(r,'mother');w=world(r);baseline=digest(w)
            roots=[f for f in m['forms'].values() if f.get('lived_affect')]
            self.assertEqual(len(roots),int(formed))
            if formed:
                f,=roots;self.assertEqual(f['id'],ctl['root']);self.assertTrue(lived_affect_standing(materialize(m,w),f))
                self.assertEqual(f['scope'],{'locations':['home'],**({'counterpart':'nadia'} if particular else {})})
                self.assertNotIn(f['id'],person(r,'nadia')['forms']);self.assertNotIn(f['id'],person(r,'other_child')['forms'])
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            ctl['phase']='quiet';r.step('mother',requested_action='REST')
            ctl['phase']='later_call';x=r.step(later_child)
            self.assertEqual((x['attempt'],x['status']),('SIGNAL','PARTIAL'))
            w=world(r);m=person(r,'mother');a=actor_access(m,w)
            self.assertTrue(any(c['kind']=='performed_signal' and c.get('source_actor')==later_child for c in a.cues))
            expected=formed and (not particular or later_child=='nadia')
            self.assertEqual(ctl['root'] in {f['id'] for f in compose(materialize(m,w),a).recruited},expected)
            if formed:
                cut=deepcopy(m);ev=ctl['basis']['current_event_ref']
                cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=ev]
                self.assertFalse(lived_affect_standing(materialize(cut,w),cut['forms'][ctl['root']]))
                self.assertNotIn(ctl['root'],{f['id'] for f in compose(materialize(cut,w),a).recruited})
            before=len(person(r,later_child)['experienced_care_events']);prior=person(r,later_child)['body']['comfort']
            ctl['phase']='later_care';x=r.step('mother')
            self.assertEqual((x['attempt'],x['status']),('CARE' if expected else 'WAIT','PERFORMED'))
            self.assertEqual(ctl['later_recruited'],expected)
            self.assertEqual(len(person(r,later_child)['experienced_care_events']),before+int(expected))
            if expected:
                self.assertGreater(person(r,later_child)['body']['comfort'],prior)
                self.assertEqual(person(r,later_child)['experienced_care_events'][-1]['giver_ref'],'mother')
            self.assertTrue(r.verify()['valid']);return baseline
        finally:r.close()

    def test_independent_matched_sign_and_later_care(self):
        baselines=[]
        for mode in ('particular','generic','decline'):
            for later in ('nadia','other_child'):
                with self.subTest(mode=mode,later=later),TemporaryDirectory() as d:
                    baselines.append(self.arm(Path(d)/'life',mode,later))
        self.assertEqual(len(set(baselines)),1)

if __name__=='__main__':unittest.main()
