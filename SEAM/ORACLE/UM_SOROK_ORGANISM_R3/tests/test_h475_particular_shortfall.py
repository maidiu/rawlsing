"""Distinct historical shortfalls recruit independently within one operation."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.standing_earned import PLEDGE,REVIEW,SUPPLEMENT,REVIEW_SIGN,SHORTFALL_PACKET
from um_sorok_organism.earned_household_cash import GROUND,alternatives
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from test_h40_m2_household_reproduction import household_world

class ParticularShortfall(unittest.TestCase):
    def test_distinct_owed_history_not_operation_wide_inhibition(self):
        for arm in ('withhold','both','approach','none'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                st={'op':None,'amount':None,'ref':None,'form':False,'seen':[],'packet':{}}
                def model(task,p):
                    if task=='actor_attempt':
                        opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND and q['operation']==st['op']]
                        st['seen']=deepcopy(opts);st['packet']=deepcopy(p['situated'])
                        if st['amount'] is not None:opts=[q for q in opts if q['earned_cash_basis'].get('amount')==st['amount']]
                        if st['ref'] is not None:opts=[q for q in opts if q['earned_cash_basis'].get('settlement_ref')==st['ref']]
                        return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                    if task=='development':
                        offers=p.get(SHORTFALL_PACKET,[])
                        if p['actor']['id']=='father' and st['form'] and offers and arm!='none':
                            q=offers[0]
                            self.assertEqual(q['particular_settlement_ref'],st['origin'])
                            form={'id':'particular-meaning','kind':'TENSION','content':'This particular earlier shortfall matters differently.',
                                'object':q['particular_settlement_ref'],'cues':[REVIEW_SIGN],'enables':[],
                                'scope':{'locations':[q['location']]},'tendencies':[{'action':SUPPLEMENT,'polarity':pol,
                                'cue_terms':[REVIEW_SIGN]} for pol in (['APPROACH','WITHHOLD'] if arm=='both' else [arm.upper()])]}
                            return {'task':task,'candidates':[{'kind':'ADD_FORM','form':form,'formation_basis':q['formation_basis']}]}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=household_world();w['accounts']['father']=.75;w['accounts']['workshop_steward']=0.
                    w['household_reproduction_charters']['household'].update(earned_standing_worksite='workshop',
                        standing_interval=4,standing_count=2,earned_cash_request_units=[.1,.25])
                    total=sum(w['accounts'].values());r.ledger.initialize(w,people)
                    reg=r.register_sourcefree_work_regime({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','source_ref':'particular-shortfall',
                        'site':'workshop','controller':'workshop_steward','eligible_workers':['father'],'delegates':['father']})
                    def act(op,**kw):self.assertEqual(r.step('father',requested_action=op,**kw)['status'],'PERFORMED')
                    def choose(op,amount=None,ref=None,expected=None):
                        st.update(op=op,amount=amount,ref=ref)
                        x=r.step('father');self.assertEqual((x['attempt'],x['status']),(expected or op,'PERFORMED'))
                    act('INSPECT',object_ref=reg['terms_notice_ref']);act('ACCEPT_WORK_TERMS');act('MOVE',object_ref='home')
                    choose(PLEDGE);r.background(4,[]);r.background(4,[])
                    w=r.ledger.world()[1];refs=[q['id'] for q in w['household_support_history'] if q['kind']=='STANDING_CASH_SETTLEMENT']
                    self.assertEqual(len(refs),2);a,b=refs
                    choose(REVIEW);choose(SUPPLEMENT,.1,a);st['origin']=a
                    st['form']=True;choose(REVIEW,ref=None);st['form']=False
                    # Formation callback needs the originating selected object's
                    # identity, not the current review's target filter.
                    w=r.ledger.world()[1];actor=r.ledger.actor('father')[1]
                    if arm!='none':
                        self.assertEqual(actor['forms']['particular-meaning']['historical_formation']['contextual_meaning_source']['particular_settlement_ref'],a)
                    r.background(8,[]);choose(REVIEW)
                    w=r.ledger.world()[1];actor=r.ledger.actor('father')[1]
                    self.assertEqual({q['earned_cash_basis']['settlement_ref'] for q in alternatives(w,actor,actor_access(actor,w),SUPPLEMENT)},{a,b})
                    choose(SUPPLEMENT,.15,a,expected='WAIT' if arm=='withhold' else SUPPLEMENT)
                    self.assertIn(b,{q['earned_cash_basis']['settlement_ref'] for q in st['seen']})
                    self.assertEqual(a in {q['earned_cash_basis']['settlement_ref'] for q in st['seen']},arm!='withhold')
                    if arm=='both':self.assertTrue(st['packet']['particular_shortfall_antagonisms'])
                    if arm=='withhold':self.assertTrue(st['packet']['particular_shortfall_suspended'])
                    choose(SUPPLEMENT,.25,b)
                    w=r.ledger.world()[1];self.assertAlmostEqual(w['accounts']['household-purse'],.35 if arm=='withhold' else .5)
                    self.assertAlmostEqual(sum(w['accounts'].values()),total);self.assertTrue(r.verify()['valid'])
                finally:r.close()
