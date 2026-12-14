"""Original R29 native life, re-run with successor mediated-receipt reader.
Original adverse expectation is frozen at 1bfeb1463619f37a1f1d3e763cb74d5ba51998bc.
"""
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
        packets=[];counts=[];mediation=[]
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
                for i in range(14):
                    q=r.step('a');self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
                    a=r.ledger.actor('a')[1];w=r.ledger.world()[1];p=a['evidence_paths'][-1]
                    rr=situated_recurrence_context(a,packets[-1],p['event'])
                    counts.append([x['sampled_prior_support_count'] for x in rr])
                self.assertEqual(len(a['forms']),2);self.assertEqual(len(a['relational_motifs']),int(bool(polarity)))
                s=compose(materialize(a,w),actor_access(a,w));currents=s.currents
                direct={(x['form_ref'],x['polarity']) for x in currents if x['kind']=='ACQUIRED_ACTION_CURRENT'}
                self.assertEqual(direct,{('f1','APPROACH'),('f2','WITHHOLD')})
                mediation=[x['polarity'] for x in currents if x['kind']=='RELATIONALLY_MEDIATED_ACTION_CURRENT']
                self.assertEqual(mediation,[polarity] if polarity else [])
                self.assertEqual(counts[11:],[[9],[10],[10]] if polarity else [[9],[10],[11]])
                self.assertTrue(r.verify()['valid'])
                print(polarity or 'NULL', 'support',counts[11:],'mediation',mediation)
                return w,a['body']
            finally:r.close()
    def test_repetition_and_optional_opposed_interconstitution(self):
        a=self.arm(None);b=self.arm('APPROACH');c=self.arm('WITHHOLD')
        self.assertEqual(a,b);self.assertEqual(b,c)

if __name__=='__main__':unittest.main()
