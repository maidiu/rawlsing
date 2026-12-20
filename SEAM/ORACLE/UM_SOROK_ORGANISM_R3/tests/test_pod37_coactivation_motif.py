"""POD37: repeated receipt permits, but does not compel, local relational formation."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.constitution import compose, materialize, actor_access
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import adult, blank_world


class CoactivationMotif(unittest.TestCase):
    def arm(self,db,mode):
        stage={'new':True,'act':'WAIT'};offers=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                act=stage['act']
                if act=='LATER':act='REST' if any(o['action']=='REST' for o in p['options']) else 'WAIT'
                return {'task':task,'action':act}
            if task!='development':raise AssertionError(task)
            if stage['new']:
                stage['new']=False
                return {'task':task,'candidates':[
                    *[{'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','content':fid,'cues':['never_current'],
                    'always_recruitable':True,'enables':['REST'],'scope':{'locations':['home']}}} for fid in ('care','avoid')],
                    {'kind':'LINK_FORMS','source':'care','target':'avoid','relation':'INHIBITS'}]}
            rows=p.get('historically_possible_coactivation_motifs',[]);offers.append(copy.deepcopy(rows))
            if not rows or mode=='abstain' or stage['act']=='LATER':return {'task':task,'candidates':[]}
            b=rows[0]
            return {'task':task,'candidates':[{'kind':'ACQUIRE_RELATIONAL_MOTIF',
                'coactivation_basis_ref':'forged' if mode=='forge' else b['id'],
                'motif':{'source_forms':['avoid','care'],'locations':['home'],'cue_terms':[],
                    'effects':[{'kind':'RELATION_MEDIATION','source':'avoid','target':'care','relation':'CONFLICTS_WITH',
                                'mediated_action':'REST','polarity':'WITHHOLD'}]}}]}
        service=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(db,semantic=service)
        try:
            rt.ledger.initialize(blank_world(),[adult('a','A')]);rt.step('a');rt.step('a')
            self.assertEqual(offers,[[]]);old=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'COACTIVATION_MOTIF_UNQUALIFIED'):rt.step('a')
                self.assertEqual(rt.ledger.actor('a')[1],old);self.assertEqual(rt.ledger.world()[1],w);self.assertTrue(rt.verify()['valid']);return
            rt.step('a');self.assertTrue(offers[-1]);a=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            self.assertEqual(a['forms'],old['forms']);self.assertEqual(a['links'],old['links'])
            formed=mode=='admit';self.assertEqual(bool(a['relational_motifs']),formed)
            if formed:
                m=a['relational_motifs'][0];b=m['coactivation_origin']
                self.assertEqual(b['direct_target_means'],{'care':['REST']})
                s=compose(materialize(a,w),actor_access(a,w))
                self.assertIn('avoid',s.inhibited);self.assertNotIn('avoid',[f['id'] for f in s.recruited])
                self.assertTrue(any(c.get('motif_ref')==m['id'] and c.get('kind')=='RELATIONALLY_MEDIATED_ACTION_CURRENT' for c in s.currents))
                self.assertNotIn('REST',[o['action'] for o in s.candidate_actions])
                for ref in (b['earlier_receipt_ref'],b['current_receipt_ref']):
                    cut=copy.deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('situated_coactivation_analytic_only',{}).get('id')!=ref]
                    s=compose(materialize(cut,w),actor_access(cut,w))
                    self.assertIn('REST',[o['action'] for o in s.candidate_actions]);self.assertEqual(cut['relational_motifs'],a['relational_motifs'])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        stage['act']='LATER';cold=ConstitutiveRuntime(db,semantic=service)
        try:
            self.assertEqual(cold.ledger.actor('a')[1],a);r=cold.step('a')
            self.assertEqual(r['attempt'],'WAIT' if formed else 'REST');self.assertEqual(r['status'],'PERFORMED');self.assertTrue(cold.verify()['valid'])
        finally:cold.close()

    def test_optional_actual_conjunction_changes_later_operation(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
