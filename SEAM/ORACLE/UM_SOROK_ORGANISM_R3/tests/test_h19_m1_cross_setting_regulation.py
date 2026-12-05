"""An exercised historical means can be re-recruited in another lived course.
Actual R66/H18 continuing child, independent material response and site-specific
practice, not automatic portability or a new subjective supervisor.
"""
import shutil
import unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.historical_routine_reorganization import (method_standing,
    cross_setting_method_basis, available_methods)
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.constitution import compose, materialize, actor_access
from um_sorok_organism.historical_symbolic_means import symbolic_basis_standing
import test_h18_m1_developmental_reconstitution as h18


class CrossSettingRegulation(unittest.TestCase):
    def test_continuing_child_recruits_exercised_method_at_distinct_site(self):
        h18.DevelopmentalReconstitution().child_course(self.continue_child)

    def continue_child(self, db, after_culture=None):
        ctl={'phase':'establish','offers':[],'basis':None,'mode':'admit'}
        def policy(task,p):
            aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid=='mother' and p.get('requesting_actor')=='nadia':
                    return {'task':task,'action':'FEED'}
                if aid=='mother' and ctl['phase']=='receive_culture':
                    rows=[q for q in p.get('practical_options',[])
                          if q.get('grounds_status') in ('UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE','ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE')
                          and q.get('world_request',{}).get('material_object_ref')==ctl['object']]
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='nadia':
                    if ctl['phase']=='culture':
                        rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE'
                              and q.get('world_request',{}).get('material_object_ref')==ctl['object']]
                        self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                    if ctl['phase']=='speak_culture':
                        rows=[q for q in p.get('practical_options',[]) if q.get('project_id')=='new-cultural-activity' and q['operation']=='SPEAK']
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                    rows=[q for q in p.get('practical_options',[]) if q.get('project_id')
                          and q['operation']=='SING' and not q.get('invited_actor_refs')]
                    if rows:
                        self.assertEqual(len(rows),1)
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                return {'task':task,'action':'REST'}
            if task!='development':raise AssertionError(task)
            if aid=='mother' and ctl['phase']=='receive_culture':
                rows=[q for q in p.get('historically_possible_cultural_references',[]) if q.get('speaker_ref')=='nadia']
                return {'task':task,'candidates':rows}
            if aid!='nadia':return {'task':task,'candidates':[]}
            if ctl['phase']=='culture':
                sym=p.get('historically_qualified_symbolic_means_sources',[])
                self.assertTrue(sym);b=sym[-1]
                methods=[m for m in p.get('historically_exercised_regulatory_method_sources',[]) if m['method_ref']==ctl['method']]
                ctl['cultural_method_offers']=deepcopy(methods)
                mode=ctl['culture_mode']
                if mode=='abstain':return {'task':task,'candidates':[]}
                if mode=='dependent':self.assertEqual(len(methods),1)
                if mode=='forged_source':self.assertFalse(methods)
                sources=[ctl['method']] if mode in ('dependent','forged_source') else []
                prior=[methods[0]['prior_episode_ref']] if methods and mode=='dependent' else []
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'form':{'id':'new-cultural-form','kind':'MEDIATOR',
                            'content':'Leaving a little room for looking at this shape together.',
                            'cues':['material_object'],'enables':['SPEAK'],'scope':{'locations':['home']}},
                    'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[b['formation_sign_ref']],
                                       'prior_episode_refs':prior,'source_form_refs':sources},
                    **({'source_links':[{'source_form_ref':ctl['method'],'relation':'DERIVED_FROM'}]} if sources else {}),
                    'new_undertaking':{'id':'new-cultural-activity','object':'Show the familiar object to another person',
                        'motive':'Invite someone to look together','means':['SPEAK'],'symbolic_means_basis_ref':b['id']}}]}
            if ctl['phase']!='establish' and ctl['phase']!='use':return {'task':task,'candidates':[]}
            for q in p.get('historically_possible_recurrent_routines',[]):
                if q['basis']['operation']=='SING' and q['basis']['location']=='home':
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],
                        'window_days':60,'hours_per_active_day':2.,'provisional_exposure_fraction':1.}]}
            rows=[q for q in p.get('historically_possible_routine_revisions',[])
                  if q['basis']['location']=='home']
            if rows:
                self.assertEqual(len(rows),1);q=rows[0]
                methods=q.get('historically_available_regulatory_methods',[])
                ctl['offers'].append(deepcopy(methods));ctl['basis']=deepcopy(q['basis'])
                if ctl['phase']=='use' and ctl['mode']!='abstain':
                    ref='forged-method' if ctl['mode']=='forge' else ctl['method']
                    return {'task':task,'candidates':[{'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],
                        'mode':'RESIZE','dose':{'hours_per_active_day':1.,'provisional_exposure_fraction':1.},
                        'regulatory_method_ref':ref,'interpretive_hypothesis':'Keep singing in this setting at a different dose.'}]}
            return {'task':task,'candidates':[]}

        def runtime(path):return ConstitutiveRuntime(str(path),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def actor(rt):return rt.ledger.actor('nadia')[1]
        def world(rt):return rt.ledger.world()[1]
        def local(rt):
            rows=[r for p in actor(rt)['projects'] for r in p.get('recurrent_routines',[]) if r['location']=='home' and r['operation']=='SING']
            self.assertEqual(len(rows),1);return rows[0]
        def period(rt):
            rows=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
                  for p in acquired_routine_processes(world(rt)) if p['actor']=='nadia']
            return rt.background(1,rows)['period']
        def selected(rt):
            result=rt.step('nadia');self.assertEqual((result['attempt'],result['status']),('SING','PERFORMED'))
            self.assertEqual(result['selection_grade'],'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE')
        rt=runtime(db)
        try:
            a=actor(rt);forms=[f for f in a['forms'].values() if f.get('routine_reorganization_basis') and f['lifecycle']=='ACTIVE']
            self.assertEqual(len(forms),1);form=forms[0];ctl['method']=form['id'];self.assertTrue(method_standing(a,form))
            self.assertEqual(form['routine_reorganization_basis']['location'],'workshop')
            projects={p['id'] for p in a['projects']}
            self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            before=world(rt)['sites']['home']['food']
            self.assertEqual(rt.step('nadia',requested_action='SIGNAL',target='mother')['coactor'],'FEED')
            self.assertEqual(world(rt)['sites']['home']['food'],before-1)
            selected(rt);selected(rt)
            self.assertEqual(ctl['offers'][-1],[]) # no local settled practice yet
            ref=local(rt)['id'];initial_period=period(rt)
            self.assertEqual([(d['source_ref'],d['supported_hours']) for d in initial_period['supported_practice_doses']],[(ref,2.)])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        for mode in ('admit','abstain','forge'):
            with self.subTest(mode=mode):
                branch=Path(db).with_name('local-'+mode+'.db');shutil.copyfile(db,branch)
                rt=runtime(branch);ctl.update(phase='use',mode=mode)
                try:
                    if mode=='forge':
                        before=(world(rt),rt.ledger.actors(),rt.verify()['events'])
                        with self.assertRaises(InvalidDevelopment):selected(rt)
                        self.assertEqual((world(rt),rt.ledger.actors(),rt.verify()['events']),before)
                        continue
                    selected(rt);self.assertEqual(len(ctl['offers'][-1]),1)
                    self.assertTrue(ctl['offers'][-1][0]['requalified_at_new_site'])
                    a=actor(rt);f=a['forms'][ctl['method']];basis=ctl['basis'];transfer=cross_setting_method_basis(a,f,basis)
                    self.assertIsNotNone(transfer);self.assertEqual(transfer['local_period_ref'],initial_period['id'])
                    self.assertEqual(transfer['origin_location'],'workshop');self.assertEqual(transfer['location'],'home')
                    self.assertTrue(method_standing(a,f))
                    # Remove only each actually realized aggregate practice record,
                    # retaining nominal hours, all routine identities and the form.
                    for which in ('origin','local'):
                        bad=deepcopy(a);rid=transfer[which+'_routine_ref'];pid=transfer[which+'_period_ref']
                        r=next(r for project in bad['projects'] for r in project.get('recurrent_routines',[]) if r['id']==rid)
                        q=next(q for q in r['modeled_course_receipts'] if q['period_ref']==pid)
                        bad['practice_exposures']=[e for e in bad['practice_exposures'] if e['id'] not in q['own_aggregate_effect_refs']]
                        self.assertIsNone(cross_setting_method_basis(bad,f,basis))
                        self.assertFalse(available_methods(bad,basis))
                    # Prior method itself remains at its historical source site;
                    # new use does not silently expand its scope or alter ancestry.
                    self.assertEqual(f,form)
                    r=local(rt)
                    if mode=='admit':
                        rev=r['revisions'][-1]
                        self.assertEqual(rev['regulatory_method_transfer_basis'],transfer)
                        self.assertEqual(rev['regulatory_method_ref'],f['id'])
                        self.assertEqual(world(rt)['routine_source_registry'][ref]['revisions'][-1],rev)
                    else:self.assertFalse(r.get('revisions'))
                    snapshot=(world(rt),rt.ledger.actors());rt.close();rt=runtime(branch)
                    self.assertEqual((world(rt),rt.ledger.actors()),snapshot)
                    result=period(rt)
                    self.assertEqual(result['actor_time_claims']['nadia'],1. if mode=='admit' else 2.)
                    self.assertEqual([(d['source_ref'],d['supported_hours']) for d in result['supported_practice_doses']],[(ref,1. if mode=='admit' else 2.)])
                    self.assertEqual({p['id'] for p in actor(rt)['projects']},projects)
                    self.assertTrue(rt.verify()['valid'])
                    print('H19 local course',mode,'hours',result['actor_time_claims']['nadia'],'nutrition',actor(rt)['body']['nutrition'],'rest',actor(rt)['body']['rest'],flush=True)
                finally:rt.close()
                if mode!='forge':
                    for culture_mode in (('dependent','abstain') if mode=='admit' else ('forged_source','independent')):
                        with self.subTest(culture_mode=culture_mode):
                            cultural=Path(db).with_name('culture-'+culture_mode+'.db');shutil.copyfile(branch,cultural)
                            rt=runtime(cultural);ctl.update(phase='culture',culture_mode=culture_mode)
                            try:
                                a=actor(rt);w=world(rt);obj,=w['material_objects'];ctl['object']=obj
                                before=(w,rt.ledger.actors(),rt.verify()['events'])
                                if culture_mode=='forged_source':
                                    with self.assertRaisesRegex(InvalidDevelopment,'UNEXERCISED_REGULATORY_METHOD_SOURCE'):
                                        rt.step('nadia')
                                    self.assertEqual((world(rt),rt.ledger.actors(),rt.verify()['events']),before)
                                    continue
                                outcome=rt.step('nadia');self.assertEqual((outcome['attempt'],outcome['status']),('INSPECT','PERFORMED'))
                                self.assertEqual(bool(ctl['cultural_method_offers']),mode=='admit')
                                formed=culture_mode!='abstain'
                                self.assertEqual(any(p['id']=='new-cultural-activity' for p in actor(rt)['projects']),formed)
                                if formed:
                                    a=actor(rt);f=a['forms']['new-cultural-form'];p=next(p for p in a['projects'] if p['id']=='new-cultural-activity')
                                    self.assertTrue(symbolic_basis_standing(a,p['symbolic_means_basis']))
                                    uses=f['historical_formation'].get('regulatory_method_uses',[])
                                    self.assertEqual(bool(uses),culture_mode=='dependent')
                                    if uses:
                                        self.assertEqual(len(uses),1);u=uses[0]
                                        self.assertEqual(u['period_ref'],result['id']);self.assertEqual(u['routine_ref'],ref)
                                        self.assertEqual(p['historical_undertaking_basis']['regulatory_method_uses'],uses)
                                        def offered(person):
                                            composed=compose(materialize(person,world(rt)),actor_access(person,world(rt)))
                                            return [x for q in composed.candidate_actions for x in q.get('practical_alternatives',[]) if x.get('project_id')=='new-cultural-activity']
                                        # At the fresh post-formation clock, later world step is needed
                                        # before a formed project is eligible; test after cold reentry below.
                                # Ordinary rest here is a real requested activity, not a health reset.
                                ctl['phase']='quiet';rt.step('nadia',requested_action='REST')
                                snapshot=(world(rt),rt.ledger.actors());rt.close();rt=runtime(cultural)
                                self.assertEqual((world(rt),rt.ledger.actors()),snapshot)
                                if culture_mode=='dependent':
                                    a=actor(rt);self.assertTrue(offered(a));f=a['forms']['new-cultural-form'];u=f['historical_formation']['regulatory_method_uses'][0]
                                    r=next(r for p in a['projects'] for r in p.get('recurrent_routines',[]) if r['id']==ref)
                                    q=next(q for q in r['modeled_course_receipts'] if q['period_ref']==u['period_ref'])
                                    bad=deepcopy(a);bad['practice_exposures']=[e for e in bad['practice_exposures'] if e['id'] not in q['own_aggregate_effect_refs']]
                                    self.assertTrue(symbolic_basis_standing(bad,next(p for p in bad['projects'] if p['id']=='new-cultural-activity')['symbolic_means_basis']))
                                    self.assertTrue(method_standing(bad,bad['forms'][ctl['method']]))
                                    self.assertFalse(offered(bad))
                                    bad=deepcopy(a);bad['forms']['new-cultural-form']['historical_formation'].pop('regulatory_method_uses')
                                    self.assertFalse(offered(bad))
                                ctl['phase']='speak_culture';spoken=rt.step('nadia')
                                self.assertEqual(spoken['attempt'],'SPEAK' if formed else 'WAIT')
                                if formed:
                                    self.assertEqual(spoken['status'],'PERFORMED')
                                    self.assertTrue(any(x.get('actual_spoken_object_demonstration') and x.get('source_actor')=='nadia' and x.get('material_object_ref')==obj for x in world(rt)['cues']))
                                    # Independent Other receives and elects the distinct inquiry.
                                    ctl['phase']='receive_culture';received=rt.step('mother')
                                    self.assertEqual((received['attempt'],received['status']),('INSPECT','PERFORMED'))
                                    self.assertTrue(any(q.get('particular_speaker_ref')=='nadia' and q.get('object_ref')==obj for q in rt.ledger.actor('mother')[1]['cultural_reference_practices']))
                                self.assertEqual(len(actor(rt)['projects']),len(projects)+int(formed))
                                self.assertTrue(rt.verify()['valid'])
                                print('H19 cultural',culture_mode,'new_project',formed,'method_source',culture_mode=='dependent','selected',spoken['attempt'],flush=True)
                            finally:rt.close()

                            if after_culture and culture_mode=='dependent':after_culture(cultural)
