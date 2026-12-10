"""Actual acoustic quality becomes a possible actor-specific discrimination."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from copy import deepcopy
import unittest
import test_h36_m2_ordinary_material_life as owner
from um_sorok_organism.material_objects import AUTHORED_SOUND_POLICY
from um_sorok_organism.material_sound_genesis import sound_quality_ref

BASE=owner.habitat

def habitat():
    w=BASE()
    w['material_objects']['tile']['ordinary_sound']={
        'policy':AUTHORED_SOUND_POLICY,'source_ref':'physical-toy',
        'participant_kinds':['HUMAN'],
        'operations':{'TURN_OBJECT':{'quality':'a wooden rattle','threshold':.2,'lasting_ticks':1},
                      'PLACE_OBJECT':{'quality':'a quiet tap','threshold':.2,'lasting_ticks':1}}}
    return w

class AcousticDiscrimination(unittest.TestCase):
    def test_distinct_emissions_not_automatic_formation_and_later_recruitment(self):
        for accept in (True,False):
            with self.subTest(accept=accept),TemporaryDirectory() as d:
                candidates=[];selected=[]
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION' and q.get('modality')=='auditory']
                        if rows and p['actor']['id']=='child':
                            selected.extend(deepcopy(rows))
                            return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':
                        rows=p.get('historically_possible_sound_discriminations',[])
                        if p['actor']['id']=='child' and rows:
                            candidates.extend(deepcopy(rows))
                            if accept:
                                b=rows[0]
                                return {'task':task,'candidates':[{'kind':'ADD_FORM','material_sound_basis':b,
                                    'form':{'kind':'DISCRIMINATION','object':'recurring acoustic quality',
                                        'cues':[b['quality_ref']],'enables':['ORIENT'],
                                        'scope':{'locations':[b['location']]},'strength':.7}}]}
                        return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                with patch.object(owner,'habitat',habitat):
                    r,n=owner.build(Path(d)/'life',policy,visible=False)
                try:
                    for i in (1,2):
                        before=r.ledger.actors()
                        self.assertEqual(n.contribute('turn'+str(i),'TURN_OBJECT',target_object_ref='tile')['status'],'PERFORMED')
                        self.assertEqual(r.ledger.actors(),before)
                        x=r.step('child')
                        self.assertEqual((x['attempt'],x['status']),('ORIENT','PERFORMED'))
                        self.assertEqual(len(selected),i)
                        own=r.ledger.actor('child')[1]['evidence_paths'][-1]
                        self.assertIn('own_selected_sound_reception',own)
                        self.assertEqual(own['own_selected_sound_reception']['quality'],'a wooden rattle')
                        if i==1:self.assertFalse(r.ledger.actor('child')[1]['forms'])
                    self.assertEqual(len(candidates),1)
                    self.assertEqual(len(candidates[0]['own_reception_refs']),2)
                    child=r.ledger.actor('child')[1]
                    self.assertEqual(bool(child['forms']),accept)
                    self.assertFalse(child['projects']);self.assertFalse(child['possible_ends'])
                    self.assertEqual(n.contribute('place','PLACE_OBJECT',target_object_ref='tile',destination='shelf')['status'],'PERFORMED')
                    if accept:
                        fid,=child['forms']
                        self.assertFalse(any(q.get('ref')==fid for q in r.situated('child')['currents']))
                    self.assertEqual(r.step('child')['status'],'PERFORMED')
                    self.assertEqual(n.contribute('turn3','TURN_OBJECT',target_object_ref='tile')['status'],'PERFORMED')
                    if accept:
                        self.assertTrue(any(q.get('ref')==fid for q in r.situated('child')['currents']))
                        from um_sorok_organism.constitution import materialize,actor_access,compose
                        w=r.ledger.world()[1];frozen=deepcopy(child)
                        cut=deepcopy(child)
                        cut['evidence_paths']=[q for q in cut['evidence_paths'] if 'own_selected_sound_reception' not in q]
                        actual=compose(materialize(cut,w),actor_access(cut,w))
                        self.assertIn(fid,actual.dormant)
                        self.assertFalse(any(q.get('ref')==fid for q in actual.currents))
                        missing=deepcopy(w)
                        oldref=next(q['own_selected_sound_reception']['sound_occurrence_ref']
                                    for q in child['evidence_paths'] if 'own_selected_sound_reception' in q)
                        missing['cues']=[q for q in missing['cues'] if q['id']!=oldref]
                        self.assertIn(fid,compose(materialize(child,missing),actor_access(child,missing)).dormant)
                        self.assertEqual(child,frozen)
                    self.assertEqual(r.step('child')['status'],'PERFORMED')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
