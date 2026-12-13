"""Personally exercised economic course: semantic alternatives become actual currents."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.standing_earned import PLEDGE,REVIEW,SUPPLEMENT,REVIEW_SIGN,SHORTFALL_PACKET
from um_sorok_organism.earned_household_cash import GROUND,alternatives
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.modality_history import FIELD
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from test_h40_m2_household_reproduction import household_world

class ShortfallMeaning(unittest.TestCase):
    def test_source_qualified_differentiated_currents(self):
        for arm in ('approach','withhold','both','none','approach_no_cash'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'op':None,'amount':None,'form':False,'offers':[]}
                def model(task,p):
                    if task=='actor_attempt':
                        opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND and q['operation']==state['op']]
                        if state['amount'] is not None:opts=[q for q in opts if q['earned_cash_basis'].get('amount')==state['amount']]
                        return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                    if task=='development':
                        offers=p.get(SHORTFALL_PACKET,[])
                        if p['actor']['id']=='father' and state['form']:
                            state['offers']=deepcopy(offers)
                            if offers and arm!='none':
                                q=offers[0]
                                polarity=['APPROACH','WITHHOLD'] if arm=='both' else ['APPROACH' if arm=='approach_no_cash' else arm.upper()]
                                meanings={'approach':'I can make a separate contribution when my wages fail.',
                                    'withhold':'The extra contribution threatens what I can keep for myself.',
                                    'both':'I want to help and also retain some control over my own means.',
                                    'approach_no_cash':'The shortfall still matters to me.'}
                                form={'id':'shortfall-meaning','kind':'TENSION','content':meanings[arm],
                                    'cues':[REVIEW_SIGN],'enables':[],'scope':{'locations':[q['location']]},
                                    'tendencies':[{'action':SUPPLEMENT,'polarity':pol,'cue_terms':[REVIEW_SIGN]} for pol in polarity]}
                                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':form,'formation_basis':q['formation_basis']}]}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=household_world();w['accounts']['father']=.1 if arm=='approach_no_cash' else .75;w['accounts']['workshop_steward']=0.
                    c=w['household_reproduction_charters']['household']
                    c.update(earned_standing_worksite='workshop',standing_interval=4,standing_count=1,earned_cash_request_units=[.1,.25])
                    r.ledger.initialize(w,people)
                    reg=r.register_sourcefree_work_regime({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','source_ref':'h471-meaning',
                        'site':'workshop','controller':'workshop_steward','eligible_workers':['father'],'delegates':['father']})
                    def act(op,**kw):self.assertEqual(r.step('father',requested_action=op,**kw)['status'],'PERFORMED')
                    def choose(op,amount=None,expected=None,status='PERFORMED'):
                        state.update(op=op,amount=amount);x=r.step('father')
                        self.assertEqual((x['attempt'],x['status']),(expected or op,status))
                    act('INSPECT',object_ref=reg['terms_notice_ref']);act('ACCEPT_WORK_TERMS');act('MOVE',object_ref='home')
                    choose(PLEDGE);r.background(4,[]);state['form']=True;choose(REVIEW)
                    self.assertFalse(state['offers'])
                    state['form']=False;choose(SUPPLEMENT,.1)
                    state['form']=True;choose(REVIEW);state['form']=False
                    self.assertEqual(len(state['offers']),1)
                    w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                    origin=state['offers'][0]['formation_basis']['cue_refs'][0]
                    self.assertIn(origin,[q['id'] for q in actor_access(a,w).cues])
                    r.background(8,[])
                    w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                    self.assertFalse(any(q['kind']==REVIEW_SIGN for q in actor_access(a,w).cues))
                    dormant=compose(materialize(a,w),actor_access(a,w))
                    self.assertNotIn('shortfall-meaning',[q['id'] for q in dormant.recruited])
                    self.assertTrue(alternatives(w,a,actor_access(a,w),SUPPLEMENT))
                    # Actual fresh encounter, not a re-created genesis sign.
                    choose(REVIEW)
                    w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                    fresh=[q for q in actor_access(a,w).cues if q['kind']==REVIEW_SIGN]
                    self.assertEqual(len(fresh),1);self.assertNotEqual(fresh[0]['id'],origin)
                    view=compose(materialize(a,w),actor_access(a,w))
                    self.assertEqual('shortfall-meaning' in a['forms'],arm!='none')
                    if arm!='none':
                        self.assertIn('shortfall-meaning',[q['id'] for q in view.recruited])
                        currents=[q for q in view.currents if q.get('form_ref')=='shortfall-meaning' and q.get('action')==SUPPLEMENT]
                        self.assertEqual({q['polarity'] for q in currents},{'APPROACH','WITHHOLD'} if arm=='both' else {'APPROACH' if arm=='approach_no_cash' else arm.upper()})
                        damaged=deepcopy(a)
                        cue=state['offers'][0]['formation_basis']['cue_refs'][0]
                        for p in damaged['evidence_paths']:
                            if cue in p.get('received_cue_refs',[]):p.pop(FIELD,None)
                        v=compose(materialize(damaged,w),actor_access(damaged,w))
                        self.assertNotIn('shortfall-meaning',[q['id'] for q in v.recruited])
                    if arm=='both':self.assertTrue(any(q['action']==SUPPLEMENT for q in view.antagonisms))
                    self.assertTrue(alternatives(w,a,actor_access(a,w),SUPPLEMENT))
                    choose(SUPPLEMENT,.15,expected='WAIT' if arm=='withhold' else SUPPLEMENT,status='BLOCKED' if arm=='approach_no_cash' else 'PERFORMED')
                    self.assertAlmostEqual(r.ledger.world()[1]['accounts']['household-purse'],.1 if arm in ('withhold','approach_no_cash') else .25)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
