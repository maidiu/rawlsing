"""Extracted allocator, exact lexical/site and transport controls.
Standing/exposure ports are controlled; no native life claim.
"""
from collections import Counter
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
import unittest
from test_ha_xci_attention_particularity import Access
from um_sorok_organism.types import canonical,digest
from um_sorok_organism.slow_recurrence import symbolic_scope_available,attach_exact_symbolic_offers
from um_sorok_organism.attention_field import partition_symbolic_attention,symbolic_attention_known,situate_attention


def words(ref,text,actor='b'):
    return {'id':ref,'source_actor':actor,'kind':'performed_speak','tags':['speech'],'modality':'auditory',
            'utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE',
            'lexical_comprehension':'SOURCEFREE_CAPACITY_ELIGIBLE',
            'utterance_text_hash':digest(text),'spoken_text':text}


def symbolic(text='Rest belongs within ordinary sustenance.'):
    return {'id':'f','cues':['speech'],'scope':{'locations':['home']},
            'historical_formation':{'symbolic_recognition_basis':{'location':'home','words_digest':digest(text)}}}


class SymbolicScopeAttention(unittest.TestCase):
    def test_same_lexical_content_not_generic_speech(self):
        f=symbolic();actual=words('actual','Rest belongs within ordinary sustenance.')
        other=words('other','We are working.')
        a=Access('a','home',5,[actual,other]);orig=deepcopy(f)
        self.assertEqual(partition_symbolic_attention([f]),([],[f]))
        self.assertTrue(symbolic_attention_known(['speech'],actual,a,[f]))
        for c in [other,{**actual,'utterance_text_hash':digest('other')},
                  {**actual,'spoken_text':'different'},{**actual,'lexical_comprehension':'UNAVAILABLE'},
                  {**actual,'utterance_grade':'UNQUALIFIED'}]:
            self.assertFalse(symbolic_attention_known(['speech'],c,a,[f]))
        self.assertEqual(f,orig)
        f['scope']={'locations':['home','workshop']}
        self.assertFalse(symbolic_scope_available(f,'workshop'))
        self.assertFalse(symbolic_attention_known(['speech'],actual,Access('a','workshop',5,[actual]),[f]))
        f['scope']={'locations':['home'],'counterpart':'c'}
        self.assertFalse(symbolic_attention_known(['speech'],actual,a,[f]))
        self.assertTrue(symbolic_attention_known(['speech'],actual,Access('a','home',5,[actual,words('c','Here.','c')]),[f]))

    def test_real_focal_allocator_and_no_capacity_inflation(self):
        actual=words('actual','Rest belongs within ordinary sustenance.')
        other=words('other','We are working.')
        rare={'id':'rare','kind':'ambient_feature_present','tags':['rare'],'modality':'visual'}
        cues=[rare,other,actual]
        def run(f,site='home',language=.8,standing=True):
            a=Access('a',site,5,deepcopy(cues));before=deepcopy(a)
            c=SimpleNamespace(actor='a',body={'rest':.8,'comfort':.8,'arousal':.2,'language':language},projects=[],forms={'f':f},historical_orientations=[])
            with (patch('um_sorok_organism.attention_field.exposure_counter',return_value=Counter()),
                  patch('um_sorok_organism.attention_field.recruit_cross_object_attention',return_value=[]),
                  patch('um_sorok_organism.historical_formation.historical_form_standing',return_value=standing),
                  patch('um_sorok_organism.historical_work_care.work_care_attention',return_value=[])):
                out=situate_attention(c,a,ceiling=2)
            frame=out['frame'];self.assertEqual(a,before)
            self.assertEqual(frame['focal_capacity_provisional'],2)
            self.assertEqual(set(frame['focally_eligible_cue_refs']+frame['accessible_but_not_focally_selected_refs']),{'rare','other','actual'})
            return frame['focally_eligible_cue_refs']
        self.assertEqual(run(symbolic()),['rare','actual'])
        f=symbolic();f['scope']={'locations':['home','workshop']}
        for form,site,lang,stands in [(f,'workshop',.8,True),(symbolic(),'home',.1,True),(symbolic(),'home',.8,False),({'id':'f','cues':['speech']},'home',.8,True)]:
            self.assertEqual(run(form,site,lang,stands),['rare','other'])

    def test_exact_row_transport_under_utf8_budget(self):
        base={'actor':'a'};key='offers';big={'id':'big','targets':['é'*200]};small={'id':'small','targets':['q']}
        cap=len(canonical({**base,key:[small]}).encode('utf-8'))
        self.assertEqual(attach_exact_symbolic_offers(base,key,[big,small],raw_cap=cap),{**base,key:[small]})
        self.assertEqual(attach_exact_symbolic_offers(base,key,[big,small],raw_cap=cap-1),base)
        self.assertEqual(base,{'actor':'a'})
        existing={**base,key:[big]}
        self.assertIs(attach_exact_symbolic_offers(existing,key,[small],raw_cap=cap),existing)


if __name__=='__main__':unittest.main()
