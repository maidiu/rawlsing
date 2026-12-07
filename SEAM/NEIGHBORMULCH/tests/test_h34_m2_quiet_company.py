"""Quiet company: actual addressed interval, not copresence or inferred assent."""
from pathlib import Path
from copy import deepcopy
import tempfile, unittest
import sys
ROOT=Path(__file__).resolve().parents[3]
for path in (ROOT/'SEAM'/'ORACLE'/'UM_SOROK_ORGANISM_R3',
             ROOT/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1',
             ROOT/'SEAM'/'NEIGHBORMULCH'):
    sys.path.insert(0,str(path))
import mii
from neighbor_runtime import NeighborEncounter, _own_vocal_coordination, _exact_current_actor_occurrence
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,Attempt,canonical
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.world import qualified_human_vocal_receipt, IndependentWorldAuthority

PRIVATE='This quiet company may become welcome to me; I do not know the visitor\'s feeling.'

class QuietCompany(unittest.TestCase):
    def build(self,db,*,see=True,visitor_see=True):
        state={'select':False,'remember':False,'experienced':[],'options':[]}
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTUAL_ADDRESSED_QUIET_OPPORTUNITY']
                state['options']=deepcopy(rows)
                if state['select'] and rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'REST' if state['select'] else 'WAIT'}
            if task=='development':
                exp=p['experience'];state['experienced'].append(deepcopy(exp))
                if state['remember'] and exp.get('reciprocated_partner')=='visitor':
                    return {'task':task,'candidates':[{'kind':'MEMORY','content':PRIVATE,'cue_terms':['quiet_company']},
                        {'kind':'CHANGE_OTHER_MODEL','other_ref':'visitor','hypothesis':'May be willing to share quiet time; not certain.'}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        sem=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=sem)
        a=adult('a','A');a['body']['rest']=.45;a['projects']=[]
        b=adult('b','B');b['projects']=[]
        r.ledger.initialize(blank_world(),[a,b]);n=NeighborEncounter(r,'visitor',mii_module=mii)
        n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
            'user_conditions':{'home':{'light':'lit' if visitor_see else 'dark','sightline':'unobstructed' if visitor_see else 'blocked','hearing':True,'sound_path':'audible','legibility':'readable'}},
            'actor_conditions':{who:{'facing':'entrance','visual':see if who=='a' else True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in ('a','b')}},request_id='geometry')
        n.contribute('enter','MOVE',destination='home');return r,n,sem,state

    def test_producer_exact_qualification_and_no_automatic_assent(self):
        with tempfile.TemporaryDirectory() as d:
            r,n,sem,state=self.build(Path(d)/'life')
            try:
                before=r.ledger.actors();ordinary=n.contribute('ordinary','WAIT');self.assertEqual(ordinary['potential_actor_evidence'],[])
                clock=r.ledger.world()[1]['clock'];out=n.contribute('quiet','WAIT',target_actor_ref='a');self.assertEqual(out['status'],'PERFORMED')
                self.assertEqual(r.ledger.actors(),before);self.assertEqual(r.ledger.world()[1]['clock'],clock+1)
                self.assertEqual(len(out['potential_actor_evidence']),1);cue=out['potential_actor_evidence'][0];self.assertEqual(cue['actor'],'a')
                self.assertEqual(n.contribute('quiet','WAIT',target_actor_ref='a')['receipt'],out['receipt'])
                w=r.ledger.world()[1];a=r.ledger.actor('a')[1];e=r.ledger.events()[-1]
                attempt=Attempt('a','REST',target='visitor',intention='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',practical_selection={'selected_human_quiet_ref':out['event_ref'],'selected_human_quiet_cue_ref':cue['cue_ref']})
                self.assertIsNotNone(qualified_human_vocal_receipt(w,a,attempt,e))
                for bad in ('source','cue','address','expiry','scope'):
                    ww,ee,aa=deepcopy(w),deepcopy(e),deepcopy(attempt)
                    if bad=='source':ee['envelope']['payload']['payload_hash']='x'
                    if bad=='cue':aa.practical_selection['selected_human_quiet_cue_ref']='x'
                    if bad=='address':next(c for c in ww['cues'] if c['id']==cue['cue_ref'])['visitor_quiet_addressed_to_recipient']=False
                    if bad=='expiry':ww['clock']+=1
                    if bad=='scope':aa.target='b'
                    self.assertIsNone(qualified_human_vocal_receipt(ww,a,aa,ee),bad)
                # Owner settlement contract with a controlled Attempt fixture;
                # independent runtime selector exercised in separate consumer court.
                authority=IndependentWorldAuthority(lambda *args: self.fail('no synthetic human coactor'))
                ww=deepcopy(w);actual,_,_=authority.resolve(ww,deepcopy(before),attempt,committed_human_event=e)
                self.assertEqual(actual.objective_description,'JOINT_ACTIVITY_PERFORMED');self.assertEqual(ww['clock'],w['clock']+1)
                self.assertEqual(ww['relations']['rel:a:visitor']['history'][-1]['contributions'][1]['committed_user_event_ref'],out['event_ref'])
                self.assertNotIn('visitor',before);self.assertTrue(r.verify()['valid'])
                actual,_,_=authority.resolve(deepcopy(w),deepcopy(before),attempt)
                self.assertEqual(actual.objective_description,'BODY_RESTED')
                print('H34 owner: ordinary WAIT no cue, directed WAIT one private cue, exact source joins; five severances refused',flush=True)
            finally:r.close()

    def test_no_visible_or_reachable_recipient_no_invitation_sign(self):
        for see,visitor_see in ((False,True),(True,False)):
            with self.subTest(see=see,visitor_see=visitor_see), tempfile.TemporaryDirectory() as d:
                r,n,sem,state=self.build(Path(d)/'life',see=see,visitor_see=visitor_see)
                try:
                    o=n.contribute('quiet','WAIT',target_actor_ref='a');self.assertEqual(o['potential_actor_evidence'],[])
                    self.assertEqual(o['status'],'PERFORMED' if visitor_see else 'BLOCKED')
                    self.assertFalse(any(q.get('participants')==['a','visitor'] for q in r.ledger.world()[1]['relations'].values()))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
