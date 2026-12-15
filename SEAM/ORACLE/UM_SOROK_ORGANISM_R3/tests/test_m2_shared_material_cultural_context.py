"""Shared ordinary-material state opens a cultural occasion and later receipt.

One person's independent manipulation of a shared ordinary object changes its
actual physical state. A drop-in cultural occasion at that site requires the
changed state, so another person's participation becomes possible or remains
impossible through the changed material circumstances. The actual participation
receipt is retained by the incumbent occasion/lived-course owners and can feed
existing cross-setting possible-end formation through an independently received
public arrival. No actor is told who changed the object, no shared motive is
inferred, and no second psychological or world store is added.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.types import adult,blank_world,GRADE,stable_id,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import (OPEN_SHARED_USE_POLICY,ordinary_object_state,
    ordinary_object_state_at)
from um_sorok_organism.ordinary_occasions import (DROP_IN_POLICY,drop_in_ref,occasion_terms,history,
    drop_in_material_context,personally_lived_drop_in_participation,charters)
from um_sorok_organism.ordinary_course_formation import (ordinary_course_end_standing,
    ordinary_course_world_standing,projected_ordinary_course_ends)
from um_sorok_organism.material_conjunction import (admit_authored_structural_history,
    evaluate_material_conjunction)
from um_sorok_organism.practical_inquiry import (PUBLIC_DESTINATION_GROUND,
    personally_lived_public_destination_arrivals)


def state_clause(face=1):
    return {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece',
            'location':'home','surface':'table','face':face}


def cultural_world():
    w=blank_world()
    w['sites']['home']['ordinary_surfaces']=['table']
    w['sites']['workshop']['ordinary_surfaces']=['shelf']
    w['sites']['hall']['access']='public'
    w['material_objects']['workpiece']={
        'id':'workpiece','kind':'ORDINARY_MATERIAL_OBJECT','location':'home',
        'visible':True,'grade':GRADE,'condition':.96,'owner':'community',
        'ordinary_handling':{
            'source_ref':'fiction:shared-material-cultural-workpiece',
            'initial':{'location':'home','surface':'table','face':0},
            'faces':[{'hue':'blue','contour':'round','pattern':'plain'},
                     {'hue':'red','contour':'round','pattern':'striped'}],
            'participants':[],'destinations':['home'],
            'handling_policy':OPEN_SHARED_USE_POLICY}}
    charter={'id':'evening','policy':DROP_IN_POLICY,
        'source_ref':'fiction:shared-material-cultural-evening','site':'home',
        'activity':'SING','participants':['turner','b','c'],'places':2,
        'start':4,'end':12,'public_notice_ref':'song-poster',
        'required_material_context':state_clause()}
    day_charter={'id':'daytime','policy':DROP_IN_POLICY,
        'source_ref':'fiction:shared-material-cultural-daytime','site':'home',
        'activity':'SING','participants':['turner','b','c'],'places':2,
        'start':4,'end':12,'public_notice_ref':'day-poster',
        'required_material_context':state_clause(face=0)}
    hall_charter={'id':'hall-song','policy':DROP_IN_POLICY,
        'source_ref':'fictional hall singing','site':'hall','activity':'SING',
        'participants':['b','c','turner'],'places':2,'start':12,'end':40,
        'public_notice_ref':'hall-song-poster'}
    w['ordinary_occasion_charters']={'evening':charter,'daytime':day_charter,'hall-song':hall_charter}
    w['public_notices']=[
        {'id':'song-poster','location':'home','public':True,'effective_from':0,
         'effective_until':3,'public_text':'Singing is available from 4 through 12.',
         'public_terms':['singing','open participation'],
         'ordinary_occasion_terms':occasion_terms(charter)},
        {'id':'direction','location':'home','public':True,'effective_from':0,
         'public_terms':['destination:hall'],'public_text':'The hall is a named destination.'},
        {'id':'hall-song-poster','location':'hall','public':True,'effective_from':0,
         'effective_until':11,'public_text':'Local singing from 12 to 40.',
         'public_terms':['singing','open participation'],
         'ordinary_occasion_terms':occasion_terms(hall_charter)},
        {'id':'day-poster','location':'home','public':True,'effective_from':0,
         'effective_until':3,'public_text':'Singing is available from 4 through 12.',
         'public_terms':['singing','open participation'],
         'ordinary_occasion_terms':occasion_terms(day_charter)}]
    return w


class SharedMaterialCulturalContext(unittest.TestCase):
    def runtime(self,db,cb):
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(
            CallbackLLMProvider(cb)))

    def test_other_turn_changes_this_person_cultural_participation(self):
        for arm in ('turned','withheld','absent','declined'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
                    raise AssertionError(task)
                r=self.runtime(Path(d)/'life',cb)
                try:
                    w=cultural_world()
                    turner=adult('turner','Turner','home')
                    b=adult('b','B','workshop')
                    c=adult('c','C','home')
                    people=[turner,b,c]
                    self.assertIsNone(drop_in_material_context(w,w['ordinary_occasion_charters']['evening']))
                    r.ledger.initialize(w,people)
                    if arm in ('turned','absent','declined'):
                        x=r.step('turner',requested_action='TURN_OBJECT',object_ref='workpiece')
                        self.assertEqual((x['attempt'],x['status']),('TURN_OBJECT','PERFORMED'))
                    else:
                        self.assertEqual(r.step('turner',requested_action='REST')['status'],'PERFORMED')
                    if arm!='absent':
                        x=r.step('b',requested_action='MOVE',object_ref='home')
                        self.assertEqual((x['attempt'],x['status']),('MOVE','PERFORMED'))
                    w1=r.ledger.world()[1]
                    self.assertEqual(ordinary_object_state(w1,w1['material_objects']['workpiece'])['face'],
                                     1 if arm in ('turned','absent','declined') else 0)
                    # B was absent for the turn and receives no privileged cause
                    # sign of that material act.
                    turn_events=[e for e in w1['public_history']
                                 if e.get('action')=='TURN_OBJECT' and e.get('status')=='PERFORMED']
                    if arm in ('turned','absent','declined'):
                        self.assertEqual(len(turn_events),1)
                        b_actor=r.ledger.actor('b')[1]
                        received={ref for p in b_actor.get('evidence_paths',[])
                                  for ref in p.get('received_cue_refs',[])}
                        self.assertNotIn(turn_events[0]['primary_occurrence_cue_ref'],received)
                    now=w1['clock']
                    if now<4:r.background(4-now)
                    ref=drop_in_ref('evening');day_ref=drop_in_ref('daytime')
                    w_now=r.ledger.world()[1]
                    self.assertEqual(drop_in_material_context(w_now,
                                     w_now['ordinary_occasion_charters']['evening']) is not None,
                                     arm in ('turned','absent','declined'))
                    self.assertEqual(drop_in_material_context(w_now,
                                     w_now['ordinary_occasion_charters']['daytime']) is not None,
                                     arm=='withheld')
                    if arm=='declined':
                        x=r.step('b',requested_action='REST')
                        self.assertEqual((x['attempt'],x['status']),('REST','PERFORMED'))
                    else:
                        x=r.step('b',requested_action='SING',object_ref=ref)
                        expect='PERFORMED' if arm=='turned' else 'BLOCKED'
                        self.assertEqual((x['attempt'],x['status']),('SING',expect))
                    if arm=='turned':
                        x=r.step('c',requested_action='SING',object_ref=day_ref)
                        self.assertEqual((x['attempt'],x['status']),('SING','BLOCKED'))
                    elif arm=='withheld':
                        x=r.step('c',requested_action='SING',object_ref=day_ref)
                        self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'))
                    r.background(max(0,12-r.ledger.world()[1]['clock']))
                    w2=r.ledger.world()[1]
                    ps,_,_,_,acts=history(w2)
                    p=ps['evening']
                    participation=personally_lived_drop_in_participation(w2,r.ledger.actor('b')[1],'evening')
                    if arm=='turned':
                        self.assertEqual(set(acts.get(ref,{})),{'b'})
                        self.assertNotIn(day_ref,acts)
                        self.assertEqual(len(participation),1)
                        row=acts[ref]['b']
                        receipt=row['material_context_receipt']
                        self.assertEqual(receipt['opening_clock'],4)
                        self.assertEqual(receipt['opening_state']['face'],1)
                        self.assertEqual(receipt['opening_state']['location'],'home')
                        self.assertEqual(receipt['opening_state_digest'],
                                         digest(receipt['opening_state']))
                        self.assertEqual(receipt['requirement_digest'],
                                         digest(p['required_material_context']))
                        self.assertTrue(receipt['not_actual_use_or_personal_perception'])
                        self.assertNotIn('turner',str(receipt))
                        self.assertNotIn('turner',str(participation))
                        b_final=r.ledger.actor('b')[1]
                        self.assertTrue(any(e.get('actor_felt_attempt')=='SING'
                            and not e.get('unfinished_own_activity')
                            for e in b_final['lived_genesis_episodes']))
                        self.assertTrue(b_final['evidence_paths'])
                    else:
                        self.assertNotIn(ref,acts)
                        self.assertEqual(participation,[])
                        if arm in ('absent','declined'):
                            # The object condition is physically satisfied at home,
                            # but absence or non-attendance yields no participation.
                            self.assertIsNotNone(drop_in_material_context(w2,p))
                        else:
                            self.assertIsNone(drop_in_material_context(w2,p))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
                finally:r.close()
                r=self.runtime(Path(d)/'life',cb)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_changed_shared_state_participation_reaches_cross_setting_end(self):
        for arm in ('turned','withheld'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'stage':'WAIT','offers':[]}
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':
                        if p['actor']['id']!='b':return {'task':task,'candidates':[]}
                        if state['stage']=='focal':
                            rows=[q for q in p.get('historically_possible_ordinary_course_ends',[])
                                  if q.get('cross_setting_arrival')]
                            state['offers'].extend(deepcopy(rows))
                            if arm=='turned' and rows:
                                q=rows[0]
                                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                                    'possible_object':'Explore singing in this new setting',
                                    'possible_means':['SING'],'cue_terms':[],
                                    'perceived_cue_ref':q['perceived_cue_ref'],
                                    'ordinary_course_end_basis':q}]}
                        return {'task':task,'candidates':[]}
                    if task!='actor_attempt':raise AssertionError(task)
                    if p['actor']['id']!='b':return {'task':task,'action':'WAIT'}
                    if state['stage']=='read':
                        rows=[q for q in p['practical_options']
                              if q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'
                              and q['world_request']['material_object_ref']=='direction']
                    elif state['stage']=='read_local':
                        rows=[q for q in p['practical_options'] if q.get('operation')=='INSPECT'
                              and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                              and q.get('occasion_basis')=='VISIBLE_PUBLIC_NOTICE_NOT_YET_READ'
                              and q['world_request']['material_object_ref']=='hall-song-poster']
                    elif state['stage']=='move':
                        rows=[q for q in p['practical_options']
                              if q.get('grounds_status')==PUBLIC_DESTINATION_GROUND]
                    elif state['stage']=='focal':
                        rows=[q for q in p['practical_options'] if q.get('operation')=='SING'
                              and q.get('project_id') is None
                              and q.get('grounds_status')=='EXPLORATORY_OR_UNRESOLVED_PROJECT_END'
                              and q.get('world_request')=={'operation':'SING',
                                  'addressed_party_ref':None,'material_object_ref':None}]
                    else:return {'task':task,'action':'WAIT'}
                    self.assertLessEqual(len(rows),1)
                    return ({'task':task,'practical_option_id':rows[0]['option_id']}
                            if rows else {'task':task,'action':'WAIT'})
                r=self.runtime(Path(d)/'life',cb)
                try:
                    w=cultural_world()
                    turner=adult('turner','Turner','home')
                    b=adult('b','B','workshop')
                    c=adult('c','C','home')
                    r.ledger.initialize(w,[turner,b,c])
                    if arm=='turned':
                        self.assertEqual(r.step('turner',requested_action='TURN_OBJECT',
                            object_ref='workpiece')['status'],'PERFORMED')
                    else:
                        self.assertEqual(r.step('turner',requested_action='REST')['status'],'PERFORMED')
                    self.assertEqual(r.step('b',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    now=r.ledger.world()[1]['clock']
                    if now<4:r.background(4-now)
                    x=r.step('b',requested_action='SING',object_ref=drop_in_ref('evening'))
                    self.assertEqual((x['attempt'],x['status']),
                                     ('SING','PERFORMED' if arm=='turned' else 'BLOCKED'))
                    state['stage']='read'
                    self.assertEqual(r.step('b')['attempt'],'INSPECT')
                    state['stage']='move'
                    x=r.step('b');self.assertEqual((x['attempt'],x['status']),('MOVE','PERFORMED'))
                    self.assertEqual(r.ledger.world()[1]['positions']['b'],'hall')
                    arrivals=personally_lived_public_destination_arrivals(r.ledger.world()[1],
                        r.ledger.actor('b')[1],'hall')
                    self.assertEqual(len(arrivals),1)
                    state['stage']='read_local'
                    self.assertEqual(r.step('b')['attempt'],'INSPECT')
                    now=r.ledger.world()[1]['clock']
                    if now<12:r.background(12-now)
                    state['stage']='focal'
                    x=r.step('b');self.assertEqual(x['attempt'],'SING')
                    if arm=='turned':
                        self.assertEqual(x['status'],'PERFORMED')
                        self.assertEqual(len(state['offers']),1)
                        basis=state['offers'][0]
                        self.assertEqual((basis['source']['location'],basis['location']),('home','hall'))
                        self.assertIn('cross_setting_arrival',basis)
                        self.assertEqual(basis['source']['operation'],'SING')
                        b_actor=r.ledger.actor('b')[1]
                        self.assertTrue(ordinary_course_end_standing(b_actor,basis))
                        self.assertTrue(ordinary_course_world_standing(r.ledger.world()[1],b_actor,basis))
                        ends=[e for e in b_actor['possible_ends'] if e.get('ordinary_course_end_basis')]
                        self.assertEqual(len(ends),1)
                        self.assertEqual(ends[0]['ordinary_course_end_basis'],basis)
                        self.assertFalse(projected_ordinary_course_ends(r.ledger.world()[1],b_actor)[0]
                            ['ordinary_course_source_unavailable'])
                        self.assertNotIn('turner',str(ends[0]))
                        self.assertTrue(any(q.get('public_notice_ref')=='direction'
                            for q in b_actor['notice_exposures']))
                    else:
                        self.assertEqual(state['offers'],[])
                        self.assertFalse(any(e.get('ordinary_course_end_basis') is not None
                            for e in r.ledger.actor('b')[1].get('possible_ends',[])))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
                finally:r.close()
                r=self.runtime(Path(d)/'life',cb)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_ordinary_state_context_validation_and_receipt_replay(self):
        base=cultural_world()
        p=base['ordinary_occasion_charters']['evening']
        for bad in (
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'missing','face':1},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','face':True},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','face':2},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','marked':'yes'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','location':'missing'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','surface':'missing'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','mark_form':'cross'},
                {'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','face':1,'extra':True}):
            trial=deepcopy(base)
            trial['positions']={'turner':'home','b':'workshop','c':'home'}
            trial['ordinary_occasion_charters']['evening']['required_material_context']=bad
            trial['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(
                trial['ordinary_occasion_charters']['evening'])
            with self.subTest(bad=bad),self.assertRaisesRegex(ValueError,
                    'OCCASION_INVALID_MATERIAL_CONTEXT'):
                charters(trial)
        # A location-only context lets us forge the recorded state while keeping
        # the clause satisfied; actual object-history replay must refuse it.
        w=deepcopy(base)
        p=w['ordinary_occasion_charters']['evening']
        p['required_material_context']={'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece',
                                        'location':'home','surface':'table'}
        w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(p)
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            raise AssertionError(task)
        with TemporaryDirectory() as d:
            r=self.runtime(Path(d)/'life',cb)
            try:
                turner=adult('turner','Turner','home');b=adult('b','B','home')
                c=adult('c','C','home')
                r.ledger.initialize(w,[turner,b,c])
                self.assertEqual(r.step('turner',requested_action='TURN_OBJECT',
                    object_ref='workpiece')['status'],'PERFORMED')
                now=r.ledger.world()[1]['clock']
                if now<4:r.background(4-now)
                self.assertEqual(r.step('b',requested_action='SING',
                    object_ref=drop_in_ref('evening'))['status'],'PERFORMED')
                world=r.ledger.world()[1];ref=drop_in_ref('evening')
                row=history(world)[4][ref]['b'];receipt=row['material_context_receipt']
                self.assertEqual(receipt['opening_state']['face'],1)
                self.assertEqual(ordinary_object_state_at(world,world['material_objects']['workpiece'],
                    receipt['opening_clock']),receipt['opening_state'])
                # Removing the receipt is refused.
                bad=deepcopy(world)
                del bad['ordinary_occasion_history'][0]['material_context_receipt']
                with self.assertRaises(ValueError):history(bad)
                # Forged opening_state with recomputed digest and id is refused by
                # exact object-history replay, not only by hash consistency.
                bad=deepcopy(world)
                rr=bad['ordinary_occasion_history'][0]['material_context_receipt']
                rr['opening_state']['face']=0
                rr['opening_state_digest']=digest(rr['opening_state'])
                rr.pop('id');rr['id']=stable_id('ordinary_occasion_material_context',rr)
                with self.assertRaisesRegex(ValueError,'OCCASION_INVALID_MATERIAL_CONTEXT_RECEIPT'):
                    history(bad)
                # A wrong opening clock is refused.
                bad=deepcopy(world)
                rr=bad['ordinary_occasion_history'][0]['material_context_receipt']
                rr['opening_clock']=3;rr.pop('id')
                rr['id']=stable_id('ordinary_occasion_material_context',rr)
                with self.assertRaises(ValueError):history(bad)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()



    def test_shared_object_absence_opens_cultural_occasion_and_return_closes_it(self):
        def absence_world():
            w=cultural_world()
            w['material_objects']['workpiece']['ordinary_handling']['destinations']=['home','workshop']
            charter={'id':'clear-table','policy':DROP_IN_POLICY,
                'source_ref':'fiction:shared-material-clear-table','site':'home',
                'activity':'SING','participants':['mover','b'],'places':2,
                'start':4,'end':12,'public_notice_ref':'clear-poster',
                'required_material_context':{'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':'workpiece'}}
            w['ordinary_occasion_charters']={'clear-table':charter}
            w['public_notices']=[{'id':'clear-poster','location':'home','public':True,
                'effective_from':0,'effective_until':3,
                'public_text':'Singing is available from 4 through 12 when the table is clear.',
                'public_terms':['singing','open participation'],
                'ordinary_occasion_terms':occasion_terms(charter)}]
            return w
        def law():
            return {'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY',
                'source_ref':'fiction:clear-table-practice-law','positions':[],
                'rules':[{'id':'practice-needs-clear-table','operation':'PRACTICE',
                    'location':'home','source_ref':'fiction:clear-table-practice-law',
                    'effective_from':0,'effective_until':None,
                    'all_of':[{'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':'workpiece'}]}]}
        for arm in ('carried','withheld'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
                    raise AssertionError(task)
                r=self.runtime(Path(d)/'life',cb)
                try:
                    w=absence_world();spec=law()
                    mover=adult('mover','Mover','home');b=adult('b','B','home')
                    admit_authored_structural_history(w,{'mover','b'},spec)
                    self.assertEqual(evaluate_material_conjunction(w,'b','home','PRACTICE')['decision'],
                                     'BLOCKED')
                    self.assertIsNone(drop_in_material_context(w,
                        w['ordinary_occasion_charters']['clear-table']))
                    r.ledger.initialize(w,[mover,b],source_seals=[
                        ('state_law','FICTIONAL_WORLD_CONDITIONING',spec)])
                    r.background(4)
                    ref=drop_in_ref('clear-table')
                    x=r.step('b',requested_action='SING',object_ref=ref)
                    self.assertEqual((x['attempt'],x['status']),('SING','BLOCKED'))
                    if arm=='carried':
                        x=r.step('mover',requested_action='CARRY_OBJECT',
                                 object_ref='workpiece',target='workshop')
                        self.assertEqual((x['attempt'],x['status']),('CARRY_OBJECT','PERFORMED'))
                        w1=r.ledger.world()[1]
                        self.assertEqual(ordinary_object_state(w1,
                            w1['material_objects']['workpiece'])['location'],'workshop')
                        self.assertEqual(evaluate_material_conjunction(w1,'b','home','PRACTICE')['decision'],
                                         'PERMITTED_BY_ALL_RULES')
                        self.assertIsNotNone(drop_in_material_context(w1,
                            w1['ordinary_occasion_charters']['clear-table']))
                        x=r.step('b',requested_action='SING',object_ref=ref)
                        self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'))
                        w2=r.ledger.world()[1];ps,_,_,_,acts=history(w2)
                        row=acts[ref]['b'];receipt=row['material_context_receipt']
                        self.assertEqual(receipt['opening_state']['location'],'workshop')
                        self.assertEqual(receipt['opening_state_digest'],
                                         digest(receipt['opening_state']))
                        self.assertEqual(receipt['requirement_digest'],
                                         digest(ps['clear-table']['required_material_context']))
                        self.assertTrue(receipt['not_actual_use_or_personal_perception'])
                        self.assertNotIn('mover',str(receipt))
                        participation=personally_lived_drop_in_participation(
                            w2,r.ledger.actor('b')[1],'clear-table')
                        self.assertEqual(len(participation),1)
                        self.assertNotIn('mover',str(participation))
                        # Forged opening state that still looks absent is
                        # refused by exact replay at the opening clock.
                        bad=deepcopy(w2)
                        rr=bad['ordinary_occasion_history'][0]['material_context_receipt']
                        rr['opening_state']['location']='hall'
                        rr['opening_state_digest']=digest(rr['opening_state'])
                        rr.pop('id');rr['id']=stable_id('ordinary_occasion_material_context',rr)
                        with self.assertRaisesRegex(ValueError,
                                'OCCASION_INVALID_MATERIAL_CONTEXT_RECEIPT'):
                            history(bad)
                        # The return independently closes the same possibility
                        # without rewriting the earlier attendance.
                        x=r.step('mover',requested_action='CARRY_OBJECT',
                                 object_ref='workpiece',target='home')
                        self.assertEqual((x['attempt'],x['status']),('CARRY_OBJECT','PERFORMED'))
                        w3=r.ledger.world()[1]
                        self.assertIsNone(drop_in_material_context(w3,
                            w3['ordinary_occasion_charters']['clear-table']))
                        self.assertEqual(evaluate_material_conjunction(w3,'b','home','PRACTICE')['decision'],
                                         'BLOCKED')
                        self.assertEqual(history(w3)[4][ref]['b'],row)
                    else:
                        self.assertEqual(r.step('mover',requested_action='REST')['status'],'PERFORMED')
                        self.assertIsNone(drop_in_material_context(r.ledger.world()[1],
                            r.ledger.world()[1]['ordinary_occasion_charters']['clear-table']))
                        self.assertEqual(evaluate_material_conjunction(r.ledger.world()[1],
                            'b','home','PRACTICE')['decision'],'BLOCKED')
                        self.assertEqual(history(r.ledger.world()[1])[4].get(ref,{}),{})
                        self.assertEqual(personally_lived_drop_in_participation(
                            r.ledger.world()[1],r.ledger.actor('b')[1],'clear-table'),[])
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
                finally:r.close()
                r=self.runtime(Path(d)/'life',cb)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        # Malformed absence clauses are refused in both existing owners.
        base=absence_world();base['positions']={'mover':'home','b':'home'}
        for bad in ({'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':'missing'},
                    {'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':'workpiece','location':'home'},
                    {'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':'workpiece','extra':True},
                    {'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':''}):
            trial=deepcopy(base)
            trial['ordinary_occasion_charters']['clear-table']['required_material_context']=bad
            trial['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(
                trial['ordinary_occasion_charters']['clear-table'])
            with self.subTest(bad=bad),self.assertRaisesRegex(ValueError,
                    'OCCASION_INVALID_MATERIAL_CONTEXT'):
                charters(trial)
            spec=law();spec['rules'][0]['all_of']=[bad]
            with self.assertRaisesRegex(ValueError,'STRUCTURAL_HISTORY_INVALID_CLAUSE'):
                admit_authored_structural_history(deepcopy(base),{'mover','b'},spec)

if __name__=='__main__':
    unittest.main()
