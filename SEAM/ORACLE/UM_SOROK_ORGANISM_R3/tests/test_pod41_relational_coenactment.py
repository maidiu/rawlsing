"""POD41: two differently constituted positive grounds co-determine an actual movement."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.psychodynamics import choose_relational_coenactment
from um_sorok_organism.semantics import CallbackLLMProvider,HeuristicSemanticProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world


class RelationalCoenactment(unittest.TestCase):
    def arm(self,db,mode):
        stage={'new':True,'act':'WAIT','acquire':True,'direct':False}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':return {'task':task,'action':stage['act']}
            if task!='development':raise AssertionError(task)
            if stage['new']:
                stage['new']=False
                return {'task':task,'candidates':[
                    *[{'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','content':fid,'cues':['never_current'],
                    'always_recruitable':True,'enables':ops,'strength':strength,'scope':{'locations':['home']}}}
                    for fid,ops,strength in [('care',['SING'],.05),('avoid',['SING'],.05),('ordinary-rest',['REST'],1.)]],
                    {'kind':'LINK_FORMS','source':'care','target':'avoid','relation':'INHIBITS'}]}
            rows=p.get('historically_possible_coactivation_motifs',[])
            if rows and stage['acquire']:
                stage['acquire']=False
                if mode!='no-motif':return {'task':task,'candidates':[{'kind':'ACQUIRE_RELATIONAL_MOTIF','coactivation_basis_ref':rows[0]['id'],
                    'motif':{'source_forms':['avoid','care'],'locations':['home'],'cue_terms':[],
                        'effects':[{'kind':'RELATION_MEDIATION','source':'avoid','target':'care','relation':'SUPPORTS','mediated_action':'SING','polarity':'APPROACH'}]}}]}
            if stage['direct']:
                stage['direct']=False;e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_sing')
                if mode!='no-direct':return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'song-joy','kind':'TENSION','content':'The activity is worth continuing.','cues':['performed_sing'],'enables':['SING'],'strength':.05,'scope':{'locations':['home']},
                    'tendencies':[{'action':'SING','polarity':'WITHHOLD' if mode=='opposed' else 'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]}
            return {'task':task,'candidates':[]}
        rt=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        try:
            a=adult('a','A');a['body'].update(rest=.99,nutrition=.99,comfort=.99);rt.ledger.initialize(blank_world(),[a]);rt.step('a');rt.step('a');rt.step('a')
            stage.update(act='SING',direct=True);self.assertEqual(rt.step('a')['status'],'PERFORMED')
            a=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            def offers(actor):return [r for o in compose(materialize(actor,w),actor_access(actor,w)).candidate_actions for r in o.get('relational_coenactments',[])]
            formed=mode in ('native','external','forge','unattributed');self.assertEqual(len(offers(a)),int(formed))
            if formed:
                row=offers(a)[0];self.assertEqual(row['direct_form_ref'],'song-joy');self.assertTrue(row['mediated_current']['has_inhibited_source'])
                ss=compose(materialize(a,w),actor_access(a,w));options=ss.candidate_actions
                self.assertIsNone(choose_relational_coenactment(options,{**a['body'],'rest':.2}))
                self.assertTrue(set(row['motif_origin_receipt_refs'])<=set(ss.readset))
                m=a['relational_motifs'][0];cut=copy.deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('situated_coactivation_analytic_only',{}).get('id')!=m['coactivation_origin']['earlier_receipt_ref']];self.assertEqual(offers(cut),[])
                cut=copy.deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('event')!=a['forms']['song-joy']['origin'][0]];self.assertEqual(offers(cut),[])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        def external(task,p):
            if task=='actor_attempt' and mode=='unattributed':return {'task':task,'action':'SING','purpose_selection_grade':'SOURCEFREE_RELATIONAL_COENACTMENT'}
            if task=='actor_attempt':return {'task':task,'action':'SING','relational_coenactment_ref':'forged' if mode=='forge' else row['id'],'practical_option_id':row['option_ref']}
            return {'task':task,'candidates':[]} if task=='development' else {'task':task,'surface':'Ordinary life.'}
        svc=ValidatingSemanticService(CallbackLLMProvider(external) if mode in ('external','forge','unattributed') else HeuristicSemanticProvider());cold=ConstitutiveRuntime(db,semantic=svc)
        try:
            if mode=='forge':
                with self.assertRaisesRegex(ValueError,'OPERATIVE_UNISSUED_RELATIONAL_COENACTMENT'):cold.step('a')
                self.assertEqual(cold.ledger.actor('a')[1],a);self.assertEqual(cold.ledger.world()[1],w);return
            r=cold.step('a');self.assertEqual(r['attempt'],'SING' if formed else 'REST');self.assertEqual(r['status'],'PERFORMED')
            aa=cold.ledger.actor('a')[1];witness=aa['evidence_paths'][-1]['pre_world_operative_policy_witness_analytic_only']
            if formed and mode!='unattributed':
                self.assertEqual(witness['relational_coenactment'],row);self.assertEqual(witness['policy_path'],'OFFLINE_RELATIONAL_COENACTMENT' if mode=='native' else 'SEMANTIC_EXPLICIT_RELATIONAL_COENACTMENT_NOT_CAUSAL_PROOF')
                self.assertTrue(any(e['event_ref']==aa['evidence_paths'][-1]['event'] and e['own_status']=='PERFORMED' and e['own_attempted_operation']=='SING' for e in aa['participation_history']))
            else:self.assertNotIn('relational_coenactment',witness)
            self.assertTrue(cold.verify()['valid'])
        finally:cold.close()
    def test_joint_positive_movement_and_lawful_indeterminacy(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('native','external','no-motif','no-direct','opposed','forge','unattributed'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
