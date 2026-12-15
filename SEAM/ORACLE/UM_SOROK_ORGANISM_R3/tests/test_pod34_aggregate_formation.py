"""POD34: an actual supported ordinary course becomes optional formation material."""
import copy
import tempfile
import unittest
from dataclasses import replace
from unittest.mock import patch
from pathlib import Path

from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import newborn, blank_world


class AggregateFormation(unittest.TestCase):
    def arm(self, db, *, supported, admit, forged=False, expire=False, contextual=False, course_policy=False, world_cut=False):
        stage={'action':'SIGNAL','form':False};offers=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary play.'}
            if task=='actor_attempt':
                action=stage['action']
                if action=='LATER':
                    action='SING' if any('ordinary_play' in o.get('basis',[]) and o['action']=='SING' for o in p['options']) else 'WAIT'
                return {'task':task,'action':action}
            if task!='development':raise AssertionError(task)
            if not stage['form']:return {'task':task,'candidates':[]}
            rows=[r for r in p.get('historically_possible_aggregate_practice_formations',[]) if r['source_operation']=='PRACTICE']
            offers.extend(copy.deepcopy(rows))
            if not admit or not rows:return {'task':task,'candidates':[]}
            r=rows[0];e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['id']==r['current_sign_ref'])
            return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'ordinary_play','kind':'PRACTICE',
                'content':'the familiar movement opens into a pleasing vocal play','cues':[sign['kind']],
                'enables':['SING'],'scope':{'locations':[r['location']]},'access':'tacit'},
                'formation_basis':{'experience_ref':e['ref'],'cue_refs':[r['current_sign_ref']],
                'prior_episode_refs':[r['prior_episode_ref']],'source_form_refs':[],
                'aggregate_practice_basis_ref':'invented' if forged else r['id'],
                **({'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'} if contextual else {})}}]}
        service=ValidatingSemanticService(CallbackLLMProvider(policy))
        rt=ConstitutiveRuntime(str(db),semantic=service)
        try:
            world=blank_world()
            if course_policy:
                from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
                world['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
            rt.ledger.initialize(world,[newborn('nadia','Nadia')])
            def child():return rt.ledger.actor('nadia')[1]
            def period(op,days,use=True):
                ref=next(e['id'] for e in child()['power_exercises'] if e['operation']==op and e.get('actor_selected_preproject_exercise'))
                start=rt.ledger.world()[1]['clock']
                source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home',
                    'start_clock':start,'end_clock':start+days,'max_hours_per_active_day':1,'description':'bounded ordinary bodily exploration',
                    'operation':op,'preproject_exercise_ref':ref})['source_ref']
                proc={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','source_ref':source,
                    'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':op,'mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}
                return rt.background(days,[proc] if use else [])['period']
            self.assertEqual(rt.step('nadia')['status'],'PERFORMED');period('SIGNAL',100-child()['age_days'])
            stage['action']='PRACTICE';self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            covered=period('PRACTICE',125-child()['age_days'],supported)
            self.assertEqual(bool(covered['qualified_aggregate_practice_refs']),supported)
            if course_policy:
                from um_sorok_organism.ordinary_life import actor_local_period_basis, resolve_actor_period_course
                world=rt.ledger.world()[1]
                course=resolve_actor_period_course(world,covered['id'],'nadia')
                own=actor_local_period_basis(world,child(),covered['id'])
                self.assertEqual(own['course_ref'],course['id'])
                self.assertEqual(own['qualified_personal_aggregate_receipt_refs'],covered['qualified_aggregate_practice_refs'])
                self.assertEqual(course['individual_occurrences'],'UNKNOWN_NOT_RENDERED')
                severed=copy.deepcopy(child());severed['practice_exposures']=[]
                self.assertEqual(actor_local_period_basis(world,severed,covered['id'])['qualified_personal_aggregate_receipt_refs'],[])
                if supported:
                    for field,value in (('modeled_practice_hours',9999),
                                        ('supported_exposure_fraction',-1),
                                        ('source_qualified_exposure_fraction',-1),
                                        ('location','not-the-actual-setting')):
                        with self.subTest(forged_course_field=field):
                            altered=copy.deepcopy(child())
                            receipt=next(x for x in altered['practice_exposures']
                                         if x['id']==covered['qualified_aggregate_practice_refs'][0])
                            receipt[field]=value
                            self.assertEqual(actor_local_period_basis(world,altered,covered['id'])['qualified_personal_aggregate_receipt_refs'],[])
                self.assertNotIn('objective_environment_opportunity_refs',own)
                self.assertNotIn('material_effects',own)
            rt.background(160-child()['age_days'])
            self.assertEqual(child()['forms'],{});self.assertEqual(child()['memories'],[])
            stage.update(action='SING',form=True)
            if forged:
                old=child();w=rt.ledger.world()[1];count=rt.verify()['events']
                with self.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_AGGREGATE_PRACTICE_SOURCE'):rt.step('nadia')
                self.assertEqual(child(),old);self.assertEqual(rt.ledger.world()[1],w);self.assertEqual(rt.verify()['events'],count)
                return
            captures=[]
            from um_sorok_organism.development import admit as admit_owner
            def capture(actor,experience,event,candidates,**kwargs):
                if world_cut:captures.append((copy.deepcopy(actor),copy.deepcopy(experience),event,copy.deepcopy(candidates),copy.deepcopy(kwargs)))
                return admit_owner(actor,experience,event,candidates,**kwargs)
            with patch('um_sorok_organism.runtime.admit',side_effect=capture):
                self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            self.assertEqual(bool(offers),supported)
            a=child();w=rt.ledger.world()[1];formed=supported and admit
            self.assertEqual('ordinary_play' in a['forms'],formed)
            self.assertEqual(a['memories'],[]);self.assertEqual(a['projects'],[])
            if formed:
                f=a['forms']['ordinary_play'];basis=f['historical_formation']['aggregate_practice_basis']
                self.assertEqual(basis['practice_ref'],covered['qualified_aggregate_practice_refs'][0])
                if course_policy:
                    self.assertIn(basis['practice_ref'],own['qualified_personal_aggregate_receipt_refs'])
                self.assertTrue(historical_form_standing(a,f))
                # Check the actual stored native receiving identity. An
                # aggregate symbolic target does not remember microepisodes,
                # and the target still needs native source standing.
                from um_sorok_organism.slow_recurrence import _other_symbolic_target
                origin,detail=_other_symbolic_target(a,f['historical_formation'],'home',w['clock']+1)
                self.assertEqual(origin['id'],basis['receiving_episode_ref'])
                self.assertEqual(detail['target_formation_kind'],'AGGREGATE_PRACTICE')
                self.assertEqual(detail['historical_constituents']['practice_ref'],basis['practice_ref'])
                self.assertTrue(detail['historical_constituents']['not_recalled_microepisode_or_inferred_recurring_meaning'])
                self.assertIsNone(_other_symbolic_target(a,f['historical_formation'],'home',origin['clock']))
                self.assertIsNone(_other_symbolic_target(a,f['historical_formation'],'workshop',w['clock']+1))
                cut=copy.deepcopy(a)
                next(e for e in cut['lived_genesis_episodes'] if e['id']==origin['id'])['clock']+=1
                self.assertIsNone(_other_symbolic_target(cut,f['historical_formation'],'home',w['clock']+1))
                if world_cut:
                    self.assertEqual(len(captures),1)
                    raw,experience,event,candidates,kwargs=captures[0]
                    self.assertIn(basis,kwargs['issued_aggregate_practice_sources'])
                    before=copy.deepcopy(raw)
                    kwargs['issued_aggregate_practice_sources']=[]
                    with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_WORLD_BACKED_AGGREGATE_PRACTICE_SOURCE'):
                        admit_owner(raw,experience,event,candidates,**kwargs)
                    self.assertEqual(raw,before)
                    self.assertIn(basis['practice_ref'],materialize(a,w).qualified_aggregate_practice_world_refs)
                    cuts=[]
                    for field in ('historical_periods','historical_time_allocations','routine_source_registry'):
                        cut=copy.deepcopy(w);cut[field]={} if field=='routine_source_registry' else []
                        cuts.append(cut)
                    cut=copy.deepcopy(w)
                    for allocation in cut['historical_time_allocations']:
                        allocation['simultaneous_body_reserve_claims']=[]
                    cuts.append(cut)
                    for cut in cuts:
                        const=materialize(a,cut)
                        self.assertFalse(historical_form_standing(const,f))
                        self.assertNotIn('ordinary_play',[r['id'] for r in compose(const,actor_access(a,cut)).recruited])
                        self.assertEqual(a['forms']['ordinary_play'],f)
                    self.assertIn(basis['practice_ref'],materialize(a,w).qualified_aggregate_practice_world_refs)
                for field,key in (('practice_exposures','practice_ref'),('power_exercises','anchor_ref'),
                                  ('lived_genesis_episodes','receiving_episode_ref'),('lived_genesis_episodes','prior_episode_ref')):
                    cut=copy.deepcopy(a);cut[field]=[r for r in cut[field] if r['id']!=basis[key]]
                    self.assertFalse(historical_form_standing(cut,f))
                    s=compose(materialize(cut,w),actor_access(cut,w))
                    self.assertNotIn('ordinary_play',[r['id'] for r in s.recruited])
            if expire:
                stage.update(action='WAIT',form=False)
                self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                a=child();w=rt.ledger.world()[1];access=actor_access(a,w);constitution=materialize(a,w)
                self.assertFalse(any(c['kind']=='performed_sing' for c in access.cues))
                s=compose(constitution,access)
                self.assertEqual('ordinary_play' in [r['id'] for r in s.recruited],formed and contextual)
                self.assertEqual(any(c['kind']=='HISTORICALLY_INHABITED_ORDINARY_CONTEXT' for c in s.currents),formed and contextual)
                other=compose(constitution,replace(access,location='workshop'))
                self.assertNotIn('ordinary_play',[r['id'] for r in other.recruited])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        stage.update(action='LATER',form=False)
        cold=ConstitutiveRuntime(str(db),semantic=service)
        try:
            self.assertEqual(cold.ledger.actor('nadia')[1],a)
            later=cold.step('nadia')
            self.assertEqual(later['attempt'],'SING' if formed and (not expire or contextual) else 'WAIT')
            self.assertEqual(later['status'],'PERFORMED')
            self.assertTrue(cold.verify()['valid'])
        finally:cold.close()

    def test_supported_course_optional_formation_and_later_play(self):
        with tempfile.TemporaryDirectory() as d:
            for supported,admit in ((True,True),(True,False),(False,True)):
                with self.subTest(supported=supported,admit=admit):
                    self.arm(Path(d)/f'{supported}-{admit}.db',supported=supported,admit=admit)

    def test_forged_aggregate_source_rolls_back_actual_beat(self):
        with tempfile.TemporaryDirectory() as d:
            self.arm(Path(d)/'forged.db',supported=True,admit=True,forged=True)

    def test_inhabited_ordinary_context_after_origin_sign_expires(self):
        with tempfile.TemporaryDirectory() as d:
            for contextual,admit in ((True,True),(False,True),(True,False)):
                with self.subTest(contextual=contextual,admit=admit):
                    self.arm(Path(d)/f'{contextual}-{admit}.db',supported=True,admit=admit,expire=True,contextual=contextual)

    def test_same_material_course_and_personal_formation_after_sign_expiry(self):
        # Both owner routes refer to the very same actual supported practice,
        # not two independently scripted histories or a new psyche.
        with tempfile.TemporaryDirectory() as d:
            for supported,admit in ((True,True),(True,False),(False,True)):
                with self.subTest(supported=supported,admit=admit):
                    self.arm(Path(d)/f'joined-{supported}-{admit}.db',supported=supported,admit=admit,
                             expire=True,contextual=True,course_policy=True)

    def test_world_backing_is_issued_at_admission_and_requalified_on_composition(self):
        with tempfile.TemporaryDirectory() as d:
            for course_policy in (False,True):
                with self.subTest(course_policy=course_policy):
                    self.arm(Path(d)/f'world-backed-{course_policy}.db',supported=True,admit=True,
                             contextual=True,expire=True,world_cut=True,course_policy=course_policy)
