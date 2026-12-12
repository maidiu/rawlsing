"""H169 actual cultural marking and erasure are material acts with finite
resources, not attendance, inferred literacy, or a common intention."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from tests.test_h162_material_play import play_world
from tests.test_h130_ordinary_cultural_series import model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (DROP_IN_POLICY,occasion_terms,drop_in_ref,
    history,personally_lived_drop_in_participation,read_personally_received_cultural_contacts)
from um_sorok_organism.material_objects import ordinary_object_state,ordinary_surface

def mark_world():
    w=play_world()
    obj=w['material_objects']['tile']
    obj['ordinary_handling']['marking']={'markers':['a','b'],'erasers':['b'],
        'forms':['circle','line'],'capacity':2,'budget':1}
    p=w['ordinary_occasion_charters']['evening']
    p.update(activity='MARK_OBJECT',activity_mark_form='circle')
    w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(p)
    w['public_notices'][0]['public_text']='A circle-making opportunity.'
    e={k:deepcopy(v) for k,v in p.items() if k not in
        ('series_interval','series_occurrences','activity_mark_form')}
    e.update(id='erase',policy=DROP_IN_POLICY,activity='ERASE_OBJECT_MARK',start=7,end=9,
        public_notice_ref='erase-notice',source_ref='separate erasure charter')
    w['ordinary_occasion_charters']['erase']=e
    w['public_notices'].append({'id':'erase-notice','location':'home','public':True,
        'public_text':'Erase a mark.','effective_from':0,'effective_until':9,
        'ordinary_occasion_terms':occasion_terms(e)})
    return w

class MaterialMarkCourse(unittest.TestCase):
    def test_actual_mark_and_independent_erasure_with_spent_material(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                r.ledger.initialize(mark_world(),[adult(a,a.upper()) for a in ('a','b','c')])
                r.background(4);ref=drop_in_ref('evening',4);erase=drop_in_ref('erase')
                from um_sorok_organism.continuity_clock import resolve_notice_context
                def feasible(program,op):
                    return resolve_notice_context(r.ledger.world()[1],r.ledger.actors(),'home',[{
                        'kind':'AVAILABLE_MATERIAL_DROP_IN','program_ref':program,'activity':op,'object_ref':'tile'}])
                self.assertIsNotNone(feasible('evening','MARK_OBJECT'))
                self.assertEqual(r.step('a',requested_action='MARK_OBJECT',object_ref=ref,target='line')['status'],'BLOCKED')
                self.assertEqual(r.step('a',requested_action='MARK_OBJECT',object_ref=ref)['status'],'PERFORMED')
                w=r.ledger.world()[1];obj=w['material_objects']['tile']
                self.assertEqual(ordinary_surface(w,obj,close=True)['mark_1'],'circle')
                self.assertEqual(ordinary_object_state(w,obj)['mark_budget'],0)
                mark=deepcopy(history(w)[4][ref]['a'])
                self.assertEqual(mark['activity_mark_form'],'circle')
                self.assertEqual(w['public_history'][-1]['target'],'circle')
                self.assertEqual(w['public_history'][-1]['ordinary_object_act_ref'],mark['ordinary_object_act_ref'])
                self.assertIsNone(feasible('evening','MARK_OBJECT'))
                self.assertEqual(r.step('b',requested_action='MARK_OBJECT',object_ref=ref)['status'],'BLOCKED')
                self.assertIsNotNone(feasible('erase','ERASE_OBJECT_MARK'))
                self.assertEqual(r.step('a',requested_action='ERASE_OBJECT_MARK',object_ref=erase)['status'],'BLOCKED')
                self.assertEqual(r.step('b',requested_action='ERASE_OBJECT_MARK',object_ref=erase)['status'],'PERFORMED')
                w=r.ledger.world()[1];obj=w['material_objects']['tile']
                self.assertEqual(ordinary_surface(w,obj,close=True)['marked'],'no')
                self.assertEqual(ordinary_object_state(w,obj)['mark_budget'],0)
                self.assertEqual(history(w)[4][ref]['a'],mark)
                self.assertEqual(set(history(w)[4][erase]),{'b'})
                while r.ledger.world()[1]['clock']<12:
                    now=r.ledger.world()[1]['clock']
                    from um_sorok_organism.ordinary_occasions import next_boundary
                    boundary=next_boundary(r.ledger.world()[1],12-now)
                    r.background((boundary['at'] if boundary else 12)-now)
                self.assertIsNone(feasible('evening','MARK_OBJECT'))
                self.assertEqual(r.step('a',requested_action='MARK_OBJECT',object_ref=drop_in_ref('evening',12))['status'],'BLOCKED')
                w=r.ledger.world()[1];obj=w['material_objects']['tile']
                self.assertEqual(len(obj['ordinary_handling_history']),2)
                self.assertEqual(len(personally_lived_drop_in_participation(w,r.ledger.actor('a')[1],'evening')),1)
                self.assertEqual(len(personally_lived_drop_in_participation(w,r.ledger.actor('b')[1],'erase')),1)
                other=read_personally_received_cultural_contacts(r.ledger,'a',0,w['clock'])['contacts']
                self.assertEqual([q['received_material_change']['surface_as_received']['marked'] for q in other],['no'])
                for mode in ('target','form'):
                    bad=deepcopy(w)
                    if mode=='target':next(e for e in bad['public_history'] if e.get('ordinary_occasion_ref')==mark['id'])['target']='line'
                    else:bad['ordinary_occasion_charters']['evening']['activity_mark_form']='line'
                    with self.subTest(mode=mode),self.assertRaises(ValueError):history(bad)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
