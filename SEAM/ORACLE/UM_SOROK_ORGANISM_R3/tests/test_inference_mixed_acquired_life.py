"""Controlled native mixed-history continuation, actual provider boundary."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.mediated_efficacy import situated_component_efficacy
from continuing_life_r52 import ContinuingLife,acquired_period_evidence
from modern_generation_port_r28 import RecursionRefusal

def action(op):return {'action':op}
def policy(actions):return {'actions':actions,'formation':{'base':'NONE','rules':[]}}
def retro(r):
    prev=r['previous']
    if prev is None:return None
    return {'batch_id':prev['batch_id'],'history_hash':prev['history_hash'],'event_ids':[e['event_id'] for e in prev['events']],
            'impressions':[{'event_id':e['event_id'],'interpretations':[]} for e in prev['events']]}
class Checkpoint:
    def __init__(self):self.requests=[]
    def call(self,r):
        self.requests.append(deepcopy(r));c=r['context'];t=c['clock'];n=len(self.requests)
        return {'retrospective':retro(r),'prospective':None if r['mode']=='TERMINAL' else [
            {'event_id':f'rest-{n}-{i}','event_time':t+i+1,'operation':'CONTINUE_ACTOR_LIFE',
             'source_refs':[c['source_ref']],'participants':[a],
             'circumstances':{'policies':{a:policy([action('REST'),action('WAIT')])}}}
            for i,a in enumerate(('a','b','a'))]}
class Live:
    def __init__(self):self.requests=[]
    def call(self,r):
        self.requests.append(deepcopy(r))
        return {'policies':{r['principal']:policy([action('REST'),action('WAIT')])}}
class AcquiredMixedLife(unittest.TestCase):
    def arm(self,folder,both):
        folder.mkdir();db=folder/'native.sqlite';phase={'op':'REST'}
        def semantic(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            aid=p['actor']['id']
            if task=='actor_attempt':
                op='SING' if p.get('requesting_actor') else phase['op']
                rows=[q for q in p.get('practical_options',[]) if q.get('operation')==op and q.get('project_id')==aid+'-song']
                return {'task':task,'practical_option_id':rows[0]['option_id']} if rows and op=='SING' else {'task':task,'action':op}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis'].get('coactivity_partner') and (aid=='a' or both):
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],
                            'window_days':80,'hours_per_active_day':3. if aid=='a' else 2.,
                            'provisional_exposure_fraction':1. if aid=='a' else .5}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        service=ValidatingSemanticService(CallbackLLMProvider(semantic))
        def open_rt():return ConstitutiveRuntime(str(db),semantic=service)
        historical=Checkpoint();live=Live()
        def operator(rt):return ContinuingLife(rt,folder/'operator','a',historical_provider=historical,
                                             live_provider=live,sourcefree_attested=True)
        rt=open_rt()
        try:
            aa=adult('a','A');bb=adult('b','B')
            for a,b in ((aa,'b'),(bb,'a')):a['projects']=[{'id':a['id']+'-song','object':'a particular shared practice','means':['SING'],
                                                           'addressed_party_ref':b,'status':'active','priority':.7}]
            rt.ledger.initialize(blank_world(),[aa,bb])
            for _ in range(3):
                for a,op in (('a','REST'),('b','REST'),('a','SING')):
                    phase['op']=op;self.assertEqual(rt.step(a)['status'],'PERFORMED')
            self.assertEqual(len(rt.ledger.world()[1]['routine_source_registry']),2 if both else 1)
            s=operator(rt)
            try:s.historical_checkpoint();s.finish_history()
            finally:s.close()
        finally:rt.close()
        rt=open_rt();s=operator(rt)
        try:
            start=rt.ledger.world()[1]['clock'];prior=deepcopy(rt.ledger.actors())
            f0={a:situated_component_efficacy(q,'SING','home')['technical_component_facility_estimate'] for a,q in prior.items()}
            target=start+22;segments=[]
            def step():
                row=s.absent_mixed_segment(target,ordinary_span=10,detail_beats=1)
                self.assertEqual(len(row['segments']),1);seg=row['segments'][0];segments.append(seg)
                self.assertEqual(row['provider_attempted'],seg['kind'] in ('INDEPENDENT_DETAIL','DUE_ACTOR_OCCASION'))
                self.assertEqual(seg['receipt'],rt.ledger.latest_event()['id'])
                if seg['kind']=='QUALIFIED_ORDINARY_INTERVAL':
                    proof=row['ordinary_realization']
                    self.assertEqual(proof,s.receipts()[-1]['ordinary_realization'])
                    self.assertEqual(len(proof['settled']),2 if both else 0)
                    self.assertEqual(len(proof['native_course_receipts']),2 if both else 1)
                    self.assertEqual(proof['remote_calls'],0)
                    if both:self.assertTrue(all(q['own_supported_practice_hours']>0 for q in proof['native_course_receipts']))
                    else:self.assertTrue(proof['withheld'])
                else:self.assertNotIn('ordinary_realization',row)
                return row
            with self.assertRaisesRegex(RecursionRefusal,'LIFE_MIXED_COMPOUND_SEGMENT_LIMIT'):
                s.continue_absent_mixed_until(target,ordinary_span=10,detail_beats=1,max_segments=0)
            first=s.continue_absent_mixed_until(target,ordinary_span=10,detail_beats=1,max_segments=1)
            self.assertEqual(first['hold_reason'],'FINITE_SEGMENT_BUDGET')
            self.assertEqual(first['provider_attempts'],0);self.assertEqual(len(live.requests),0)
            segments.extend(first['segments'])
            self.assertEqual(first['ordinary_realizations'],[s.receipts()[-1]['ordinary_realization']])
            with self.assertRaisesRegex(RecursionRefusal,'LIFE_USE_CONSERVED_MIXED_RESOLUTION'):
                s.ordinary_absent_interval(target)
            with self.assertRaisesRegex(RecursionRefusal,'LIFE_MIXED_RESOLUTION_CHANGED_WITHIN_ABSENCE'):
                s.absent_mixed_segment(target,ordinary_span=20,detail_beats=1)
            self.assertFalse(s.status()['held'])
        finally:s.close();rt.close()
        rt=open_rt();s=operator(rt)
        try:
            second=s.continue_absent_mixed_until(target,ordinary_span=10,detail_beats=1,max_segments=20)
            self.assertEqual(second['status'],'MODELED_HISTORY_CUT_REACHED')
            self.assertEqual(second['provider_attempts'],2);segments.extend(second['segments'])
            self.assertTrue(all(q['remote_calls']==0 for q in second['ordinary_realizations']))
            allrows=first['ordinary_realizations']+second['ordinary_realizations']
            self.assertEqual(sum(q['through_clock']-q['from_clock'] for q in allrows),20)
            self.assertEqual(sum(q.get('own_supported_practice_hours',0) for r in allrows for q in r['native_course_receipts']),40 if both else 0)
            self.assertEqual(len({r['native_receipt'] for r in allrows}),len(allrows))
            native={e['id']:e for e in rt.ledger.events()}
            registry=rt.ledger.world()[1]['routine_source_registry'];tallies=[]
            for proof in allrows:
                period=native[proof['native_receipt']]['envelope']['payload']['period']
                q=acquired_period_evidence(period,proof,registry);tallies.append(q)
                self.assertEqual(q['acquired_settled_source_rows'],2 if both else 0)
                bad=deepcopy(proof);bad['settled']=[] if both else [{'source_ref':'fake','actor':'a','kind':'QUALIFIED_ROUTINE_PRACTICE'}]
                with self.assertRaisesRegex(ValueError,'LIFE_ACQUIRED_PERIOD_SETTLEMENT'):
                    acquired_period_evidence(period,bad,registry)
            self.assertEqual(sum(q['acquired_supported_practice_actor_hours_model'] for q in tallies),40 if both else 0)
            stop=s.continue_absent_mixed_until(target,ordinary_span=10,detail_beats=1,max_segments=20)
            self.assertEqual(stop['segments'],[]);self.assertEqual(stop['provider_attempts'],0)
            from collections import Counter
            with s.live() as session:turns=session.custody.receipts()
            self.assertEqual(len(turns),2)
            observer_development=0
            for row in turns:
                principal=row['principal_local_semantic_tasks'];others=row['other_local_semantic_tasks']
                tasks=Counter(principal);tasks.update(row['unattributed_local_semantic_tasks'])
                self.assertNotIn(row['principal'],others)
                for other in others.values():tasks.update(other);observer_development+=other.get('development',0)
                self.assertEqual(dict(tasks),row['local_semantic_tasks'])
                self.assertEqual(principal.get('development'),1)
            self.assertGreater(observer_development,0)
            from um_sorok_organism.inference_lab import local_task_role_evidence,constitutive_continuation_report
            roles=[local_task_role_evidence(row) for row in turns]
            self.assertEqual(sum(r['principal']['development'] for r in roles),2)
            self.assertEqual(sum(r['other']['development'] for r in roles),2)
            for row,role in zip(turns,roles):
                self.assertEqual(role['status'],'ROLE_PARTITIONED')
                legacy={k:v for k,v in row.items() if k not in ('principal_local_semantic_tasks','other_local_semantic_tasks','unattributed_local_semantic_tasks')}
                self.assertEqual(local_task_role_evidence(legacy),{'status':'LEGACY_UNPARTITIONED','unpartitioned':row['local_semantic_tasks']})
                bad=deepcopy(row);bad['principal_local_semantic_tasks']['development']+=1
                with self.assertRaisesRegex(ValueError,'LAB_LOCAL_TASK_ROLE_TOTAL'):local_task_role_evidence(bad)
                bad=deepcopy(row);bad['other_local_semantic_tasks'][row['principal']]={}
                with self.assertRaisesRegex(ValueError,'LAB_LOCAL_TASK_ROLE_ACTOR'):local_task_role_evidence(bad)
                bad=deepcopy(row);del bad['unattributed_local_semantic_tasks']
                with self.assertRaisesRegex(ValueError,'LAB_LOCAL_TASK_ROLE_PARTIAL'):local_task_role_evidence(bad)
            report=constitutive_continuation_report(s,sourcefree_attested=True)['groups']['LIVE']
            self.assertEqual(report['material_interval_clock_ticks'],20)
            self.assertEqual(report['actor_life_transitions'],2)
            self.assertEqual(report['elapsed_owner_clock_ticks'],22)
            self.assertEqual(report['acquired_ordinary_reproduction']['acquired_supported_practice_actor_hours_model'],40 if both else 0)
            self.assertEqual(report['acquired_ordinary_reproduction']['zero_event_operator_returns'],1)
            role_report=report['local_task_role_evidence']
            self.assertEqual(role_report['receipt_status_counts'],{'ROLE_PARTITIONED':2})
            self.assertEqual(role_report['principal']['development'],2)
            self.assertEqual(role_report['other']['development'],2)
            self.assertEqual(role_report['unpartitioned'],{})
            print('ROLE_REPORT',both,roles,flush=True)
            print('ACTOR_TASK_CUSTODY',both,'other_development',observer_development,flush=True)
            self.assertEqual(len(live.requests),2)
            self.assertEqual([x['from_clock'] for x in segments if x['kind']=='INDEPENDENT_DETAIL'],[start+10,start+21])
            self.assertEqual(sum(x['through_clock']-x['from_clock'] for x in segments if x['kind']=='QUALIFIED_ORDINARY_INTERVAL'),20)
            after=deepcopy(rt.ledger.actors());f1={a:situated_component_efficacy(q,'SING','home')['technical_component_facility_estimate'] for a,q in after.items()}
            self.assertTrue(all((f1[a]>f0[a])==both for a in prior))
            self.assertEqual(len(historical.requests),2)
            self.assertTrue(rt.verify()['valid']);self.assertFalse(s.status()['held'])
            ancestry=deepcopy(rt.ledger.events());s.resume_history();self.assertEqual(rt.ledger.events()[:len(ancestry)],ancestry)
            self.assertTrue(rt.verify()['valid']);self.assertFalse(s.status()['held'])
            print('MIXED_ACQUIRED',both,{'start':start,'target':target,'detail':len(live.requests),'ordinary_days':20,'segments':len(segments),'facility_before':f0,'facility_after':f1})
        finally:s.close();rt.close()
    def test_reciprocal_and_unilateral(self):
        with tempfile.TemporaryDirectory() as d:
            for b in (True,False):
                with self.subTest(both=b):self.arm(Path(d)/str(b),b)
if __name__=='__main__':unittest.main(verbosity=2)
