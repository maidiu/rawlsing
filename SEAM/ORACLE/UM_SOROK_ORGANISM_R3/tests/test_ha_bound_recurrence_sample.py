"""Detached HA checks for exact bounded recurrence-sample requalification.

Component owner ports are mocked: no claim of native whole-life execution.
"""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

from um_sorok_organism import slow_recurrence as sr
from um_sorok_organism.types import digest,stable_id


def fixture(extra=True):
    actor={'id':'nadia','forms':{},'evidence_paths':[],'lived_genesis_episodes':[]}
    rows={};episodes={}
    for name,clock,company in [('a',1,[]),('b',6,[]),('c',10,[]),('extra',12,[]),('now',18,[])]:
        if name=='extra' and not extra:continue
        event=name;ex='experience_'+name;ep='episode_'+name;sign='sign_'+name
        p={'event':event,'experience_ref':ex,'own_action':'REST',
           'situated_coactivation_analytic_only':{'location':'home'},
           'received_cue_refs':[sign]}
        choice=stable_id('practical_option',{'actor':'nadia','clock':clock-1,'action':'REST','project_ref':None})
        p['practical_option_ref']=choice
        actor['evidence_paths'].append(p)
        episode={'id':ep,'actor':'nadia','event_ref':event,'experience_ref':ex,'clock':clock,
                 'location':'home','actor_felt_attempt':'REST','selected_project_refs':[],
                 'selected_addressed_party_ref':None,'selected_practical_option_ref':choice,
                 'personally_perceived_sign_sources':[{'source_actor':'nadia','kind':'performed_rest','cue_ref':sign}]}
        episodes[event]=episode
        actor['lived_genesis_episodes'].append(episode)
        rows[event]={'actor':'nadia','event_ref':event,'experience_ref':ex,'episode_ref':ep,
          'episode_digest':digest(episode),'clock':clock,'location':'home','operation':'REST',
          'perceived_company':company,'sources':[{'family':'COACTIVATION','receipt_ref':'r_'+name,
           'receipt_digest':'d_'+name,'configuration':[{'situated_role':'MEDIATED','motif_ref':'motif'}]}]}
    return actor,rows,episodes


class TestBoundRecurrenceSample(TestCase):
    def setUp(self):
        self.actor,self.rows,self.episodes=fixture()
        self.exp={'actor':'nadia','ref':'experience_now','status':'PERFORMED','participated':True,'clock':18,'location':'home'}
        self.cut=set()
        self.patches=[
            patch.object(sr,'_receipt',side_effect=lambda actor,p,*args:None if p['event'] in self.cut else self.rows[p['event']]),
            patch('um_sorok_organism.historical_formation._receiving_exercise',
                  side_effect=lambda actor,event,ex:self.episodes.get(event)),
            patch('um_sorok_organism.historical_formation.historical_form_standing_reader',return_value=lambda f:True),
        ]
        for p in self.patches:p.start();self.addCleanup(p.stop)

    def offer(self):
        self.cut={'extra'}
        ctx=sr.situated_recurrence_context(self.actor,self.exp,'now',bind_sample=True)
        offers=sr.recurrent_formation_sources(self.actor,'now',self.exp['ref'],hypotheses=ctx)
        self.cut=set()
        self.assertEqual(len(offers),1)
        return offers[0]

    def read(self,q,issued=None):
        return sr.requalify_issued_recurrent_formation(self.actor,self.exp,'now',q['id'],[q] if issued is None else issued)

    def test_raw_superset_does_not_rerank_issued_sample(self):
        q=self.offer()
        self.assertEqual(q['qualified_sample_event_refs'],['now','a','b','c'])
        self.assertEqual(q['sampled_prior_support_count'],3)
        self.assertNotIn(q,sr.recurrent_formation_sources(self.actor,'now',self.exp['ref']))
        self.assertEqual(self.read(q),q)

    def test_source_cuts_and_mutation_fail_closed(self):
        q=self.offer()
        for bad in ['a','b','c','now']:
            self.cut={bad}
            self.assertIsNone(self.read(q))
        self.cut=set()
        self.assertEqual(self.read(q),q)
        for changed in [['now','a','b','c','future'],['now','b','a','c'],['now','a','a','c'],None]:
            z=deepcopy(q);z['qualified_sample_event_refs']=changed
            self.assertIsNone(self.read(z))
        z=deepcopy(q);z['configuration_digest']='wrong'
        self.assertIsNone(self.read(z))

    def test_unissued_and_ambiguous_rejected_legacy_preserved(self):
        q=self.offer()
        self.assertIsNone(self.read(q,[]))
        self.assertIsNone(self.read(q,[q,q]))
        legacy=sr.recurrent_formation_sources(self.actor,'now',self.exp['ref'])[0]
        self.assertNotIn('qualified_sample_event_refs',legacy)
        self.assertEqual(self.read(legacy),legacy)

    def test_later_path_cannot_join_historical_sample(self):
        q=self.offer()
        self.actor['evidence_paths'].append({'event':'future','own_action':'REST','situated_coactivation_analytic_only':{'location':'home'}})
        self.assertEqual(self.read(q),q)

    def test_unbound_analytic_context_keeps_legacy_identity(self):
        context=sr.situated_recurrence_context(self.actor,self.exp,'now')
        self.assertTrue(context)
        self.assertNotIn('qualified_sample_event_refs',context[0])
        self.assertEqual(sr.recurrent_formation_sources(self.actor,'now',self.exp['ref'],hypotheses=context),
                         sr.recurrent_formation_sources(self.actor,'now',self.exp['ref']))
