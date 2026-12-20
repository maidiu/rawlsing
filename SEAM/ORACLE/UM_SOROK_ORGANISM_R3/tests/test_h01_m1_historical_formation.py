"""H01-M1 actor-owned historical formation: sourcefree joined runtime contrasts."""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment, admit
from um_sorok_organism.constitution import compose, materialize, actor_access


class HistoricalFormation(unittest.TestCase):
    def arm(self, db, mode, *, absent=False):
        state = {'first': True}
        def policy(task, p):
            if task == 'expression':
                return {'task':task,'surface':'Ordinary life.'}
            if task == 'actor_attempt':
                if p['actor']['id'] != 'giver':
                    return {'task':task,'action':'WAIT'}
                rows = [q for q in p['practical_options'] if q.get('project_id') == 'morning'
                        and q['operation'] == 'CARE' and q['world_request']['addressed_party_ref'] == 'nadia']
                if rows:
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task == 'development':
                ex=p['experience']
                if (p['actor']['id']!='giver' or ex.get('own_action')!='CARE' or not state['first']):
                    return {'task':task,'candidates':[]}
                state['first']=False
                if mode=='none':return {'task':task,'candidates':[]}
                cues=[q['id'] for q in ex['perceived_cues'] if q['kind']=='performed_care' or q.get('source_actor')=='nadia']
                form={'id':'new_care','kind':'RELATIONAL_INVESTMENT',
                      'content':'The small pause while she settles has become a worthwhile part of the morning.',
                      'cues':['nadia'],'enables':['CARE'],'scope':{'counterpart':'nadia'},
                      'tendencies':[{'action':'CARE','polarity':'APPROACH'}]}
                basis={'experience_ref':ex['ref'],'cue_refs':cues,
                       'prior_episode_refs':[],'source_form_refs':[]}
                candidate={'kind':'ADD_FORM','form':form,'formation_basis':basis,'activity_refs':['morning']}
                if mode=='forged':basis['cue_refs']=['unreceived']
                if mode=='alien':form['tendencies']=[{'action':'REST','polarity':'WITHHOLD'}]
                if mode=='bare':candidate.pop('formation_basis');form['kind']='TENSION'
                return {'task':task,'candidates':[candidate]}
            raise ValueError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        rt=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            g=adult('giver','Giver')
            g['projects']=[{'id':'morning','object':'morning care','means':['CARE'],
                            'addressed_party_ref':'nadia','cue_terms':['opening_ritual'],
                            'contextual_only':True,'status':'active'}]
            n=newborn('nadia','Nadia');n['body']['comfort']=.2
            rt.ledger.initialize(blank_world(),[g,n])
            rt.cue(kind='ritual',tags=['opening_ritual'])
            before=rt.ledger.world(),rt.snapshot('giver'),rt.snapshot('nadia'),rt.verify()['events']
            if mode in ('forged','alien','bare'):
                with self.assertRaisesRegex(InvalidDevelopment,'H01_FORMATION_'):
                    rt.step('giver')
                self.assertEqual(before,(rt.ledger.world(),rt.snapshot('giver'),rt.snapshot('nadia'),rt.verify()['events']))
                self.assertTrue(rt.verify()['valid']);return
            self.assertEqual(rt.step('giver')['status'],'PERFORMED')
            if mode=='formed':
                f=rt.snapshot('giver')['forms']['new_care']
                self.assertEqual(f['historical_formation']['actor'],'giver')
                self.assertNotIn('new_care',rt.snapshot('nadia')['forms'])
            rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
            if absent:
                # Independent world change; do not rewrite the giver's psyche.
                rt.step('giver',requested_action='MOVE',object_ref='workshop')
            else:
                rt.step('nadia',requested_action='WAIT')
            view=rt.situated('giver')
            recruited={q['id'] for q in view['recruited']}
            self.assertEqual('new_care' in recruited,mode=='formed' and not absent)
            prior=rt.snapshot('nadia')['body']['comfort']
            outcome=rt.step('giver')
            self.assertEqual(outcome['attempt'],'CARE' if mode=='formed' and not absent else 'WAIT')
            self.assertEqual(rt.snapshot('nadia')['body']['comfort']>prior,mode=='formed' and not absent)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_joined_contrasts(self):
        for mode in ('formed','none','forged','alien','bare'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                self.arm(Path(d)/'life.db',mode)
        with tempfile.TemporaryDirectory() as d:
            self.arm(Path(d)/'life.db','formed',absent=True)

    def test_lifecycle_authority(self):
        a=adult('a','A');ex={'actor':'a','ref':'r','participated':True}
        for status in ({'active':True},'impossible'):
            with self.assertRaisesRegex(InvalidDevelopment,'INVALID_PROJECT_LIFECYCLE'):
                admit(a,ex,'event',[{'kind':'ADD_PROJECT','project':{'object':'work','means':['WAIT'],'status':status}}])
            self.assertEqual(a['projects'],[])
        admit(a,ex,'event',[{'kind':'ADD_PROJECT','project':{'id':'p','object':'work','means':['WAIT'],'status':'active'}}])
        old=deepcopy(a)
        with self.assertRaisesRegex(InvalidDevelopment,'INVALID_PROJECT_LIFECYCLE'):
            admit(a,ex,'event2',[{'kind':'REORGANIZE_PROJECT','project_id':'p','status':{'state':'ended'}}])
        self.assertEqual(a,old)

    def test_inhibited_only_if_reached(self):
        for variant in ('reached','uncued','dormant','ended','excluded','body'):
            with self.subTest(variant=variant):
                a=adult('a','A');w=blank_world();w['positions']['a']='home'
                base={'kind':'MEDIATOR','origin':['old'],'enables':[]}
                a['forms']={'veto':dict(base,id='veto',cues=['go']),
                            'source':dict(base,id='source',cues=['go'],enables=['SPEAK']),
                            'target':dict(base,id='target',cues=['go'])}
                f=a['forms']['source']
                if variant=='uncued':f['cues']=['not_here']
                if variant in ('dormant','ended'):f['lifecycle']=variant.upper()
                if variant=='excluded':f['scope']={'locations':['workshop']}
                if variant=='body':f['body_min']=1.
                a['links']=[{'source':'veto','target':'source','relation':'INHIBITS','origin':['old']}]
                a['relational_motifs']=[{'id':'m','source_forms':['source','target'],
                   'origin':['old'],'effects':[{'kind':'ACTION_CURRENT','action':'WAIT','polarity':'WITHHOLD'}]}]
                from um_sorok_organism.world import add_cue
                add_cue(w,'ordinary',['go'])
                s=compose(materialize(a,w),actor_access(a,w))
                self.assertNotIn('SPEAK',{x['action'] for x in s.candidate_actions})
                self.assertEqual('WAIT' in {x['action'] for x in s.candidate_actions},variant!='reached')

if __name__=='__main__':unittest.main()
