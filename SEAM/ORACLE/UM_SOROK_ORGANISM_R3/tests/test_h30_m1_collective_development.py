"""Previously lived cultural/practical significance can become a means of
changing the very institution on which further practice depends.
Controlled sourcefree continuation, not spontaneous politics or empirical age.
"""
import shutil, unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing, exercised_formation_source_rows
from um_sorok_organism.institutional_reproduction import finite_hall_state, PRACTICE_OPENING_KIND
from um_sorok_organism.material_conjunction import admit_authored_structural_history, evaluate_material_conjunction
from um_sorok_organism.development import InvalidDevelopment
import test_h18_m1_developmental_reconstitution as h18
import test_h19_m1_cross_setting_regulation as h19

class CollectiveDevelopment(unittest.TestCase):
    def test_continuing_child_collective_purpose(self):
        h18.DevelopmentalReconstitution().child_course(lambda db:h19.CrossSettingRegulation().continue_child(db,self.course))

    def course(self,base):
        ctl={'phase':'quiet','mode':'form','prior':None,'offers':[],'support':'MAKE_SPACE'}
        def policy(task,p):
            who=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if p.get('requesting_actor'):
                    return {'task':task,'action':'FEED' if phase=='feed' else ctl['support']}
                if who!='nadia':return {'task':task,'action':'REST'}
                if phase=='opening':return {'task':task,'action':'SING'}
                if phase in ('practice','later','first','renew'):
                    op='PRACTICE' if phase in ('practice','later') else 'SIGN_HALL_PETITION'
                    pid={'practice':None,'later':'hall-purpose','first':None,'renew':'collective-purpose'}[phase]
                    qs=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid
                        and (phase!='practice' or q.get('grounds_status')=='PERSONALLY_ACCESSIBLE_PRACTICE_OPENING')]
                    if not qs:return {'task':task,'action':'WAIT'}
                    self.assertEqual(len(qs),1,qs);return {'task':task,'practical_option_id':qs[0]['option_id']}
                return {'task':task,'action':'REST'}
            self.assertEqual(task,'development');ex=p['experience'];cs=[]
            if who=='nadia' and phase in ('practice','first') and ex.get('status')=='PERFORMED':
                op='PRACTICE' if phase=='practice' else 'SIGN_HALL_PETITION'
                if ex.get('own_action')!=op:return {'task':task,'candidates':[]}
                qs=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='new-cultural-form' and q.get('source_location')=='home']
                ctl['offers']=deepcopy(qs)
                if phase=='first' and mode in ('abstain','injected'):return {'task':task,'candidates':[]}
                q,=qs
                sign,=[x for x in ex['perceived_cues'] if x.get('kind')=='performed_'+op.lower() and x.get('source_actor')=='nadia']
                prior=[q['prior_episode_ref']]
                if phase=='first':prior.append(ctl['prior'] if mode!='forge' else 'fabricated-denial')
                cues=[sign['id']]
                if phase=='practice':
                    mother,=[x for x in ex['perceived_cues'] if x.get('kind')=='coactor_present' and x.get('source_actor')=='mother'];cues.append(mother['id'])
                formid='hall-form' if phase=='practice' else 'collective-form'
                purpose='hall-purpose' if phase=='practice' else 'collective-purpose'
                content='A shared movement can be worth returning to.' if phase=='practice' else 'The shared activity can be worth making room for even when I cannot do it now.'
                cs=[{'kind':'ADD_FORM','form':{'id':formid,'kind':'MEDIATOR','content':content,
                    'cues':['mother'] if phase=='practice' else ['sign_hall_petition'],'enables':[op],'scope':{'locations':['hall']}},
                    'formation_basis':{'experience_ref':ex['ref'],'cue_refs':cues,'prior_episode_refs':prior,'source_form_refs':['new-cultural-form'],'exercised_form_source_refs':['new-cultural-form']},
                    'new_undertaking':{'id':purpose,'object':content,'motive':content,'means':[op],'priority':.8}}]
            return {'task':task,'candidates':cs}
        def rt(db):return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def w(r):return r.ledger.world()[1]
        def n(r):return r.ledger.actor('nadia')[1]
        def act(r,a,op,status='PERFORMED',**kw):
            out=r.step(a,requested_action=op,**kw);self.assertEqual(out['status'],status,out);return out
        def rows(r):return [x for x in w(r)['positioned_material_records'] if x.get('kind')==PRACTICE_OPENING_KIND]
        def gate(r,a='nadia'):return evaluate_material_conjunction(w(r),a,'hall','PRACTICE')['decision']
        def sing(r,a):
            ctl['phase']='opening';out=act(r,a,'SING',target='mother');ctl['phase']='quiet';return out
        seed=Path(base).with_name('h30-seed.db');shutil.copyfile(base,seed);r=rt(seed)
        try:
            self.assertTrue(exercised_formation_source_rows(n(r),n(r)['forms']['new-cultural-form'],'home',w(r)['clock']+1))
            v,world=r.ledger.world();ref='fiction:h30-collective-practice';start=world['clock']
            board=world['institutions']['hall_board'];petition=deepcopy(board['petition_procedure']);petition.update(public_window_ticks=12,source_ref=ref,posted_at=['hall','home'])
            charter={'id':'hall:h30:practice','source_ref':ref,'duration_ticks':32,'concurrent_places':1,
                     'collective_capacity':{'procedure_ref':petition['id'],'extra_places':1}}
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':ref,'positions':[], 'rules':[{'id':ref+':practice','operation':'PRACTICE','location':'hall','source_ref':ref,'effective_from':start,'effective_until':None,'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':charter['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
            r.ledger.seal_source(ref,'FICTIONAL_WORLD_CONDITIONING',{'spec':spec,'charter':charter,'petition':petition},expected_world=v)
            v,world=r.ledger.world();world['institutions']['hall_board'].update(members=['mother'],practice_opening_procedure=charter,petition_procedure=petition);world['sites']['hall'].update(access='controlled',admitted=['mother','father','nadia'])
            admit_authored_structural_history(world,set(r.ledger.actors()),spec)
            r.ledger.commit(world['id'],v,world,{}, {},'SOURCEFREE_AUTHORED_INSTITUTIONAL_CONDITION',None,{'source_ref':ref,'not_actor_experience':True})
            ctl['phase']='feed';act(r,'mother','REST');act(r,'mother','EAT')
            for _ in range(3):self.assertEqual(r.step('nadia',requested_action='SIGNAL',target='mother')['coactor'],'FEED')
            ctl['phase']='quiet';act(r,'nadia','REST');act(r,'nadia','REST');act(r,'mother','REST');act(r,'father','REST')
            for a in ('mother','nadia','father'):act(r,a,'MOVE',object_ref='hall')
            sing(r,'nadia');self.assertEqual(gate(r),'PERMITTED_BY_ALL_RULES');ctl['phase']='practice';out=r.step('nadia');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'),out)
            self.assertTrue(historical_form_standing(n(r),n(r)['forms']['hall-form']));ctl['phase']='quiet'
            old=deepcopy(rows(r)[0]);r.background(old['effective_until']+1-w(r)['clock'],[])
            for a in ('mother','father','nadia'):act(r,a,'REST')
            sing(r,'father');self.assertEqual(gate(r,'father'),'PERMITTED_BY_ALL_RULES');self.assertEqual(gate(r),'BLOCKED')
            ctl['phase']='later';out=r.step('nadia');self.assertEqual((out['attempt'],out['status']),('PRACTICE','BLOCKED'),out)
            self.assertTrue(historical_form_standing(n(r),n(r)['forms']['hall-form']));ctl['phase']='quiet'
            e=n(r)['lived_genesis_episodes'][-1];self.assertEqual(e['actor_felt_attempt'],'PRACTICE');ctl['prior']=e['id']
            print('H30 seed body',n(r)['body'],flush=True)
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        for mode in ('form','abstain','no_other','forge','injected'):
            with self.subTest(mode=mode):
                db=Path(base).with_name('h30-'+mode+'.db');shutil.copyfile(seed,db);r=rt(db);ctl.update(mode=mode,phase='first',offers=[])
                try:
                    before=(w(r),r.ledger.actors(),r.verify()['events'])
                    if mode=='forge':
                        with self.assertRaisesRegex(InvalidDevelopment,'UNKNOWN_PRIOR_EPISODE'):r.step('nadia')
                        self.assertEqual(before,(w(r),r.ledger.actors(),r.verify()['events']));continue
                    out=r.step('nadia',requested_action='SIGN_HALL_PETITION') if mode=='injected' else r.step('nadia')
                    self.assertEqual((out['attempt'],out['status']),('SIGN_HALL_PETITION','PERFORMED'),out)
                    formed=mode in ('form','no_other');self.assertEqual('collective-form' in n(r)['forms'],formed)
                    self.assertIsNone(finite_hall_state(w(r))['active']);self.assertEqual(gate(r),'BLOCKED')
                    ctl['phase']='quiet';act(r,'mother','SIGN_HALL_PETITION');first=finite_hall_state(w(r))['active'];self.assertTrue(first)
                    self.assertEqual(gate(r),'BLOCKED');sing(r,'nadia');self.assertEqual(gate(r),'PERMITTED_BY_ALL_RULES')
                    self.assertEqual(rows(r)[-1]['collective_policy_ref'],first['id']);self.assertEqual(gate(r,'father'),'PERMITTED_BY_ALL_RULES')
                    ctl['phase']='later';out=r.step('nadia');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'),out)
                    if formed:
                        f=n(r)['forms']['collective-form'];self.assertTrue(historical_form_standing(n(r),f));self.assertIn(ctl['prior'],[x['ref'] for x in f['historical_formation']['prior_episodes']])
                        witnesses=f['historical_formation']['explicit_prior_episode_witnesses']
                        self.assertIn(ctl['prior'],[q['episode_ref'] for q in witnesses])
                        denial=next(e for e in n(r)['lived_genesis_episodes'] if e['id']==ctl['prior'])
                        for field in ('lived_genesis_episodes','evidence_paths'):
                            bad=deepcopy(n(r));bad[field]=[e for e in bad[field] if e.get('id')!=ctl['prior'] and e.get('event')!=denial['event_ref']]
                            self.assertFalse(historical_form_standing(bad,f),field)
                            # The independent earlier hall purpose remains standing.
                            self.assertTrue(historical_form_standing(bad,bad['forms']['hall-form']))
                    ctl['phase']='quiet';r.background(first['effective_until']+1-w(r)['clock'],[])
                    # If the old base place has expired, establish a new actual
                    # competing tenure; the child does not automatically occupy it.
                    if gate(r,'father')!='PERMITTED_BY_ALL_RULES':sing(r,'father')
                    self.assertEqual(gate(r),'BLOCKED');self.assertEqual(gate(r,'father'),'PERMITTED_BY_ALL_RULES')
                    act(r,'nadia','REST');act(r,'mother','REST');snap=(w(r),r.ledger.actors());r.close();r=rt(db);self.assertEqual(snap,(w(r),r.ledger.actors()))
                    ctl['phase']='renew';out=r.step('nadia');self.assertEqual(out['attempt'],'SIGN_HALL_PETITION' if formed else 'WAIT',out)
                    ctl['phase']='quiet';act(r,'mother','WAIT' if mode=='no_other' else 'SIGN_HALL_PETITION')
                    reopened=formed and mode!='no_other';self.assertEqual(bool(finite_hall_state(w(r))['active']),reopened)
                    self.assertEqual(gate(r),'BLOCKED');sing(r,'nadia');motor=n(r)['body']['motor'];ctl['phase']='later';out=r.step('nadia')
                    self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED' if reopened else 'BLOCKED'),out)
                    self.assertAlmostEqual(n(r)['body']['motor']-motor,.008 if reopened else 0.);self.assertTrue(r.verify()['valid']);print('H30',mode,'formed',formed,'reopened',reopened,'motor',motor,n(r)['body']['motor'],flush=True)
                finally:r.close()
