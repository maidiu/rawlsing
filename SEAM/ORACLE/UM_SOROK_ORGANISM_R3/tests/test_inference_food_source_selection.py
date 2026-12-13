"""Scoped JOB67/68 receiving: actual native meal-source selection, not historical checkpoint election."""
import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from modern_generation_port_r28 import ConditionalPolicy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider

class FoodSourceSelection(unittest.TestCase):
    def test_actual_meal_source_conditional_and_live_index(self):
        if not __import__("inspect").signature(ConstitutiveRuntime.background).parameters.get("electing_actor_ids"):
            self.skipTest("exact native C56 owner required")
        from test_h42_m2_dependent_care import fixture
        from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection
        for source in ("GIVER_HELD_FOOD","SHARED_SITE_FOOD"):
            with self.subTest(source=source),TemporaryDirectory() as d:
                self_test=self;seen=[]
                def model(task,p):
                    if task=="actor_attempt":
                        if p["actor"]["id"]!="mother":return {"task":task,"action":"WAIT"}
                        rows=[q for q in p["practical_options"] if q.get("project_id")=="own-meals"
                              and q.get("selected_self_meal_source")==source]
                        q,=rows;idx={"selection":{"roster":"practical_options","index":p["practical_options"].index(q)}}
                        expected={"task":task,"practical_option_id":q["option_id"]}
                        self_test.assertEqual(expand_actor_attempt_selection(p,{"task":task,**idx}),expected)
                        live=expand_live_principal_selection({"principal":"mother","principal_packet":p,"peer_tips":{}},
                            {"principal_selection":idx,"principal_policy":{}})
                        self_test.assertEqual(ConditionalPolicy(live["policies"]).propose(task,p),expected)
                        bad=deepcopy(p);bad["situated"]["candidate_actions"]=[]
                        with self_test.assertRaisesRegex(ValueError,"FOOD_SOURCE_UNBOUND"):
                            expand_actor_attempt_selection(bad,{"task":task,**idx})
                        seen.append(q["option_id"]);return expected
                    if task=="development":return {"task":task,"candidates":[]}
                    if task=="expression":return {"task":task,"surface":"A meal."}
                    raise AssertionError(task)
                rt=ConstitutiveRuntime(str(Path(d)/"native.db"),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,actors=fixture();w["holdings"]["mother"]["food"]=2
                    w["sites"]["home"].update(food=3,shared_household_food=True,provisioning_rule="PROPORTIONAL_DECLARED_CLAIMS_R1")
                    next(a for a in actors if a["id"]=="mother")["projects"].append(
                        {"id":"own-meals","object":"own nourishment","means":["EAT"],"status":"active"})
                    rt.ledger.initialize(w,actors)
                    self.assertEqual(rt.step("mother")["attempt"],"EAT")
                    after=rt.ledger.world()[1]
                    self.assertEqual(after["holdings"]["mother"]["food"],1 if source=="GIVER_HELD_FOOD" else 2)
                    self.assertEqual(after["sites"]["home"]["food"],3 if source=="GIVER_HELD_FOOD" else 2)
                    self.assertEqual(len(seen),1);self.assertTrue(rt.verify()["valid"])
                finally:rt.close()

    def test_actual_feeding_source_and_recipient_not_substitutable(self):
        from test_h42_m2_dependent_care import fixture
        from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection
        from modern_generation_port_r28 import current_food_source_options
        for source in ('GIVER_HELD_FOOD','SHARED_SITE_FOOD'):
            with self.subTest(source=source),TemporaryDirectory() as d:
                seen=[]
                def model(task,p):
                    if task=='actor_attempt':
                        if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
                        q,=[q for q in p['practical_options'] if q.get('project_id')=='care'
                            and q.get('selected_feeding_source')==source
                            and q['world_request']['addressed_party_ref']=='nadia']
                        idx={'selection':{'roster':'practical_options','index':p['practical_options'].index(q)}}
                        expected={'task':task,'practical_option_id':q['option_id']}
                        self.assertEqual(expand_actor_attempt_selection(p,{'task':task,**idx}),expected)
                        live=expand_live_principal_selection({'principal':'mother','principal_packet':p,'peer_tips':{}},
                            {'principal_selection':idx,'principal_policy':{}})
                        self.assertEqual(ConditionalPolicy(live['policies']).propose(task,p),expected)
                        for field in ('option_id','as_of_clock','source_base_option_ref','selected_feeding_source'):
                            bad=deepcopy(q);bad[field]='forged';self.assertEqual(current_food_source_options(p,'mother',[bad]),[])
                        bad=deepcopy(p);bad['accessible']['cues']=[c for c in bad['accessible']['cues'] if c.get('source_actor')!='nadia']
                        with self.assertRaisesRegex(ValueError,'FOOD_SOURCE_UNBOUND'):
                            expand_actor_attempt_selection(bad,{'task':task,**idx})
                        seen.append(q['option_id']);return expected
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary care.'}
                    raise AssertionError(task)
                rt=ConstitutiveRuntime(str(Path(d)/'native.db'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,actors=fixture();w['holdings']['mother']['food']=2
                    w['sites']['home'].update(food=3,shared_household_food=True,provisioning_rule='PROPORTIONAL_DECLARED_CLAIMS_R1')
                    rt.ledger.initialize(w,actors)
                    before=rt.ledger.actor('nadia')[1]['body']['nutrition']
                    result=rt.step('mother');self.assertEqual(result['attempt'],'FEED');self.assertEqual(result['status'],'PERFORMED')
                    after=rt.ledger.world()[1]
                    self.assertEqual(after['holdings']['mother']['food'],1 if source=='GIVER_HELD_FOOD' else 2)
                    self.assertEqual(after['sites']['home']['food'],3 if source=='GIVER_HELD_FOOD' else 2)
                    self.assertGreater(rt.ledger.actor('nadia')[1]['body']['nutrition'],before)
                    self.assertEqual(len(seen),1);self.assertTrue(rt.verify()['valid'])
                finally:rt.close()
