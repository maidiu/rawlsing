"""Typed care availability must qualify focal familiarity without widening access."""
from dataclasses import dataclass
from types import SimpleNamespace
from collections import Counter
from copy import deepcopy
from unittest.mock import patch
import unittest
from um_sorok_organism.attention_field import _attention_form_terms,_attention_known,situate_attention

@dataclass
class Access:
    actor:str
    location:str
    world_clock:int
    cues:list


def cue(ref,other,kind='performed_signal',tags=('signal',)):
    return {'id':ref,'source_actor':other,'kind':kind,'tags':list(tags),'modality':'auditory'}


def form(b):
    return {'id':'f','cues':['Signal'],'lived_affect':{'basis':b}}


def present(other):
    return cue('present-'+other,other,'coactor_present',('present',))


class TypedCareAttention(unittest.TestCase):
    def test_both_typed_routes_and_conjunction(self):
        for key,ref in [('received_care_affect_scope','giver_ref'),('own_care_response_scope','recipient_ref')]:
            b={key:{ref:'nadia','location':'home'}};f=form(b);before=deepcopy(f)
            a=Access('mother','home',5,[present('nadia'),present('other')])
            ordinary,specific=_attention_form_terms([f],access=a)
            self.assertEqual(ordinary,set())
            self.assertTrue(_attention_known(['signal'],cue('n','nadia'),'home',ordinary,specific))
            self.assertFalse(_attention_known(['signal'],cue('o','other'),'home',ordinary,specific))
            for access in [None,Access('mother','away',5,a.cues),Access('mother','home',5,[present('other')])]:
                self.assertEqual(_attention_form_terms([f],access=access),(set(),[]))
            self.assertEqual(f,before)
            b={**b,'particular_received_sign_scope':{'other_ref':'nadia','contexts':[{'location':'home','sign_kind':'performed_signal'}],'origin_event_refs':['old']}}
            o,s=_attention_form_terms([form(b)],access=a)
            self.assertTrue(_attention_known(['signal'],cue('n','nadia'),'home',o,s))
            self.assertFalse(_attention_known(['signal'],cue('n','nadia','performed_care'),'home',o,s))
        conflicting=form({'received_care_affect_scope':{'giver_ref':'nadia','location':'home'},'own_care_response_scope':{'recipient_ref':'other','location':'home'}})
        self.assertEqual(_attention_form_terms([conflicting],access=a),(set(),[]))
        o,s=_attention_form_terms([form({}),conflicting],access=a)
        self.assertTrue(_attention_known(['signal'],cue('o','other'),'home',o,s))

    def test_actual_focal_allocator(self):
        cues=[cue('rare','x',tags=('novel',)),cue('other','other'),cue('nadia','nadia'),present('other'),present('nadia')]
        def run(b,site='home',standing=True,language=.8):
            c=SimpleNamespace(actor='mother',body={'rest':.8,'comfort':.8,'arousal':.2,'language':language},projects=[],forms={'f':form(b)},historical_orientations=[])
            a=Access('mother',site,5,deepcopy(cues));before=deepcopy(a)
            with (patch('um_sorok_organism.attention_field.exposure_counter',return_value=Counter()),
                  patch('um_sorok_organism.attention_field.recruit_cross_object_attention',return_value=[]),
                  patch('um_sorok_organism.historical_formation.historical_form_standing',return_value=standing),
                  patch('um_sorok_organism.historical_work_care.work_care_attention',return_value=[])):
                out=situate_attention(c,a,ceiling=2)
            frame=out['frame'];focal=frame['focally_eligible_cue_refs'];omitted=frame['accessible_but_not_focally_selected_refs']
            self.assertEqual(a,before);self.assertEqual(len(focal),2)
            self.assertEqual(set(focal+omitted),{q['id'] for q in cues})
            return focal
        for key,ref in [('received_care_affect_scope','giver_ref'),('own_care_response_scope','recipient_ref')]:
            b={key:{ref:'nadia','location':'home'}}
            self.assertEqual(run(b),['rare','nadia'])
            self.assertEqual(run(b,'away'),['rare','other'])
            self.assertEqual(run(b,standing=False),['rare','other'])
            self.assertEqual(run(b,language=.1),['rare','other'])
        self.assertEqual(run({}),['rare','other'])


if __name__=='__main__':unittest.main()
