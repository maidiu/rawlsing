"""Actual acquired repair and production ends compete for one independent stock.
Controlled semantic choices; not inferred fairness, empathy, or autonomous policy.
"""
import tempfile, shutil, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,particular_repair_project_available
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.institutional_reproduction import finite_hall_state,PRACTICE_OPENING_KIND
from um_sorok_organism.development import InvalidDevelopment

class CompetingMaterialPurposes(unittest.TestCase):
    def test_actual_acquired_repair_or_production(self):
        ctl={'phase':'care','mode':'repair','object':None,'support':'MAKE_SPACE'}
        def policy(task,p):
            aid=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if p.get('requesting_actor'):return {'task':task,'action':ctl['support']}
                if aid!='boarder':return {'task':task,'action':'WAIT'}
                op,pid={'care':('CARE','morning'),'exercise':('CARE','morning'),
                    'produce':('MAKE_OBJECT','ordinary_make'),'repair':('REPAIR',None),
                    'later':('REPAIR','maintain') if mode in ('repair','absent','denied') else ('MAKE_OBJECT','expand') if mode in ('produce','refusal') else ('WAIT',None)}.get(phase,('WAIT',None))
                rows=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid]
                if op=='REPAIR':rows=[q for q in rows if q['world_request'].get('material_object_ref')==ctl['object']]
                if phase=='later' and not rows:return {'task':task,'action':'WAIT'}
                self.assertEqual(len(rows),1,(phase,op,pid,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
            self.assertEqual(task,'development');ex=p['experience'];cs=[]
            if aid!='boarder' or ex.get('status')!='PERFORMED':return {'task':task,'candidates':[]}
            if phase=='care':
                cues=[q['id'] for q in ex['perceived_cues'] if q['kind']=='performed_care' or q.get('source_actor')=='nadia']
                cs=[{'kind':'ADD_FORM','form':{'id':'home-care','kind':'RELATIONAL_INVESTMENT','content':'Someone else can have a place in my time.','cues':['nadia'],'enables':['CARE'],'scope':{'locations':['home'],'counterpart':'nadia'}},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':cues,'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['morning']}]
            if phase in ('produce','repair'):
                op='MAKE_OBJECT' if phase=='produce' else 'REPAIR'
                if ex.get('own_action')!=op:return {'task':task,'candidates':[]}
                if phase=='repair' and mode in ('abstain','injected'):return {'task':task,'candidates':[]}
                q,=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='home-care']
                sign,=[q for q in ex['perceived_cues'] if q['kind']=='performed_'+op.lower() and q.get('source_actor')=='boarder']
                # Object presence can recruit either end, but they are distinct.
                # Choose only a term actually received in the formation sign.
                visible=[c for c in ex['perceived_cues'] if c.get('kind')=='coactor_present' and c.get('source_actor')=='teacher']
                self.assertEqual(len(visible),1)
                cue='teacher'
                content='Make another place for someone to practise.' if phase=='produce' else 'Keep this particular shared place usable.'
                fid,pid=('expand-form','expand') if phase=='produce' else ('maintain-form','maintain')
                undertaking={'id':pid,'object':content,'motive':content,'means':[op],'priority':.8}
                if phase=='repair':undertaking['material_object_ref']='forged-object' if mode=='forge' else ctl['object']
                cs=[{'kind':'ADD_FORM','form':{'id':fid,'kind':'MEDIATOR','content':content,'cues':[cue],'enables':[op],'scope':{'locations':['hall']}},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']]+[c['id'] for c in visible],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':['home-care'],'exercised_form_source_refs':['home-care']},'new_undertaking':undertaking}]
            return {'task':task,'candidates':cs}
        def rt(db):return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def w(r):return r.ledger.world()[1]
        def a(r):return r.ledger.actor('boarder')[1]
        def gate(r,aid='nadia'):return evaluate_material_conjunction(w(r),aid,'hall','PRACTICE')['decision']
        def act(r,aid,op,status='PERFORMED',**kw):
            out=r.step(aid,requested_action=op,**kw);self.assertEqual(out['status'],status,out);return out
        def sing(r,aid,obj):return act(r,aid,'SING',target='teacher',object_ref=obj)
        def choose(r,op,status='PERFORMED'):
            out=r.step('boarder');self.assertEqual((out['attempt'],out['status']),(op,status),out);return out
        with tempfile.TemporaryDirectory() as d:
            seed=Path(d)/'seed';r=rt(seed)
            world=blank_world();board=world['institutions']['hall_board'];board['members']=['teacher'];board['petition_procedure'].update(public_window_ticks=30,source_ref='fiction:h31-cost',posted_at=['hall'])
            world['sites']['hall'].update(stock=5,admitted=['teacher','adult','nadia','boarder'],material_use_grants=['teacher','boarder'])
            charter={'id':'hall:practice','source_ref':'fiction:h31-cost','duration_ticks':70,'concurrent_places':1,'material_minimum_condition':.40,'exclusive_material_stations':True,'reassign_station_within_place':True,'collective_capacity':{'procedure_ref':board['petition_procedure']['id'],'extra_places':1}}
            board['practice_opening_procedure']=charter
            b=adult('boarder','Boarder');n=newborn('nadia','Nadia');t=adult('teacher','Teacher');inc=adult('adult','Adult')
            for actor in (b,n,t,inc):actor['body'].update(rest=1.,nutrition=.95)
            n['body'].update(motor=.45,language=.4,comfort=.2)
            b['projects']=[{'id':'morning','object':'ordinary care','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}, {'id':'ordinary_make','object':'ordinary production','means':['MAKE_OBJECT'],'status':'active'}, {'id':'ordinary_repair','object':'ordinary repair','means':['REPAIR'],'status':'active'}]
            n['projects']=[{'id':'practice','object':'ordinary practice','means':['PRACTICE','SING','SIGN_HALL_PETITION'],'status':'active'}]
            t['projects']=[{'id':'support','object':'ordinary support','means':['MAKE_SPACE'],'status':'active'}]
            inc['projects']=[{'id':'practice','object':'ordinary practice','means':['SING','PRACTICE'],'status':'active'}]
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':charter['source_ref'],'positions':[],'rules':[{'id':'practice-capacity','operation':'PRACTICE','location':'hall','source_ref':charter['source_ref'],'effective_from':0,'effective_until':None,'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':charter['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
            admit_authored_structural_history(world,{x['id'] for x in (b,n,t,inc)},spec);r.ledger.initialize(world,[b,n,t,inc],source_seals=[('charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':charter})])
            try:
                choose(r,'CARE');ctl['phase']='exercise';choose(r,'CARE');ctl['phase']='quiet'
                for x in ('boarder','nadia','teacher','adult'):act(r,x,'MOVE',object_ref='hall')
                act(r,'boarder','REST');ctl['phase']='produce';choose(r,'MAKE_OBJECT');ctl['phase']='quiet';first,=w(r)['material_objects'];ctl['object']=first
                self.assertTrue(historical_form_standing(a(r),a(r)['forms']['expand-form']))
                act(r,'adult','INSPECT',object_ref=first);sing(r,'adult',first);self.assertEqual(gate(r,'adult'),'PERMITTED_BY_ALL_RULES')
                act(r,'nadia','SIGN_HALL_PETITION');act(r,'boarder','SIGN_HALL_PETITION');self.assertIsNotNone(finite_hall_state(w(r))['active']);act(r,'nadia','INSPECT',object_ref=first);sing(r,'nadia',first);act(r,'nadia','PRACTICE','BLOCKED')
                self.assertEqual(w(r)['sites']['hall']['stock'],3);act(r,'boarder','REST');self.assertTrue(r.verify()['valid'])
            finally:r.close()
            for mode in ('repair','produce','abstain','forge','injected','absent','denied','refusal'):
                with self.subTest(mode=mode):
                    db=Path(d)/mode;shutil.copyfile(seed,db);r=rt(db);ctl.update(phase='repair',mode=mode)
                    try:
                        snap=(w(r),r.ledger.actors(),r.verify()['events'])
                        if mode=='forge':
                            with self.assertRaisesRegex(InvalidDevelopment,'PARTICULAR_REPAIR_SELECTION'):r.step('boarder')
                            self.assertEqual(snap,(w(r),r.ledger.actors(),r.verify()['events']));continue
                        if mode=='injected':act(r,'boarder','REPAIR',object_ref=first)
                        else:choose(r,'REPAIR')
                        self.assertEqual(w(r)['sites']['hall']['stock'],2)
                        formed=mode not in ('abstain','injected');self.assertEqual('maintain-form' in a(r)['forms'],formed)
                        if formed:
                            owner=a(r);form=owner['forms']['maintain-form'];project=next(x for x in owner['projects'] if x['id']=='maintain');self.assertTrue(historical_form_standing(owner,form))
                            def available(owner,world,project):return particular_repair_project_available(materialize(owner,world),project,actor_access(owner,world))
                            self.assertTrue(available(owner,w(r),project))
                            for field in ('power_exercises','object_encounters','evidence_paths','lived_genesis_episodes'):
                                bad=deepcopy(owner);bad[field]=[x for x in bad[field] if x.get('event_ref',x.get('event'))!=form['historical_formation']['event']];self.assertFalse(historical_form_standing(bad,form),field)
                            bad=deepcopy(project);bad['material_object_ref']='wrong';self.assertFalse(available(owner,w(r),bad))
                            bad=deepcopy(project);bad.pop('particular_repair_basis');self.assertFalse(available(owner,w(r),bad))
                        ctl['phase']='quiet';act(r,'boarder','REST')
                        if mode=='absent':act(r,'boarder','MOVE',object_ref='home')
                        if mode=='denied':
                            # Independent actual production consumes stock, not a psychological edit.
                            act(r,'teacher','MAKE_OBJECT')
                            self.assertEqual(w(r)['sites']['hall']['stock'],0)
                        snap=(w(r),r.ledger.actors());r.close();r=rt(db);self.assertEqual(snap,(w(r),r.ledger.actors()))
                        ctl['phase']='later';old=set(w(r)['material_objects']);stock=w(r)['sites']['hall']['stock'];before=r.ledger.actor('nadia')[1]['body']['motor'];rest=a(r)['body']['rest']
                        if mode in ('repair','produce','refusal'):
                            options=[q for o in r.situated('boarder')['candidate_actions'] for q in o['practical_alternatives']]
                            self.assertTrue(any(q.get('project_id')=='maintain' and q['world_request']['material_object_ref']==first for q in options))
                            self.assertTrue(any(q.get('project_id')=='expand' and q['world_request']['material_object_ref'] is None for q in options))
                        choose(r,'REPAIR' if mode in ('repair','denied') else 'MAKE_OBJECT' if mode in ('produce','refusal') else 'WAIT','BLOCKED' if mode=='denied' else 'PERFORMED')
                        if mode in ('repair','produce','refusal'):self.assertLess(a(r)['body']['rest'],rest)
                        ctl['phase']='quiet';self.assertEqual(w(r)['sites']['hall']['stock'],stock-1*(mode=='repair')-2*(mode in ('produce','refusal')))
                        if mode in ('produce','refusal'):
                            second,=set(w(r)['material_objects'])-old
                            self.assertEqual((w(r)['material_objects'][second]['owner'],w(r)['material_objects'][second]['maker']),('hall_board','boarder'))
                            act(r,'nadia','INSPECT',object_ref=second)
                            ctl['support']='REFUSE' if mode=='refusal' else 'MAKE_SPACE'
                            act(r,'nadia','SING','PARTIAL' if mode=='refusal' else 'PERFORMED',target='teacher',object_ref=second);ctl['support']='MAKE_SPACE'
                            self.assertEqual(gate(r),'BLOCKED' if mode=='refusal' else 'PERMITTED_BY_ALL_RULES')
                        elif mode!='absent':self.assertEqual(gate(r),'BLOCKED')
                        self.assertEqual(gate(r,'adult'),'PERMITTED_BY_ALL_RULES');act(r,'nadia','PRACTICE','PERFORMED' if mode=='produce' else 'BLOCKED')
                        after=r.ledger.actor('nadia')[1]['body']['motor'];self.assertAlmostEqual(after-before,.008 if mode=='produce' else 0.)
                        if formed:self.assertTrue(historical_form_standing(a(r),a(r)['forms']['maintain-form']))
                        self.assertTrue(r.verify()['valid']);print('H31',mode,'stock',stock,w(r)['sites']['hall']['stock'],'motor',before,after,flush=True)
                    finally:r.close()
