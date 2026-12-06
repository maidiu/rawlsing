"""A continuing child may differentiate an acquired meaning after the same
course yields a changed personally received appearance. Not a belief oracle.
"""
import shutil,tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.material_objects import apparent_material_condition
import test_h18_m1_developmental_reconstitution as h18
import test_h19_m1_cross_setting_regulation as h19
import test_h20_m1_exercised_formation as h20


class ContraryEncounter(unittest.TestCase):
    def test_changed_lived_course_can_differentiate_without_erasing(self):
        def cont(db):
            h19.CrossSettingRegulation().continue_child(db,lambda d:h20.FurtherInquiry().inquiry_course(d,self.changed_course,modes=('admit',)))
        h18.DevelopmentalReconstitution().child_course(cont)

    def changed_course(self,base,obj,pid):
        ctl={'phase':'observe','mode':'admit','offers':[]}
        def policy(task,p):
            aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid!='nadia':return {'task':task,'action':'REST'}
                if ctl['phase']=='later' and ctl['mode']!='continue':
                    opts=[o for o in p['options'] if o['action']=='INSPECT']
                    if any(o.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION' for o in opts):return {'task':task,'action':'WAIT'}
                q,=[q for q in p['practical_options'] if q.get('project_id')==pid and q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==obj]
                return {'task':task,'practical_option_id':q['option_id']}
            self.assertEqual(task,'development')
            if aid!='nadia' or ctl['phase']!='observe':return {'task':task,'candidates':[]}
            rows=[q for q in p.get('historically_possible_changed_formed_encounters',[]) if q['source_form_ref']=='comparison-form'];ctl['offers'].append(deepcopy(rows))
            if not rows or ctl['mode']=='abstain':return {'task':task,'candidates':[]}
            q,=rows
            return {'task':task,'candidates':[{'kind':'DIFFERENTIATE','form':{'id':'changed-comparison','kind':'TENSION','content':'Looking again matters, but what I saw before may not settle what is here now.','cues':['material_object'],'enables':['INSPECT'],'scope':{'locations':['home']},'tendencies':[{'action':'INSPECT','polarity':'APPROACH','cue_terms':['material_object']},{'action':'INSPECT','polarity':'WITHHOLD','cue_terms':['material_object']}]},'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':['comparison-form'],'exercised_form_source_refs':['comparison-form'],'changed_encounter_basis_ref':q['basis_ref'] if ctl['mode']!='forge' else 'forged'},'source_links':[{'source_form_ref':'comparison-form','relation':'REVALUES'}],'activity_refs':[pid]}]}
        def rt(db):return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def state(r):return r.ledger.actor('nadia')[1]
        def world(r):return r.ledger.world()[1]
        def read(r,a=None):
            a=state(r) if a is None else a
            return compose(materialize(a,world(r)),actor_access(a,world(r)))
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','continue','abstain','unchanged','injected','forge'):
                with self.subTest(mode=mode):
                    db=Path(d)/(mode+'.db');shutil.copyfile(base,db);r=rt(db);ctl.update(mode=mode,phase='observe',offers=[])
                    try:
                        initial=state(r);old=deepcopy(initial['forms']['comparison-form']);oldprojects={p['id'] for p in initial['projects']}
                        orig=world(r)['material_objects'][obj];before=apparent_material_condition(orig['condition']);stock=world(r)['sites']['home']['stock']
                        self.assertEqual(r.step('father',requested_action='REST')['status'],'PERFORMED')
                        if mode!='unchanged':
                            result=r.step('father',requested_action='REPAIR',object_ref=obj)
                            self.assertEqual(result['status'],'PERFORMED',result)
                            self.assertEqual(world(r)['sites']['home']['stock'],stock-1)
                            self.assertNotEqual(apparent_material_condition(world(r)['material_objects'][obj]['condition']),before)
                        else:
                            self.assertEqual(r.step('father',requested_action='WAIT')['status'],'PERFORMED')
                        if mode=='forge':
                            snap=(world(r),r.ledger.actors(),r.verify()['events'])
                            with self.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_CHANGED_ENCOUNTER'):r.step('nadia')
                            self.assertEqual((world(r),r.ledger.actors(),r.verify()['events']),snap);continue
                        observed=(r.step('nadia',requested_action='INSPECT',object_ref=obj) if mode=='injected' else r.step('nadia'));self.assertEqual((observed['attempt'],observed['status']),('INSPECT','PERFORMED'),observed)
                        self.assertEqual(bool(ctl['offers'][-1]),mode not in ('unchanged','injected'))
                        a=state(r);formed=mode in ('admit','continue');self.assertEqual('changed-comparison' in a['forms'],formed)
                        self.assertEqual(a['forms']['comparison-form'],old);self.assertTrue(historical_form_standing(a,old))
                        if formed:
                            f=a['forms']['changed-comparison'];b=f['historical_formation']['changed_encounter_basis'];self.assertTrue(historical_form_standing(a,f))
                            self.assertEqual(b['object_ref'],obj);self.assertNotEqual(b['earlier_receipt']['appearance'],b['later_receipt']['appearance'])
                            self.assertEqual(b['prior_use']['project_ref'],pid);self.assertEqual(b['later_use']['project_ref'],pid)
                            broken=deepcopy(a);broken['object_encounters']=[q for q in broken['object_encounters'] if q['id']!=b['earlier_receipt']['encounter_ref']]
                            self.assertFalse(historical_form_standing(broken,f));self.assertTrue(historical_form_standing(broken,old))
                            absent=deepcopy(a);absent['forms']['changed-comparison']['historical_formation'].pop('changed_encounter_basis');self.assertFalse(historical_form_standing(absent,absent['forms']['changed-comparison']))
                            self.assertFalse(any('changed-comparison' in x.get('withhold',[]) for x in read(r,broken).antagonisms))
                            self.assertTrue(any('changed-comparison' in x.get('approach',[]) and 'changed-comparison' in x.get('withhold',[]) for x in read(r).antagonisms))
                        snapshot=(world(r),r.ledger.actors());r.close();r=rt(db)
                        self.assertEqual((world(r),r.ledger.actors()),snapshot)
                        ctl['phase']='later';later=r.step('nadia');self.assertEqual((later['attempt'],later['status']),('WAIT' if mode=='admit' else 'INSPECT','PERFORMED'),later)
                        self.assertEqual({p['id'] for p in state(r)['projects']},oldprojects);self.assertEqual(world(r)['material_objects'][obj]['owner'],orig['owner']);self.assertTrue(r.verify()['valid'])
                        if formed:
                            self.assertTrue(historical_form_standing(state(r),state(r)['forms']['changed-comparison']))
                            self.assertEqual(state(r)['forms']['comparison-form'],old)
                        print('H21 contrary encounter',mode,'formed',formed,'later',later['attempt'],later['status'],flush=True)
                    finally:r.close()
