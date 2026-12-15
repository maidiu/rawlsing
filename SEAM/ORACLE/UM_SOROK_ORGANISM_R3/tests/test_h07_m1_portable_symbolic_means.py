"""Portable cultural means require prior actual use and new situated formation.

A new organization does not follow mechanically from an artifact loan.
Exercise the inherited newborn developmental path, then actual circulation.
"""
import tempfile
import unittest
import shutil
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, newborn, blank_world, copy
from um_sorok_organism.constitution import materialize, compose, actor_access
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.historical_symbolic_means import symbolic_basis_standing, symbolic_basis_available


class PortableSymbolicMeans(unittest.TestCase):
    def test_cross_setting_reconstitution_after_actual_artifact_circulation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);stage={'action':'SIGNAL','other':None,'reply':'SPEAK','formation':None}
            seen=[]
            def model(task,p):
                aid=p.get('actor',{}).get('id')
                if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
                if task=='development':
                    rows=p.get('historically_possible_social_vocal_development',[])+p.get('historically_possible_cultural_references',[])
                    mode=stage['formation']
                    if aid=='nadia' and mode:
                        sources=p.get('historically_qualified_symbolic_means_sources',[])
                        src=[b for b in sources if bool(b.get('transfer_kind'))==(mode!='initial')]
                        if mode=='return':src=[b for b in src if b.get('source_project_ref')=='new_setting_end']
                        if mode!='initial':seen.append(copy(src))
                        if src and mode not in ('abstain','no_prior'):
                            b=src[-1];loc=p['experience']['location'];name={'initial':'origin','return':'return_setting'}.get(mode,'new_setting')
                            rows.append({'kind':'ADD_FORM','form':{'id':name+'_form','kind':'MEDIATOR',
                                'content':'A situated invitation to look together.','cues':['material_object'],
                                'enables':['SPEAK'],'scope':{'locations':[loc]}},
                                'formation_basis':{'experience_ref':p['experience']['ref'],
                                     'cue_refs':[b['formation_sign_ref']],'prior_episode_refs':[],'source_form_refs':[]},
                                'new_undertaking':{'id':name+'_end','object':'this familiar shape in '+loc,
                                      'motive':'Let another person attend to it here.','means':['SPEAK'],
                                      'symbolic_means_basis_ref':b['id'] if mode!='forged' else 'fabricated'}})
                    return {'task':task,'candidates':rows}
                if task=='actor_attempt':
                    if p.get('requesting_actor'):return {'task':task,'action':stage['reply']}
                    if aid!='nadia':
                        loan=stage.get('loan')
                        if loan and aid==loan[0]:
                            rows=[o for o in p['practical_options'] if o.get('grounds_status')=='ACTOR_ACCESSIBLE_ARTIFACT_CUSTODY_COURSE'
                                  and o['operation']==loan[1] and o['world_request']['addressed_party_ref']==loan[2]]
                            self.assertEqual(len(rows),1)
                            return {'task':task,'practical_option_id':rows[0]['option_id']}
                        if aid=='visitor' and stage.get('visitor_inspect'):
                            rows=[o for o in p['practical_options'] if o.get('grounds_status')=='UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE']
                            if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'REST'}
                    action=stage['action']
                    if action in ('ORIGIN_SPEAK','NEW_SPEAK','RETURN_SPEAK'):
                        ref={'ORIGIN_SPEAK':'origin_end','NEW_SPEAK':'new_setting_end','RETURN_SPEAK':'return_setting_end'}[action]
                        rows=[o for o in p['practical_options'] if o.get('project_id')==ref and o['operation']=='SPEAK']
                        if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if action=='INSPECT':
                        rows=[o for o in p['practical_options'] if o.get('grounds_status') in (
                            'UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE','ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE')]
                        if not rows:rows=[o for o in p['practical_options'] if o.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE' and o['operation']=='INSPECT']
                        if stage['formation']=='return':
                            self.assertTrue(rows)
                            rows=sorted(rows,key=lambda o:o['option_id'])[:1]
                        self.assertEqual(len(rows),1)
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                    if action=='SIGNAL' and stage['other']:
                        rows=[o for o in p['practical_options'] if o.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION'
                              and o['world_request']['addressed_party_ref']==stage['other']]
                        self.assertEqual(len(rows),1)
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':action}
                raise AssertionError(task)
            def runtime(db):return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            def child(rt):return rt.ledger.actor('nadia')[1]
            def options(rt,person=None,world=None):
                a=person if person is not None else rt.ledger.actor('nadia')[1]
                w=world if world is not None else rt.ledger.world()[1]
                return compose(materialize(a,w),actor_access(a,w))
            baseline=root/'baseline.db';rt=runtime(baseline)
            try:
                adults=[adult('father','Father'),adult('mother','Mother')]
                for a in adults:a['projects']=[{'id':'vocal:'+a['id'],'object':'ordinary vocal and care activity',
                    'means':['SPEAK','FEED'],'priority':.2,'cue_terms':['home'],'status':'active'}]
                w=blank_world();w['institutions']['home_library']={'controls':'home','artifact_loan_charter':{
                    'id':'library-loan','source_ref':'fictional:library-loan','duration_ticks':60,
                    'lenders':['father'],'destinations':['home','workshop']}}
                w['sites']['home']['material_use_grants']=['father']
                rt.ledger.initialize(w,[newborn('nadia','Nadia'),*adults,adult('visitor','Visitor','workshop')],
                    source_seals=[('library_loan','FICTIONAL_WORLD_CONDITIONING',w['institutions']['home_library'])])
                rt.step('nadia')
                anchor=next(r['id'] for r in child(rt)['power_exercises'] if r.get('actor_selected_preproject_exercise'))
                w=rt.ledger.world()[1];source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia',
                    'location':'home','start_clock':w['clock'],'end_clock':w['clock']+180,'max_hours_per_active_day':1,
                    'description':'ordinary bodily exploration','operation':'SIGNAL','preproject_exercise_ref':anchor})
                rt.background(180,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','source_ref':source['source_ref'],
                    'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':'SIGNAL',
                    'mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':anchor}])
                stage.update(other='father',reply='FEED');self.assertEqual(rt.step('nadia')['coactor'],'FEED')
                stage['reply']='SPEAK';rt.step('nadia');rt.background(14);stage['other']='mother';rt.step('nadia')
                rt.background(450-child(rt)['age_days'])
                for i in range(4):
                    stage.update(action='REST',other=None);rt.step('nadia');rt.step('father');rt.step('mother')
                    stage.update(action='SIGNAL',other='father' if i%2==0 else 'mother');rt.step('nadia');rt.background(14)
                self.assertEqual(child(rt)['projects'],[])
                self.assertEqual(rt.step('father',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                obj=next(iter(rt.ledger.world()[1]['material_objects']))
                self.assertEqual(rt.step('father',requested_action='SPEAK',object_ref=obj)['status'],'PERFORMED')
                stage.update(action='INSPECT',other=None);self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                stage.update(action='SING');self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                stage.update(action='INSPECT',formation='initial');self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                self.assertEqual(len(child(rt)['projects']),1)
                original=copy(child(rt)['projects'][0]['symbolic_means_basis'])
                self.assertTrue(symbolic_basis_standing(child(rt),original))
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            for mode in ('formed','abstain','no_prior','forged'):
                with self.subTest(mode=mode):
                    db=root/(mode+'.db');shutil.copyfile(baseline,db);rt=runtime(db)
                    try:
                        stage.update(formation=None,loan=None,visitor_inspect=False,action='REST')
                        rt.step('nadia')
                        if mode!='no_prior':
                            stage['action']='ORIGIN_SPEAK';self.assertEqual(rt.step('nadia')['attempt'],'SPEAK')
                        # The caregiver independently moves to a familiar site and returns.
                        for dest in ('workshop','home'):
                            self.assertEqual(rt.step('mother',requested_action='MOVE',object_ref=dest)['status'],'PERFORMED')
                        rt.step('mother');rt.step('father')
                        for aid,op,target in (('father','OFFER_ARTIFACT_LOAN','mother'),('mother','ACCEPT_ARTIFACT_LOAN','father'),('mother','CARRY_ARTIFACT','workshop')):
                            stage['loan']=(aid,op,target);res=rt.step(aid);self.assertEqual(res['attempt'],op);self.assertEqual(res['status'],'PERFORMED')
                            self.assertEqual(res['selection_grade'],'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE')
                        stage['loan']=None
                        w=rt.ledger.world()[1];self.assertEqual(w['material_objects'][obj]['location'],'workshop')
                        self.assertTrue(symbolic_basis_standing(child(rt),original))
                        self.assertFalse(any(a.get('project_id')=='origin_end' for o in options(rt).candidate_actions for a in o.get('practical_alternatives',[])))
                        stage.update(action='REST');rt.step('nadia')
                        self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                        self.assertFalse(symbolic_basis_available(materialize(child(rt),rt.ledger.world()[1]),actor_access(child(rt),rt.ledger.world()[1]),original))
                        stage.update(action='INSPECT',formation=mode);seen.clear()
                        if mode=='forged':
                            before=rt.ledger.actors(),rt.ledger.world(),rt.verify()['events']
                            with self.assertRaisesRegex(InvalidDevelopment,'H01_SYMBOLIC_MEANS_UNQUALIFIED_SOURCE'):rt.step('nadia')
                            self.assertEqual(before,(rt.ledger.actors(),rt.ledger.world(),rt.verify()['events']));continue
                        self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                        self.assertEqual(bool(seen and seen[-1]),mode!='no_prior')
                        self.assertEqual(len(child(rt)['projects']),2 if mode=='formed' else 1)
                        stage.update(formation=None,action='REST');rt.step('nadia')
                        stage.update(action='NEW_SPEAK')
                    finally:rt.close()
                    rt=runtime(db)
                    try:
                        if mode=='formed':
                            a=child(rt);new=next(p['symbolic_means_basis'] for p in a['projects'] if p['id']=='new_setting_end')
                            self.assertEqual(new['source_symbolic_basis_ref'],original['id'])
                            self.assertTrue(symbolic_basis_standing(a,new))
                            # Severed prior exercised practice, form, or precise cultural ancestry
                            # defeats the later new course even when the current object remains.
                            for field in ('cultural_reference_practices','forms','lived_genesis_episodes'):
                                bad=copy(a)
                                if field=='forms':bad[field].pop('origin_form')
                                else:bad[field]=[]
                                self.assertFalse(any(q.get('project_id')=='new_setting_end' for o in options(rt,bad).candidate_actions for q in o.get('practical_alternatives',[])))
                        res=rt.step('nadia');self.assertEqual(res['attempt'],'SPEAK' if mode=='formed' else 'WAIT')
                        if mode=='formed':
                            self.assertEqual(res['status'],'PERFORMED')
                            stage['visitor_inspect']=True;self.assertEqual(rt.step('visitor')['status'],'PERFORMED')
                            self.assertTrue(any(x['particular_speaker_ref']=='nadia' and x['object_ref']==obj for x in rt.snapshot('visitor')['cultural_reference_practices']))
                            # The independently owned artifact actually returns.
                            # Neither circulation nor earlier standing creates a new end.
                            stage['visitor_inspect']=False
                            for op,target in (('CARRY_ARTIFACT','home'),('RETURN_ARTIFACT_LOAN','father')):
                                stage['loan']=('mother',op,target);returned=rt.step('mother')
                                self.assertEqual(returned['attempt'],op)
                                self.assertEqual(returned['status'],'PERFORMED')
                                self.assertEqual(returned['selection_grade'],'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE')
                            stage.update(loan=None,action='REST',formation=None)
                            rt.step('nadia')
                            self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                            self.assertEqual(rt.ledger.world()[1]['material_objects'][obj]['location'],'home')
                            self.assertEqual(len(child(rt)['projects']),2)
                            stage.update(action='INSPECT',formation='return');seen.clear()
                            self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                            self.assertTrue(seen and seen[-1])
                            a=child(rt);projects={p['id']:p for p in a['projects']}
                            self.assertEqual(len(projects),3)
                            returned=projects['return_setting_end']['symbolic_means_basis']
                            self.assertEqual(returned['source_symbolic_basis_ref'],new['id'])
                            self.assertEqual(returned['source_project_ref'],'new_setting_end')
                            self.assertEqual(returned['origin_location'],'workshop')
                            self.assertEqual(returned['location'],'home')
                            self.assertTrue(all(symbolic_basis_standing(a,b) for b in (original,new,returned)))
                            bad=copy(a)
                            next(p for p in bad['projects'] if p['id']=='new_setting_end')['operational_history']=[]
                            self.assertTrue(symbolic_basis_standing(bad,original))
                            self.assertTrue(symbolic_basis_standing(bad,new))
                            self.assertFalse(symbolic_basis_standing(bad,returned))
                            self.assertFalse(any(q.get('project_id')=='return_setting_end' for o in options(rt,bad).candidate_actions for q in o.get('practical_alternatives',[])))
                            stage.update(formation=None,action='REST');rt.step('nadia')
                            stage['action']='RETURN_SPEAK'
                            last=rt.step('nadia')
                            self.assertEqual(last['attempt'],'SPEAK')
                            self.assertEqual(last['status'],'PERFORMED')
                            self.assertEqual(last['selection_grade'],'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE')
                        self.assertTrue(rt.verify()['valid'])
                    finally:rt.close()
