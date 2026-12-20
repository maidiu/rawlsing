"""Actual work, independently earned use allowance, expenditure and child access.
Provisional opt-in institutional law; not a general wage or moral entitlement.
"""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.material_objects import earned_material_use_balance,can_make
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.material_conjunction import admit_authored_structural_history
import test_h28_m2_reproductive_station_succession as station

class EarnedMaterialUse(unittest.TestCase):
    def initialize(self,r,stock,*,exclusive=True):
        w=blank_world();b=w['institutions']['hall_board'];b['members']=['teacher']
        b['petition_procedure'].update(public_window_ticks=30,source_ref='fiction:material-capacity',posted_at=['hall'])
        w['sites']['hall'].update(stock=stock,admitted=['teacher','adult','nadia','boarder'],material_use_grants=['teacher'])
        use={'id':'hall:earned-use','source_ref':'fiction:earned-use','controller':'hall_board','effective_from':0,'workers':['boarder']}
        w['sites']['hall']['earned_material_use']=use;b['wage']=.25;w['accounts']['hall_board']=10.
        c={'id':'hall:practice','source_ref':'fiction:material-capacity','duration_ticks':70,'concurrent_places':1,
           'material_minimum_condition':.40,'reassign_station_within_place':True,
           'collective_capacity':{'procedure_ref':b['petition_procedure']['id'],'extra_places':1}}
        if exclusive:c['exclusive_material_stations']=True
        b['practice_opening_procedure']=c
        n=newborn('nadia','Nadia');n['body'].update(motor=.45,language=.4)
        people=[n,adult('adult','Adult'),adult('teacher','Teacher'),adult('boarder','Boarder')]
        for a in people:
            a['body'].update(rest=1.,nutrition=.95)
            a['projects']=[{'id':'practice','object':'ordinary cultural activity','means':['SING','PRACTICE','SIGN_HALL_PETITION','MAKE_SPACE','MAKE_OBJECT','REPAIR'],'status':'active'}]
        people[-1]['projects'].append({'id':'livelihood','object':'earn a living at the hall','means':['WORK'],'status':'active'})
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':c['source_ref'],'positions':[],'rules':[
            {'id':'practice-capacity','operation':'PRACTICE','location':'hall','source_ref':c['source_ref'],'effective_from':0,'effective_until':None,
             'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':c['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
        admit_authored_structural_history(w,{a['id'] for a in people},spec)
        r.ledger.initialize(w,people,source_seals=[('charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':c,'petition':b['petition_procedure'],'earned_material_use':use})])
        for a in people: self.f.act(r,a['id'],'MOVE',object_ref='hall')

    def test_recurrent_actual_replenishment_and_separate_use(self):
        for course in ('renew','other_work','abstain'):
            with self.subTest(course=course),tempfile.TemporaryDirectory() as d:
                ctl={'support':'MAKE_SPACE','phase':'quiet'};f=station.ReproductiveStationSuccession();self.f=f
                def policy(task,p):
                    if task=='actor_attempt':
                        if p.get('requesting_actor'):return {'task':task,'action':ctl['support']}
                        if p['actor']['id']=='boarder' and ctl['phase'] in ('work','renew','repair'):
                            phase=ctl['phase'];op='REPAIR' if phase=='repair' else 'WORK'
                            pid={'work':'livelihood','renew':'reproduce-means','repair':None}[phase]
                            rows=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid]
                            if op=='REPAIR':rows=[q for q in rows if q['world_request']['material_object_ref']==ctl['first']]
                            if phase=='renew' and not rows:return {'task':task,'action':'WAIT'}
                            self.assertEqual(len(rows),1,rows);return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'REST'}
                    if task=='development':
                        ex=p['experience'];phase=ctl['phase']
                        if (p['actor']['id']=='boarder' and phase in ('work','repair') and course!='abstain'
                                and ex.get('status')=='PERFORMED'):
                            op='WORK' if phase=='work' else 'REPAIR'
                            sign,=[q for q in ex['perceived_cues'] if q.get('kind')=='performed_'+op.lower() and q.get('source_actor')=='boarder']
                            teacher,=[q for q in ex['perceived_cues'] if q.get('kind')=='coactor_present' and q.get('source_actor')=='teacher']
                            fid,pid,meaning=('renew-form','reproduce-means','Working here can keep means available for later activity.') if phase=='work' else ('repair-form','preserve-place','Keep this particular station usable.')
                            undertaking={'id':pid,'object':meaning,'motive':meaning,'means':[op]}
                            if op=='REPAIR':undertaking['material_object_ref']=ctl['first']
                            return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':fid,'kind':'MEDIATOR','content':meaning,'cues':['teacher'],'enables':[op],'scope':{'locations':['hall']}},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id'],teacher['id']],'prior_episode_refs':[],'source_form_refs':[]},'new_undertaking':undertaking}]}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=Path(d)/'life'
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.initialize(r,2)
                    w=lambda:f.w(r);balance=lambda:earned_material_use_balance(w(),'hall','boarder')['balance']
                    first=f.make(r,'teacher');ctl['first']=first;f.act(r,'adult','INSPECT',object_ref=first);f.sing(r,'adult',first)
                    f.act(r,'nadia','SIGN_HALL_PETITION');f.act(r,'boarder','SIGN_HALL_PETITION')
                    f.act(r,'boarder','MAKE_OBJECT','BLOCKED');self.assertEqual(balance(),0)
                    f.act(r,'boarder','REST');f.act(r,'boarder','REST')
                    # Own actual work, not a petition or another worker's output, earns use.
                    wage=w()['accounts'].get('boarder',0);rest=r.ledger.actor('boarder')[1]['body']['rest']
                    ctl['phase']='work';out=r.step('boarder');self.assertEqual((out['attempt'],out['status']),('WORK','PERFORMED'),out);ctl['phase']='quiet'
                    self.assertLess(r.ledger.actor('boarder')[1]['body']['rest'],rest)
                    self.assertAlmostEqual(w()['accounts']['boarder']-wage,.25);self.assertEqual(balance(),2)
                    self.assertEqual(w()['sites']['hall']['stock'],2);ctl['phase']='repair';out=r.step('boarder');ctl['phase']='quiet';self.assertEqual((out['attempt'],out['status']),('REPAIR','PERFORMED'),out)
                    a=r.ledger.actor('boarder')[1]
                    for fid in ('renew-form','repair-form'):
                        self.assertEqual(fid in a['forms'],course!='abstain')
                        if course!='abstain':self.assertTrue(historical_form_standing(a,a['forms'][fid]))
                    self.assertEqual(balance(),1);self.assertEqual(w()['sites']['hall']['stock'],1)
                    # Distinct worker creates enough physical stock, but not Boarder's allowance.
                    f.act(r,'teacher','REST');f.act(r,'teacher','WORK');self.assertEqual(w()['sites']['hall']['stock'],3);self.assertEqual(balance(),1)
                    self.assertFalse(can_make(w(),'boarder','hall'));f.act(r,'boarder','MAKE_OBJECT','BLOCKED');self.assertEqual(balance(),1)
                    snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()))
                    if course=='renew':
                        f.act(r,'boarder','REST');f.act(r,'boarder','REST');ctl['phase']='renew';out=r.step('boarder');ctl['phase']='quiet';self.assertEqual((out['attempt'],out['status']),('WORK','PERFORMED'),out)
                        self.assertEqual(balance(),3);second=f.make(r,'boarder');self.assertEqual(balance(),1)
                        self.assertEqual(w()['material_objects'][second]['owner'],'hall_board');self.assertEqual(w()['material_objects'][second]['maker'],'boarder')
                        f.act(r,'nadia','INSPECT',object_ref=second);ctl['support']='REFUSE';f.sing(r,'nadia',second,'PARTIAL');self.assertEqual(f.gate(w()),'BLOCKED')
                        ctl['support']='MAKE_SPACE';f.sing(r,'nadia',second)
                    elif course=='other_work':
                        f.act(r,'teacher','REST');f.act(r,'teacher','WORK');self.assertEqual(balance(),1)
                        f.act(r,'boarder','MAKE_OBJECT','BLOCKED')
                    else:
                        ctl['phase']='renew';out=r.step('boarder');ctl['phase']='quiet';self.assertEqual(out['attempt'],'WAIT')
                    before=r.ledger.actor('nadia')[1]['body']['motor'];f.act(r,'nadia','PRACTICE','PERFORMED' if course=='renew' else 'BLOCKED');after=r.ledger.actor('nadia')[1]['body']['motor'];self.assertAlmostEqual(after-before,.008 if course=='renew' else 0.)
                    self.assertEqual(balance(),1);self.assertTrue(r.verify()['valid'])
                    for mode in ('sever_work','sever_spend','sever_claim','remove_charter','sever_object'):
                        bad=deepcopy(w())
                        if mode=='sever_work':bad['public_history']=[x for x in bad['public_history'] if not(x.get('actor')=='boarder' and x.get('action')=='WORK')]
                        elif mode=='sever_spend':bad['material_objects'][first]['objective_labor_history'][-1].pop('earned_material_use')
                        elif mode=='sever_claim':bad['material_claims']=[x for x in bad['material_claims'] if x.get('kind')!='OBJECT_REPAIRED_WITH_EARNED_USE']
                        elif mode=='sever_object':bad['material_objects'].pop(first)
                        else:bad['sites']['hall'].pop('earned_material_use')
                        with self.assertRaisesRegex(ValueError,'MATERIAL_USE_'):earned_material_use_balance(bad,'hall','boarder')
                    print('H31 M2',course,'stock',w()['sites']['hall']['stock'],'allowance',balance(),'wage',w()['accounts']['boarder'],'motor',before,after,flush=True)
                finally:r.close()

if __name__=='__main__':unittest.main()
