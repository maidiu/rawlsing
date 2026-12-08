"""Actual finite arrangements beneath two separately constituted project premises.

Controlled policies witness the native interface, not live organismic
determination or historical acquisition of the authored starting projects.
"""
import tempfile,unittest
from pathlib import Path
from test_h51_m2_ordinary_occasions import fixture
from test_h37_m2_food_production_household import semantic
from test_h42_m2_dependent_care import do
from modern_generation_port_r28 import ConditionalPolicy,policy_check
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_occasions import OFFER,ACCEPT,DECLINE,CANCEL,history
from um_sorok_organism.semantics import ValidatingSemanticService,HeuristicSemanticProvider
from um_sorok_organism.types import copy

def project(a,other,op):
    return {'id':a+'-song','object':'a particular occasion for singing',
        'motive':'enjoy singing' if a=='father' else 'time away from ordinary work',
        'status':'active','priority':.8,'means':op,
        'ordinary_occasion_program_ref':'song','ordinary_occasion_partner_ref':other}

def policy(a,op,ref):
    return {'actions':[{'action':op,'option_match':{
        'grounds_status':'ACTOR_LOCAL_ORDINARY_OCCASION_COURSE',
        'project_id':a+'-song','world_request':{'material_object_ref':ref}}},
        {'action':'WAIT'}]}

