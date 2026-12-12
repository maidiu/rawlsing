"""H168: material change is received personally and can enter existing,
contradictory investments; later play recruits only the actor's own history."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h162_material_play import play_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history

class MaterialVariationInvestment(unittest.TestCase):
    def test_distinct_received_courses_and_optional_contradictory_investment(self):
        with TemporaryDirectory() as d:
            stage={'read':False,'play':False,'invest':False};seen=[];choices=[]
            def policy(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                if task=='actor_attempt':
                    op='INSPECT' if stage['read'] else 'TURN_OBJECT'
                    rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION' and q['operation']==op]
                    if rows and (stage['read'] or stage['play']):
                        choices.append(rows[0])
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                if task=='development':
                    if p['actor']['id']!='a' or not stage['invest']:return {'task':task,'candidates':[]}
                    rows=[q for q in p['historically_possible_material_meanings'] if q['material_object_ref']=='tile']
                    if not rows:return {'task':task,'candidates':[]}
                    course=rows[0]['own_received_material_variation_course']
                    if len(course)<2:return {'task':task,'candidates':[]}
                    seen.extend(course)
                    return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':'tile',
                        'orientation':orientation,'material_variation_basis':[q['encounter_ref'] for q in course]}
                        for orientation in ('SUSTAIN','WITHHOLD')]}
                raise AssertionError(task)
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
            try:
                w=play_world();r.ledger.initialize(w,[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
                stage['read']=True;self.assertEqual(r.step('a')['status'],'PERFORMED');stage['read']=False
                r.background(3);first=drop_in_ref('evening',4)
                self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref=first)['status'],'PERFORMED')
                stage['invest']=True
                self.assertEqual(r.step('b',requested_action='TURN_OBJECT',object_ref=first)['status'],'PERFORMED')
                stage['invest']=False
                a=r.ledger.actor('a')[1];b=r.ledger.actor('b')[1];c=r.ledger.actor('c')[1]
                self.assertEqual([q['received_material_variation']['surface']['hue'] for q in seen],['blue','red'])
                self.assertEqual({q['orientation'] for q in a['material_investments']},{'SUSTAIN','WITHHOLD'})
                self.assertFalse(b['material_investments']);self.assertFalse(c['material_investments'])
                self.assertFalse(a['projects']);self.assertFalse(a['possible_ends'])
                # A new independently opened window is not itself a motive.
                while r.ledger.world()[1]['clock']<12:r.background(min(4,12-r.ledger.world()[1]['clock']))
                stage['play']=True
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                chosen=choices[-1]
                self.assertEqual(chosen['acquired_object_orientations'],['SUSTAIN','WITHHOLD'])
                self.assertTrue(chosen['opposed_object_orientation_unresolved'])
                self.assertEqual(chosen['invested_occasion_object_ref'],'tile')
                self.assertEqual(set(chosen['source_investment_refs']),{q['id'] for q in a['material_investments']})
                self.assertEqual(set(history(r.ledger.world()[1])[4][drop_in_ref('evening',12)]),{'a'})
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
