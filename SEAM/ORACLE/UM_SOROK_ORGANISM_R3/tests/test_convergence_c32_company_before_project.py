"""BG21 adapted to the exact H52 flexible window and C30 historical receipt.
Controlled native selection; no live provider, automatic motive or installed song project.
"""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from dataclasses import asdict
from test_h51_m2_ordinary_occasions import fixture
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import OFFER,ACCEPT,DECLINE,FLEX_POLICY,window_request,history,preproject_occasion_alternatives
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.types import digest

class CompanyBeforeProject(unittest.TestCase):
    def arm(self,mode):
        state={'ops':{},'phase':'offer','options':{},'trials':[]}
        requested=window_request('song',14,18)
        def callback(task,p):
            aid=p.get('actor',{}).get('id')
            if task=='actor_attempt':
                rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status') in ('ACTOR_LOCAL_ORDINARY_OCCASION_COURSE','ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION')]
                state['options'][aid]=deepcopy(rows)
                op=state['ops'].get(aid,'WAIT')
                if op=='TRIAL':
                    trials=[q for q in p.get('possible_end_trials',[]) if q.get('operation')=='SING']
                    state['trials']=deepcopy(trials)
                    if trials:
                        self.assertEqual(len(trials),1)
                        return {'task':task,'possible_end_trial_id':trials[0]['trial_id']}
                    return {'task':task,'action':'WAIT'}
                picked=[q for q in rows if q['operation']==op and
                    ((aid=='neighbor' and q.get('project_id') is None) or (aid=='father' and q.get('project_id')=='occasion')) and
                    (op!=OFFER or q['world_request']['material_object_ref']==requested)]
                if picked:
                    self.assertEqual(len(picked),1)
                    return {'task':task,'practical_option_id':picked[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                exp=p['experience']
                if aid=='neighbor' and state['phase']=='participate' and mode=='notice' and exp.get('own_action')=='SING':
                    cues=[q for q in exp['perceived_cues'] if q.get('kind')=='performed_sing' and q.get('source_actor')=='neighbor']
                    self.assertEqual(len(cues),1)
                    return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                        'possible_object':'Sing again when company is welcome.',
                        'possible_means':['SING'],'cue_terms':['coactor'],'perceived_cue_ref':cues[0]['id']}]}
                return {'task':task,'candidates':[]}
            raise RuntimeError(task)
        service=ValidatingSemanticService(CallbackLLMProvider(callback))
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=service)
            try:
                w,people=fixture();w['ordinary_occasion_charters']['song'].update(policy=FLEX_POLICY,start=10,end=22)
                father=next(a for a in people if a['id']=='father');receiver=next(a for a in people if a['id']=='neighbor')
                father['projects'].append({'id':'occasion','object':'a shared song','means':[OFFER,'SING'],
                    'status':'active','ordinary_occasion_program_ref':'song','ordinary_occasion_partner_ref':'neighbor',
                    'ordinary_occasion_window_preferences':[[14,18]]})
                if mode=='no_sensor':receiver['body']['sensor']=0.
                if mode=='withhold':
                    receiver['forms']['withhold_occasion']={'id':'withhold_occasion','kind':'orientation',
                        'object':'decline new engagements','cues':['ordinary_occasion_offer'],'enables':[],
                        'strength':.5,'tendencies':[{'action':ACCEPT,'polarity':'WITHHOLD','cue_terms':['ordinary_occasion_offer']}],
                        'scope':{},'access':'tacit'}
                original=deepcopy(receiver['projects']);r.ledger.initialize(w,people)
                state['ops']['father']=OFFER
                x=r.step('father');self.assertEqual((x['attempt'],x['status']),(OFFER,'PERFORMED'))
                w=r.ledger.world()[1];offer=w['ordinary_occasion_history'][-1];ref=offer['id']
                self.assertEqual((offer['start'],offer['end']),(14,18))
                a=r.ledger.actor('neighbor')[1]
                self.assertEqual(any(q.get('ordinary_occasion_offer_ref')==ref and q['kind']=='addressed_ordinary_occasion_offer' for q in actor_access(a,w).cues),mode!='no_sensor')
                pre=(digest(w),digest(a['body']),digest(r.ledger.actor('father')[1]))
                accepted=mode in ('notice','no_notice','no_attendance')
                state['ops']['neighbor']=DECLINE if mode=='decline' else 'WAIT' if mode=='ignore' else ACCEPT
                state['phase']='response';x=r.step('neighbor')
                expected=ACCEPT if accepted else DECLINE if mode=='decline' else 'WAIT'
                self.assertEqual((x['attempt'],x['status']),(expected,'PERFORMED'))
                rows=state['options']['neighbor'];ops=sorted(q['operation'] for q in rows)
                self.assertEqual(ops,[] if mode=='no_sensor' else [DECLINE] if mode=='withhold' else sorted([ACCEPT,DECLINE]))
                self.assertTrue(all(q['occasion_terms']=={'activity':'SING','start':14,'end':18} for q in rows))
                state['ops']['father']='WAIT';r.step('father')
                # Earlier charter opening does not grant the particular act.
                w=r.ledger.world()[1];r.background(10-w['clock'],[])
                state['ops']['neighbor']='SING';self.assertEqual(r.plan('neighbor').action,'WAIT')
                r.background(14-r.ledger.world()[1]['clock'],[])
                r.close();r=ConstitutiveRuntime(db,semantic=service);w=r.ledger.world()[1]
                a=r.ledger.actor('neighbor')[1];self.assertEqual(a['projects'],original)
                if accepted:
                    offer_sign=next(e['occasion_offer_cue_ref'] for e in w['public_history'] if e.get('ordinary_occasion_ref')==ref)
                    own_sign=next(e['primary_occurrence_cue_ref'] for e in w['public_history'] if e['action']==ACCEPT and e['actor']=='neighbor')
                    for cut in (offer_sign,own_sign):
                        b=deepcopy(a);b['evidence_paths']=[p for p in b['evidence_paths'] if cut not in p.get('received_cue_refs',[])]
                        access=actor_access(b,w);options=asdict(compose(materialize(b,w),access))['candidate_actions']
                        self.assertFalse(any(q.get('project_id') is None and q['world_request']['material_object_ref']==ref for opt in options if opt['action']=='SING' for q in preproject_occasion_alternatives(w,b,access,opt['action'])))
                    self.assertIn(ref,history(w)[2])
                state['phase']='participate';state['ops']['neighbor']='WAIT' if mode=='no_attendance' else 'SING';state['ops']['father']='SING' if accepted else 'WAIT'
                x=r.step('neighbor');y=r.step('father');w=r.ledger.world()[1];a=r.ledger.actor('neighbor')[1]
                self.assertEqual(x['attempt'],'SING' if accepted and mode!='no_attendance' else 'WAIT')
                self.assertEqual(y['attempt'],'SING' if accepted else 'WAIT')
                self.assertEqual(a['projects'],original)
                ends=a.get('possible_ends',[]);self.assertEqual(len(ends),int(mode=='notice'))
                if ends:self.assertEqual(ends[0]['status'],'POSSIBLE_NOT_ACQUIRED_MOTIVE')
                self.assertEqual(set(history(w)[4].get(ref,{})),{'father','neighbor'} if accepted and mode!='no_attendance' else {'father'} if accepted else set())
                self.assertFalse(any(q.get('ordinary_occasion_offer_ref')==ref for q in actor_access(r.ledger.actor('mother')[1],w).cues))
                if mode in ('notice','no_notice'):
                    if ends:
                        for attr,match in [('evidence_paths',lambda p:ends[0]['actor_perceived_cue_ref'] in p.get('received_cue_refs',[])),
                            ('lived_genesis_episodes',lambda e:e.get('event_ref')==ends[0]['origin_event'])]:
                            b=deepcopy(a);b[attr]=[p for p in b[attr] if not match(p)]
                            broken=asdict(compose(materialize(b,w),actor_access(b,w)))
                            self.assertFalse(any(o.get('possible_end_trials') for o in broken['candidate_actions'] if o['action']=='SING'))
                            self.assertFalse(any(q.get('kind')=='HISTORICALLY_NOTICED_POSSIBLE_END' and q.get('ref')==ends[0]['id'] for q in broken['currents']))
                            self.assertEqual(b['possible_ends'],ends)
                    state['phase']='trial';state['ops']['neighbor']='TRIAL';x=r.step('neighbor')
                    a=r.ledger.actor('neighbor')[1];w=r.ledger.world()[1]
                    self.assertEqual(x['attempt'],'SING' if ends else 'WAIT')
                    self.assertEqual(sum(len(e.get('trial_history',[])) for e in a.get('possible_ends',[])),int(bool(ends)))
                    self.assertIsNone(w['public_history'][-1].get('object_ref'))
                    self.assertEqual(a['projects'],original)
                self.assertTrue(r.verify()['valid'])
                return pre
            finally:r.close()
    def test_independent_entry_and_optional_new_end(self):
        pre=[]
        for mode in ('notice','no_notice','no_attendance','decline','ignore','no_sensor','withhold'):
            with self.subTest(mode=mode):
                value=self.arm(mode)
                if mode not in ('no_sensor','withhold'):pre.append(value)
        self.assertEqual(len(set(pre)),1)
