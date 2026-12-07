"""Collective institutional change expands finite practice, not actor motives.
An opt-in authored constitution; no universal law or automatic grant.
"""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.institutional_reproduction import finite_hall_state
from um_sorok_organism.material_conjunction import admit_authored_structural_history, temporal_material_gate_boundaries
import test_h27_m2_finite_practice_places as fixture
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing

class CollectivePracticeCapacity(unittest.TestCase):
    def initialize(self,r,expand):
        w=blank_world();b=w['institutions']['hall_board'];b['members']=['teacher']
        b['petition_procedure'].update(public_window_ticks=12,source_ref='fiction:collective-practice',posted_at=['hall','home'])
        w['sites']['hall']['admitted']=['teacher','adult','nadia','other']
        c={'id':'hall:practice','source_ref':'fiction:collective-practice','duration_ticks':80,'concurrent_places':1}
        if expand:c['collective_capacity']={'procedure_ref':b['petition_procedure']['id'],'extra_places':1}
        b['practice_opening_procedure']=c
        n=newborn('nadia','Nadia');n['body'].update(motor=.45,language=.4)
        people=[n,adult('adult','Adult'),adult('teacher','Teacher'),adult('other','Other')]
        for a in people:
            a['body'].update(rest=1.,nutrition=.95)
            a['projects']=[{'id':'practice','object':'ordinary cultural activity','means':['SING','PRACTICE','SIGN_HALL_PETITION','MAKE_SPACE'],'status':'active'}]
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':c['source_ref'],'positions':[],'rules':[
            {'id':'practice-capacity','operation':'PRACTICE','location':'hall','source_ref':c['source_ref'],'effective_from':0,'effective_until':None,
             'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':c['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
        admit_authored_structural_history(w,{a['id'] for a in people},spec)
        r.ledger.initialize(w,people,source_seals=[('charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':c,'petition':b['petition_procedure']})])
        for a in people:self.act(r,a['id'],'MOVE',object_ref='hall')
    def act(self,r,a,op,status='PERFORMED',**kw):
        res=r.step(a,requested_action=op,**kw);self.assertEqual(res['status'],status,res);return res
    def w(self,r):return r.ledger.world()[1]
    def gate(self,r,a):return fixture.FinitePracticePlaces().gate(self.w(r),a)
    def rows(self,r):return fixture.FinitePracticePlaces().rows(self.w(r))
    def sing(self,r,a,status='PERFORMED'):return self.act(r,a,'SING',status,target='teacher')
    def test_collective_change_without_displacing_incumbent(self):
        for expand in (True,False):
            with self.subTest(expand=expand), tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';ctl={};r=fixture.FinitePracticePlaces().runtime(db,ctl)
                try:
                    self.initialize(r,expand);self.sing(r,'adult');original,=deepcopy(self.rows(r))
                    self.sing(r,'nadia');self.assertEqual(self.rows(r),[original]);self.act(r,'nadia','PRACTICE','BLOCKED')
                    # Excluded person can take a real independently costly part
                    # in changing the institutional condition of future life.
                    self.act(r,'nadia','SIGN_HALL_PETITION');self.act(r,'nadia','SIGN_HALL_PETITION','BLOCKED')
                    self.assertIsNone(finite_hall_state(self.w(r))['active']);self.sing(r,'nadia');self.assertEqual(self.rows(r),[original])
                    self.act(r,'other','SIGN_HALL_PETITION');policy=finite_hall_state(self.w(r))['active']
                    self.assertEqual(policy['objective_signer_refs'],['nadia','other'])
                    self.assertEqual(self.rows(r),[original]);self.assertEqual(self.gate(r,'nadia'),'BLOCKED')
                    ctl['support']='REFUSE';self.sing(r,'nadia','PARTIAL');self.assertEqual(self.rows(r),[original])
                    ctl['support']='MAKE_SPACE';self.sing(r,'nadia');rows=deepcopy(self.rows(r));self.assertEqual(rows[0],original)
                    self.assertEqual(len(rows),2 if expand else 1)
                    if expand:
                        extra=rows[1];self.assertEqual(extra['collective_policy_ref'],policy['id']);self.assertEqual(extra['effective_until'],policy['effective_until'])
                        for mode in ('missing_signature','missing_policy','forged_policy','extended_tenure'):
                            bad=deepcopy(self.w(r));b=bad['institutions']['hall_board']
                            if mode=='missing_signature':b['hall_petition_signatures'].pop()
                            elif mode=='missing_policy':b['rule_history'].pop()
                            elif mode=='forged_policy':fixture.FinitePracticePlaces().rows(bad)[1]['collective_policy_ref']='forged'
                            else:fixture.FinitePracticePlaces().rows(bad)[1]['effective_until']+=1
                            snap=deepcopy(bad)
                            with self.assertRaisesRegex(ValueError,'FINITE_HALL_|PRACTICE_OPENING_'):fixture.FinitePracticePlaces().gate(bad,'nadia')
                            self.assertEqual(bad,snap)
                    self.sing(r,'other');self.assertEqual(self.rows(r),rows)
                    before=r.ledger.actor('nadia')[1]['body']['motor'];self.act(r,'nadia','PRACTICE','PERFORMED' if expand else 'BLOCKED');after=r.ledger.actor('nadia')[1]['body']['motor']
                    self.assertAlmostEqual(after-before,.008 if expand else 0.)
                    self.assertEqual(self.gate(r,'adult'),'PERMITTED_BY_ALL_RULES')
                    end=policy['effective_until']+1;now=self.w(r)['clock'];self.assertLess(now,end)
                    if expand:self.assertTrue(any(x['at']==end and x['after_decision']=='BLOCKED' for x in temporal_material_gate_boundaries(self.w(r),'nadia','hall','PRACTICE',now,end)))
                    r.background(end-now,[]);self.assertEqual(self.gate(r,'nadia'),'BLOCKED');self.assertEqual(self.gate(r,'adult'),'PERMITTED_BY_ALL_RULES')
                    self.assertEqual(self.rows(r),rows);snap=(r.ledger.world(),r.ledger.actors());r.close();r=fixture.FinitePracticePlaces().runtime(db,ctl)
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    # New round is not a renewal of the old learner's grant.
                    self.act(r,'other','SIGN_HALL_PETITION');self.act(r,'adult','SIGN_HALL_PETITION');new=finite_hall_state(self.w(r))['active'];self.assertNotEqual(new['id'],policy['id'])
                    self.assertEqual(self.gate(r,'nadia'),'BLOCKED');self.sing(r,'other')
                    self.assertEqual(self.gate(r,'other'),'PERMITTED_BY_ALL_RULES' if expand else 'BLOCKED');self.assertEqual(self.gate(r,'nadia'),'BLOCKED')
                    self.assertEqual(self.rows(r)[:len(rows)],rows);self.assertTrue(r.verify()['valid'])
                    print('H29 collective capacity',expand,'motor',before,after,'old/new rounds',policy['round'],new['round'],'places',len(self.rows(r)),flush=True)
                finally:r.close()
    def test_acquired_collective_purpose_reconstitutes_anothers_opportunity(self):
        for form,other_joins in ((True,True),(False,True),(True,False)):
            with self.subTest(form=form,other_joins=other_joins),tempfile.TemporaryDirectory() as d:
                ctl={'phase':'quiet','offers':0,'selected':[]}
                def policy(task,p):
                    aid=p.get('actor',{}).get('id')
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        if p.get('requesting_actor'):return {'task':task,'action':'MAKE_SPACE'}
                        if aid=='other' and ctl['phase']=='first':return {'task':task,'action':'SIGN_HALL_PETITION'}
                        if aid=='other' and ctl['phase']=='renew':
                            rows=[o for o in p['practical_options'] if o.get('project_id')=='renew_practice' and o['operation']=='SIGN_HALL_PETITION']
                            if rows:
                                self.assertEqual(len(rows),1);ctl['selected'].append(rows[0]['option_id'])
                                return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    self.assertEqual(task,'development')
                    offers=p.get('historically_possible_collective_formations',[])
                    if aid!='other' or ctl['phase']!='opening' or not offers:return {'task':task,'candidates':[]}
                    self.assertEqual(len(offers),1);ctl['offers']+=1;o=offers[0]
                    if not form:return {'task':task,'candidates':[]}
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','collective_opening_basis_ref':o['id'],
                        'form':{'id':'collective_practice_investment','kind':'RELATIONAL_INVESTMENT','content':'The earlier contribution made a shared opportunity possible; I can help sustain it.',
                                'cues':['sign_hall_petition'],'enables':['SIGN_HALL_PETITION'],'scope':{'locations':['hall']}},
                        'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[o['received_opening_cue_ref']],
                                           'prior_episode_refs':[o['own_episode_ref']],'source_form_refs':[]},
                        'new_undertaking':{'id':'renew_practice','object':'continuing collective cultural opportunity','motive':'Keep an opportunity for others','means':['SIGN_HALL_PETITION']}}]}
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.initialize(r,True);self.sing(r,'adult');original=deepcopy(self.rows(r)[0]);self.sing(r,'other');self.act(r,'other','PRACTICE','BLOCKED')
                    ctl['phase']='first';a=r.step('other');self.assertEqual((a['attempt'],a['status']),('SIGN_HALL_PETITION','PERFORMED'))
                    ctl['phase']='opening';self.act(r,'teacher','SIGN_HALL_PETITION');first=finite_hall_state(self.w(r))['active']
                    self.assertEqual(ctl['offers'],1);actor=r.ledger.actor('other')[1];self.assertEqual('collective_practice_investment' in actor['forms'],form)
                    if form:self.assertTrue(historical_form_standing(actor,actor['forms']['collective_practice_investment']))
                    ctl['phase']='quiet';self.sing(r,'other');self.assertEqual(self.gate(r,'other'),'PERMITTED_BY_ALL_RULES');self.assertEqual(self.gate(r,'nadia'),'BLOCKED')
                    r.background(first['effective_until']+1-self.w(r)['clock'],[]);self.assertEqual(self.gate(r,'other'),'BLOCKED')
                    r.close();r=ConstitutiveRuntime(str(db),semantic=svc)
                    ctl['phase']='renew';a=r.step('other');self.assertEqual(a['attempt'],'SIGN_HALL_PETITION' if form else 'WAIT');self.assertEqual(len(ctl['selected']),int(form))
                    self.assertIsNone(finite_hall_state(self.w(r))['active'])
                    ctl['phase']='quiet';self.act(r,'teacher','SIGN_HALL_PETITION' if other_joins else 'WAIT')
                    opened=form and other_joins;self.assertEqual(bool(finite_hall_state(self.w(r))['active']),opened)
                    self.assertEqual(self.gate(r,'nadia'),'BLOCKED');self.sing(r,'nadia');before=r.ledger.actor('nadia')[1]['body']['motor']
                    self.act(r,'nadia','PRACTICE','PERFORMED' if opened else 'BLOCKED');after=r.ledger.actor('nadia')[1]['body']['motor']
                    self.assertAlmostEqual(after-before,.008 if opened else 0.);self.assertEqual(self.rows(r)[0],original)
                    self.assertNotIn('collective_practice_investment',r.ledger.actor('nadia')[1]['forms']);self.assertTrue(r.verify()['valid'])
                    print('H29 acquired purpose',form,'independent quorum',other_joins,'selected',a['attempt'],'motor',before,after,flush=True)
                finally:r.close()

if __name__=='__main__':unittest.main()
