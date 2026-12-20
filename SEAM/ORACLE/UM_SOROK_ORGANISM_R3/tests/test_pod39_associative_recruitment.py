"""POD39: optional earlier jointly lived third form, not automatic pairwise wiring."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world


class AssociativeRecruitment(unittest.TestCase):
    def arm(self,db,mode):
        stage={'new':True,'act':'REST'};offers=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                act=stage['act']
                if act=='LATER':act='SING' if any('song' in o.get('basis',[]) for o in p['options'] if o['action']=='SING') else 'WAIT'
                return {'task':task,'action':act}
            if task!='development':raise AssertionError(task)
            if stage['new']:
                stage['new']=False
                return {'task':task,'candidates':[
                    *[{'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','content':fid,'cues':['never_current'],
                    'always_recruitable':True,'enables':['REST'],'scope':{'locations':['home']}}} for fid in ('care','avoid')],
                    {'kind':'ADD_FORM','form':{'id':'song','kind':'PRACTICE','content':'song','cues':['performed_rest'],'enables':['SING'],'scope':{'locations':['home']}}},
                    {'kind':'ADD_FORM','form':{'id':'unlived','kind':'PRACTICE','content':'unlived','cues':['never_current'],'enables':['SING'],'scope':{'locations':['home']}}}]}
            rows=[r for r in p.get('historically_possible_coactivation_motifs',[]) if r.get('earlier_direct_associative_targets')]
            offers.extend(copy.deepcopy(rows))
            if not rows or mode=='abstain' or stage['act']=='LATER':return {'task':task,'candidates':[]}
            return {'task':task,'candidates':[{'kind':'ACQUIRE_RELATIONAL_MOTIF','coactivation_basis_ref':rows[0]['id'],
                'motif':{'source_forms':['care','avoid'],'locations':['home'],'cue_terms':[],
                    'effects':[{'kind':'RECRUIT_FORM','target_form':'unlived' if mode=='forge' else 'song'}]}}]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            rt.ledger.initialize(blank_world(),[adult('a','A')]);rt.step('a');stage['act']='WAIT';rt.step('a')
            old=rt.ledger.actor('a')[1];w=rt.ledger.world()[1];self.assertEqual(offers,[])
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'COACTIVATION_MOTIF_UNQUALIFIED'):rt.step('a')
                self.assertEqual(rt.ledger.actor('a')[1],old);self.assertEqual(rt.ledger.world()[1],w);return
            rt.step('a');a=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            self.assertTrue(offers);self.assertEqual(offers[0]['earlier_direct_associative_targets'],['song'])
            formed=mode=='admit';self.assertEqual(bool(a['relational_motifs']),formed)
            self.assertEqual(a['forms'],old['forms']);self.assertEqual(a['links'],old['links'])
            def recruited(actor):return [f['id'] for f in compose(materialize(actor,w),actor_access(actor,w)).recruited]
            self.assertEqual('song' in recruited(a),formed);self.assertNotIn('unlived',recruited(a))
            if formed:
                b=a['relational_motifs'][0]['coactivation_origin']
                for ref in (b['earlier_receipt_ref'],b['current_receipt_ref']):
                    cut=copy.deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('situated_coactivation_analytic_only',{}).get('id')!=ref];self.assertNotIn('song',recruited(cut))
                cut=copy.deepcopy(a);cut['forms']['song']['origin']=['forged'];self.assertNotIn('song',recruited(cut))
                cut=copy.deepcopy(a);cut['forms']['song']['lifecycle']='DORMANT';self.assertNotIn('song',recruited(cut))
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        stage['act']='LATER';cold=ConstitutiveRuntime(db,semantic=svc)
        try:
            r=cold.step('a');self.assertEqual(r['attempt'],'SING' if formed else 'WAIT');self.assertEqual(r['status'],'PERFORMED');self.assertTrue(cold.verify()['valid'])
        finally:cold.close()
    def test_actual_earlier_third_form_can_be_recruited_again(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
