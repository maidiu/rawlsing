"""Actual continuing R66/H18/H19 child, independently opened further activity."""
import shutil,unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,exercised_formation_source_rows
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND
from um_sorok_organism.development import InvalidDevelopment
import test_h18_m1_developmental_reconstitution as h18
import test_h19_m1_cross_setting_regulation as h19

class InstitutionalDevelopment(unittest.TestCase):
    def test_child_new_activity_through_independent_institution(self):
        h18.DevelopmentalReconstitution().child_course(lambda db:h19.CrossSettingRegulation().continue_child(db,self.continuation))

    def continuation(self,base):
        ctl={'phase':'quiet','mode':'admit','support':'MAKE_SPACE','offers':[]}
        def policy(task,p):
            who=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if who=='mother' and p.get('requesting_actor')=='nadia':
                    return {'task':task,'action':'FEED' if phase=='feed' else ctl['support']}
                if who!='nadia':return {'task':task,'action':'REST'}
                if phase=='opening':return {'task':task,'action':'SING'}
                if phase in ('receive','later'):
                    pid=None if phase=='receive' else 'hall-movement-purpose'
                    qs=[q for q in p['practical_options'] if q['operation']=='PRACTICE' and q.get('project_id')==pid and
                        (pid is not None or q.get('grounds_status')=='PERSONALLY_ACCESSIBLE_PRACTICE_OPENING')]
                    if not qs:return {'task':task,'action':'WAIT'}
                    self.assertEqual(len(qs),1,qs);return {'task':task,'practical_option_id':qs[0]['option_id']}
                return {'task':task,'action':'REST'}
            self.assertEqual(task,'development');cs=[]
            if who=='nadia' and phase=='receive':
                ex=p['experience'];offers=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='new-cultural-form' and q.get('source_location')=='home'];ctl['offers']=deepcopy(offers)
                if ex.get('own_action')!='PRACTICE' or ex.get('status')!='PERFORMED' or mode in ('abstain','injected'):return {'task':task,'candidates':[]}
                q,=offers
                sign,=[x for x in ex['perceived_cues'] if x.get('kind')=='performed_practice' and x.get('source_actor')=='nadia']
                mother,=[x for x in ex['perceived_cues'] if x.get('kind')=='coactor_present' and x.get('source_actor')=='mother']
                basis={'experience_ref':ex['ref'],'cue_refs':[sign['id'],mother['id']], 'prior_episode_refs':[q['prior_episode_ref'] if mode!='forge' else 'unlived-source'], 'source_form_refs':['new-cultural-form'],'exercised_form_source_refs':['new-cultural-form']}
                cs=[{'kind':'ADD_FORM','formation_basis':basis,'form':{'id':'hall-movement-form','kind':'MEDIATOR','content':'The earlier shared showing matters in this place as a new occasion to move together.','cues':['mother'],'enables':['PRACTICE'],'scope':{'locations':['hall']}},'new_undertaking':{'id':'hall-movement-purpose','object':'Return to moving here together','motive':'Take up another occasion of shared movement','means':['PRACTICE'],'priority':.8}}]
            return {'task':task,'candidates':cs}
        def open_rt(db):return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def w(r):return r.ledger.world()[1]
        def n(r):return r.ledger.actor('nadia')[1]
        def act(r,a,op,**kw):
            out=r.step(a,requested_action=op,**kw);self.assertEqual(out['status'],'PERFORMED',out);return out
        def rows(r):return [q for q in w(r)['positioned_material_records'] if q.get('kind')==PRACTICE_OPENING_KIND]
        seed=Path(base).with_name('h29-seed.db');shutil.copyfile(base,seed);r=open_rt(seed)
        try:
            self.assertTrue(exercised_formation_source_rows(n(r),n(r)['forms']['new-cultural-form'],'home',w(r)['clock']+1))
            self.assertFalse(any('PRACTICE' in q['means'] for q in n(r)['projects']))
            v,world=r.ledger.world();ref='fiction:h29-finite-place';start=world['clock']
            charter={'id':'hall:h29:practice','source_ref':ref,'duration_ticks':9,'concurrent_places':1,'material_minimum_condition':.35,'reassign_station_within_place':True}
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':ref,'positions':[], 'rules':[{'id':ref+':practice','operation':'PRACTICE','location':'hall','source_ref':ref,'effective_from':start,'effective_until':None,'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':charter['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
            r.ledger.seal_source(ref,'FICTIONAL_WORLD_CONDITIONING',{'spec':spec,'charter':charter},expected_world=v)
            v,world=r.ledger.world();world['institutions']['hall_board'].update(members=['mother'],practice_opening_procedure=charter);world['sites']['hall'].update(access='public',stock=6,material_use_grants=['mother'])
            admit_authored_structural_history(world,set(r.ledger.actors()),spec)
            r.ledger.commit(world['id'],v,world,{}, {},'SOURCEFREE_AUTHORED_INSTITUTIONAL_CONDITION',None,{'source_ref':ref,'not_actor_experience':True})
            ctl['phase']='feed';act(r,'mother','REST');act(r,'mother','EAT')
            for _ in range(3):self.assertEqual(r.step('nadia',requested_action='SIGNAL',target='mother')['coactor'],'FEED')
            ctl['phase']='quiet';act(r,'nadia','REST');act(r,'nadia','REST');act(r,'mother','REST');act(r,'mother','MOVE',object_ref='hall');act(r,'nadia','MOVE',object_ref='hall')
            before=set(w(r)['material_objects']);act(r,'mother','MAKE_OBJECT');station,=set(w(r)['material_objects'])-before
            act(r,'nadia','INSPECT',object_ref=station);act(r,'nadia','REST')
            self.assertGreater(n(r)['body']['nutrition'],.25)
            self.assertFalse(any(q['action']=='PRACTICE' for q in r.situated('nadia')['candidate_actions']))
        finally:r.close()
        for mode in ('admit','abstain','refuse','forge','blocked','injected'):
            with self.subTest(mode=mode):
                db=Path(base).with_name('h29-'+mode+'.db');shutil.copyfile(seed,db);r=open_rt(db)
                ctl.update(phase='opening',mode=mode,support='REFUSE' if mode=='refuse' else 'MAKE_SPACE',offers=[])
                try:
                    opening=r.step('nadia',requested_action='SING',target='mother',object_ref=station)
                    self.assertEqual(opening['status'],'PARTIAL' if mode=='refuse' else 'PERFORMED',opening)
                    self.assertEqual(len(rows(r)),int(mode!='refuse'))
                    # A visible opening is a practical possibility, not a guarantee.
                    # An independent additional rule may prohibit exercise even
                    # while the earlier outward sign remains accessible.
                    if mode=='blocked':
                        v,world=r.ledger.world();ref='fiction:h29-new-restriction';at=world['clock']
                        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':ref,'positions':[{'id':ref+':closed','actor':'nadia','field':ref,'value':'closed','source_ref':ref,'effective_from':at,'effective_until':None}], 'rules':[{'id':ref+':rule','operation':'PRACTICE','location':'hall','source_ref':ref,'effective_from':at,'effective_until':None,'all_of':[{'kind':'RECORDED_POSITION','field':ref,'equals':'open'}]}]}
                        r.ledger.seal_source(ref,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v);v,world=r.ledger.world();admit_authored_structural_history(world,set(r.ledger.actors()),spec)
                        r.ledger.commit(world['id'],v,world,{}, {},'SOURCEFREE_AUTHORED_PRACTICE_RESTRICTION',None,{'source_ref':ref,'not_actor_experience':True})
                    available=[q for q in r.situated('nadia')['candidate_actions'] if q['action']=='PRACTICE']
                    self.assertEqual(bool(available),mode!='refuse')
                    if available:self.assertTrue(available[0]['practice_opening_sign_refs'])
                    ctl['phase']='receive';before=(w(r),r.ledger.actors(),r.verify()['events']);motor=n(r)['body']['motor']
                    if mode=='forge':
                        with self.assertRaisesRegex(InvalidDevelopment,'H01_FORMATION_UNKNOWN_PRIOR_EPISODE'):r.step('nadia')
                        self.assertEqual(before,(w(r),r.ledger.actors(),r.verify()['events']));continue
                    out=r.step('nadia',requested_action='PRACTICE') if mode=='injected' else r.step('nadia');self.assertEqual((out['attempt'],out['status']),('WAIT' if mode=='refuse' else 'PRACTICE','BLOCKED' if mode=='blocked' else 'PERFORMED'),out)
                    self.assertAlmostEqual(n(r)['body']['motor']-motor,.008 if mode not in ('refuse','blocked') else 0.)
                    # WAIT may itself be an actual receiving episode; no practice is attributed.
                    if mode!='refuse':self.assertEqual(bool(ctl['offers']),mode not in ('blocked','injected'))
                    formed=mode=='admit';self.assertEqual('hall-movement-form' in n(r)['forms'],formed)
                    if formed:
                        f=n(r)['forms']['hall-movement-form'];self.assertTrue(historical_form_standing(n(r),f));u,=f['historical_formation']['exercised_formation_uses'];self.assertEqual(u['location'],'home');self.assertEqual(f['historical_formation']['cross_setting_exercised_formation_receipt']['operation'],'PRACTICE')
                        c=f['historical_formation']['cross_setting_exercised_formation_receipt']['particular_opening_choice'];self.assertEqual(c['choice']['source']['support_actor'],'mother');self.assertEqual(c['choice']['source']['receiving_actor'],'nadia')
                        bad=deepcopy(n(r));bad['lived_genesis_episodes']=[e for e in bad['lived_genesis_episodes'] if e['id']!=c['prior_episode_ref']];self.assertFalse(historical_form_standing(bad,f))
                        bad=deepcopy(n(r));bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=u['event_ref']];self.assertFalse(historical_form_standing(bad,f))
                    snap=(w(r),r.ledger.actors());r.close();r=open_rt(db);self.assertEqual(snap,(w(r),r.ledger.actors()))
                    ctl['phase']='later';after=r.step('nadia');self.assertEqual((after['attempt'],after['status']),('PRACTICE' if formed else 'WAIT','PERFORMED'),after)
                    if formed:
                        prior=deepcopy(rows(r)[0]);ctl['phase']='quiet'
                        # The child's acquired organization survives a change
                        # of the independent material station. A distinct actual
                        # labor act and own inspection precede fresh support.
                        before=set(w(r)['material_objects']);stock=w(r)['sites']['hall']['stock']
                        act(r,'mother','MAKE_OBJECT');second,=set(w(r)['material_objects'])-before
                        self.assertEqual(w(r)['sites']['hall']['stock'],stock-2)
                        act(r,'nadia','INSPECT',object_ref=second)
                        ctl['phase']='opening';out=r.step('nadia',requested_action='SING',target='mother',object_ref=second);self.assertEqual(out['status'],'PERFORMED',out)
                        original,successor=rows(r);self.assertEqual(original,prior);self.assertEqual(successor['replaces_opening_ref'],prior['id']);self.assertEqual(successor['effective_until'],prior['effective_until']);self.assertEqual(successor['station_object_ref'],second)
                        self.assertTrue(historical_form_standing(n(r),n(r)['forms']['hall-movement-form']))
                        ctl['phase']='later';m=n(r)['body']['motor'];out=r.step('nadia');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'),out);self.assertAlmostEqual(n(r)['body']['motor']-m,.008)
                        gate=w(r)['material_gate_audit'][-1]['objective_rule_evaluation'];self.assertIn(successor['id'],gate['readset']);self.assertNotIn(prior['id'],gate['readset'])
                        ctl['phase']='quiet'
                        while w(r)['clock']<=prior['effective_until']:act(r,'mother','REST')
                        self.assertEqual(evaluate_material_conjunction(w(r),'nadia','hall','PRACTICE')['decision'],'BLOCKED')
                        self.assertTrue(historical_form_standing(n(r),n(r)['forms']['hall-movement-form']))
                        ctl['phase']='later';m=n(r)['body']['motor'];out=r.step('nadia');self.assertEqual((out['attempt'],out['status']),('PRACTICE','BLOCKED'),out);self.assertEqual(n(r)['body']['motor'],m)
                        # Expiry is not psychic erasure; new support, not mere
                        # historical standing, permits the next actual exercise.
                        ctl['phase']='quiet';act(r,'nadia','REST');act(r,'mother','REST');act(r,'nadia','INSPECT',object_ref=second)
                        ctl['phase']='opening';out=r.step('nadia',requested_action='SING',target='mother',object_ref=second);self.assertEqual(out['status'],'PERFORMED',out)
                        renewed=rows(r)[-1];self.assertGreater(renewed['effective_from'],prior['effective_until']);self.assertNotIn('replaces_opening_ref',renewed)
                        ctl['phase']='later';out=r.step('nadia');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'),out);self.assertAlmostEqual(n(r)['body']['motor']-m,.008)
                    self.assertTrue(r.verify()['valid']);print('H29',mode,'opening',len(rows(r)),'formed',formed,'later',after['attempt'],'nutrition',n(r)['body']['nutrition'],flush=True)
                finally:r.close()
