"""Adapted H160: material aggregate care, later actual co-presence, optional orientation.
Local negative fixture replaces unavailable R14 fixture; corrected H166 indentation."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from tests.test_material_provisioning_r16 import family
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.co_regulation_history import (conserve_received_period_care,
    sourcefree_co_regulation_proposal)
from um_sorok_organism.ordinary_life import (LIVED_COURSE_POLICY,
    world_qualified_aggregate_care_refs)

def period():
    return {'id':'unanchored_negative','recipient':'nadia','giver':'mother','source_ref':'not_registered',
            'site':'home','grade':'SOURCEFREE_QUALIFIED_AGGREGATE_CARE',
            'modeled_labor_hours':16.,'recipient_comfort_effect_model':.2,'start_clock':0,'end_clock':0}

class WorldQualifiedCareGenesis(unittest.TestCase):
    def test_positive_actual_and_optional_nonformation_with_legacy_source(self):
        with TemporaryDirectory() as d:
            for opted,accept in ((True,True),(True,False),(False,True)):
                with self.subTest(opted=opted,accept=accept):
                    seen=[]
                    def policy(task,p):
                        if task=='actor_attempt':return {'task':task,'action':'WAIT'}
                        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                        if task=='development':
                            rows=p.get('historically_possible_co_regulation',[]) if p['actor']['id']=='nadia' else []
                            if rows:seen.extend(deepcopy(rows))
                            return {'task':task,'candidates':sourcefree_co_regulation_proposal(rows) if accept else []}
                        raise AssertionError(task)
                    r=ConstitutiveRuntime(str(Path(d)/str((opted,accept))),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
                    try:
                        w,a=family()
                        if opted:w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                        w['positions'].clear()
                        r.ledger.initialize(w,list(a.values()))
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE',
                            'actor':'mother','location':'home','start_clock':0,'end_clock':4,
                            'max_hours_per_active_day':4,'description':'actual care'})
                        r.background(4,[{'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','recipient':'nadia',
                            'location':'home','source_ref':src['source_ref'],'hours_per_active_day':4,
                            'provisional_exposure_fraction':1.0}])
                        w=r.ledger.world()[1];n=r.ledger.actor('nadia')[1]
                        ref=n['undergone_care_periods'][0]['id']
                        self.assertEqual(world_qualified_aggregate_care_refs(w,n,[ref]),{ref})
                        self.assertFalse(n['co_regulation_orientations'])
                        self.assertEqual(r.step('nadia',requested_action='ORIENT')['status'],'PERFORMED')
                        self.assertTrue(seen)
                        self.assertEqual(seen[0]['source_care_period_refs'],[ref])
                        self.assertEqual(bool(r.ledger.actor('nadia')[1]['co_regulation_orientations']),accept)
                        self.assertTrue(r.verify()['valid'])
                    finally:r.close()

    def test_unanchored_personal_claim_does_not_reach_formation_or_bypass_admission(self):
        with TemporaryDirectory() as d:
            for attack in (False,True):
                seen=[]
                def policy(task,p):
                    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':
                        if p['actor']['id']=='nadia':
                            seen.extend(deepcopy(p.get('historically_possible_co_regulation',[])))
                            self.assertFalse(p.get('historically_possible_plural_care',[]))
                            if attack:
                                cue=next(c for c in p['experience']['perceived_cues'] if c.get('kind')=='coactor_present' and c.get('source_actor')=='mother')
                                return {'task':task,'candidates':[{'kind':'ACQUIRE_CO_REGULATION_ORIENTATION',
                                    'caregiver_ref':'mother','perceived_cue_ref':cue['id'],'period_refs':[ref]}]}
                        return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/str(attack)),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
                try:
                    w,a=family();fake={**period(),'start_clock':0,'end_clock':0}
                    ref=conserve_received_period_care(a['nadia'],fake)['id']
                    w['positions'].clear()
                    r.ledger.initialize(w,list(a.values()))
                    self.assertEqual(world_qualified_aggregate_care_refs(r.ledger.world()[1],r.ledger.actor('nadia')[1],[ref]),set())
                    snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    if attack:
                        with self.assertRaisesRegex(ValueError,'LIVED_CARE_ADMISSION_UNQUALIFIED_WORLD_SOURCE'):
                            r.step('nadia',requested_action='ORIENT')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                    else:self.assertEqual(r.step('nadia',requested_action='ORIENT')['status'],'PERFORMED')
                    self.assertEqual(seen,[])
                    self.assertFalse(r.ledger.actor('nadia')[1]['co_regulation_orientations'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
