"""H172: an actual human act, individually selected reception, optional investment."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
import test_h36_m2_ordinary_material_life as owner


class HumanMaterialFocal(unittest.TestCase):
    def test_human_changes_are_not_automatic_personal_history(self):
        for visible in (True,False):
            with self.subTest(visible=visible),TemporaryDirectory() as d:
                stage={'select':False,'invest':False};choices=[];seen=[]
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        rows=[q for q in p.get('focal_encounter_options',[]) if q.get('encounter_kind')=='HUMAN_MATERIAL_CHANGE']
                        choices.extend(deepcopy(rows))
                        if rows and stage['select']:
                            return {'task':task,'action':'ORIENT','focal_encounter_id':rows[0]['attention_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':
                        if p['actor']['id']!='a' or not stage['invest']:return {'task':task,'candidates':[]}
                        rows=[q for q in p['historically_possible_material_meanings'] if q['material_object_ref']=='tile']
                        if not rows:return {'task':task,'candidates':[]}
                        course=rows[0]['own_received_material_variation_course']
                        if len(course)<2:return {'task':task,'candidates':[]}
                        seen.extend(deepcopy(course))
                        return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':'tile',
                            'orientation':o,'material_variation_basis':[q['encounter_ref'] for q in course]}
                            for o in ('SUSTAIN','WITHHOLD')]}
                    raise AssertionError(task)
                r,n=owner.build(Path(d)/'life',policy,visible=visible)
                try:
                    for i in (1,2):
                        before=r.ledger.actors()
                        out=n.contribute('turn'+str(i),'TURN_OBJECT',target_object_ref='tile')
                        self.assertEqual(out['status'],'PERFORMED')
                        self.assertEqual(r.ledger.actors(),before)
                        stage['select']=True;stage['invest']=i==2
                        self.assertEqual(r.step('a')['status'],'PERFORMED')
                    a=r.ledger.actor('a')[1]
                    if visible:
                        self.assertEqual(len(choices),2)
                        self.assertTrue(all(q['counterpart_ref'] is None for q in choices))
                        self.assertEqual([q['received_material_variation']['surface']['hue'] for q in seen],['blue','red'])
                        self.assertTrue(all(q['received_material_variation']['source_actor_as_received'] is None for q in seen))
                        self.assertEqual({q['orientation'] for q in a['material_investments']},{'SUSTAIN','WITHHOLD'})
                    else:
                        self.assertFalse(choices);self.assertFalse(seen);self.assertFalse(a['material_investments'])
                    self.assertNotIn('visitor',r.ledger.actors())
                    self.assertFalse(a['projects']);self.assertFalse(a['possible_ends'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
