"""Controlled qualified historical form and recurrence ports, not native life."""
from copy import deepcopy
from unittest.mock import patch
import unittest
from um_sorok_organism import slow_recurrence as sr


def form(fid,clock,kind='recurrent',site='home'):
    b={'id':'basis-'+fid,'location':site,'clock':clock,'event_ref':'event-'+fid,
       'experience_ref':'ex-'+fid,'current_episode_ref':'ep-'+fid}
    if kind=='recurrent':
        b['recurrence_hypothesis_digest']=sr.digest({'recurring_configuration':['quiet','care']})
        key='recurrent_configuration_basis'
    else:
        b.update(source_event_ref='earlier-exercise',source_episode_ref='earlier-ep',
                 mediator_ref='older-symbol',target_ref='older-power',receiving_operation='EAT',
                 source_use={'id':'earlier-use'},mediator_meaning='mutual provision',target_meaning='quiet')
        key='symbolic_participation_basis'
    f={'id':fid,'actor':'a','origin':[b['event_ref']],'kind':'TENSION','content':'new meaning '+fid,
       'cues':['eat'],'enables':['EAT'],'historical_formation':{'event':b['event_ref'],
       'experience_ref':b['experience_ref'],key:b}}
    ep={'actor':'a','event_ref':b['event_ref'],'experience_ref':b['experience_ref'],
        'id':b['current_episode_ref'],'clock':clock,'location':site,'actor_felt_attempt':'EAT'}
    return f,ep


class RecursiveSymbolicTargets(unittest.TestCase):
    def setUp(self):
        p=patch.object(sr,'_recurrence_at_receipt',return_value=[{'recurring_configuration':['quiet','care']}])
        p.start();self.addCleanup(p.stop)

    def read(self,f,ep,site='home',clock=20,standing=True):
        a={'id':'a','lived_genesis_episodes':[ep]}
        return sr._symbolic_recognition_target_row(a,f['id'],f,site,clock,lambda q:standing)

    def test_original_recurrence_shape_preserved(self):
        f,ep=form('r',4);q=self.read(f,ep)
        self.assertEqual(set(q),{'form_ref','form_meaning_digest','personal_meaning','formation_digest',
            'origin_episode_ref','origin_event_ref','origin_clock','recurrent_configuration','recurrence_hypothesis_digest'})
        self.assertEqual(q['recurrent_configuration'],['quiet','care'])

    def test_further_formation_retains_actual_participation_ancestry(self):
        f,ep=form('p',9,'participation');before=deepcopy((f,ep));q=self.read(f,ep)
        self.assertEqual(q['source_kind'],'ACTUALLY_FORMED_SYMBOLIC_PARTICIPATION')
        self.assertEqual(q['prior_symbolic_participation']['source_use_ref'],'earlier-use')
        self.assertEqual(q['prior_symbolic_participation']['mediator_meaning'],'mutual provision')
        self.assertEqual(q['origin_episode_ref'],'ep-p');self.assertEqual((f,ep),before)
        self.assertNotIn('recurrent_configuration',q)

    def test_new_target_must_be_prior_local_actual_and_standing(self):
        for cut in ('actor','site','clock','episode','action','standing','source','mixed'):
            f,ep=form('p',9,'participation');b=f['historical_formation']['symbolic_participation_basis']
            if cut=='actor':f['actor']='b'
            if cut=='episode':ep['id']='other'
            if cut=='action':ep['actor_felt_attempt']='REST'
            if cut=='source':b['source_use']={}
            if cut=='mixed':f['historical_formation']['recurrent_configuration_basis']=deepcopy(b)
            self.assertIsNone(self.read(f,ep,site='shop' if cut=='site' else 'home',
                clock=9 if cut=='clock' else 20,standing=cut!='standing'),cut)

    def test_bounded_offer_keeps_original_and_new_and_cold_selected_set(self):
        old=[self.read(*form('r'+str(i),i+1)) for i in range(5)]
        new=[self.read(*form('p'+str(i),i+10,'participation')) for i in range(5)]
        q=sr._bounded_symbolic_targets(old+new,4,None)
        self.assertEqual({r['form_ref'] for r in q},{'r4','r3','r2','p4'})
        self.assertEqual(sr._bounded_symbolic_targets(old,4,None),list(reversed(old))[:4])
        self.assertEqual(sr._bounded_symbolic_targets(new,4,None),list(reversed(new))[:4])
        selected=[old[0],new[0],new[1],new[2]]
        self.assertEqual({r['form_ref'] for r in sr._bounded_symbolic_targets(selected,4,set('r0 p0 p1 p2'.split()))},
                         {r['form_ref'] for r in selected})


if __name__=='__main__':unittest.main()
