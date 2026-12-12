"""Fictional aggregate adult history opens a particular MOVE, not a map."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import ValidatingSemanticService, CallbackLLMProvider
from um_sorok_organism.types import copy
from um_sorok_organism.types import blank_world
from um_sorok_organism.ordinary_mobility import POLICY
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.practical_difference import fictional_adult_destination_rows,familiar_destination_rows

def service():
    def callback(task,p):
        if task=='adult_constructor':
            return {'task':task,'forms':[{'id':'f','kind':'PRACTICE','content':'Ordinary work',
                'object':'work','cues':['work'],'enables':['WORK']}],
                'projects':[{'id':'p','object':'ordinary work','means':['WORK'],'priority':.5,'status':'active'}],
                'fictional_practice_periods':[{'past_period_ref':'former-work','operation':'WORK',
                    'location':'workshop','duration_days':120,'participation_fraction':.5}]}
        if task=='actor_attempt':
            opts=[q for q in p['practical_options'] if q.get('grounds_status')=='FICTIONAL_AGGREGATE_HISTORICAL_DESTINATION']
            return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
        if task=='development':return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'An ordinary day.'}
        raise AssertionError(task)
    return ValidatingSemanticService(CallbackLLMProvider(callback))

class AdultSpatialEntrance(unittest.TestCase):
    def test_constructed_aggregate_not_lived_event_and_actual_world_settlement(self):
        for allowed in (True,False):
            with self.subTest(allowed=allowed),TemporaryDirectory() as d:
                svc=service();db=str(Path(d)/'life')
                a=construct_parent('parent','Parent',{'answers':{'q':'yes'}},svc)
                w=blank_world('w1')
                w['ordinary_route_network']={'policy':POLICY,'source_ref':'independent-world',
                    'edges':[{'id':'out','origin':'home','destination':'workshop','first_clock':0,'last_clock':100,
                    'modes':['ACTOR'] if allowed else ['HUMAN']},
                    {'id':'other','origin':'home','destination':'hall','first_clock':0,'last_clock':100,'modes':['ACTOR']}]}
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[a]);w=r.ledger.world()[1];a=r.ledger.actor('parent')[1]
                    c=materialize(a,w);e=actor_access(a,w)
                    self.assertEqual(familiar_destination_rows(c,e),[])
                    self.assertEqual([q['site'] for q in fictional_adult_destination_rows(c,e)],['workshop'])
                    for mode in ('cut','foreign','zero','duplicate','child'):
                        x=copy(a)
                        if mode=='cut':x['fictional_practice_period_refs']=[]
                        if mode=='foreign':x['practice_exposures'][0]['actor']='other'
                        if mode=='zero':x['practice_exposures'][0]['modeled_participation_days']=0
                        if mode=='duplicate':x['practice_exposures'].append(copy(x['practice_exposures'][0]))
                        if mode=='child':x['role']='child'
                        self.assertEqual(fictional_adult_destination_rows(materialize(x,w),actor_access(x,w)),[])
                    self.assertFalse(a['lived_genesis_episodes'])
                    result=r.step('parent')
                    self.assertEqual(result['attempt'],'MOVE')
                    self.assertEqual(result['status'],'PERFORMED' if allowed else 'BLOCKED')
                    self.assertEqual(r.ledger.world()[1]['positions']['parent'],'workshop' if allowed else 'home')
                    self.assertTrue(r.verify()['valid'])
                    snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()
