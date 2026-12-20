"""H06: lived contrast may reconstitute (not erase) a standing relation.
Actual world events, cold continuation, no inferred consent or compulsory valence.
"""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.types import adult,newborn,blank_world,copy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.development import InvalidDevelopment

class HistoricalRelationalRevaluation(unittest.TestCase):
    def arm(self,path,mode):
        state={'stage':0,'offers':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Another ordinary moment.'}
            if task=='actor_attempt':
                pid={'observer':'observer_care','giver':'giver_care'}.get(p['actor']['id'])
                rows=[r for r in p['practical_options'] if r.get('project_id')==pid and r.get('operation')=='CARE' and r['world_request'].get('addressed_party_ref')=='nadia']
                if any(x.get('action')=='CARE' and x.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION' for x in p['options']):rows=[]
                return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']!='observer':return {'task':task,'candidates':[]}
                offers=[o for o in p.get('historically_possible_witnessed_third_party_relations',[]) if o['source_actor_ref']=='giver' and o['target_actor_ref']=='nadia']
                if not offers:return {'task':task,'candidates':[]}
                o=offers[0];stage=state['stage'];ex=p['experience'];state['offers'].append(copy(o));ref=o['operative_model_ref']
                if stage==0 and o['witnessed_act']!='CARE' or stage==1 and o['witnessed_act']!='IMPOSE' or stage==2 and o['witnessed_act']!='CARE' or stage>=3:
                    return {'task':task,'candidates':[]}
                state['stage']+=1
                model={'kind':'CHANGE_OTHER_MODEL','other_ref':'giver','about_relation_with_ref':'nadia','witnessed_cue_ref':o['witnessed_cue_ref'],'operative_model_ref':ref,'hypothesis':['Their care may make room for me too.','His act now feels quite different.','His new care may make participation possible again.'][stage]}
                if stage==1 and mode=='model_only':return {'task':task,'candidates':[model]}
                if stage==1 and mode=='abstain':return {'task':task,'candidates':[]}
                fid=['investment','reservation','renewed_investment'][stage]
                prior=['investment','reservation'][stage-1] if stage else None
                withhold=stage==1 and mode!='sustain'
                form={'id':fid,'kind':'TENSION' if withhold else 'RELATIONAL_INVESTMENT','content':['Care is a worthwhile shared possibility.','I am reluctant to continue this arrangement.' if withhold else 'I want to sustain care despite this disagreement.','I can make room for care again.'][stage],
                      'cues':['giver'],'enables':[] if withhold else ['CARE'],'scope':{'counterpart':'nadia','locations':['home']},'tendencies':[{'action':'CARE','polarity':'WITHHOLD' if withhold else 'APPROACH'}]}
                candidate={'kind':'DIFFERENTIATE' if stage else 'ADD_FORM','form':form,'witnessed_relation_model_ref':ref,
                    'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[c['id'] for c in ex['perceived_cues'] if c['id']==o['witnessed_cue_ref'] or c.get('source_actor') in ('giver','nadia')],
                    'prior_episode_refs':[e['id'] for e in p['recent_personally_lived_genesis_witnesses_analyst_only'] if e['actor_felt_attempt']=='CARE'], 'source_form_refs':[prior] if stage else []},'activity_refs':['observer_care']}
                if stage:
                    revision=[r for r in o['qualified_later_revaluations'] if r['predecessor_form_ref']==prior]
                    if len(revision)!=1:raise AssertionError(('missing actual contrasting offer',prior,o))
                    candidate['relational_revaluation']={'ref':revision[0]['id'],'relation':'COMPETES' if mode=='compete' else 'INHIBITS'}
                    if mode=='forged':candidate['relational_revaluation']['ref']='invented'
                    if mode=='wrong_source':candidate['formation_basis']['source_form_refs']=[]
                return {'task':task,'candidates':[model,candidate]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            o=adult('observer','Observer');g=adult('giver','Giver');n=newborn('nadia','Nadia');n['body']['comfort']=.1
            for a,cue in [(o,'observer_ritual'),(g,'giver_ritual')]:
                a['projects']=[{'id':a['id']+'_care','object':'care','means':['CARE'],'addressed_party_ref':'nadia','cue_terms':[cue],'contextual_only':True,'status':'active'}]
            w=blank_world();rt.ledger.initialize(w,[o,g,n])
            rt.cue(kind='ritual',tags=['observer_ritual']);self.assertEqual(rt.step('observer')['status'],'PERFORMED')
            rt.cue(kind='ritual',tags=['giver_ritual']);self.assertEqual(rt.step('giver')['status'],'PERFORMED')
            original=copy(rt.snapshot('observer')['forms']['investment']);self.assertEqual(state['stage'],1)
            rt.step('nadia',requested_action='WAIT');rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            self.assertIn('investment',{f['id'] for f in rt.situated('observer')['recruited']})
            if mode=='absent_return':
                rt.step('giver',requested_action='MOVE',object_ref='workshop')
                rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                self.assertEqual(rt.snapshot('observer')['forms']['investment'],original)
                self.assertNotIn('investment',{f['id'] for f in rt.situated('observer')['recruited']})
                self.assertEqual(rt.step('observer')['attempt'],'WAIT')
                rt.step('giver',requested_action='MOVE',object_ref='home')
                self.assertIn('investment',{f['id'] for f in rt.situated('observer')['recruited']})
                return
            if mode=='unseen':rt.step('observer',requested_action='MOVE',object_ref='workshop')
            before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
            if mode in ('forged','wrong_source'):
                with self.assertRaises(InvalidDevelopment):rt.step('giver',requested_action='IMPOSE',target='nadia')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
            imposed=rt.step('giver',requested_action='IMPOSE',target='nadia');self.assertEqual((imposed['attempt'],imposed['status']),('IMPOSE','PERFORMED'))
            if mode=='unseen':
                self.assertEqual(state['stage'],1);rt.step('observer',requested_action='MOVE',object_ref='home')
            rt.step('nadia',requested_action='WAIT');rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            snapshot=rt.snapshot('observer');self.assertEqual(snapshot['forms']['investment'],original)
            self.assertEqual('reservation' in snapshot['forms'],mode in ('revalue','sustain','compete','restore'))
            actor=rt.ledger.actor('observer')[1];world=rt.ledger.world()[1]
            def recruited(a):return {f['id'] for f in compose(materialize(a,world),actor_access(a,world)).recruited}
            held=mode in ('revalue','restore');self.assertEqual('investment' in recruited(actor),not held and mode!='sustain')
            if held:
                self.assertIn('reservation',recruited(actor))
                # Later source severance releases the earlier form, not all care.
                sever=copy(actor);sever['other_models']['giver']=[m for m in sever['other_models']['giver'] if m.get('operative_witness',{}).get('witnessed_kind')!='performed_impose']
                self.assertIn('investment',recruited(sever));self.assertNotIn('reservation',recruited(sever))
                # Severing the older source cannot leave its differentiation standing on air.
                sever=copy(actor);sever['other_models']['giver']=[m for m in sever['other_models']['giver'] if m.get('operative_witness',{}).get('witnessed_kind')!='performed_care']
                self.assertFalse({'investment','reservation'} & recruited(sever))
            prior=rt.snapshot('nadia')['body']['comfort'];result=rt.step('observer')
            expected='WAIT' if held or mode=='compete' else 'CARE'
            self.assertEqual(result['attempt'],expected);self.assertEqual(rt.snapshot('nadia')['body']['comfort']>prior,expected=='CARE')
            if mode=='restore':
                rt.cue(kind='ritual',tags=['giver_ritual']);self.assertEqual(rt.step('giver')['status'],'PERFORMED')
                rt.step('nadia',requested_action='WAIT');rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                self.assertEqual(set(rt.snapshot('observer')['forms']) & {'investment','reservation','renewed_investment'},{'investment','reservation','renewed_investment'})
                rec={f['id'] for f in rt.situated('observer')['recruited']};self.assertIn('renewed_investment',rec);self.assertNotIn('reservation',rec)
                self.assertEqual(rt.step('observer')['attempt'],'CARE')
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_revaluation_and_restoration_through_actual_life(self):
        for mode in ('revalue','restore','sustain','compete'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)
    def test_optional_and_access_qualified(self):
        for mode in ('abstain','model_only','unseen','absent_return'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)
    def test_unissued_and_severed_predecessor_atomic(self):
        for mode in ('forged','wrong_source'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)

if __name__=='__main__':unittest.main()