class OccasionRecruitment(unittest.TestCase):
    def test_independent_ordinary_activity_with_and_without_attendance(self):
        for both in (False,True):
            with self.subTest(both=both),tempfile.TemporaryDirectory() as d:
                db=str(Path(d)/'world');r=ConstitutiveRuntime(db,semantic=semantic({}))
                try:
                    w,people=fixture()
                    for a in people:
                        if a['id']=='father':
                            a['projects']=[project('father','neighbor',[OFFER,CANCEL,'SING'])]
                        elif a['id']=='neighbor':
                            a['projects']=[project('neighbor','father',[ACCEPT,DECLINE,'SING'])]
                    r.ledger.initialize(w,people)
                    def select(a,op,ref):
                        q=policy(a,op,ref);policy_check(q)
                        r.semantic=ValidatingSemanticService(ConditionalPolicy({a:q}))
                        return r.plan(a)
                    plan=select('father',OFFER,'song')
                    self.assertEqual((plan.action,plan.target,plan.object_ref),(OFFER,'neighbor','song'))
                    self.assertEqual(plan.purpose_selection['project_id'],'father-song')
                    before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    with self.assertRaisesRegex(ValueError,'OCCASION_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                        r.step('father',target='mother')
                    self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']))
                    self.assertEqual(r.step('father')['status'],'PERFORMED')
                    w=r.ledger.world()[1];o=w['ordinary_occasion_history'][-1]['id']
                    self.assertFalse(history(w)[2])
                    offer_sign=w['public_history'][-1]['occasion_offer_cue_ref']
                    _,recipient=r.ledger.actor('neighbor')
                    self.assertEqual(sum(offer_sign in p.get('received_cue_refs',[]) for p in recipient['evidence_paths']),1)
                    for who in ('mother','father'):
                        _,other=r.ledger.actor(who)
                        self.assertFalse(any(offer_sign in p.get('received_cue_refs',[]) for p in other['evidence_paths']))
                    self.assertEqual(select('mother',ACCEPT,o).action,'WAIT')
                    self.assertEqual(select('father','SING',o).action,'WAIT')
                    plan=select('neighbor',ACCEPT,o)
                    self.assertEqual((plan.action,plan.target,plan.object_ref),(ACCEPT,'father',o))
                    self.assertEqual(plan.purpose_selection['project_id'],'neighbor-song')
                    self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertIn(o,history(w)[2])
                    self.assertFalse(history(w)[4])
                    response_sign=w['public_history'][-1]['occasion_response_cue_ref']
                    _,inviter=r.ledger.actor('father')
                    self.assertEqual(sum(response_sign in p.get('received_cue_refs',[]) for p in inviter['evidence_paths']),1)
                    for who in ('mother','neighbor'):
                        _,other=r.ledger.actor(who)
                        self.assertFalse(any(response_sign in p.get('received_cue_refs',[]) for p in other['evidence_paths']))
                    self.assertEqual(select('father','SING',o).action,'WAIT')
                    r.background(14-w['clock'],[])
                    plan=select('father','SING',o)
                    self.assertEqual((plan.action,plan.target,plan.object_ref),('SING',None,o))
                    self.assertEqual(plan.practical_selection['selected_ordinary_occasion_course']['occasion_ref'],o)
                    self.assertEqual(r.step('father')['status'],'PERFORMED')
                    self.assertEqual(set(history(r.ledger.world()[1])[4][o]),{'father'})
                    self.assertEqual(select('father','SING',o).action,'WAIT')
                    if both:
                        self.assertEqual(select('neighbor','SING',o).action,'SING')
                        self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                    else:
                        # Mere agreement does not commandeer another person.
                        r.semantic=semantic({})
                        self.assertEqual(do(r,'neighbor','MOVE',obj='home')['status'],'PERFORMED')
                        self.assertEqual(select('neighbor','SING',o).action,'WAIT')
                    w=r.ledger.world()[1];pub=copy(w['public_history'])
                    r.background(22-w['clock'],[]);w=r.ledger.world()[1]
                    _,_,_,closed,acts=history(w)
                    self.assertEqual(set(acts[o]),{'father','neighbor'} if both else {'father'})
                    self.assertEqual(closed[o]['unrepresented_participants'],[] if both else ['neighbor'])
                    self.assertEqual(w['public_history'],pub)
                    self.assertTrue(r.verify()['valid']);snapshot=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=semantic({}))
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snapshot)
                finally:r.close()

    def test_sourcefree_fallback_does_not_manufacture_consent_or_attendance(self):
        body={};row={'option_id':'arranged','project_id':'p',
            'grounds_status':'ACTOR_LOCAL_ORDINARY_OCCASION_COURSE',
            'binding_status':'OWN_SITUATED_COURSE_NOT_ASSENT_OR_SUCCESS'}
        packet={'actor':{'id':'a','body':body},'options':[
            {'action':ACCEPT,'practical_alternatives':[row]},
            {'action':'WAIT','practical_alternatives':[]}]}
        self.assertEqual(HeuristicSemanticProvider().propose('actor_attempt',packet)['action'],'WAIT')
        # A normal song remains available, separately from the arrangement.
        packet['options']=[{'action':'SING','project_courses':[{'project_id':'p'}],
            'practical_alternatives':[row,{'option_id':'solo','project_id':None}]},
            {'action':'WAIT','practical_alternatives':[]}]
        result=HeuristicSemanticProvider().propose('actor_attempt',packet)
        self.assertEqual(result['action'],'SING')
        self.assertEqual(result['practical_option_id'],'solo')
        self.assertIsNone(result['project_id'])

    def test_particular_windows_independently_recruited(self):
        from um_sorok_organism.ordinary_occasions import FLEX_POLICY,window_request
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'world'),semantic=semantic({}))
            try:
                w,people=fixture()
                w['ordinary_occasion_charters']['song'].update(policy=FLEX_POLICY,start=10,end=28)
                for a in people:
                    if a['id'] in ('father','neighbor'):
                        other='neighbor' if a['id']=='father' else 'father'
                        p=project(a['id'],other,[OFFER,ACCEPT,DECLINE,CANCEL,'SING'])
                        p['ordinary_occasion_window_preferences']=[[12,16]] if a['id']=='father' else [[18,22]]
                        a['projects']=[p]
                r.ledger.initialize(w,people)
                def choose(a,op,ref,expected):
                    q=policy(a,op,ref);policy_check(q)
                    r.semantic=ValidatingSemanticService(ConditionalPolicy({a:q}))
                    plan=r.plan(a)
                    self.assertEqual(plan.action,expected)
                    if expected!='WAIT':
                        self.assertEqual(plan.object_ref,ref)
                        self.assertEqual(plan.purpose_selection['project_id'],a+'-song')
                    return plan
                first=window_request('song',12,16)
                counter=window_request('song',18,22)
                choose('father',OFFER,counter,'WAIT')
                choose('father',OFFER,first,OFFER)
                self.assertEqual(r.step('father')['status'],'PERFORMED')
                o=r.ledger.world()[1]['ordinary_occasion_history'][-1]['id']
                choose('neighbor',DECLINE,o,DECLINE)
                self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                choose('neighbor',OFFER,first,'WAIT')
                choose('neighbor',OFFER,counter,OFFER)
                self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                w=r.ledger.world()[1];q=w['ordinary_occasion_history'][-1]['id']
                self.assertEqual(history(w)[1][q]['start'],18)
                self.assertNotIn(q,history(w)[2])
                choose('father',ACCEPT,q,ACCEPT)
                self.assertEqual(r.step('father')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(history(w)[3][o]['operation'],DECLINE)
                self.assertIn(q,history(w)[2])
                r.background(18-w['clock'],[])
                choose('father','SING',q,'SING')
                self.assertEqual(r.step('father')['status'],'PERFORMED')
                choose('neighbor','SING',q,'SING')
                self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(set(history(w)[4][q]),{'father','neighbor'})
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
