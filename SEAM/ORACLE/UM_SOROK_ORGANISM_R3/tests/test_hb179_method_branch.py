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

class HB179_MethodBranch(unittest.TestCase):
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
                if phase in ('pause','resize','resume','change-dose','reuse-dose','forged-application','mixed-application','explicit-dose','abstain-dose','branch-use','branch-forge'):
                    wanted={'pause':'PRACTICE','resize':'CARE','resume':'PRACTICE','change-dose':'CARE','reuse-dose':'CARE','forged-application':'CARE','mixed-application':'CARE','explicit-dose':'CARE','abstain-dose':'CARE','branch-use':'CARE','branch-forge':'CARE'}[phase]
                    chosen={'pause':'PAUSE','resize':'RESIZE','resume':'RESUME','change-dose':'RESIZE','reuse-dose':'RESIZE','forged-application':'RESIZE','mixed-application':'RESIZE','explicit-dose':'RESIZE','abstain-dose':'RESIZE','branch-use':'RESIZE','branch-forge':'RESIZE'}[phase]
                    if phase=='resume' and mode in ('resized_reentry','no_method_reentry','forged_reentry','dormant_reentry','denied_reentry'):chosen='RESIZE'
                    rows=[q for q in p.get('historically_possible_routine_revisions',[]) if q['basis']['operation']==wanted and chosen in q['allowed_modes']]
                    self.assertEqual(len(rows),1);q=rows[0];methods=q.get('historically_available_regulatory_methods',[])
                    ctl['methods'].append(deepcopy(methods))
                    if phase=='pause' or (methods and mode!='abstain'):
                        c={'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'mode':chosen,
                           'interpretive_hypothesis':'Consider the relation between my continuing commitments.'}
                        if chosen=='RESIZE':c['dose']={'hours_per_active_day':3. if phase=='resume' and mode=='denied_reentry' else 2.,'provisional_exposure_fraction':1.}
                        if phase!='pause':c['regulatory_method_ref']=methods[0]['method_ref']
                        if phase in ('branch-use','branch-forge'):
                            c['dose']['hours_per_active_day']=3.
                            c['regulatory_method_ref']=ctl['first_method'] if phase=='branch-use' else ctl['new_method']
                        if phase=='resume' and mode=='no_method_reentry':c.pop('regulatory_method_ref')
                        if phase=='resume' and mode=='forged_reentry':c['regulatory_method_ref']='invented'
                        if phase=='resume' and mode=='dormant_reentry':c['regulatory_method_ref']=ctl['first_method']
                        if mode=='forged_use' and phase=='resize':c['regulatory_method_ref']='invented'
                        if mode=='reuse' and phase=='resize':c.pop('interpretive_hypothesis')
                        if phase=='change-dose':
                            c.pop('regulatory_method_ref');c['dose']['hours_per_active_day']=3.
                        if phase in ('reuse-dose','forged-application','mixed-application'):
                            m,=methods;app,=[x for x in m.get('reusable_applications',[]) if x['dose']['hours_per_active_day']==2.]
                            c={'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'regulatory_method_ref':m['method_ref'],
                               'reuse_application_ref':'forged' if phase=='forged-application' else app['application_ref']}
                            if phase=='mixed-application':c['dose']={'hours_per_active_day':1.,'provisional_exposure_fraction':1.}
                        if phase=='explicit-dose':c['interpretive_hypothesis']='Make room to reconsider commitments.'
                        if phase=='abstain-dose':c=None
                        if c is not None:cs.append(c)
                        if phase in ('reuse-dose','explicit-dose'):ctl[phase+'_bytes']=len(__import__('um_sorok_organism.types',fromlist=['canonical']).canonical(c).encode())
                if phase in ('form','revise_method'):
                    rows=p.get('historically_possible_regulatory_methods',[]);ctl['offers'].append(deepcopy(rows))
                    if rows and mode!='abstain':
                        q=rows[0] if phase=='form' else next(q for q in rows if q['prior_method_ref'])
                        c={'kind':'ACQUIRE_REFLECTIVE_REGULATION','routine_reorganization_basis_ref':q['basis_ref'],
                           'historical_source_ref':q['historical_source_ref'],'perceived_cue_ref':q['perceived_cue_ref'],
                           'future_operation':'REST','recruitment_polarity':'APPROACH' if phase=='form' else 'WITHHOLD',
                           'method_meaning':'Make room to reconsider commitments.' if phase=='form' else 'Do not automatically withdraw from other commitments.'}
                        if phase=='revise_method' and mode in ('retain','forge-disposition','explicit-supersede'):
                            c['prior_method_disposition']={'retain':'RETAIN','forge-disposition':'REACTIVATE','explicit-supersede':'SUPERSEDE'}[mode]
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
            if first:ctl['first_method']=first['id']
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
            if mode=='reuse':
                from um_sorok_organism.historical_routine_reorganization import exercised_method_source_rows
                from um_sorok_organism.types import canonical
                old=deepcopy(care['revisions'][-1]);self.assertEqual(old['interpretive_hypothesis'],first['content']);self.assertIn('retained_regulatory_meaning',old)
                # Same capacity, freshly chosen independent variation; no new acquisition.
                selected('REST','recovery','change-dose');self.assertEqual(len(forms()),1)
                r=next(p for p in state()['projects'] if p['id']=='care')['recurrent_routines'][0]
                self.assertEqual(r['revisions'][-1]['effective_dose']['hours_per_active_day'],3.)
                varied=rt.background(1,f.processes(rt,work))['period'];self.assertEqual(varied['actor_time_claims']['mother'],15.)
                rt.close()
                import shutil
                alternatives={}
                for phase in ('explicit-dose','abstain-dose'):
                    branch=Path(str(db)+'-'+phase);shutil.copyfile(db,branch);rt=ConstitutiveRuntime(str(branch),semantic=svc)
                    selected('REST','recovery',phase)
                    p0=rt.background(2,f.processes(rt,work))['period']
                    alternatives[phase]=(p0['actor_time_claims']['mother'],rt.ledger.actor('mother')[1]['body'],rt.ledger.actor('nadia')[1]['body'],rt.ledger.world()[1]['accounts'])
                    self.assertEqual(len(forms()),1);rt.close()
                rt=ConstitutiveRuntime(str(db),semantic=svc)
                for phase,error in [('forged-application','UNQUALIFIED_APPLICATION'),('mixed-application','INVALID_FIELDS')]:
                    snap=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                    with self.assertRaisesRegex(InvalidDevelopment,error):selected('REST','recovery',phase)
                    self.assertEqual(snap,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                selected('REST','recovery','reuse-dose')
                r=next(p for p in state()['projects'] if p['id']=='care')['recurrent_routines'][0];rev=r['revisions'][-1];app=rev['reused_regulatory_application']
                self.assertEqual(rev['effective_dose'],old['effective_dose']);self.assertEqual(app['prior_revision_ref'],old['id']);self.assertEqual(app['prior_period_ref'],p['id']);self.assertEqual(rev['interpretive_hypothesis'],first['content']);self.assertEqual(len(forms()),1)
                self.assertEqual(r['revisions'][0],old)
                p2=rt.background(2,f.processes(rt,work))['period'];self.assertTrue(p2['care_period_refs']);self.assertEqual(p2['actor_time_claims']['mother'],14.)
                self.assertEqual((p2['actor_time_claims']['mother'],rt.ledger.actor('mother')[1]['body'],rt.ledger.actor('nadia')[1]['body'],rt.ledger.world()[1]['accounts']),alternatives['explicit-dose'])
                self.assertEqual(alternatives['abstain-dose'][0],15.);self.assertLess(ctl['reuse-dose_bytes'],ctl['explicit-dose_bytes'])
                print('SELECTED_CANDIDATE_BYTES',ctl['reuse-dose_bytes'],ctl['explicit-dose_bytes'],'equal actual accounts, bodies and time; abstain 15h',flush=True)
                rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc);a=state();now=rt.ledger.world()[1]['clock']+1
                uses=exercised_method_source_rows(a,first,'workshop',now)
                self.assertIn(rev['id'],{x['revision_ref'] for x in uses});self.assertTrue(method_standing(a,first))
                bad=deepcopy(a);row=next(p for p in bad['projects'] if p['id']=='care')['recurrent_routines'][0];row['modeled_course_receipts']=[q for q in row['modeled_course_receipts'] if q['period_ref']!=app['prior_period_ref']]
                self.assertNotIn(rev['id'],{x['revision_ref'] for x in exercised_method_source_rows(bad,first,'workshop',now)});self.assertTrue(method_standing(bad,first))
                # Later novelty can still use the reproduced method as historical material.
                selected('REST','recovery','revise_method');fs=forms();self.assertEqual(len(fs),2);new=fs[-1];self.assertEqual(new['routine_reorganization_basis']['prior_method_ref'],first['id']);self.assertTrue(method_standing(state(),new))
                self.assertEqual(new['routine_reorganization_basis']['revision_ref'],rev['id'])
                bad=deepcopy(state());row=next(p for p in bad['projects'] if p['id']=='care')['recurrent_routines'][0];row['modeled_course_receipts']=[q for q in row['modeled_course_receipts'] if q['period_ref']!=app['prior_period_ref']]
                self.assertFalse(method_standing(bad,new));self.assertTrue(method_standing(bad,first));self.assertTrue(rt.verify()['valid'])
                print('HISTORICALLY_REUSED_METHOD',first['id'],'settled',p2['actor_time_claims']['mother'],'new_method',new['id'],flush=True)
                return
            if active:
                self.assertEqual(p['actor_time_claims']['mother'],14.)
                if mode=='forge-disposition':
                    before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                    with self.assertRaisesRegex(InvalidDevelopment,'REGULATORY_METHOD_INVALID_PARENT_DISPOSITION'):
                        selected('REST','recovery','revise_method')
                    self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
                selected('REST','recovery','revise_method')
                fs=forms();self.assertEqual(len(fs),2);old,new=fs
                if mode in ('retain','baseline','explicit-supersede'):
                    self.assertEqual(old['lifecycle'],'ACTIVE' if mode=='retain' else 'DORMANT')
                    self.assertEqual(new['routine_reorganization_basis']['prior_method_ref'],old['id'])
                    self.assertTrue(method_standing(state(),old));self.assertTrue(method_standing(state(),new))
                    ctl['new_method']=new['id'];rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
                    selected('CARE','care','branch-use')
                    self.assertEqual([m['method_ref'] for m in ctl['methods'][-1]],[old['id']] if mode=='retain' else [])
                    care=next(p for p in state()['projects'] if p['id']=='care')['recurrent_routines'][0]
                    self.assertEqual(care['revisions'][-1]['effective_dose']['hours_per_active_day'],3. if mode=='retain' else 2.)
                    p2=rt.background(2,f.processes(rt,work))['period']
                    self.assertEqual(p2['actor_time_claims']['mother'],15. if mode=='retain' else 14.)
                    self.assertTrue(p2['care_period_refs']);self.assertTrue(rt.verify()['valid'])
                    from um_sorok_organism.historical_routine_reorganization import exercised_method_source_rows
                    if mode=='retain':
                        self.assertEqual(care['revisions'][-1]['regulatory_method_ref'],old['id'])
                        a=state();now=rt.ledger.world()[1]['clock']+1
                        uses=exercised_method_source_rows(a,old,'workshop',now)
                        self.assertIn(care['revisions'][-1]['id'],{x['revision_ref'] for x in uses})
                        broken=deepcopy(a);broken['evidence_paths']=[p for p in broken['evidence_paths'] if p['event']!=old['routine_reorganization_basis']['revision_event_ref']]
                        self.assertFalse(method_standing(broken,old));self.assertFalse(method_standing(broken,new))
                        self.assertFalse(exercised_method_source_rows(broken,old,'workshop',now))
                        before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                        with self.assertRaisesRegex(InvalidDevelopment,'LIVED_ROUTINE_REVISION_UNQUALIFIED_METHOD'):
                            selected('CARE','care','branch-forge')
                        self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                    print('HB179',mode,'parent',old['lifecycle'],'care hours',care['revisions'][-1]['effective_dose']['hours_per_active_day'],'settled actor hours',p2['actor_time_claims']['mother'],flush=True)
                    return
                self.assertEqual(old['lifecycle'],'DORMANT');self.assertEqual(new['routine_reorganization_basis']['prior_method_ref'],old['id']);self.assertTrue(method_standing(state(),new))
                rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
                ctl.update(phase='quiet',op='REST',project='recovery')
                self.assertEqual(rt.step('mother')['attempt'],'WAIT') # the revised method has operative withholding
                if mode in ('forged_reentry','dormant_reentry'):
                    before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
                    with self.assertRaisesRegex(InvalidDevelopment,'LIVED_ROUTINE_REVISION_UNQUALIFIED_METHOD'):selected('CARE','care','resume')
                    self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
                selected('CARE','care','resume')
                culture=next(p for p in state()['projects'] if p['id']=='culture')['recurrent_routines'][0]
                resized=mode in ('resized_reentry','no_method_reentry','denied_reentry')
                self.assertEqual(culture['revisions'][-1]['mode'],'RESIZE' if resized else 'RESUME')
                if mode=='no_method_reentry':self.assertNotIn('regulatory_method_ref',culture['revisions'][-1])
                else:self.assertEqual(culture['revisions'][-1]['regulatory_method_ref'],new['id'])
                # Actual competing claims remain independently settled.
                p=rt.background(2,f.processes(rt,work))['period']
                if resized:
                    from um_sorok_organism.routine_sources import resolve_routine_revision_material_application
                    app=next(a for a in p['routine_revision_material_applications'] if a['project_ref']=='culture')
                    self.assertEqual(app['revision_ref'],culture['revisions'][-1]['id'])
                    settled=mode!='denied_reentry'
                    self.assertEqual(app['disposition'],'REVISED_DOSE_SETTLED' if settled else 'WITHHELD_UNDER_INDEPENDENT_OR_OTHER_CONDITION')
                    self.assertEqual(bool(p['supported_practice_doses']),settled)
                    if settled:self.assertEqual(p['actor_time_claims']['mother'],16.)
                    world=rt.ledger.world()[1];self.assertEqual(resolve_routine_revision_material_application(world,state(),app['id']),app)
                    # All previous exact method ancestors remain resolvable; no
                    # update to historical receipt digests to fit the new version.
                    self.assertTrue(method_standing(state(),new));self.assertTrue(method_standing(state(),old))
                    rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
                    self.assertEqual(resolve_routine_revision_material_application(rt.ledger.world()[1],state(),app['id']),app)
                else:
                    self.assertFalse(p['supported_practice_doses']);self.assertTrue(p['situationally_withheld_processes'])
                self.assertEqual(len(forms()),2)
            else:self.assertEqual(len(forms()),0)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_actual_parent_branch(self):
        for mode in ('baseline','retain','explicit-supersede','forge-disposition'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
    def test_unmodified_baseline_only(self):
        with tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life','baseline')
