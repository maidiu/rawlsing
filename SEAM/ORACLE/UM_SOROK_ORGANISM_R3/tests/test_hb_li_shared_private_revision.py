"""HB LI/LII: detached component court; upstream private/formation witnesses mocked.

These tests exercise real offer, admission qualification and cold site projection
functions. They do not claim actual formation, private activity or world settlement.
The joined HB178 variant is a distinct owner-level court.
"""
import unittest
from unittest.mock import patch
from copy import deepcopy
from um_sorok_organism import historical_formation as h
from um_sorok_organism import reflective_regulation as rr
from um_sorok_organism.relational_metabolism import qualified_relation_links, situated_relation_links
from um_sorok_organism.types import digest, stable_id


class HBLISharedPrivateRevision(unittest.TestCase):
    def setUp(self):
        self.evidence={'event':'origin','experience_ref':'ex-origin',
                       'reconstitutive_current_witness':{'kind':'RECEIVED_OTHER_SIGN','received_sign_refs':['sign']},
                       'received_signs':[{'ref':'sign','source_actor':'other','kind':'directed_speech'}]}
        self.link={'id':'shared','source':'new','target':'old','relation':'INHIBITS',
                   'contexts':['X','Y'],'origin':['origin'],'evidence':self.evidence,
                   'historically_reconstitutive_edge':True}
        self.actor={'id':'a','links':[self.link],'forms':{'new':{'historical_formation':self.evidence}},
                    'evidence_paths':[{'event':'origin'},{'event':'compare'},{'event':'compare2'}]}
        self.obj={'relation_ref':'shared','source_form_ref':'new','target_form_ref':'old',
                  'original_receipt_digest':digest(self.evidence),'original_contexts':['X','Y'],
                  'not_current_activation_or_objective_fact':True}
        self.comparison={'id':'private','comparison_sources':[{'option':{'relation_object':self.obj}},
                            {'option':{'memory_ref':'other-memory'}}]}
        self.exp={'actor':'a','location':'Z','ref':'ex-compare'}
        self.own={'kind':'PRIVATE_COMPARISON','comparison_ref':'private',
                  'comparison_digest':'actual-private-digest','location':'Z','interval_witness':{'own_status':'PERFORMED'}}
        self.w={'kind':'ACTUAL_PRIVATE_RELATION_COMPARISON','comparison_digest':'actual-private-digest',
                'relation_object':self.obj}
        self.patches=[patch.object(h,'reconstitutive_link_standing',return_value=True),
                      patch.object(h,'_private_comparison_witness',return_value=self.own),
                      patch.object(h,'_relation_revision_witness',return_value=self.w)]
        self.mocks=[p.start() for p in self.patches]
        for p in self.patches:self.addCleanup(p.stop)

    def offers(self,actor=None,exp=None,event='compare',comparison=None):
        return h.possible_reconstitutive_relation_revisions(
            self.actor if actor is None else actor,self.exp if exp is None else exp,event,{},
            self.comparison if comparison is None else comparison)

    def candidate(self,offer,site='X'):
        return {'kind':'REVALUE_RELATION','relation_id':'shared','new_relation':'SUPPORTS',
                'contexts':[site],'reconstitution_basis_ref':offer['basis_ref']}

    def qualify(self,offer,c=None,actor=None,exp=None,event='compare'):
        a=self.actor if actor is None else actor
        return h.qualify_reconstitutive_relation_revision(a,a['links'][0],self.exp if exp is None else exp,
            event,self.candidate(offer) if c is None else c,[offer])

    def store(self,rev,site='X',event='compare',ex='ex-compare'):
        # Exactly the existing development-owned contextual row shape.
        self.link.setdefault('contextual_revaluations',[]).append({**rev,'event_ref':event,
            'experience_ref':ex,'location':site,'previous_relation':rev['basis']['previous_relation'],
            'admission_ordinal':0,'grade':'SOURCEFREE_TEST_ONLY'})

    def relations(self,actor=None):
        q=qualified_relation_links(self.actor if actor is None else actor)
        self.assertEqual(len(q),1)
        return [situated_relation_links(q,s)[0]['relation'] for s in ('X','Y','Z')]

    def test_target_is_not_comparison_location_and_decline_is_null(self):
        q=self.offers()
        self.assertEqual([o['basis']['contexts'] for o in q],[['X'],['Y']])
        self.assertEqual([o['basis']['shared_site_witness']['comparison_location'] for o in q],['Z','Z'])
        self.assertEqual(self.relations(),['INHIBITS']*3)
        rev=self.qualify(q[0]);self.store(rev)
        self.assertEqual(self.relations(),['SUPPORTS','INHIBITS','INHIBITS'])
        self.assertEqual(self.link['relation'],'INHIBITS')
        self.assertEqual(self.link['contexts'],['X','Y'])
        self.assertEqual(self.link['origin'],['origin'])
        self.assertEqual(self.offers(),[]) # one shared-edge revision per actual event
        with self.assertRaises(h.InvalidHistoricalFormation):
            self.qualify(q[1],self.candidate(q[1],'Y'))

    def test_scope_and_missing_witness_refusals(self):
        x=self.offers()[0];c=self.candidate(x)
        for bad in ({**c,'contexts':['Y']},{**c,'contexts':['Z']},
                    {**c,'contexts':['X','Y']},{k:v for k,v in c.items() if k!='contexts'},
                    {**c,'reconstitution_basis_ref':'unissued'}):
            before=deepcopy(self.actor)
            with self.assertRaises(h.InvalidHistoricalFormation):self.qualify(x,bad)
            self.assertEqual(self.actor,before)
        self.assertEqual(self.offers(exp={**self.exp,'location':'not-Z'}),[])
        self.assertEqual(self.offers(exp={**self.exp,'actor':'other'}),[])
        self.assertEqual(self.offers(comparison={'id':'private','comparison_sources':[]}),[])
        self.mocks[1].return_value=None
        self.assertEqual(self.offers(),[])
        with self.assertRaises(h.InvalidHistoricalFormation):self.qualify(x)

    def test_cold_cut_and_independent_later_site(self):
        q=self.offers();self.store(self.qualify(q[0]))
        # Distinct later comparison can revise Y without borrowing X's history.
        exp={**self.exp,'ref':'ex-compare2'}
        q2=self.offers(exp=exp,event='compare2')
        y=next(q for q in q2 if q['basis']['contexts']==['Y'])
        self.assertIsNone(y['basis']['prior_revision_ref'])
        x=next(q for q in q2 if q['basis']['contexts']==['X'])
        self.assertEqual(x['basis']['prior_revision_ref'],self.link['contextual_revaluations'][0]['id'])
        rev=self.qualify(y,self.candidate(y,'Y'),exp=exp,event='compare2')
        self.store(rev,'Y','compare2','ex-compare2')
        self.assertEqual(self.relations(),['SUPPORTS','SUPPORTS','INHIBITS'])
        cut=deepcopy(self.actor)
        cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!='compare']
        self.assertEqual(self.relations(cut),['INHIBITS','SUPPORTS','INHIBITS'])
        self.mocks[1].return_value=None
        self.assertEqual(self.relations(),['INHIBITS']*3)
        self.mocks[1].return_value=self.own
        self.assertEqual(self.relations(),['SUPPORTS','SUPPORTS','INHIBITS'])
        self.assertEqual(self.link['id'],'shared')

    def test_unsupported_specialized_source_not_bypassed(self):
        self.link['evidence']['material_cultural_reconstitution_basis']={'required':'distinct owner'}
        self.obj['original_receipt_digest']=digest(self.evidence)
        self.assertEqual(self.offers(),[])

    def test_received_relation_object_exact_founding_sign_only(self):
        mem={'origin':['origin'],'experience':'ex-origin',
             'received_event_memory':{'sign_ref':'sign','source_actor':'other','sign_kind':'directed_speech'}}
        with patch.object(rr,'received_event_memory_standing',return_value=True):
            self.assertEqual(rr._historical_relation_object(self.actor,mem,'shared'),self.obj)
            wrong=deepcopy(mem);wrong['received_event_memory']['sign_ref']='unrelated'
            self.assertIsNone(rr._historical_relation_object(self.actor,wrong,'shared'))
            wrong=deepcopy(mem);wrong['received_event_memory']['source_actor']='another'
            self.assertIsNone(rr._historical_relation_object(self.actor,wrong,'shared'))
            wrong=deepcopy(mem);wrong['origin']=['other-origin']
            self.assertIsNone(rr._historical_relation_object(self.actor,wrong,'shared'))
        with patch.object(rr,'received_event_memory_standing',return_value=False):
            self.assertIsNone(rr._historical_relation_object(self.actor,mem,'shared'))


if __name__=='__main__':
    unittest.main()
