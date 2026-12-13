"""Actual personal variation, opposed investment and derived source cuts."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h162_material_play import play_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,preproject_occasion_alternatives
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.material_investments import material_investment_standing

class VariationStanding(unittest.TestCase):
    def test_actual_cold_play_and_derived_source_cuts(self):
        for accept in (True,False):
            with self.subTest(accept=accept), TemporaryDirectory() as d:
                stage={'read':True,'invest':False,'play':False};selected=[]
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        op='INSPECT' if stage['read'] else 'TURN_OBJECT'
                        rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION' and q['operation']==op]
                        if p['actor']['id']=='a' and rows and (stage['read'] or stage['play']):
                            selected.append(rows[0]);return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':
                        if p['actor']['id']!='a' or not stage['invest'] or not accept:return {'task':task,'candidates':[]}
                        rows=[q for q in p['historically_possible_material_meanings'] if q['material_object_ref']=='tile']
                        course=rows[0]['own_received_material_variation_course'] if rows else []
                        return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':'tile','orientation':v,'material_variation_basis':[q['encounter_ref'] for q in course]} for v in ('SUSTAIN','WITHHOLD')] if len(course)>=2 else []}
                    raise AssertionError(task)
                db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(play_world(),[adult('a','A'),adult('b','B'),adult('c','C','workshop')]);r.step('a');stage['read']=False
                    r.background(3);ref=drop_in_ref('evening',4)
                    r.step('a',requested_action='TURN_OBJECT',object_ref=ref)
                    stage['invest']=True;r.step('b',requested_action='TURN_OBJECT',object_ref=ref);stage['invest']=False
                    while r.ledger.world()[1]['clock']<12:r.background(min(4,12-r.ledger.world()[1]['clock']))
                    w=r.ledger.world()[1];a=r.ledger.actor('a')[1]
                    def options(x):return preproject_occasion_alternatives(w,x,actor_access(x,w),'TURN_OBJECT')
                    def invested(x):return [q for q in options(x) if q.get('source_investment_refs')]
                    self.assertTrue(options(a));self.assertEqual(bool(invested(a)),accept)
                    if accept:
                        earlier=a['material_investments'][0]['material_variation_basis'][0]
                        for cut in ('encounter','path','cue','modality','surface','source_actor','duplicate'):
                            with self.subTest(cut=cut):
                                x=deepcopy(a);q=next(v for v in x['object_encounters'] if v['id']==earlier['encounter_ref']);path=next(v for v in x['evidence_paths'] if v['event']==earlier['event_ref'])
                                if cut=='encounter':x['object_encounters'].remove(q)
                                if cut=='path':x['evidence_paths'].remove(path)
                                if cut=='cue':path['received_cue_refs'].remove(q['perceived_cue_ref'])
                                if cut=='modality':path.pop('received_sensory_modalities_analytic_only')
                                if cut=='surface':q['received_material_variation']['surface']['hue']='green'
                                if cut=='source_actor':q['received_material_variation']['source_actor_as_received']='c'
                                if cut=='duplicate':x['object_encounters'].append(deepcopy(q))
                                snap=deepcopy(x);self.assertTrue(options(x));self.assertFalse(invested(x));self.assertEqual(x,snap)
                                self.assertFalse(any(material_investment_standing(x,v) for v in x['material_investments']))
                    snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                    stage['play']=True;self.assertEqual(r.step('a')['status'],'PERFORMED')
                    self.assertEqual(bool(selected[-1].get('source_investment_refs')),accept)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
