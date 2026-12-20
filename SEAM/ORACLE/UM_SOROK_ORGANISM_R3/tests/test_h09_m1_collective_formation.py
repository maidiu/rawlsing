"""Independent institutional reproduction can become an acquired personal activity."""
import tempfile,unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.institutional_reproduction import finite_hall_state
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.types import copy
import test_h08_m2_recurrent_institution as recurrent

class CollectiveFormation(unittest.TestCase):
    def arm(self,db,mode):
        stage={'phase':'first','offers':0,'selected':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary day.'}
            if task=='actor_attempt':
                if stage['phase']=='first' and p['actor']['id']=='teacher':
                    self.assertIn('SIGN_HALL_PETITION',{o['action'] for o in p['options']})
                    return {'task':task,'action':'SIGN_HALL_PETITION'}
                if stage['phase']=='renew' and p['actor']['id']=='teacher':
                    rows=[o for o in p['practical_options'] if o.get('project_id')=='renew_hall' and o['operation']=='SIGN_HALL_PETITION']
                    if rows:
                        self.assertEqual(len(rows),1);stage['selected'].append(rows[0]['option_id'])
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                offers=p.get('historically_possible_collective_formations',[])
                if p['actor']['id']!='teacher' or stage['phase']!='opening' or not offers:return {'task':task,'candidates':[]}
                self.assertEqual(len(offers),1);stage['offers']+=1
                o=offers[0];ex=p['experience']
                self.assertNotIn('policy_ref_analytic_only',o)
                if mode=='abstain':return {'task':task,'candidates':[]}
                c={'kind':'ADD_FORM','collective_opening_basis_ref':o['id'],
                   'form':{'id':'collective_investment','kind':'RELATIONAL_INVESTMENT','content':'I can contribute to making this place available for ordinary practice.',
                           'cues':['sign_hall_petition'],'enables':['SIGN_HALL_PETITION'],'scope':{'locations':['home']}},
                   'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[o['received_opening_cue_ref']],
                      'prior_episode_refs':[o['own_episode_ref']],'source_form_refs':[]},
                   'new_undertaking':{'id':'renew_hall','object':'continuing common cultural access','motive':'sustaining room for practice','means':['SIGN_HALL_PETITION']}}
                if mode=='forged':c['collective_opening_basis_ref']='forged'
                return {'task':task,'candidates':[c]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        rt=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            fixture=recurrent.RecurrentInstitution();fixture.setup_life(rt,duration=10)
            if mode=='injected':r=rt.step('teacher',requested_action='SIGN_HALL_PETITION')
            else:r=rt.step('teacher')
            self.assertEqual((r['attempt'],r['status']),('SIGN_HALL_PETITION','PERFORMED'))
            if mode=='absent':rt.step('teacher',requested_action='MOVE',object_ref='workshop')
            stage['phase']='opening';before=(rt.ledger.actors(),rt.ledger.world(),rt.verify()['events'])
            if mode=='forged':
                with self.assertRaisesRegex(InvalidDevelopment,'COLLECTIVE_FORMATION_UNQUALIFIED'):rt.step('boarder',requested_action='SIGN_HALL_PETITION')
                self.assertEqual(before,(rt.ledger.actors(),rt.ledger.world(),rt.verify()['events']));return
            self.assertEqual(rt.step('boarder',requested_action='SIGN_HALL_PETITION')['status'],'PERFORMED')
            w=rt.ledger.world()[1];first=copy(finite_hall_state(w)['active']);self.assertIsNotNone(first)
            formed=mode in ('formed','severed','changed_site','no_other')
            a=rt.snapshot('teacher');self.assertEqual('collective_investment' in a['forms'],formed)
            self.assertEqual(stage['offers'],int(mode not in ('absent','injected')))
            if formed:
                self.assertNotIn('collective_investment',{f['id'] for f in rt.situated('teacher')['recruited']})
                self.assertIn('collective_investment',rt.snapshot('teacher')['forms'])
            # The opportunity closes independently of the psyche, no fabricated eviction.
            rt.background(first['effective_until']+1-w['clock'],[])
            self.assertEqual(rt.ledger.world()[1]['sites']['hall']['access'],'controlled')
            if mode=='absent':rt.step('teacher',requested_action='MOVE',object_ref='home')
            if mode=='changed_site':rt.step('teacher',requested_action='MOVE',object_ref='workshop')
            rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
            a=rt.ledger.actor('teacher')[1];w=rt.ledger.world()[1]
            def recruited(actor):return {f['id'] for f in compose(materialize(actor,w),actor_access(actor,w)).recruited}
            if formed and mode!='changed_site':
                self.assertIn('collective_investment',recruited(a))
                for field in ('evidence_paths','participation_history','lived_genesis_episodes'):
                    broken=copy(a);broken[field]=[];self.assertNotIn('collective_investment',recruited(broken),field)
                # An old basis does not become a public right or another's assent.
                self.assertEqual(rt.ledger.world()[1]['sites']['hall']['access'],'controlled')
            if mode=='severed':return # projection negatives above; do not rewrite committed history
            stage['phase']='renew';r=rt.step('teacher')
            selected=formed and mode!='changed_site'
            self.assertEqual(r['attempt'],'SIGN_HALL_PETITION' if selected else 'WAIT')
            self.assertEqual(len(stage['selected']),int(selected))
            self.assertEqual(rt.ledger.world()[1]['sites']['hall']['access'],'controlled')
            if mode=='no_other':rt.step('other',requested_action='WAIT')
            else:self.assertEqual(rt.step('other',requested_action='SIGN_HALL_PETITION')['status'],'PERFORMED')
            opens=selected and mode!='no_other';self.assertEqual(rt.ledger.world()[1]['sites']['hall']['access'],'public' if opens else 'controlled')
            if opens:
                active=finite_hall_state(rt.ledger.world()[1])['active'];self.assertEqual(active['objective_signer_refs'],['other','teacher']);self.assertNotEqual(active['id'],first['id'])
                self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='hall')['status'],'PERFORMED')
                self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED')
                self.assertNotIn('collective_investment',rt.snapshot('nadia')['forms'])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_historical_collective_investment_reproduces_later_quorum(self):
        for mode in ('formed','abstain','no_other'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)
    def test_own_contribution_and_personal_reception_required(self):
        for mode in ('absent','injected','changed_site','severed','forged'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)

if __name__=='__main__':unittest.main()
