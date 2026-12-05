"""B19: actual third-party receipt -> actor's provisional model -> formed conduct."""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.types import adult,newborn,blank_world,copy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.development import InvalidDevelopment


class TriadicHistoricalFormation(unittest.TestCase):
    def arm(self,path,mode='formed',absent=False):
        state={'offers':0,'formation':False}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                name=p['actor']['id']; pid={'observer':'observer_care','giver':'giver_care'}.get(name)
                if name=='observer' and state['formation'] and mode=='new_course':pid='new_care'
                if name=='observer' and any(o.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION' and o['action']=='CARE' for o in p['options']):
                    return {'task':task,'action':'WAIT'}
                rows=[r for r in p['practical_options'] if r.get('project_id')==pid and
                      r.get('operation')=='CARE' and r['world_request'].get('addressed_party_ref')=='nadia']
                return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']!='observer' or state['formation']:
                    return {'task':task,'candidates':[]}
                offers=[o for o in p.get('historically_possible_witnessed_third_party_relations',[]) if o['source_actor_ref']=='giver' and o['target_actor_ref']=='nadia']
                if not offers:return {'task':task,'candidates':[]}
                state['offers']+=1;state['formation']=True
                o=offers[0];ex=p['experience']
                if mode=='none':return {'task':task,'candidates':[]}
                model={'kind':'CHANGE_OTHER_MODEL','other_ref':'giver','about_relation_with_ref':'nadia',
                       'witnessed_cue_ref':o['witnessed_cue_ref'],'hypothesis':'Her morning care seems to open a possibility I could share.',
                       'operative_model_ref':o['operative_model_ref']}
                if mode=='model_only':return {'task':task,'candidates':[model]}
                priors=[e['id'] for e in p['recent_personally_lived_genesis_witnesses_analyst_only'] if e['actor_felt_attempt']=='CARE']
                cues=[c['id'] for c in ex['perceived_cues'] if c['id']==o['witnessed_cue_ref'] or c.get('source_actor') in ('giver','nadia')]
                form={'id':'triadic','kind':'RELATIONAL_INVESTMENT','content':'The care we can offer here matters when both are here.',
                      'cues':['giver'],'enables':['CARE'],'scope':{'counterpart':'nadia','locations':['home']},
                      'tendencies':[{'action':'CARE','polarity':'APPROACH'}]}
                candidate={'kind':'ADD_FORM','form':form,'witnessed_relation_model_ref':o['operative_model_ref'],
                           'formation_basis':{'experience_ref':ex['ref'],'cue_refs':cues,'prior_episode_refs':priors,'source_form_refs':[]},
                           'activity_refs':['observer_care']}
                if mode=='new_course':
                    candidate['activity_refs']=[]
                    candidate['new_undertaking']={'id':'new_care','object':'sharing care','motive':'Making room for the other caregiver','means':['CARE'],'addressed_party_ref':'nadia'}
                if mode in ('withhold','contradictory'):
                    second=copy(candidate);second['form'].update(id='reservation' if mode=='contradictory' else 'triadic',kind='TENSION',content='I feel reluctant to repeat the arrangement.',enables=[],tendencies=[{'action':'CARE','polarity':'WITHHOLD'}])
                    return {'task':task,'candidates':[model,candidate,second] if mode=='contradictory' else [model,second]}
                if mode=='forged':candidate['witnessed_relation_model_ref']='forged'
                if mode=='wrong_pair':model['about_relation_with_ref']='alien'
                if mode=='no_prior':candidate['formation_basis']['prior_episode_refs']=[]
                if mode=='unreceived':candidate['formation_basis']['cue_refs']=['invented']
                return {'task':task,'candidates':[model,candidate]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            o=adult('observer','Observer');g=adult('giver','Giver');n=newborn('nadia','Nadia');n['body']['comfort']=.1
            for a,cue in [(o,'observer_ritual'),(g,'giver_ritual')]:
                a['projects']=[{'id':a['id']+'_care','object':'care','means':['CARE'],
                                'addressed_party_ref':'nadia','cue_terms':[cue],'contextual_only':True,'status':'active'}]
            w=blank_world();rt.ledger.initialize(w,[o,g,n])
            rt.cue(kind='ritual',tags=['observer_ritual']);first=rt.step('observer')
            self.assertEqual((first['attempt'],first['status']),('CARE','PERFORMED'))
            # A separate actual caregiver's performance supplies a passive third-party sign.
            if mode=='inaccessible':rt.step('observer',requested_action='MOVE',object_ref='workshop')
            rt.cue(kind='ritual',tags=['giver_ritual'])
            before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
            if mode in ('forged','wrong_pair','no_prior','unreceived'):
                with self.assertRaises(InvalidDevelopment):rt.step('giver')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                return
            second=rt.step('giver');self.assertEqual((second['attempt'],second['status']),('CARE','PERFORMED'))
            self.assertEqual(state['offers'],0 if mode=='inaccessible' else 1)
            obs=rt.snapshot('observer')
            formed=mode in ('formed','new_course','withhold','contradictory')
            performs=mode in ('formed','new_course') and not absent
            self.assertEqual('triadic' in obs['forms'],formed)
            self.assertEqual(bool(obs['other_models'].get('giver')),formed or mode=='model_only')
            if mode=='inaccessible':return
            if absent:rt.step('giver',requested_action='MOVE',object_ref='workshop')
            else:rt.step('nadia',requested_action='WAIT')
            rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            if formed and not absent:
                actor=rt.ledger.actor('observer')[1];world=rt.ledger.world()[1]
                def recruited(a):return {f['id'] for f in compose(materialize(a,world),actor_access(a,world)).recruited}
                self.assertIn('triadic',recruited(actor))
                for sever in ('other_models','evidence_paths','participation_history','lived_genesis_episodes'):
                    a=copy(actor);a[sever]={} if sever=='other_models' else []
                    self.assertNotIn('triadic',recruited(a),sever)
                altered=copy(actor);altered['other_models']['giver'][0]['hypothesis']='An altered hypothesis'
                self.assertNotIn('triadic',recruited(altered))
                if mode=='withhold':self.assertNotIn('CARE',[x['action'] for x in rt.situated('observer')['candidate_actions']])
                if mode=='contradictory':self.assertTrue(any(x.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION' for x in rt.situated('observer')['candidate_actions'] if x['action']=='CARE'))
                self.assertNotIn('triadic',rt.snapshot('giver')['forms'])
                self.assertNotIn('triadic',rt.snapshot('nadia')['forms'])
            prior=rt.snapshot('nadia')['body']['comfort'];result=rt.step('observer')
            self.assertEqual(result['attempt'],'CARE' if performs else 'WAIT')
            self.assertEqual(rt.snapshot('nadia')['body']['comfort']>prior,performs)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_triadic_conduct_and_nonformation(self):
        for mode in ('formed','model_only','none','inaccessible'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)
        with tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',absent=True)

    def test_new_undertaking_and_opposed_interpretations(self):
        for mode in ('new_course','withhold','contradictory'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)

    def test_source_severance_and_forgery(self):
        for mode in ('forged','wrong_pair','no_prior','unreceived'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)

if __name__=='__main__':unittest.main()
