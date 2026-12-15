"""Particular historical susceptibility must not become a global cue rank.

The actual attention allocator is exercised with controlled standing and
exposure ports, not a native lifetime or proof of conscious attention.
"""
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


def form(scope=None,key='particular_received_sign_scope'):
    return {'id':'f','cues':['Signal'],'lived_affect':{'basis':{key:scope} if scope is not None else {}}}


def exact_scope():
    return {'other_ref':'nadia','contexts':[{'location':'home','sign_kind':'performed_signal'}],
            'origin_event_refs':['old']}


class AttentionParticularity(unittest.TestCase):
    def test_scoped_cue_not_generic_token_pool(self):
        s=exact_scope();f=form(s);before=deepcopy(f)
        ordinary,specific=_attention_form_terms([f])
        self.assertEqual(ordinary,set())
        self.assertTrue(_attention_known(['signal'],cue('n','nadia'),'home',ordinary,specific))
        for c,site in [(cue('o','other'),'home'),(cue('n','nadia'),'away'),
                       (cue('n','nadia','coactor_present'),'home'),(cue('n','nadia',tags=('unrelated',)),'home')]:
            tokens=c['tags']
            self.assertFalse(_attention_known(tokens,c,site,ordinary,specific))
        self.assertEqual(f,before)
        ordinary,specific=_attention_form_terms([f,form()])
        self.assertTrue(_attention_known(['signal'],cue('o','other'),'home',ordinary,specific))
        # Old comparison-derived particularity and portable shared-feature
        # formation use the same solicitation law, not a new affinity score.
        portable={'mode':'INDEPENDENTLY_RECEIVED_SHARED_FEATURES','actor_ref':'mother',
            'contexts':s['contexts'],'shared_received_features':['distress']}
        ordinary,specific=_attention_form_terms([form(portable,'particular_received_comparison_scope')])
        self.assertFalse(_attention_known(['signal'],cue('o','other'),'home',ordinary,specific))
        c=cue('o','other',tags=('signal','distress'))
        self.assertTrue(_attention_known(c['tags'],c,'home',ordinary,specific))
        self.assertFalse(_attention_known(c['tags'],{**c,'source_actor':'mother'},'home',ordinary,specific))

    def test_actual_allocator_exact_scope_no_capacity_or_access_widening(self):
        cues=[cue('rare','x',tags=('novel',)),cue('other','other'),cue('nadia','nadia')]
        def run(f,site='home',standing=True,language=.8):
            c=SimpleNamespace(actor='mother',body={'rest':.8,'comfort':.8,'arousal':.2,'language':language},
                projects=[],forms={} if f is None else {'f':f},historical_orientations=[])
            a=Access('mother',site,5,deepcopy(cues));before=deepcopy(a)
            with patch('um_sorok_organism.attention_field.exposure_counter',return_value=Counter()),\
                 patch('um_sorok_organism.attention_field.recruit_cross_object_attention',return_value=[]),\
                 patch('um_sorok_organism.historical_formation.historical_form_standing',return_value=standing),\
                 patch('um_sorok_organism.historical_work_care.work_care_attention',return_value=[]):
                out=situate_attention(c,a,ceiling=2)
            frame=out['frame'];focal=frame['focally_eligible_cue_refs'];omitted=frame['accessible_but_not_focally_selected_refs']
            self.assertEqual(a,before);self.assertEqual(len(focal),2);self.assertEqual(frame['focal_capacity_provisional'],2)
            self.assertEqual(set(focal+omitted),{'rare','other','nadia'})
            self.assertEqual([q['id'] for q in out['focus_access'].cues],focal)
            self.assertTrue(frame['pre_attentive_recruitment_uses_full_access'])
            return focal
        self.assertEqual(run(form(exact_scope())),['rare','nadia'])
        for f,site,standing,language in [(None,'home',True,.8),(form(),'home',True,.8),
                (form(exact_scope()),'away',True,.8),(form(exact_scope()),'home',False,.8),
                (form(exact_scope()),'home',True,.1)]:
            self.assertEqual(run(f,site,standing,language),['rare','other'])


if __name__=='__main__':unittest.main()
