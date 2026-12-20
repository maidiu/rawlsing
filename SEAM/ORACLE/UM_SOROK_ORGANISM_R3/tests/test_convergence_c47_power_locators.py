"""H52 contextual retrieval: real writers on controlled receipt histories."""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.constitution import materialize,actor_access
from um_sorok_organism.psychic_genesis import conserve_lived_episode
from um_sorok_organism.practical_powers import (retain_exercised_power,LOCATORS,
    relevant_witness_indices,situated_exercised_repertoire)
from um_sorok_organism.runtime import ConstitutiveRuntime

def lived(a,n,operation,site,partner=None,status='PERFORMED'):
    event=f'controlled-event:{n}';ref=f'controlled-exp:{n}';cue=f'controlled-sign:{n}'
    exp={'actor':a['id'],'ref':ref,'clock':n,'location':site,'own_action':operation,
         'status':status,'participated':True,'reciprocated_partner':partner,
         'felt_enactment':{'attempted_operation':operation,'objective_result_not_inferred':True},
         'perceived_cues':[{'id':cue,'kind':'controlled_received','tags':['exercise']}]}
    a['evidence_paths'].append({'event':event,'experience_ref':ref,'received_cue_refs':[cue]})
    witness=conserve_lived_episode(a,exp,event,a['body'],a['body'])
    if witness is None:raise RuntimeError('fixture lacks lived episode')
    retain_exercised_power(a,exp,event,site)
    return event

class PowerLocators(unittest.TestCase):
    def test_old_site_receipt_and_current_constraints(self):
        a=adult('a','A');w=blank_world();w['positions']['a']='workshop';w['clock']=600
        old=lived(a,1,'REPAIR','workshop')
        joint=lived(a,2,'SING','workshop','b')
        for n in range(3,518):lived(a,n,'WORK','home')
        c=materialize(a,w);access=actor_access(a,w)
        ix=relevant_witness_indices(c,access,set())
        self.assertIn(0,ix);self.assertIn(1,ix);self.assertLessEqual(len(ix),514)
        def offered(c,access):return {q['action']:q for q in situated_exercised_repertoire(c,access)['offered']}
        z=offered(c,access);self.assertIn(old,z['REPAIR']['source_event_refs'])
        self.assertIn(joint,z['PRACTICE']['source_event_refs'])
        self.assertNotIn('SING',z)
        present=replace(access,cues=access.cues+[{'kind':'coactor_present','source_actor':'b'}])
        self.assertIn(joint,offered(c,present)['SING']['source_event_refs'])
        for carrier in ('evidence_paths','lived_genesis_episodes'):
            cut=deepcopy(c);getattr(cut,carrier)[0].clear()
            self.assertNotIn('REPAIR',offered(cut,access))
        forged=deepcopy(c);forged.power_exercises[0]['encounter_location']='home'
        self.assertNotIn('REPAIR',offered(forged,access))
        denied=deepcopy(c);denied.body['motor']=0
        self.assertNotIn('REPAIR',offered(denied,access))
        self.assertNotIn('REPAIR',offered(c,replace(access,location='hall')))
        # Legacy locator absence does not silently rescan on reads.
        del a[LOCATORS];legacy=materialize(a,w)
        self.assertNotIn('REPAIR',offered(legacy,access))
        lived(a,518,'WORK','home')
        self.assertIn(old,offered(materialize(a,w),access)['REPAIR']['source_event_refs'])

    def test_native_writer_and_cold_reopen(self):
        with tempfile.TemporaryDirectory() as td:
            db=str(Path(td)/'life');r=ConstitutiveRuntime(db)
            try:
                r.ledger.initialize(blank_world(),[adult('a','A')])
                result=r.step('a',requested_action='SING')
                self.assertEqual(result['status'],'PERFORMED')
                self.assertTrue(r.verify()['valid'])
                a=r.ledger.actor('a')[1];self.assertEqual(a[LOCATORS]['indexed_count'],len(a['power_exercises']))
                self.assertTrue(a[LOCATORS]['sites'])
                index=deepcopy(a[LOCATORS]);r.close();r=ConstitutiveRuntime(db)
                self.assertEqual(r.ledger.actor('a')[1][LOCATORS],index)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

if __name__=='__main__':unittest.main()
