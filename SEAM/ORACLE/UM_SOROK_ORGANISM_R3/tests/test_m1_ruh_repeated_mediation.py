"""M1 RŪḤ: successor contrast to C R29 at 1bfeb146, preserving its adverse."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.slow_recurrence import situated_recurrence_context

class RepeatedConfiguration(unittest.TestCase):
    def arm(self,polarity):
        packets=[];counts=[];mediation=[];history=[]
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary interval.'}
            if task=='actor_attempt':return {'task':task,'action':'REST'}
            e=p['experience'];t=e['clock'];packets.append(e)
            rows=p.get('historical_psychodynamic_context',{}).get('qualified_local_recurrence_hypotheses',[])
            cs=[]
            if t<=2:
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_rest' and c['source_actor']=='a')
                cs=[{'kind':'ADD_FORM','form':{'id':'f'+str(t),'kind':'TENSION',
                    'content':'Quiet is mine' if t==1 else 'Quiet is an obligation',
                    'cues':['performed_rest'],'enables':['REST'],'strength':.05,'scope':{'locations':['home']},
                    'tendencies':[{'action':'REST','polarity':'APPROACH' if t==1 else 'WITHHOLD'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                    'prior_episode_refs':[],'source_form_refs':[]}}]
            if t==12:
                self.assertEqual(len(rows),1);self.assertEqual(rows[0]['sampled_prior_support_count'],9)
                self.assertTrue(rows[0]['current_matches'])
                if polarity:
                    q=p['historically_possible_coactivation_motifs'][0]
                    cs=[{'kind':'ACQUIRE_RELATIONAL_MOTIF','coactivation_basis_ref':q['id'],
                        'motif':{'source_forms':['f1','f2'],'locations':['home'],'cue_terms':[],
                        'effects':[{'kind':'RELATION_MEDIATION','source':'f1','target':'f2',
                        'relation':'SUPPORTS' if polarity=='APPROACH' else 'CONFLICTS_WITH',
                        'mediated_action':'REST','polarity':polarity}]}}]
            return {'task':task,'candidates':cs}
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                a=adult('a','A');a['body'].update(rest=.99,nutrition=.99,comfort=.99)
                r.ledger.initialize(blank_world(),[a])
                for i in range(25):
                    q=r.step('a');self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
                    a=r.ledger.actor('a')[1];w=r.ledger.world()[1];p=a['evidence_paths'][-1]
                    rr=situated_recurrence_context(a,packets[-1],p['event'])
                    counts.append([x['sampled_prior_support_count'] for x in rr])
                    history.append(deepcopy(rr))
                self.assertEqual(len(a['forms']),2);self.assertEqual(len(a['relational_motifs']),int(bool(polarity)))
                s=compose(materialize(a,w),actor_access(a,w));currents=s.currents
                direct={(x['form_ref'],x['polarity']) for x in currents if x['kind']=='ACQUIRED_ACTION_CURRENT'}
                self.assertEqual(direct,{('f1','APPROACH'),('f2','WITHHOLD')})
                mediation=[x['polarity'] for x in currents if x['kind']=='RELATIONALLY_MEDIATED_ACTION_CURRENT']
                self.assertEqual(mediation,[polarity] if polarity else [])
                self.assertEqual(counts[11:14],[[9],[9],[9]] if polarity else [[9],[10],[11]])
                if polarity:
                    self.assertFalse(history[12][0]['current_matches'])
                    current=history[12][0]['current_receipt']
                    mediated=[q for source in current['sources'] for q in source['configuration']
                              if q.get('situated_role')=='MEDIATED']
                    self.assertEqual(len(mediated),1)
                    self.assertEqual(mediated[0]['effect']['polarity'],polarity)
                    self.assertIsNone(mediated[0]['motif_effect_revision_ref'])
                    recurrent=[q for q in history[-1] if q['current_matches']]
                    self.assertEqual(len(recurrent),1)
                    self.assertGreaterEqual(recurrent[0]['sampled_prior_support_count'],3)
                    # Cut only the acquired relation; leave actual operations
                    # and directly acquired forms in place. No false collapse
                    # of a formerly mediated receipt into a direct recurrence.
                    cut=deepcopy(a);cut['relational_motifs']=[]
                    self.assertEqual(situated_recurrence_context(cut,packets[-1],p['event']),[])
                    # Same refs, receipts and operations, different acquired
                    # semantic content is not the same historical power.
                    from um_sorok_organism.relational_metabolism import project_coactivation_motif
                    cut=deepcopy(a);cut['forms']['f1']['content']='A different acquired meaning'
                    self.assertEqual(cut['forms']['f1']['historical_formation'],a['forms']['f1']['historical_formation'])
                    self.assertIsNone(project_coactivation_motif(cut,cut['relational_motifs'][0]))
                    self.assertEqual(situated_recurrence_context(cut,packets[-1],p['event']),[])
                    # The native owner permits contextual scope changes; do
                    # not confuse later availability with historical identity.
                    cut=deepcopy(a);cut['forms']['f1']['scope']={'locations':['elsewhere']}
                    self.assertIsNotNone(project_coactivation_motif(cut,cut['relational_motifs'][0]))
                    self.assertEqual(situated_recurrence_context(cut,packets[-1],p['event']),history[-1])
                    cut=deepcopy(a);path=cut['evidence_paths'][-1]
                    receipt=path['situated_coactivation_analytic_only']
                    receipt['operative_mediations'][0]['polarity']='WITHHOLD' if polarity=='APPROACH' else 'APPROACH'
                    from um_sorok_organism.types import stable_id
                    receipt['id']=stable_id('situated_coactivation',{k:v for k,v in receipt.items() if k!='id'})
                    self.assertEqual(situated_recurrence_context(cut,packets[-1],p['event']),[])
                else:self.assertTrue(history[-1][0]['current_matches'])
                self.assertTrue(r.verify()['valid'])
                print(polarity or 'NULL', 'support',counts[11:],'mediation',mediation)
                return w,a['body'],history[-1]
            finally:r.close()
    def test_repetition_and_optional_opposed_interconstitution(self):
        a=self.arm(None);b=self.arm('APPROACH');c=self.arm('WITHHOLD')
        self.assertEqual(a[:2],b[:2]);self.assertEqual(b[:2],c[:2])
        self.assertNotEqual(b[2],c[2])

if __name__=='__main__':unittest.main()
