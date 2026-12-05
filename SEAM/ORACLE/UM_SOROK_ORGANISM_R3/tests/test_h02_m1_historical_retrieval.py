"""B29 exact native owner helper contrast; no simulated runtime execution claim."""
import unittest
from types import SimpleNamespace
from um_sorok_organism.distributed_power import record_actor_participation, conditional_assistance_options
from um_sorok_organism.joint_practice_genesis import possible_joint_practice, admit_joint_practice
from um_sorok_organism.types import copy


class HistoricalRetrieval(unittest.TestCase):
    def test_admitted_practice_survives_unrelated_tail_without_inventing_assent(self):
        a={'id':'a'}
        def record(clock,op,status,partner=None):
            e={'actor':'a','ref':f'x{clock}','clock':clock,'location':'home','participated':True,
               'felt_enactment':{'attempted_operation':op},'status':status,
               'reciprocated_partner':partner,'perceived_cues':[{'id':f'c{clock}'}] if partner else []}
            record_actor_participation(a,e,{},f'e{clock}')
            return e
        record(1,'SIGNAL','PARTIAL')
        ex=record(2,'SIGNAL','PERFORMED','b')
        proposal=possible_joint_practice(a,ex,'e2')[0]
        admit_joint_practice(a,ex,'e2',proposal)
        def options(actor, present=True):
            c=SimpleNamespace(actor='a',clock=300,participation_history=actor['participation_history'],
                              joint_practices=actor.get('joint_practices',[]))
            access=SimpleNamespace(actor='a',world_clock=300,cues=[{'kind':'coactor_present','source_actor':'b'}] if present else [])
            return conditional_assistance_options(c,access,{'action':'SIGNAL'})
        before=options(a)[0]
        for i in range(3,260):record(i,'WAIT','PERFORMED')
        after=options(a)[0]
        self.assertEqual(before,after)
        self.assertEqual(after['acquired_joint_practice_ref'],proposal['practice_ref'])
        self.assertEqual(after['partner_consent'],'MUST_BE_INDEPENDENTLY_AUTHORED')
        self.assertEqual(after['participation_source_event_refs'],['e2'])
        self.assertEqual(options(a,False),[])
        for i in (0,1):
            severed=copy(a);severed['participation_history'].pop(i)
            self.assertEqual(options(severed),[])
        duplicate=copy(a);duplicate['participation_history'].append(duplicate['participation_history'][0])
        self.assertEqual(options(duplicate),[])
        stale=copy(a);stale['joint_practices'][0]['origin_event_refs'][0]='invented'
        self.assertEqual(options(stale),[])
        record(260,'SIGNAL','PERFORMED','b')
        self.assertEqual(options(a)[0]['acquired_joint_practice_ref'],proposal['practice_ref'])
        no_old=copy(a);no_old['participation_history'].pop(0)
        self.assertIsNone(options(no_old)[0]['acquired_joint_practice_ref'])


if __name__=='__main__':unittest.main()
