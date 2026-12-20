"""Actual H19 childhood: a formed expressive course becomes a historical
ingredient of a different inquiry. Objective access and uptake remain independent.
Controlled callback, explicit fictional permission premises and requested adult production.
"""
import shutil,tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.historical_formation import historical_form_standing,exercised_formation_source_rows
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.material_objects import material_objects_present
from test_h21_m2_particular_access import issue_access
import test_h18_m1_developmental_reconstitution as h18
import test_h19_m1_cross_setting_regulation as h19


class FurtherInquiry(unittest.TestCase):
    def test_exercised_cultural_form_qualifies_further_inquiry(self):
        def continuation(db):
            h19.CrossSettingRegulation().continue_child(db,self.inquiry_course)
        h18.DevelopmentalReconstitution().child_course(continuation)

    def inquiry_course(self,base,continuation=None,modes=('admit','abstain','expired','forge')):
        ctl={'phase':'quiet','obj':None,'end':None,'project':None,'mode':'admit','offers':[]}
        def policy(task,p):
            aid=p.get('actor',{}).get('id');phase=ctl['phase']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid!='nadia':return {'task':task,'action':'REST'}
                if phase=='trial':
                    q,=[q for q in p.get('possible_end_trials',[]) if q['possible_end_ref']==ctl['end'] and q['operation']=='INSPECT']
                    return {'task':task,'action':'INSPECT','possible_end_trial_id':q['trial_id']}
                if phase in ('inspect','takeup','form','later','independent_later'):
                    if phase=='later':
                        courses=[c for o in p['options'] if o['action']=='INSPECT' for c in o.get('project_courses',[]) if c['project_id']==ctl['project']]
                        if not any('FORM_LINK:comparison-form' in c.get('recruitment_basis',[]) for c in courses):
                            return {'task':task,'action':'WAIT'}
                    rows=[q for q in p['practical_options'] if q['operation']=='INSPECT'
                          and q['world_request'].get('material_object_ref')==ctl['obj']
                          and (q.get('project_id')==ctl['project'] if phase in ('form','later','independent_later') else
                               q.get('project_id') is None and q.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE')]
                    self.assertEqual(len(rows),1,rows);return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'REST'}
            self.assertEqual(task,'development')
            if aid!='nadia':return {'task':task,'candidates':[]}
            if phase=='inspect':
                q,=[q for q in p.get('historically_possible_cross_object_significance',[]) if q['world_material_object_ref']==ctl['obj']]
                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':q['source_cue_ref'],
                    'origin_material_object_ref':q['world_material_object_ref'],'incidental_object_end_basis':q['incidental_object_end_basis'],
                    'possible_object':'Look again at this other object','possible_means':['INSPECT'],'cue_terms':['material_object']}]}
            if phase=='takeup':
                q,=[q for q in p.get('historically_possible_incidental_takeup',[]) if q['possible_end_ref']==ctl['end']]
                return {'task':task,'candidates':[{'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':q['possible_end_ref'],
                    'later_perceived_cue_ref':q['later_perceived_cue_ref'],'incidental_takeup_basis':q,'means':['INSPECT']}]}
            if phase=='form':
                offers=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='new-cultural-form']
                ctl['offers'].append(deepcopy(offers));self.assertEqual(len(offers),1,offers)
                if ctl['mode']=='abstain':return {'task':task,'candidates':[]}
                q=offers[0];self.assertEqual(q['exercised_operation'],'SPEAK')
                prior=q['prior_episode_ref'] if ctl['mode']!='forge' else ctl['unrelated_episode']
                sign,=[s for s in p['experience']['perceived_cues'] if s.get('kind')=='performed_inspect' and s.get('source_actor')=='nadia' and s.get('material_object_ref')==ctl['obj']]
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'form':{'id':'comparison-form','kind':'MEDIATOR','content':'Showing the earlier thing to someone makes looking closely at this other thing matter differently.',
                            'cues':['material_object'],'enables':['INSPECT'],'scope':{'locations':['home']}},
                    'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[sign['id']],
                        'prior_episode_refs':[prior],'source_form_refs':['new-cultural-form'],'exercised_form_source_refs':['new-cultural-form']},
                    'source_links':[{'source_form_ref':'new-cultural-form','relation':'DERIVED_FROM'}],
                    'activity_refs':[ctl['project']]}]}
            return {'task':task,'candidates':[]}
        def runtime(path):return ConstitutiveRuntime(str(path),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def state(r):return r.ledger.actor('nadia')[1]
        def world(r):return r.ledger.world()[1]
        def composition(r,a=None):
            if a is None:a=state(r)
            return compose(materialize(a,world(r)),actor_access(a,world(r)))
        def course(r,a=None):
            return [q for o in composition(r,a).candidate_actions if o['action']=='INSPECT' for q in o.get('project_courses',[]) if q['project_id']==ctl['project']]
        def selected(r,phase):
            ctl['phase']=phase;result=r.step('nadia');self.assertEqual((result['attempt'],result['status']),('INSPECT','PERFORMED'),result);return result
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);seed=root/'seed.db';shutil.copyfile(base,seed);r=runtime(seed)
            try:
                a=state(r);source=a['forms']['new-cultural-form'];self.assertTrue(historical_form_standing(a,source))
                rows=exercised_formation_source_rows(a,source,'home',world(r)['clock']);self.assertTrue(rows,rows)
                self.assertEqual(rows[0]['operation'],'SPEAK');old=rows[0]
                ctl['unrelated_episode']=next(e['id'] for e in a['lived_genesis_episodes'] if e.get('actor_felt_attempt')=='SING')
                initial_projects={p['id'] for p in a['projects']}
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='REST')['status'],'PERFORMED')
                before=set(world(r)['material_objects']);stock=world(r)['sites']['home']['stock']
                self.assertEqual(r.step('father',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                new,=set(world(r)['material_objects'])-before;ctl['obj']=new
                self.assertEqual(world(r)['sites']['home']['stock'],stock-2)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
            for mode in modes:
                with self.subTest(mode=mode):
                    db=root/(mode+'.db');shutil.copyfile(seed,db);r=runtime(db);ctl.update(mode=mode,end=None,project=None,phase='quiet')
                    try:
                        now=world(r)['clock'];issue_access(r,new,'nadia',now,now+(4 if mode=='expired' else 20))
                        prior={e['id'] for e in state(r)['possible_ends']};selected(r,'inspect')
                        end,=[e for e in state(r)['possible_ends'] if e['id'] not in prior];ctl['end']=end['id']
                        selected(r,'trial');selected(r,'takeup')
                        inquiry,=[p for p in state(r)['projects'] if p['id'] not in initial_projects];ctl['project']=inquiry['id']
                        if mode=='forge':
                            snapshot=(world(r),r.ledger.actors(),r.verify()['events'])
                            with self.assertRaisesRegex(InvalidDevelopment,'UNEXERCISED_FORMATION_SOURCE'):selected(r,'form')
                            self.assertEqual((world(r),r.ledger.actors(),r.verify()['events']),snapshot);continue
                        selected(r,'form');formed=mode!='abstain';a=state(r)
                        self.assertEqual('comparison-form' in a['forms'],formed)
                        if formed:
                            f=a['forms']['comparison-form'];u,=f['historical_formation']['exercised_formation_uses']
                            self.assertEqual((u['source_form_ref'],u['episode_ref'],u['project_ref'],u['operation']),('new-cultural-form',old['episode_ref'],'new-cultural-activity','SPEAK'))
                            self.assertTrue(historical_form_standing(a,f));self.assertTrue(historical_form_standing(a,a['forms']['new-cultural-form']))
                            # The cultural form and independently acquired inquiry persist if
                            # the specific earlier performed-use witness is severed.
                            bad=deepcopy(a);p=next(p for p in bad['evidence_paths'] if p['event']==u['event_ref']);p.pop('pre_event_formed_course_sources_analytic_only')
                            self.assertFalse(historical_form_standing(bad,f));self.assertTrue(historical_form_standing(bad,bad['forms']['new-cultural-form']))
                            self.assertTrue(course(r,bad));self.assertFalse(any('FORM_LINK:comparison-form' in q.get('recruitment_basis',[]) for q in course(r,bad)))
                            # Explicit method ancestry of the earlier cultural form must
                            # remain qualified through the second formation as well.
                            bad=deepcopy(a);bad['forms']['new-cultural-form']['historical_formation'].pop('regulatory_method_uses')
                            self.assertFalse(historical_form_standing(bad,f))
                            self.assertTrue(course(r,bad))
                            self.assertFalse(any('FORM_LINK:comparison-form' in q.get('recruitment_basis',[]) for q in course(r,bad)))
                        snap=(world(r),r.ledger.actors());r.close();r=runtime(db)
                        self.assertEqual((world(r),r.ledger.actors()),snap)
                        self.assertTrue(course(r));ctl['phase']='later';later=r.step('nadia')
                        self.assertEqual(later['attempt'],'INSPECT' if formed else 'WAIT')
                        self.assertEqual(later['status'],'BLOCKED' if mode=='expired' else 'PERFORMED')
                        self.assertEqual({p['id'] for p in state(r)['projects']},initial_projects|{inquiry['id']})
                        if formed:self.assertTrue(historical_form_standing(state(r),state(r)['forms']['comparison-form']))
                        if mode=='abstain':selected(r,'independent_later')
                        self.assertTrue(r.verify()['valid'])
                        print('H20 further inquiry',mode,'formed',formed,'later',later['attempt'],later['status'],'nutrition',state(r)['body']['nutrition'],flush=True)
                        if continuation and mode=='admit':
                            r.close();continuation(db,ctl['obj'],ctl['project'])
                    finally:r.close()
