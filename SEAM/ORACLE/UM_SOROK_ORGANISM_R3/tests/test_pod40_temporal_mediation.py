"""POD40: a later actually enacted course can reconstitute an earlier mediation."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world


class TemporalMediation(unittest.TestCase):
    def arm(self,db,mode):
        stage={'new':True,'act':'WAIT','acquire':True,'reverse':False};offers=[]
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
                    'always_recruitable':True,'enables':['REST','SING'],'scope':{'locations':['home']}}} for fid in ('care','avoid')],
                    {'kind':'LINK_FORMS','source':'care','target':'avoid','relation':'INHIBITS'}]}
            rows=p.get('historically_possible_coactivation_motifs',[])
            if rows and stage['acquire']:
                stage['acquire']=False
                return {'task':task,'candidates':[{'kind':'ACQUIRE_RELATIONAL_MOTIF','coactivation_basis_ref':rows[0]['id'],
                    'motif':{'source_forms':['avoid','care'],'locations':['home'],'cue_terms':[],
                        'effects':[{'kind':'RELATION_MEDIATION','source':'avoid','target':'care','relation':'CONFLICTS_WITH','mediated_action':'REST','polarity':'WITHHOLD'}]}}]}
            revs=p.get('historically_possible_coactivation_revisions',[]);offers.extend(copy.deepcopy(revs))
            if not revs or mode=='abstain' or stage['act']=='LATER':return {'task':task,'candidates':[]}
            q=revs[0]
            return {'task':task,'candidates':[{'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':q['basis']['motif_ref'],
                'coactivation_revision_basis_ref':'invented' if mode=='forge' else q['basis_ref'],'new_relation':'CONFLICTS_WITH' if stage['reverse'] else 'SUPPORTS','new_polarity':'WITHHOLD' if stage['reverse'] else 'APPROACH'}]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            rt.ledger.initialize(blank_world(),[adult('a','A')]);rt.step('a');rt.step('a');rt.step('a');rt.step('a')
            self.assertEqual(offers,[]);old=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            stage['act']='SING'
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'COACTIVATION_REVISION_UNISSUED'):rt.step('a')
                self.assertEqual(rt.ledger.actor('a')[1],old);self.assertEqual(rt.ledger.world()[1],w);return
            r=rt.step('a');self.assertEqual(r['status'],'PERFORMED');self.assertTrue(offers)
            a=rt.ledger.actor('a')[1];w=rt.ledger.world()[1];m=a['relational_motifs'][0];formed=mode=='admit'
            self.assertEqual(m['effects'][0]['polarity'],'APPROACH' if formed else 'WITHHOLD')
            self.assertEqual(m['coactivation_origin'],old['relational_motifs'][0]['coactivation_origin']);self.assertEqual(a['forms'],old['forms']);self.assertEqual(a['links'],old['links'])
            def rest(actor):return any(o['action']=='REST' for o in compose(materialize(actor,w),actor_access(actor,w)).candidate_actions)
            self.assertEqual(rest(a),formed)
            if formed:
                b=m['coactivation_effect_revisions'][0]['basis'];self.assertEqual(b['actual_different_performed_operation'],'SING')
                for field,key in [('evidence_paths','receipt_ref'),('lived_genesis_episodes','episode_ref'),('participation_history',None)]:
                    cut=copy.deepcopy(a)
                    if field=='evidence_paths':cut[field]=[p for p in cut[field] if p.get('situated_coactivation_analytic_only',{}).get('id')!=b[key]]
                    elif key:cut[field]=[p for p in cut[field] if p.get('id')!=b[key]]
                    else:cut[field]=[p for p in cut[field] if p.get('event_ref')!=b['event_ref']]
                    self.assertFalse(rest(cut));self.assertEqual(cut['relational_motifs'],a['relational_motifs'])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        stage['act']='LATER';cold=ConstitutiveRuntime(db,semantic=svc)
        try:
            r=cold.step('a');self.assertEqual(r['attempt'],'REST' if formed else 'WAIT');self.assertEqual(r['status'],'PERFORMED');self.assertTrue(cold.verify()['valid'])
            if formed:
                # Second later own course transforms the same motif again;
                # loss of its evidence must restore the first revision, not base.
                stage.update(act='SING',reverse=True);r=cold.step('a');self.assertEqual(r['status'],'PERFORMED')
                aa=cold.ledger.actor('a')[1];ww=cold.ledger.world()[1];mm=aa['relational_motifs'][0];self.assertEqual(len(mm['coactivation_effect_revisions']),2)
                self.assertEqual(mm['effects'][0]['polarity'],'WITHHOLD')
                b=mm['coactivation_effect_revisions'][1]['basis'];cut=copy.deepcopy(aa)
                cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('situated_coactivation_analytic_only',{}).get('id')!=b['receipt_ref']]
                self.assertTrue(any(o['action']=='REST' for o in compose(materialize(cut,ww),actor_access(cut,ww)).candidate_actions))
                self.assertEqual(cut['relational_motifs'],aa['relational_motifs']);self.assertTrue(cold.verify()['valid'])
        finally:cold.close()
    def test_reconstitution_keeps_old_valid_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
