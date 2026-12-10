"""H124: condition a fertile occasion on independently realized worldly particulars."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,GRADE
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from tests.test_h122_open_ordinary_life import habitat,model

def setup_world():
    w=habitat();w['sites']['home']['ordinary_surfaces']=['table']
    w['sites']['home']['ordinary_environment']={'source_ref':'window-light','origin_clock':0,'phases':[
        {'ticks':12,'light':'lit','sound_path':'audible'},
        {'ticks':2,'light':'dark','sound_path':'blocked'}]}
    w['material_objects']['tile']={'id':'tile','kind':'ORDINARY_MATERIAL_OBJECT','location':'home',
        'visible':True,'grade':GRADE,'condition':.96,'owner':'household',
        'ordinary_handling':{'source_ref':'tile-physical','initial':{'location':'home','surface':'table','face':0},
            'faces':[{'hue':'red','contour':'round','pattern':'plain'},{'hue':'blue','contour':'round','pattern':'striped'}],
            'participants':['a'],'destinations':['home']}}
    return w

class ContingentActualContext(unittest.TestCase):
    def test_same_candidate_distinct_actual_audience_and_material_history(self):
        with TemporaryDirectory() as d:
            svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(Path(d)/'actual'),semantic=svc)
            try:
                r.ledger.initialize(setup_world(),[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
                r.background(4)
                self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];actors=r.ledger.actors();actual=w['public_history'][-1]
                p={'offer_id':'opportunity','at_world_clock':w['clock'],'location':'home',
                    'kind':'ordinary_contact','tags':['ordinary','song'],'description':'A brief call from the room.',
                    'required_actor_locations':{'a':'home','b':'home'},
                    'required_context':[
                        {'kind':'PRESENT_MATERIAL_OBJECT','object_ref':'tile','glance_features':{'hue':'blue','contour':'round'}},
                        {'kind':'KNOWN_OTHER_NOT_PRESENT','actor_ref':'c'},
                        {'kind':'RECENT_PUBLIC_ACT','actor_ref':'a','operation':'TURN_OBJECT','cue_ref':actual['primary_occurrence_cue_ref'],'max_age':1},
                        {'kind':'ACTIVE_PUBLIC_DROP_IN','program_ref':'evening','activity':'SING'},
                        {'kind':'CURRENT_ENVIRONMENT','light':'lit','sound_path':'audible'},
                        {'kind':'BODY_AND_STRUCTURAL_GATE','actor_ref':'b','operation':'SING','object_ref':None,'recipient_ref':None}]}
                verdict=qualify_contingent_world_notice(w,actors,p)
                self.assertEqual(verdict['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                self.assertEqual(len(verdict['qualified_context_analyst_only']),6)
                self.assertEqual(qualify_contingent_world_notice(w,actors,p),verdict)
                for mode in ('other_present','other_unknown','red_required','absent_act','unpublished','dark_required','body','rule'):
                    bad=deepcopy(w);people=deepcopy(actors);proposal=deepcopy(p)
                    if mode=='other_present':bad['positions']['c']='home'
                    if mode=='other_unknown':del people['c']
                    if mode=='red_required':proposal['required_context'][0]['glance_features']['hue']='red'
                    if mode=='absent_act':proposal['required_context'][2]['cue_ref']='nonexistent'
                    if mode=='unpublished':bad['public_notices']=[]
                    if mode=='dark_required':proposal['required_context'][4]['light']='dark'
                    if mode=='body':people['b']['body']['motor']=0.
                    if mode=='rule':bad['institutional_access_rules']=[{'id':'no-song','source_ref':'actual restriction',
                        'location':'home','operation':'SING','effective_from':0,'all_of':[{'kind':'CURRENT_SITE','equals':'workshop'}]}]
                    snap=deepcopy((bad,people))
                    self.assertEqual(qualify_contingent_world_notice(bad,people,proposal)['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED',mode)
                    self.assertEqual((bad,people),snap)
                no=deepcopy(p);no['required_context'][0]['glance_features']['hue']='red'
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                self.assertEqual(r.offer_contingent_world_notice(no)['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                self.assertEqual(r.offer_contingent_world_notice(p)['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                self.assertEqual(r.ledger.actors(),actors)
                c=r.ledger.world()[1]['cues'][-1]
                self.assertNotIn('qualified_context_analyst_only',c)
                self.assertNotIn('actor_ref',c)
                self.assertEqual(r.offer_contingent_world_notice(p)['status'],'ALREADY_ADMITTED_IN_THIS_WORLD')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
