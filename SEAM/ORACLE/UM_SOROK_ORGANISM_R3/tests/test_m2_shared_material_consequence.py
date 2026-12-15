"""Independently initiated shared material activity changes another's possibilities.

One person's own ordinary material act changes a shared physical object or
surface state. Other people's subsequent situated possibilities change through
that actual world state, and their own later receipts remain available to the
existing psychological formation owners. No shared motive, consent, teaching
intention or privileged cause is inferred.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.types import adult,newborn,blank_world,GRADE
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import (
    OPEN_EXPLORATION_POLICY,OPEN_SHARED_USE_POLICY,PRODUCT_FORM_POLICY,ordinary_object_state,ordinary_product_forms)
from um_sorok_organism.material_investments import material_investment_standing
from um_sorok_organism.material_conjunction import (
    admit_authored_structural_history,evaluate_material_conjunction)
from um_sorok_organism.originary_world import POLICY as ORIGINARY_POLICY,prepare_originary_world


def worker_runtime(db,choose=None,develop=None):
    def callback(task,packet):
        if task=='expression':
            return {'task':task,'surface':'Ordinary life.'}
        if task=='actor_attempt':
            if choose is not None:
                answer=choose(packet)
                if answer is not None:
                    return {'task':task,**answer}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            if develop is not None:
                candidates=develop(packet)
                if candidates is not None:
                    return {'task':task,'candidates':candidates}
            return {'task':task,'candidates':[]}
        raise AssertionError(task)
    return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(
        CallbackLLMProvider(callback)))


def shared_object_world(*,marked=False):
    w=blank_world()
    w['sites']['workshop'].update(ordinary_surfaces=['bench','shelf'])
    w['sites']['home'].update(ordinary_surfaces=['table'])
    if marked:
        w['material_objects']['workpiece']={
            'id':'workpiece','kind':'ORDINARY_MATERIAL_OBJECT','location':'home',
            'visible':True,'grade':GRADE,'condition':.96,'owner':'community',
            'ordinary_handling':{
                'source_ref':'fiction:shared-marked-workpiece',
                'initial':{'location':'home','surface':'table','face':0},
                'faces':[{'hue':'red','contour':'round','pattern':'plain'},
                         {'hue':'blue','contour':'round','pattern':'striped'}],
                'participants':['marker','practitioner','eraser'],'destinations':['home'],
                'marking':{'markers':['marker'],'erasers':['eraser'],
                           'forms':['circle','cross'],'capacity':2,'budget':2}}}
    else:
        w['material_objects']['workpiece']={
            'id':'workpiece','kind':'ORDINARY_MATERIAL_OBJECT','location':'workshop',
            'visible':True,'grade':GRADE,'condition':.96,'owner':'community',
            'ordinary_handling':{
                'source_ref':'fiction:shared-workpiece',
                'initial':{'location':'workshop','surface':'bench','face':0},
                'faces':[{'hue':'blue','contour':'round','pattern':'plain'},
                         {'hue':'red','contour':'round','pattern':'striped'}],
                'participants':[],'destinations':['workshop'],
                'handling_policy':OPEN_EXPLORATION_POLICY}}
    return w


def state_spec(marked=False):
    rules=[
        {'id':'practice-on-red-side','operation':'PRACTICE','location':'workshop',
         'source_ref':'fiction:shared-workpiece-state-law',
         'effective_from':0,'effective_until':None,
         'all_of':[{'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece',
                    'location':'workshop','surface':'bench','face':1}]},
        ]
    if marked:
        rules.append({'id':'practice-after-cross','operation':'PRACTICE','location':'home',
             'source_ref':'fiction:shared-workpiece-state-law',
             'effective_from':0,'effective_until':None,
             'all_of':[{'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece',
                        'location':'home','surface':'table','face':0,
                        'marked':True,'mark_form':'cross'}]})
    return {'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY',
            'source_ref':'fiction:shared-workpiece-state-law','positions':[],
            'rules':rules}


class SharedMaterialConsequence(unittest.TestCase):
    def test_independent_turn_changes_other_possibilities_and_later_receipt(self):
        for arm in ('turned','untouched','withheld'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                db=Path(d)/'life';state={'child_practice':False,'child_inspect':False}
                def choose(p):
                    aid=p['actor']['id']
                    if aid=='child' and state['child_practice']:
                        rows=[q for q in p.get('practical_options',[])
                              if q.get('operation')=='PRACTICE' and q.get('project_id')=='movement']
                        if rows:return {'practical_option_id':rows[0]['option_id']}
                    if aid=='child' and state['child_inspect']:
                        rows=[q for q in p.get('practical_options',[])
                              if q.get('operation')=='INSPECT'
                              and (q.get('world_request') or {}).get('material_object_ref')=='workpiece']
                        if rows:return {'practical_option_id':rows[0]['option_id']}
                    return None
                def develop(p):
                    if p['actor']['id']=='child' and state.get('child_invest'):
                        rows=[q for q in p.get('historically_possible_material_meanings',[])
                              if q.get('material_object_ref')=='workpiece'
                              and q.get('first_person_source_refs')]
                        if rows:return [{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':'workpiece',
                                         'orientation':'SUSTAIN'}]
                    return []
                r=worker_runtime(db,choose,develop)
                try:
                    w=shared_object_world()
                    maker=adult('maker','Maker','workshop')
                    inspector=adult('inspector','Inspector','workshop')
                    child=newborn('child','Child','home')
                    child['body'].update(motor=.45,sensor=.85,rest=.95,nutrition=.95)
                    child['projects']=[{'id':'movement','object':'practice movement',
                                        'means':['PRACTICE'],'status':'active','priority':.5}]
                    people=[maker,inspector,child]
                    admit_authored_structural_history(w,{a['id'] for a in people},state_spec())
                    r.ledger.initialize(w,people,source_seals=[
                        ('state_law','FICTIONAL_WORLD_CONDITIONING',state_spec())])
                    # Before any material change: the child is not co-present and has no object receipt.
                    self.assertFalse(r.ledger.actor('child')[1]['object_encounters'])
                    self.assertEqual(r.step('child',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    before=r.ledger.world()[1]['clock']
                    state['child_practice']=True
                    x=r.step('child')
                    self.assertEqual((x['attempt'],x['status']),('PRACTICE','BLOCKED'))
                    auditor=r.ledger.world()[1]['material_gate_audit'][-1]
                    self.assertEqual(auditor['operation'],'PRACTICE')
                    self.assertEqual(auditor['objective_rule_evaluation']['decision'],'BLOCKED')
                    self.assertIn('NOT_MET',[c['status'] for e in auditor['objective_rule_evaluation']['evaluations']
                                            for c in e['clause_outcomes']])
                    child=r.ledger.actor('child')[1]
                    blocked=[e for e in child['lived_genesis_episodes']
                             if e.get('actor_felt_attempt')=='PRACTICE' and e.get('unfinished_own_activity')]
                    self.assertEqual(len(blocked),1)
                    self.assertTrue(child['evidence_paths'][-1]['received_cue_refs'])
                    # Child leaves; the independent workshop act happens without them.
                    self.assertEqual(r.step('child',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    # Inspector's own inspection is possible and records only the visible face.
                    self.assertEqual(r.step('inspector',requested_action='INSPECT',object_ref='workpiece')['status'],'PERFORMED')
                    first_inspection=deepcopy(r.ledger.actor('inspector')[1]['object_encounters'][-1])
                    if arm=='turned':
                        self.assertEqual(r.step('maker',requested_action='TURN_OBJECT',object_ref='workpiece')['status'],'PERFORMED')
                        w2=r.ledger.world()[1]
                        self.assertEqual(ordinary_object_state(w2,w2['material_objects']['workpiece'])['face'],1)
                        # The same independent act leaves inspection possible but changes
                        # what another person can visually receive; no maker identity is shown.
                        self.assertEqual(r.step('inspector',requested_action='INSPECT',object_ref='workpiece')['status'],'PERFORMED')
                        second_inspection=r.ledger.actor('inspector')[1]['object_encounters'][-1]
                        self.assertNotEqual(first_inspection['received_public_description'],
                                            second_inspection['received_public_description'])
                        self.assertIn('red',second_inspection['received_public_description'])
                        self.assertNotIn('maker',str(second_inspection))
                    elif arm=='withheld':
                        # Inspector declines the possible turn; nothing changes automatically.
                        self.assertEqual(r.step('inspector',requested_action='REST')['status'],'PERFORMED')
                        self.assertEqual(ordinary_object_state(r.ledger.world()[1],
                            r.ledger.world()[1]['material_objects']['workpiece'])['face'],0)
                    # The child was absent for the act and has no direct object receipt yet.
                    self.assertFalse(r.ledger.actor('child')[1]['object_encounters'])
                    self.assertEqual(r.step('child',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    # Child's possibility depends on the actual changed material state.
                    x=r.step('child',requested_action='PRACTICE')
                    self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED' if arm=='turned' else 'BLOCKED'))
                    # A later independently selected inspection yields the child's own receipt.
                    child=r.ledger.actor('child')[1]
                    self.assertTrue(child['lived_genesis_episodes'])
                    state['child_practice']=False
                    state['child_inspect']=True;state['child_invest']=True
                    x=r.step('child')
                    self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                    child=r.ledger.actor('child')[1]
                    enc=[e for e in child['object_encounters'] if e.get('material_object_ref')=='workpiece']
                    self.assertEqual(len(enc),1)
                    self.assertEqual(enc[0]['personally_attempted_operation'],'INSPECT')
                    self.assertNotIn('source_actor',enc[0])
                    # Existing material-investment owner admits a personal orientation
                    # from this own receipt, without imported motive or world right.
                    self.assertEqual(len(child['material_investments']),1)
                    inv=child['material_investments'][0]
                    self.assertEqual((inv['material_object_ref'],inv['orientation']),
                                     ('workpiece','SUSTAIN'))
                    self.assertTrue(inv['source_personal_encounter_refs'])
                    self.assertNotIn('maker',str(inv))
                    self.assertTrue(material_investment_standing(child,inv))
                    if arm=='turned':
                        # Another independent act changes the shared state back;
                        # the possibility is lost again without erasing history.
                        self.assertEqual(r.step('inspector',requested_action='TURN_OBJECT',object_ref='workpiece')['status'],'PERFORMED')
                        self.assertEqual(r.step('child',requested_action='PRACTICE')['status'],'BLOCKED')
                        self.assertTrue(material_investment_standing(r.ledger.actor('child')[1],inv))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
                finally:r.close()
                r=worker_runtime(db,choose,develop)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_produced_shared_object_occupies_finite_surface_and_allows_open_use(self):
        for arm in ('cleared','declined'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                db=Path(d)/'life';stage={'make':None}
                def choose(p):
                    aid=p['actor']['id']
                    if aid=='maker' and stage['make']=='shared':
                        rows=[q for q in p.get('practical_options',[])
                              if q.get('operation')=='MAKE_OBJECT'
                              and q.get('grounds_status')=='ACTOR_LOCAL_NAMED_PRODUCTIVE_FORM']
                        if rows:return {'practical_option_id':rows[0]['option_id']}
                    if aid=='other' and stage['make']=='other':
                        rows=[q for q in p.get('practical_options',[])
                              if q.get('operation')=='MAKE_OBJECT'
                              and q.get('grounds_status')=='ACTOR_LOCAL_NAMED_PRODUCTIVE_FORM']
                        if rows:return {'practical_option_id':rows[0]['option_id']}
                    return None
                def develop(p):
                    if p['actor']['id']=='child' and stage.get('child_invest'):
                        rows=[q for q in p.get('historically_possible_material_meanings',[])
                              if q.get('material_object_ref') and q.get('first_person_source_refs')]
                        if rows:return [{'kind':'INVEST_MATERIAL_OBJECT',
                                         'material_object_ref':rows[0]['material_object_ref'],
                                         'orientation':'WITHHOLD'}]
                    return []
                r=worker_runtime(db,choose,develop)
                try:
                    w=blank_world()
                    w['sites']['workshop'].update(stock=10,material_use_grants=['maker','other'],
                        ordinary_surfaces=['bench','shelf'],ordinary_surface_limits={'bench':1})
                    shared={'id':'shared_form','source_ref':'fiction:shared-form',
                            'policy':PRODUCT_FORM_POLICY,'controller':'workshop_steward',
                            'surface':'bench',
                            'faces':[{'hue':'green','contour':'round','pattern':'plain'},
                                     {'hue':'yellow','contour':'round','pattern':'striped'}],
                            'participants':[],'destinations':['workshop'],
                            'handling_policy':OPEN_EXPLORATION_POLICY}
                    other={'id':'other_form','source_ref':'fiction:other-form',
                           'policy':PRODUCT_FORM_POLICY,'controller':'workshop_steward',
                           'surface':'bench',
                           'faces':[{'hue':'brown','contour':'angular','pattern':'plain'},
                                    {'hue':'white','contour':'angular','pattern':'plain'}],
                           'participants':['other'],'destinations':['workshop']}
                    w['sites']['workshop']['ordinary_product_forms']={'shared_form':shared,'other_form':other}
                    maker=adult('maker','Maker','workshop')
                    other=adult('other','Other','workshop')
                    child=newborn('child','Child','home')
                    child['body'].update(motor=.45,sensor=.85,rest=.95,nutrition=.95)
                    maker['projects']=[{'id':'make_shared','object':'make a shared object',
                        'means':['MAKE_OBJECT'],'material_product_form_ref':'shared_form',
                        'status':'active','priority':.6}]
                    other['projects']=[{'id':'make_other','object':'make my own object',
                        'means':['MAKE_OBJECT'],'material_product_form_ref':'other_form',
                        'status':'active','priority':.6}]
                    r.ledger.initialize(w,[maker,other,child])
                    before=r.ledger.world()[1]
                    self.assertEqual(before['sites']['workshop']['stock'],10)
                    stage['make']='shared'
                    x=r.step('maker');self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','PERFORMED'))
                    w1=r.ledger.world()[1];new=set(w1['material_objects'])-set(before['material_objects'])
                    self.assertEqual(len(new),1);ref=new.pop();obj=w1['material_objects'][ref]
                    self.assertEqual((obj['maker'],obj['owner'],obj['location'],obj['possessor']),
                                     ('maker','workshop_steward','workshop','workshop_steward'))
                    self.assertEqual(obj['ordinary_handling']['handling_policy'],OPEN_EXPLORATION_POLICY)
                    self.assertEqual(obj['ordinary_handling']['participants'],[])
                    self.assertNotIn('ordinary_title_history',obj)
                    self.assertEqual(w1['sites']['workshop']['stock'],8)
                    # The shared object occupies the finite bench; the other's
                    # independent production is now blocked without a privileged cause.
                    stage['make']='other'
                    x=r.step('other');self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','BLOCKED'))
                    w2=r.ledger.world()[1];self.assertEqual(w2['sites']['workshop']['stock'],8)
                    self.assertEqual(set(w2['material_objects']),set(w1['material_objects']))
                    self.assertEqual(w2['public_history'][-1]['outcome'],'ATTEMPT_NOT_COMPLETED')
                    other_actor=r.ledger.actor('other')[1]
                    self.assertTrue(any(e.get('actor_felt_attempt')=='MAKE_OBJECT'
                        and e.get('unfinished_own_activity') for e in other_actor['lived_genesis_episodes']))
                    # Any present person can independently manipulate the open object;
                    # no form participation, title or shared motive is required.
                    x=r.step('other',requested_action='TURN_OBJECT',object_ref=ref)
                    self.assertEqual((x['attempt'],x['status']),('TURN_OBJECT','PERFORMED'))
                    self.assertEqual(ordinary_object_state(r.ledger.world()[1],
                        r.ledger.world()[1]['material_objects'][ref])['face'],1)
                    if arm=='cleared':
                        x=r.step('other',requested_action='PLACE_OBJECT',object_ref=ref,target='shelf')
                        self.assertEqual((x['attempt'],x['status']),('PLACE_OBJECT','PERFORMED'))
                        self.assertEqual(r.ledger.world()[1]['material_objects'][ref]['owner'],'workshop_steward')
                        r.step('other',requested_action='REST')
                        stage['make']='other'
                        x=r.step('other')
                        self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','PERFORMED'))
                        self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],6)
                    else:
                        # Declining to move the independent object leaves the
                        # bench occupied and the other form impossible.
                        r.step('other',requested_action='REST')
                        stage['make']='other';x=r.step('other')
                        self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','BLOCKED'))
                    # Absent child receives no object encounter for the workshop object;
                    # after arrival, own inspection yields the receipt and existing formation.
                    child_actor=r.ledger.actor('child')[1]
                    self.assertFalse(any(e.get('material_object_ref')==ref for e in child_actor['object_encounters']))
                    self.assertNotIn(ref,str(child_actor))
                    self.assertEqual(r.step('child',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    stage['child_invest']=True
                    x=r.step('child',requested_action='INSPECT',object_ref=ref)
                    self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                    child_actor=r.ledger.actor('child')[1]
                    self.assertTrue(any(e.get('material_object_ref')==ref for e in child_actor['object_encounters']))
                    self.assertEqual(len(child_actor['material_investments']),1)
                    self.assertTrue(material_investment_standing(child_actor,child_actor['material_investments'][0]))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
                finally:r.close()
                r=worker_runtime(db,choose,develop)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()


    def test_open_shared_circulation_changes_possibilities_in_two_settings(self):
        for arm in ('carried','withheld'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                db=Path(d)/'life';state={'make':None,'child_invest':False}
                def choose(p):
                    aid=p['actor']['id']
                    if aid=='other' and state['make']=='other':
                        rows=[q for q in p.get('practical_options',[])
                              if q.get('operation')=='MAKE_OBJECT'
                              and q.get('grounds_status')=='ACTOR_LOCAL_NAMED_PRODUCTIVE_FORM']
                        if rows:return {'practical_option_id':rows[0]['option_id']}
                    return None
                def develop(p):
                    if p['actor']['id']=='child' and state.get('child_invest'):
                        rows=[q for q in p.get('historically_possible_material_meanings',[])
                              if q.get('material_object_ref')=='workpiece'
                              and q.get('first_person_source_refs')]
                        if rows:return [{'kind':'INVEST_MATERIAL_OBJECT',
                                         'material_object_ref':'workpiece','orientation':'WITHHOLD'}]
                    return []
                r=worker_runtime(db,choose,develop)
                try:
                    w=blank_world()
                    w['sites']['workshop'].update(stock=10,material_use_grants=['other'],
                        ordinary_surfaces=['bench'],ordinary_surface_limits={'bench':1})
                    w['sites']['home'].update(ordinary_surfaces=['table'],
                        ordinary_surface_limits={'table':1})
                    w['sites']['workshop']['ordinary_product_forms']={
                        'other_form':{'id':'other_form','source_ref':'fiction:other-form',
                            'policy':PRODUCT_FORM_POLICY,'controller':'workshop_steward',
                            'surface':'bench',
                            'faces':[{'hue':'brown','contour':'angular','pattern':'plain'},
                                     {'hue':'white','contour':'angular','pattern':'plain'}],
                            'participants':['other'],'destinations':['workshop']}}
                    w['material_objects']['workpiece']={
                        'id':'workpiece','kind':'ORDINARY_MATERIAL_OBJECT','location':'workshop',
                        'visible':True,'grade':GRADE,'condition':.96,'owner':'community',
                        'ordinary_handling':{
                            'source_ref':'fiction:open-circulating-workpiece',
                            'initial':{'location':'workshop','surface':'bench','face':0},
                            'faces':[{'hue':'blue','contour':'round','pattern':'plain'},
                                     {'hue':'red','contour':'round','pattern':'striped'}],
                            'participants':[],'destinations':['workshop','home'],
                            'handling_policy':OPEN_SHARED_USE_POLICY}}
                    maker=adult('maker','Maker','workshop')
                    other=adult('other','Other','workshop')
                    child=newborn('child','Child','home')
                    child['body'].update(motor=.45,sensor=.85,rest=.95,nutrition=.95)
                    child['projects']=[{'id':'movement','object':'practice movement',
                                        'means':['PRACTICE'],'status':'active','priority':.5}]
                    other['projects']=[{'id':'make_other','object':'make my own object',
                        'means':['MAKE_OBJECT'],'material_product_form_ref':'other_form',
                        'status':'active','priority':.6}]
                    people=[maker,other,child]
                    spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY',
                        'source_ref':'fiction:home-shared-workpiece-rule','positions':[],
                        'rules':[{'id':'practice-at-home','operation':'PRACTICE','location':'home',
                            'source_ref':'fiction:home-shared-workpiece-rule','effective_from':0,
                            'effective_until':None,
                            'all_of':[{'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece',
                                       'location':'home'}]}]}
                    admit_authored_structural_history(w,{a['id'] for a in people},spec)
                    r.ledger.initialize(w,people,source_seals=[
                        ('state_law','FICTIONAL_WORLD_CONDITIONING',spec)])
                    # Before the shared object arrives, the child cannot practise at home;
                    # while the object occupies the finite bench, the other cannot produce.
                    self.assertEqual(r.step('child',requested_action='PRACTICE')['status'],'BLOCKED')
                    state['make']='other'
                    x=r.step('other');self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','BLOCKED'))
                    if arm=='carried':
                        x=r.step('maker',requested_action='CARRY_OBJECT',object_ref='workpiece',target='home')
                        self.assertEqual((x['attempt'],x['status']),('CARRY_OBJECT','PERFORMED'))
                        w2=r.ledger.world()[1]
                        self.assertEqual(w2['material_objects']['workpiece']['location'],'home')
                        self.assertEqual(w2['material_objects']['workpiece']['owner'],'community')
                        self.assertEqual(w2['positions']['maker'],'home')
                        self.assertEqual(r.step('child',requested_action='PRACTICE')['status'],'PERFORMED')
                        r.step('other',requested_action='REST')
                        x=r.step('other');self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','PERFORMED'))
                        self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],8)
                        state['child_invest']=True
                        x=r.step('child',requested_action='INSPECT',object_ref='workpiece')
                        self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                        child=r.ledger.actor('child')[1]
                        self.assertEqual(len(child['material_investments']),1)
                        self.assertTrue(material_investment_standing(child,child['material_investments'][0]))
                    else:
                        # Withholding the independent carry changes neither site's state.
                        self.assertEqual(r.step('maker',requested_action='REST')['status'],'PERFORMED')
                        self.assertEqual(r.step('child',requested_action='PRACTICE')['status'],'BLOCKED')
                        x=r.step('other');self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','BLOCKED'))
                        self.assertEqual(r.ledger.world()[1]['material_objects']['workpiece']['location'],'workshop')
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
                finally:r.close()
                r=worker_runtime(db,choose,develop)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_marked_shared_state_gates_practice_and_erasure_returns_possibility(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';state={}
            def choose(p):
                if p['actor']['id']=='practitioner' and state['p']:
                    rows=[q for q in p.get('practical_options',[])
                          if q.get('operation')=='PRACTICE' and q.get('project_id')=='movement']
                    if rows:return {'practical_option_id':rows[0]['option_id']}
                if p['actor']['id']=='practitioner' and state.get('erase'):
                    rows=[q for q in p.get('practical_options',[])
                          if q.get('operation')=='ERASE_OBJECT_MARK'
                          and (q.get('world_request') or {}).get('material_object_ref')=='workpiece']
                    if rows:return {'practical_option_id':rows[0]['option_id']}
                return None
            r=worker_runtime(db,choose)
            try:
                w=shared_object_world(marked=True)
                people=[adult('marker','Marker','home'),
                        adult('practitioner','Practitioner','home'),
                        adult('eraser','Eraser','home')]
                people[1]['projects']=[{'id':'movement','object':'practice movement',
                                        'means':['PRACTICE'],'status':'active','priority':.5}]
                admit_authored_structural_history(w,{a['id'] for a in people},state_spec(marked=True))
                r.ledger.initialize(w,people,source_seals=[
                    ('state_law','FICTIONAL_WORLD_CONDITIONING',state_spec(marked=True))])
                self.assertEqual(r.step('practitioner',requested_action='PRACTICE')['status'],'BLOCKED')
                self.assertEqual(r.step('marker',requested_action='MARK_OBJECT',
                    object_ref='workpiece',target='cross')['status'],'PERFORMED')
                w1=r.ledger.world()[1];obj=w1['material_objects']['workpiece']
                self.assertEqual(ordinary_object_state(w1,obj)['marks'][0],['cross'])
                self.assertEqual(r.step('practitioner',requested_action='PRACTICE')['status'],'PERFORMED')
                self.assertEqual(r.step('eraser',requested_action='ERASE_OBJECT_MARK',
                    object_ref='workpiece')['status'],'PERFORMED')
                w2=r.ledger.world()[1];obj=w2['material_objects']['workpiece']
                self.assertEqual(ordinary_object_state(w2,obj)['marks'][0],[])
                self.assertEqual(evaluate_material_conjunction(w2,'practitioner','home','PRACTICE')['decision'],'BLOCKED')
                self.assertEqual(r.step('practitioner',requested_action='PRACTICE')['status'],'BLOCKED')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_state_clause_validation_and_tamper_refusal(self):
        base=shared_object_world();people=[adult('a','A','workshop')]
        good={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY',
              'source_ref':'fiction:state-validation','positions':[],
              'rules':[{'id':'valid','operation':'PRACTICE','location':'workshop',
                        'source_ref':'fiction:state-validation','effective_from':0,
                        'effective_until':None,
                        'all_of':[{'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece',
                                   'face':1}]}]}
        w=deepcopy(base);admit_authored_structural_history(w,{'a'},good)
        self.assertEqual(evaluate_material_conjunction(w,'a','workshop','PRACTICE')['decision'],'BLOCKED')
        for bad_clause in (
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'missing','face':0},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','face':True},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','face':2},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','face':-1},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','marked':'yes'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','location':'missing'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','surface':'missing'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','surface':'bench','mark_form':'cross'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','face':0,'extra':True}):
            spec=deepcopy(good);spec['rules'][0]['all_of']=[bad_clause]
            trial=deepcopy(base);before=deepcopy(trial)
            with self.subTest(bad_clause=bad_clause),self.assertRaisesRegex(ValueError,'STRUCTURAL_HISTORY_INVALID_CLAUSE'):
                admit_authored_structural_history(trial,{'a'},spec)
            self.assertEqual(trial,before)
        # Tampered ordinary history is an integrity refusal, not an absent object.
        tampered=deepcopy(w)
        tampered['material_objects']['workpiece']['ordinary_handling_history']=[{
            'id':'forged','clock':1,'participant':'a','participant_kind':'ACTOR',
            'object_ref':'workpiece','operation':'TURN_OBJECT','target':None,
            'contract_digest':'wrong','before':{},'after':{},'human_event_ref':None}]
        with self.assertRaises(ValueError):
            evaluate_material_conjunction(tampered,'a','workshop','PRACTICE')
        # A malformed open product form is refused before world mutation.
        bad_form=deepcopy(shared_object_world())
        bad_form['sites']['workshop']['ordinary_surfaces']=['bench']
        bad_form['sites']['workshop']['ordinary_product_forms']={
            'bad':{'id':'bad','source_ref':'bad','policy':PRODUCT_FORM_POLICY,
                   'controller':'workshop_steward','surface':'bench',
                   'faces':[{'hue':'red','contour':'round'}],
                   'participants':['a'],'destinations':['workshop'],
                   'handling_policy':OPEN_EXPLORATION_POLICY}}
        with self.assertRaisesRegex(ValueError,'ORDINARY_PRODUCT_INVALID_FORM'):
            ordinary_product_forms(bad_form,'workshop')
        # An open produced product still gets validated against its form and state.
        bad_obj=deepcopy(shared_object_world())
        bad_obj['material_objects']['workpiece']['ordinary_handling']['participants']=['a']
        with self.assertRaises(ValueError):
            ordinary_object_state(bad_obj,bad_obj['material_objects']['workpiece'])
        # Open shared-circulation forms allow multiple destinations and still
        # reject named participants or missing destinations.
        shared_world=blank_world()
        shared_world['sites']['workshop'].update(ordinary_surfaces=['bench'])
        shared_world['sites']['home'].update(ordinary_surfaces=['table'])
        shared_form={'id':'moving','source_ref':'fiction:moving','policy':PRODUCT_FORM_POLICY,
            'controller':'workshop_steward','surface':'bench',
            'faces':[{'hue':'red','contour':'round','pattern':'plain'},
                     {'hue':'blue','contour':'round','pattern':'plain'}],
            'participants':[],'destinations':['workshop','home'],
            'handling_policy':OPEN_SHARED_USE_POLICY}
        shared_world['sites']['workshop']['ordinary_product_forms']={'moving':shared_form}
        self.assertEqual(sorted(ordinary_product_forms(shared_world,'workshop')),['moving'])
        bad_shared=deepcopy(shared_world)
        bad_shared['sites']['workshop']['ordinary_product_forms']['moving']['destinations']=[]
        with self.assertRaisesRegex(ValueError,'ORDINARY_PRODUCT_INVALID_FORM'):
            ordinary_product_forms(bad_shared,'workshop')
        # Originary historical settings admit the same validated shared form.
        form={'id':'shared_form','source_ref':'fiction:originary-shared-form',
              'policy':PRODUCT_FORM_POLICY,'controller':'community','surface':'bench',
              'faces':[{'hue':'green','contour':'round','pattern':'plain'},
                       {'hue':'yellow','contour':'round','pattern':'striped'}],
              'participants':[],'destinations':['garden'],
              'handling_policy':OPEN_EXPLORATION_POLICY}
        spec={'policy':ORIGINARY_POLICY,'source_ref':'fiction:originary-shared',
              'sites':{'garden':{'source_ref':'community-garden',
                'historical_premise':'A public bench and shared form.',
                'opening':{'food':1,'stock':4,'access':'public',
                    'ordinary_surfaces':['bench'],
                    'ordinary_surface_limits':{'bench':1},
                    'ordinary_product_forms':{'shared_form':form}}}},
              'adult_locations':{'maker':'garden'}}
        prepared=prepare_originary_world('w1',spec,['maker'])
        self.assertEqual(prepared['sites']['garden']['ordinary_surface_limits'],{'bench':1})
        self.assertEqual(sorted(prepared['sites']['garden']['ordinary_product_forms']),['shared_form'])
        bad_spec=deepcopy(spec)
        bad_spec['sites']['garden']['opening']['ordinary_product_forms']['shared_form']['participants']=['maker']
        with self.assertRaises(ValueError):
            prepare_originary_world('w1',bad_spec,['maker'])


if __name__=='__main__':
    unittest.main()
