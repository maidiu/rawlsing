"""H112 convergence consumer proposal: execute on C56 plus exact H112 delta.

Not an M1 owner-branch mutation; requires existing ambient ORIENT and
possible-end consumer from convergence. No new formation operation.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from um_sorok_organism.runtime import ConstitutiveRuntime
import test_h36_m2_ordinary_material_life as owner
from test_h112_m2_surface_orientation import habitat

class SurfaceOrientationAfterlife(unittest.TestCase):
    def test_optional_own_interest_and_return_of_actual_surface(self):
        for mode in ('noticed','abstain'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                phase='first';origin={};trials=[]
                def model(task,p):
                    if task=='actor_attempt':
                        if p['actor']['id']!='child':return {'task':task,'action':'WAIT'}
                        if phase=='first':
                            q=next(q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION' and q.get('ambient_quality')=='hue red, contour round')
                            origin['ref']=q['ambient_feature_ref']
                            return {'task':task,'practical_option_id':q['option_id']}
                        rows=[q for q in p.get('possible_end_trials',[]) if q.get('operation')=='ORIENT']
                        trials[:]=deepcopy(rows)
                        return {'task':task,'possible_end_trial_id':rows[0]['trial_id']} if rows else {'task':task,'action':'WAIT'}
                    if task=='development':
                        if p['actor']['id']=='child' and phase=='first' and mode=='noticed':
                            q=next(q for q in p['experience']['perceived_cues'] if q.get('kind')=='performed_orient' and q.get('ambient_feature_ref')==origin['ref'])
                            return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'See that red rounded surface again','possible_means':['ORIENT'],'cue_terms':['ambient_visual'],'perceived_cue_ref':q['id'],'origin_ambient_feature_ref':origin['ref']}]}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                db=Path(d)/'life'
                with patch.object(owner,'habitat',habitat):r,n=owner.build(db,model)
                try:
                    self.assertEqual(r.step('child')['attempt'],'ORIENT')
                    phase='later'
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    self.assertEqual(r.step('child')['attempt'],'WAIT')
                    self.assertEqual(trials,[])
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    r.close();r=ConstitutiveRuntime(str(db),semantic=owner.service(model))
                    result=r.step('child')
                    self.assertEqual(result['attempt'],'ORIENT' if mode=='noticed' else 'WAIT')
                    self.assertEqual(bool(trials),mode=='noticed')
                    if mode=='noticed':self.assertEqual(result['status'],'PERFORMED')
                    self.assertFalse(r.ledger.actor('child')[1]['projects'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
