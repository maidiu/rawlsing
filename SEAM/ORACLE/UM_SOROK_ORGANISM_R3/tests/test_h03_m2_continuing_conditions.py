"""H03 sourcefree continuing world, not a claim of native authority."""
import tempfile
import unittest
from pathlib import Path
import sys
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import Attempt,adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.world import (IndependentWorldAuthority,select_committed_human_event,
    qualified_human_vocal_receipt,add_cue)
from um_sorok_organism.mediated_efficacy import situated_component_efficacy
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'NEIGHBORMULCH'))
from neighbor_runtime import NeighborEncounter,_exact_current_actor_occurrence

CHOSEN='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'

class ContinuingConditions(unittest.TestCase):
    def runtime(self,db):
        def model(task,p):
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':return {'task':task,'action':'REFUSE' if p.get('requesting_actor') else 'REST'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def test_neutral_response_is_not_refusal_or_an_enacted_wait(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'life.db')
            try:
                rt.ledger.initialize(blank_world(),[newborn('nadia','Nadia'),adult('mother','Mother'),adult('father','Father')])
                seen=[]
                def plan(principal,world,actors):
                    seen.append((principal.target,world['clock']))
                    return Attempt('mother','WAIT',intention=CHOSEN)
                rt.authority=IndependentWorldAuthority(plan)
                before=rt.ledger.actor('mother')[1]['body']
                r=rt.step('nadia',requested_action='SIGNAL',target='mother')
                self.assertEqual(r['status'],'PARTIAL');self.assertIsNone(r['coactor'])
                self.assertEqual(len(seen),1)
                ev=rt.ledger.events()[-1]['envelope']['payload']
                self.assertEqual(ev['coactor_policy_receipt']['disposition'],'INDEPENDENT_NONPARTICIPATION')
                self.assertIsNone(ev['coactor_attempt'])
                self.assertEqual(rt.ledger.actor('mother')[1]['body'],before)
                self.assertFalse(rt.ledger.world()[1]['social_reproductive_labor'])
                self.assertNotIn('performed_refuse',[c['kind'] for c in rt.ledger.world()[1]['cues']])
                # A later independent turn remains possible in the same history.
                self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                rt.authority=IndependentWorldAuthority(rt._independent_coactor_plan)
                r=rt.step('nadia',requested_action='SIGNAL',target='mother')
                self.assertEqual(r['coactor'],'REFUSE')
                self.assertEqual(r['status'],'PARTIAL')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_neutral_wrong_actor_or_forged_authority_refused(self):
        w=blank_world();a={x:adult(x,x) for x in ('a','b','c')};w['positions']={x:'home' for x in a}
        for c in (Attempt('c','WAIT',intention=CHOSEN),Attempt('b','WAIT',intention='injected'),
                  Attempt('b','WAIT',target='c',intention=CHOSEN)):
            old=deepcopy((w,a));owner=IndependentWorldAuthority(lambda p,w,a:c)
            with self.assertRaises(ValueError):owner.resolve(w,a,Attempt('a','SIGNAL',target='b'))
            self.assertEqual((w,a),old)

    def practice_arm(self,db,rest):
        rt=self.runtime(db)
        try:
            a=adult('a','A');a['body']['rest']=rest
            a['projects']=[{'id':'p','object':'ordinary exercise','means':['PRACTICE'],'status':'active'}]
            rt.ledger.initialize(blank_world(),[a])
            ref=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'a','location':'home',
                'start_clock':0,'end_clock':1000,'max_hours_per_active_day':8,'description':'sourcefree ordinary practice'})['source_ref']
            p={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'a','location':'home','source_ref':ref,
               'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE','hours_per_active_day':8,
               'provisional_exposure_fraction':1.}
            period=rt.background(1000,[p])['period'];row=period['supported_practice_doses'][0]
            self.assertEqual(row['source_qualified_exposure_fraction'],1.)
            self.assertEqual(period['processes'][0]['provisional_exposure_fraction'],1.)
            actual=rt.ledger.actor('a')[1]
            self.assertEqual(bool(actual['practice_exposures']),rest>0)
            self.assertEqual(row['supported_exposure_fraction']>0,rest>0)
            if rest>0:
                self.assertLess(row['supported_exposure_fraction'],1.)
                self.assertEqual(actual['practice_exposures'][0]['supported_period_practice_ref'],row['id'])
                self.assertAlmostEqual(actual['practice_exposures'][0]['modeled_participation_days'],1000*row['supported_exposure_fraction'],places=3)
            self.assertTrue(rt.verify()['valid'])
            result=situated_component_efficacy(actual,'PRACTICE','home')['provisional_exposure_dose']
        finally:rt.close()
        cold=self.runtime(db)
        try:
            self.assertEqual(cold.ledger.actor('a')[1],actual)
            self.assertTrue(cold.verify()['valid'])
        finally:cold.close()
        return result

    def test_supported_practice_not_full_source_proposal(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.practice_arm(Path(d)/'zero.db',0.),0.)
            self.assertGreater(self.practice_arm(Path(d)/'some.db',.9),0.)

    def assisted_arm(self,db,work):
        def policy(task,p):
            if task=='actor_attempt':return {'task':task,'action':'SING' if p.get('requesting_actor') else 'REST'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary singing.'}
            raise AssertionError(task)
        rt=ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        try:
            a=adult('a','A','workshop');b=adult('b','B','workshop')
            a['projects']=[{'id':'song','object':'sing together','means':['SING'],'status':'active'}]
            b['projects']=[{'id':'work','object':'work','means':['WORK'],'status':'active'}, {'id':'sing','object':'sing together','means':['SING'],'status':'active','priority':.4,'cue_terms':['workshop']}]
            a['projects'][0].update(priority=.4,cue_terms=['workshop'])
            rt.ledger.initialize(blank_world(),[a,b])
            self.assertEqual(rt.step('a',requested_action='SING',target='b')['status'],'PERFORMED')
            start=rt.ledger.world()[1]['clock'];days=1000
            def source(kind,actor):
                return rt.register_historical_routine_source({'kind':kind,'actor':actor,'location':'workshop',
                    'start_clock':start,'end_clock':start+days,'max_hours_per_active_day':8,
                    'description':'sourcefree continuing participation'})['source_ref']
            p={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'a','location':'workshop',
                'source_ref':source('QUALIFIED_ROUTINE_PRACTICE','a'),'operation':'SING',
                'mode':'ASSISTED_COMPONENT_PRACTICE','support_actor':'b',
                'hours_per_active_day':8,'provisional_exposure_fraction':1.}
            processes=[p]
            if work:processes.append({'kind':'QUALIFIED_WAGE_LABOR','actor':'b','location':'workshop',
                'source_ref':source('QUALIFIED_WAGE_LABOR','b'),'hours_per_active_day':8,
                'provisional_exposure_fraction':1.})
            period=rt.background(days,processes)['period'];world=rt.ledger.world()[1]
            row=period['supported_practice_doses'][0]
            claims={c['id']:c for c in world['historical_time_allocations'][-1]['simultaneous_body_reserve_claims']}
            self.assertEqual(len(row['required_reserve_claim_refs']),2)
            support=next(c for c in claims.values() if c['kind']=='QUALIFIED_PRACTICE_SUPPORT_LOAD')
            self.assertEqual(support['actor'],'b');self.assertGreater(support['realized_rest_expenditure_model'],0.)
            self.assertEqual(row['supported_exposure_fraction'],min(claims[k]['reserve_coverage'] for k in row['required_reserve_claim_refs']))
            self.assertEqual(bool(world.get('wage_labor_periods')),work)
            self.assertTrue(rt.verify()['valid'])
            return row['supported_hours']
        finally:rt.close()

    def test_independent_supporters_competing_work_changes_practice_dose(self):
        with tempfile.TemporaryDirectory() as d:
            alone=self.assisted_arm(Path(d)/'alone.db',False)
            competing=self.assisted_arm(Path(d)/'competing.db',True)
            self.assertGreater(alone,competing)
            print('H03_SUPPORTED_ASSISTED_HOURS',alone,competing)

    def test_exact_committed_neighbor_source_survives_unrelated_same_clock_tail(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'neighbor.db')
            try:
                rt.ledger.initialize(blank_world(),[adult('singer','Singer')])
                n=NeighborEncounter(rt,'visitor')
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
                    'user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},
                    'actor_conditions':{'singer':{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'}}},request_id='geom')
                n.contribute('arrive','MOVE',destination='home')
                result=n.contribute('song','SING',target_actor_ref='singer')
                self.assertEqual(result['status'],'PERFORMED')
                original=rt.ledger.events()[-1]
                w=rt.ledger.world()[1];actor=rt.ledger.actor('singer')[1]
                attempt=Attempt('singer','SING',target='visitor',intention=CHOSEN)
                self.assertIsNotNone(qualified_human_vocal_receipt(w,actor,attempt,original))
                # Actual ledger tail at the same clock, no second actor event.
                rt.ledger.seal_source('h03:unrelated','SOURCEFREE_FIXTURE',{'unrelated':True})
                hist=rt.ledger.events();w=rt.ledger.world()[1]
                self.assertIsNone(qualified_human_vocal_receipt(w,actor,attempt,hist[-1]))
                self.assertEqual(select_committed_human_event(w,actor,attempt,hist)['id'],original['id'])
                self.assertIsNone(select_committed_human_event(w,actor,attempt,hist+[original]))
                bad=deepcopy(w);bad['clock']+=1
                self.assertIsNone(select_committed_human_event(bad,actor,attempt,hist))
                # Outward actor occurrence, exact primary cue ref survives an unrelated actual tail.
                rt.step('singer',requested_action='SING')
                event=rt.ledger.events()[-1]
                version,w=rt.ledger.world();cue=w['cues'][-1]['id']
                add_cue(w,'unrelated_test_sign',['test'],location='home')
                rt.ledger.commit(rt.world_id,version,w,{}, {},'H03_UNRELATED_TEST_SIGN',None,{'fixture':True})
                w=rt.ledger.world()[1];hist=rt.ledger.events()
                e,p,c=_exact_current_actor_occurrence(w,hist,rt.world_id)
                self.assertEqual(e['id'],event['id']);self.assertEqual(c['id'],cue)
                self.assertNotEqual(w['cues'][-1]['id'],cue)
                bad=deepcopy(w);bad['cues'].append(deepcopy(c))
                self.assertEqual(_exact_current_actor_occurrence(bad,hist,rt.world_id),({},{},{}))
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
