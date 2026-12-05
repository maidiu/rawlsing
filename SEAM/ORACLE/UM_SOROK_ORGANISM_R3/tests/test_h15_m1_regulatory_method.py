"""A-F02: actual routine revision, lived consequences, later method and revision."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.historical_routine_reorganization import method_standing
from um_sorok_organism.routine_sources import acquired_routine_processes
import test_h14_m2_contradictory_material_life as h14

class RegulatoryMethod(unittest.TestCase):
    def arm(self,db,mode):
        ctl={'op':'WAIT','project':None,'phase':'initial','offers':[],'methods':[]}
        f=h14.ContradictoryMaterialLife()
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary day.'}
            if task=='actor_attempt':
                if p['actor']['id']=='mother':
                    for o in p.get('practical_options',[]):
                        if o['operation']==ctl['op'] and o.get('project_id')==ctl['project']:
                            return {'task':task,'practical_option_id':o['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']!='mother':return {'task':task,'candidates':[]}
                phase=ctl['phase'];cs=[]
                if phase in ('pause','resize','resume'):
                    wanted={'pause':'PRACTICE','resize':'CARE','resume':'PRACTICE'}[phase]
                    chosen={'pause':'PAUSE','resize':'RESIZE','resume':'RESUME'}[phase]
                    rows=[q for q in p.get('historically_possible_routine_revisions',[]) if q['basis']['operation']==wanted and chosen in q['allowed_modes']]
                    self.assertEqual(len(rows),1);q=rows[0];methods=q.get('historically_available_regulatory_methods',[])
                    ctl['methods'].append(deepcopy(methods))
                    if phase=='pause' or (methods and mode!='abstain'):
                        c={'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'mode':chosen,
                           'interpretive_hypothesis':'Consider the relation between my continuing commitments.'}
                        if chosen=='RESIZE':c['dose']={'hours_per_active_day':2.,'provisional_exposure_fraction':1.}
                        if phase!='pause':c['regulatory_method_ref']=methods[0]['method_ref']
                        if mode=='forged_use' and phase=='resize':c['regulatory_method_ref']='invented'
                        cs.append(c)
                if phase in ('form','revise_method'):
                    rows=p.get('historically_possible_regulatory_methods',[]);ctl['offers'].append(deepcopy(rows))
                    if rows and mode!='abstain':
                        q=rows[0] if phase=='form' else next(q for q in rows if q['prior_method_ref'])
                        c={'kind':'ACQUIRE_REFLECTIVE_REGULATION','routine_reorganization_basis_ref':q['basis_ref'],
                           'historical_source_ref':q['historical_source_ref'],'perceived_cue_ref':q['perceived_cue_ref'],
                           'future_operation':'REST','recruitment_polarity':'APPROACH' if phase=='form' else 'WITHHOLD',
                           'method_meaning':'Make room to reconsider commitments.' if phase=='form' else 'Do not automatically withdraw from other commitments.'}
                        if mode=='forged_formation':c['routine_reorganization_basis_ref']='invented'
                        cs.append(c)
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if phase=='initial' and q['basis']['operation'] in ('CARE','PRACTICE','REST'):
                        cs.append({'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,
                                   'hours_per_active_day':4.,'provisional_exposure_fraction':1.});break
                return {'task':task,'candidates':cs}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(str(db),semantic=svc)
        def state():return rt.ledger.actor('mother')[1]
        def forms():return [q for q in state()['forms'].values() if q.get('routine_reorganization_basis')]
        def selected(op,project,phase):
            ctl['phase']=phase;return f.select(rt,ctl,op,project)
        try:
            work=f.establish(rt,ctl);rt.background(10,f.processes(rt,work))
            selected('REST','recovery','pause')
            self.assertEqual(forms(),[])
            if mode!='no_period':
                period=rt.background(5,f.processes(rt,work))['period'];self.assertTrue(period['care_period_refs']);self.assertTrue(period['rest_recovery_refs'])
            # Equal own event without the independently realized period is not a method.
            before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
            if mode=='forged_formation':
                with self.assertRaisesRegex(InvalidDevelopment,'REGULATORY_METHOD_UNQUALIFIED_HISTORY'):selected('CARE','care','form')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
            selected('CARE','care','form')
            self.assertEqual(bool(ctl['offers'][-1]),mode!='no_period')
            active=mode not in ('no_period','abstain');self.assertEqual(len(forms()),int(active))
            first=deepcopy(forms()[0]) if active else None
            if active:
                self.assertTrue(method_standing(state(),first));broken=deepcopy(state());broken['evidence_paths']=[p for p in broken['evidence_paths'] if p['event']!=first['routine_reorganization_basis']['revision_event_ref']]
                self.assertFalse(method_standing(broken,first))
            rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
            before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
            if mode=='forged_use':
                with self.assertRaisesRegex(InvalidDevelopment,'LIVED_ROUTINE_REVISION_UNQUALIFIED_METHOD'):selected('REST','recovery','resize')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
            selected('REST','recovery','resize')
            self.assertEqual(bool(ctl['methods'][-1]),active)
            care=next(p for p in state()['projects'] if p['id']=='care')['recurrent_routines'][0]
            self.assertEqual(bool(care.get('revisions')),active)
            if active:
                self.assertEqual(care['revisions'][-1]['regulatory_method_ref'],first['id'])
                self.assertEqual(care['revisions'][-1]['effective_dose']['hours_per_active_day'],2.)
            p=rt.background(3,f.processes(rt,work))['period'];self.assertTrue(p['care_period_refs']);self.assertTrue(p['rest_recovery_refs'])
            if active:
                self.assertEqual(p['actor_time_claims']['mother'],14.)
                selected('REST','recovery','revise_method')
                fs=forms();self.assertEqual(len(fs),2);old,new=fs
                self.assertEqual(old['lifecycle'],'DORMANT');self.assertEqual(new['routine_reorganization_basis']['prior_method_ref'],old['id']);self.assertTrue(method_standing(state(),new))
                rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
                ctl.update(phase='quiet',op='REST',project='recovery')
                self.assertEqual(rt.step('mother')['attempt'],'WAIT') # the revised method has operative withholding
                selected('CARE','care','resume')
                culture=next(p for p in state()['projects'] if p['id']=='culture')['recurrent_routines'][0]
                self.assertEqual(culture['revisions'][-1]['mode'],'RESUME');self.assertEqual(culture['revisions'][-1]['regulatory_method_ref'],new['id'])
                # Actual competing claims now exceed finite hours; method not a planner.
                p=rt.background(2,f.processes(rt,work))['period'];self.assertFalse(p['supported_practice_doses'])
                self.assertTrue(p['situationally_withheld_processes']);self.assertEqual(len(forms()),2)
            else:self.assertEqual(len(forms()),0)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_recursive_method_and_later_actual_revision(self):
        for mode in ('formed','abstain','no_period'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
    def test_forged_source_and_method_atomic_refusal(self):
        for mode in ('forged_formation','forged_use'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
