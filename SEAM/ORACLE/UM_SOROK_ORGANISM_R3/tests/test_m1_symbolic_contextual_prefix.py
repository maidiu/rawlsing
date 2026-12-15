"""Scoped component court: shared contextual symbolic edge at historical cut.

The owner standing functions are mocked: this isolates the new consumer's
chronology, scope and identity. It is not a native joined life court.
"""
import unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
from um_sorok_organism.slow_recurrence import (
    freeze_symbolic_course_edges, _historical_symbolic_edge)

class HistoricalSharedSymbolicEdge(unittest.TestCase):
    def setUp(self):
        self.scope=['home','hall']
        self.link={'id':'edge','source':'meaning','target':'practice','relation':'RECRUITS',
            'contexts':self.scope,'origin':['origin'],'historically_reconstitutive_edge':True,
            'evidence':{}}
        def rev(ref,ev,site,previous,new):
            return {'id':ref,'event_ref':ev,'location':site,'previous_relation':previous,
                    'new_relation':new,'basis':{'shared_origin_contexts':self.scope}}
        self.home=rev('r1','home-rev','home','RECRUITS','SUPPORTS')
        self.hall=rev('r2','hall-rev','hall','RECRUITS','QUARANTINES_FROM')
        self.later=rev('r3','later','home','SUPPORTS','COMPETES')
        self.actor={'id':'a','links':[{**self.link,'contextual_revaluations':[self.home,self.hall,self.later]}],
            'evidence_paths':[{'event':q} for q in ('origin','home-rev','hall-rev','exercise','later')]}
        self.forms={'meaning':{'content':'quiet may be mine',
            'historical_formation':{'symbolic_recognition_basis':{'clock':1},'source_form_refs':['practice']}},
            'practice':{'content':'rest'}}
        self.situated={'recruited':[{'id':'meaning'},{'id':'practice'}],'disagreements':[]}
    def freeze(self,site,rows):
        c=SimpleNamespace(actor='a',clock=9,forms=self.forms,
                          links=[{**self.link,'contextual_revaluations':rows}])
        return freeze_symbolic_course_edges(c,self.situated,site)
    def standing(self,row,actor=None):
        with patch('um_sorok_organism.historical_formation.reconstitutive_link_standing',return_value=True), \
             patch('um_sorok_organism.historical_formation.shared_reconstitutive_revision_standing',
                   side_effect=lambda a,l,r,p,prior,o:r['previous_relation']==p):
            return _historical_symbolic_edge(actor or self.actor,row,3)
    def test_local_prefix_survives_other_site_and_later_revision(self):
        row,=self.freeze('home',[self.home,self.hall])
        self.assertEqual(row['operative_context_revision_ref'],'r1')
        self.assertTrue(self.standing(row))
        a=deepcopy(self.actor);a['links'][0]['contextual_revaluations'].remove(self.hall)
        self.assertTrue(self.standing(row,a))
        self.assertEqual([],self.freeze('hall',[self.home,self.hall]))
    def test_cut_local_revision_or_changed_revision_cannot_support_witness(self):
        row,=self.freeze('home',[self.home,self.hall])
        a=deepcopy(self.actor);a['links'][0]['contextual_revaluations'].remove(self.home)
        self.assertFalse(self.standing(row,a))
        a=deepcopy(self.actor);a['links'][0]['contextual_revaluations'][0]['new_relation']='RECRUITS'
        self.assertFalse(self.standing(row,a))
    def test_same_event_revision_not_retrojected(self):
        row,=self.freeze('home',[])
        a=deepcopy(self.actor)
        a['links'][0]['contextual_revaluations']=[{**self.home,'event_ref':'exercise'}]
        self.assertTrue(self.standing(row,a))
        a['links'][0]['contextual_revaluations'][0]['event_ref']='missing'
        self.assertFalse(self.standing(row,a))
    def test_legacy_single_setting_identity_unchanged(self):
        self.link['contexts']=['home']
        row,=self.freeze('home',[])
        self.assertNotIn('operative_context_scope',row)
        self.assertNotIn('operative_context_revision_prefix_digest',row)
    def test_mixed_legacy_local_revision_remains_excluded(self):
        self.assertEqual([],self.freeze('home',[{**self.home,'basis':{}}]))
