"""Particular reproduction: neither affection nor a site-wide right settles a recipient.

The independently authored material conditions distinguish recipients, not motives.
All quantities and legal conditions are explicit fictional approximations.
"""
import tempfile, unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import (admit_authored_structural_history,
    evaluate_material_conjunction,temporal_material_gate_boundaries,next_material_gate_discontinuity)
from um_sorok_organism.institutional_reproduction import settle_actual_care
from um_sorok_organism.material_provisioning import perform_one_actual_feeding


def establish_rule(rt,op,recipient,opening,closing=None):
    v,w=rt.ledger.world();now=w['clock'];source='fiction:recipient:'+recipient+':'+op
    field='particular-reproduction:'+recipient+':'+op
    positions=[{'id':source+':closed','actor':'giver','field':field,'value':'closed','source_ref':source,
                'effective_from':now,'effective_until':opening-1}] if opening>now else []
    positions.append({'id':source+':open','actor':'giver','field':field,'value':'open','source_ref':source,
                      'effective_from':opening,'effective_until':None if closing is None else closing-1})
    if closing is not None:positions.append({'id':source+':later','actor':'giver','field':field,'value':'closed','source_ref':source,'effective_from':closing,'effective_until':None})
    spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':source,'positions':positions,
          'rules':[{'id':source,'operation':op,'location':'home','source_ref':source,
                    'target_recipient_ref':recipient,'effective_from':now,'effective_until':None,
                    'all_of':[{'kind':'RECORDED_POSITION','field':field,'equals':'open'}]}]}
    rt.ledger.seal_source(source,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
    v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
    rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_RECIPIENT_CONDITION',None,{'not_actor_experience':True,'source_ref':source})
    return spec

class ParticularReproduction(unittest.TestCase):
    def setup(self,path,*,only_controller=False):
        ctl={'choice':('CARE','controller'),'response':'CARE'}
        def model(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if p.get('requesting_actor') is not None:return {'task':task,'action':ctl['response']}
                if p['actor']['id']=='giver':
                    op,recipient=ctl['choice'];opts=[o for o in p['practical_options'] if o['operation']==op and o.get('project_id')==op+':'+recipient and (op!='FEED' or o.get('selected_feeding_source')=='GIVER_HELD_FOOD')]
                    self.assertEqual(len(opts),1,opts);return {'task':task,'practical_option_id':opts[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(str(path),semantic=svc)
        g=adult('giver','Giver');g['body']['rest']=1.;g['projects']=[{'id':op+':'+a,'object':op+' '+a,'means':[op],'addressed_party_ref':a,'status':'active'} for op in ('CARE','FEED') for a in ('controller','nadia')]
        if only_controller:g['projects']=[p for p in g['projects'] if p['addressed_party_ref']=='controller']
        c=adult('controller','Controller');c['body'].update(comfort=.2,nutrition=.3)
        n=newborn('nadia','Nadia');n['body'].update(comfort=.2,nutrition=.3)
        w=blank_world();w['holdings']={'giver':{'food':10.}}
        r.ledger.initialize(w,[g,c,n]);return r,svc,ctl
    def w(self,r):return r.ledger.world()[1]
    def selected(self,r,ctl,op,recipient,status):
        ctl['choice']=(op,recipient);x=r.step('giver');self.assertEqual((x['attempt'],x['status']),(op,status),x);return x
    def test_actual_distinct_care_and_feeding_with_reopening_and_cold_return(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life';r,svc,ctl=self.setup(db)
            try:
                establish_rule(r,'CARE','nadia',5,9);establish_rule(r,'FEED','nadia',5,9)
                w=self.w(r);self.assertEqual(evaluate_material_conjunction(w,'giver','home','CARE')['decision'],'UNRESOLVED')
                self.assertEqual(evaluate_material_conjunction(w,'giver','home','CARE',recipient_ref='controller')['decision'],'NO_ADDITIONAL_RULE')
                self.assertEqual([x['at'] for x in temporal_material_gate_boundaries(w,'giver','home','CARE',0,12,recipient_ref='nadia')],[5,9])
                self.assertEqual(next_material_gate_discontinuity(w,r.ledger.actors(),12)['at'],5)
                self.selected(r,ctl,'CARE','controller','PERFORMED')
                self.assertEqual(self.w(r)['social_reproductive_labor'][-1]['recipient'],'controller')
                before=r.ledger.actor('giver')[1]['body']['rest'];self.selected(r,ctl,'CARE','nadia','BLOCKED')
                self.assertEqual(len(self.w(r)['social_reproductive_labor']),1)
                self.assertAlmostEqual(r.ledger.actor('giver')[1]['body']['rest'],before-.006)
                self.selected(r,ctl,'FEED','controller','PERFORMED');self.assertEqual(self.w(r)['holdings']['giver']['food'],9.)
                self.selected(r,ctl,'FEED','nadia','BLOCKED');self.assertEqual(self.w(r)['holdings']['giver']['food'],9.)
                # The same target-specific rule binds an independently planned response.
                ctl['response']='CARE';x=r.step('nadia',requested_action='SIGNAL',target='giver');self.assertEqual(x['status'],'PARTIAL');self.assertEqual(len(self.w(r)['social_reproductive_labor']),2)
                self.selected(r,ctl,'CARE','nadia','PERFORMED');self.assertEqual(self.w(r)['social_reproductive_labor'][-1]['recipient'],'nadia')
                ctl['response']='FEED';x=r.step('nadia',requested_action='SIGNAL',target='giver');self.assertEqual(x['status'],'PERFORMED');self.assertEqual(self.w(r)['material_feeding_events'][-1]['recipient'],'nadia');self.assertEqual(self.w(r)['holdings']['giver']['food'],8.)
                self.assertEqual(self.w(r)['material_feeding_events'][-1]['objective_particular_recipient_gate_readset'],['fiction:recipient:nadia:FEED'])
                r.step('giver',requested_action='REST');r.step('giver',requested_action='REST')
                snap=(self.w(r),r.ledger.actors());self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((self.w(r),r.ledger.actors()),snap);self.selected(r,ctl,'CARE','nadia','BLOCKED')
                ctl['response']='FEED';x=r.step('nadia',requested_action='SIGNAL',target='giver');self.assertEqual(x['status'],'PARTIAL');self.assertEqual(self.w(r)['holdings']['giver']['food'],8.)
                self.selected(r,ctl,'CARE','controller','PERFORMED');self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_aggregate_recipient_specific_gate_and_exact_owner_defense(self):
        with tempfile.TemporaryDirectory() as d:
            r,_,_=self.setup(Path(d)/'life')
            try:
                establish_rule(r,'CARE','nadia',4);establish_rule(r,'FEED','nadia',4)
                w=self.w(r);actors=r.ledger.actors();before=deepcopy((w,actors))
                self.assertEqual(settle_actual_care(w,actors,'giver','nadia','home')['status'],'BLOCKED')
                self.assertEqual(perform_one_actual_feeding(w,actors,'giver','nadia','home')['status'],'BLOCKED');self.assertEqual((w,actors),before)
                rows=[]
                for recipient in ('controller','nadia'):
                    for kind in ('QUALIFIED_REPRODUCTIVE_CARE','QUALIFIED_MATERIAL_FEEDING'):
                        ref=r.register_historical_routine_source({'kind':kind,'actor':'giver','location':'home','start_clock':0,'end_clock':8,'max_hours_per_active_day':1.,'description':'Bounded distinct reproductive course '+recipient})['source_ref']
                        row={'kind':kind,'actor':'giver','recipient':recipient,'location':'home','source_ref':ref,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}
                        if kind=='QUALIFIED_MATERIAL_FEEDING':row.update(supply_origin='GIVER_HELD_FOOD',food_units_per_active_day=.5)
                        rows.append(row)
                snap=(r.ledger.world(),r.ledger.actors());
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE'):r.background(5,rows)
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                r.background(4,rows);w=self.w(r)
                self.assertEqual({x['recipient'] for x in w['reproductive_labor_periods']},{'controller'})
                self.assertEqual({x['recipient'] for x in w['material_provisioning_periods']},{'controller'})
                self.assertEqual(w['holdings']['giver']['food'],8.)
                r.background(4,rows);w=self.w(r)
                self.assertEqual({x['recipient'] for x in w['reproductive_labor_periods']},{'controller','nadia'})
                self.assertEqual({x['recipient'] for x in w['material_provisioning_periods']},{'controller','nadia'})
                self.assertEqual(w['holdings']['giver']['food'],4.);self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_forged_recipient_scope_refuses_before_effect(self):
        with tempfile.TemporaryDirectory() as d:
            r,_,_=self.setup(Path(d)/'life')
            try:
                spec=establish_rule(r,'CARE','nadia',4);establish_rule(r,'FEED','nadia',4);w=self.w(r)
                for mutation in ('removed','widen','retarget','duplicate','alter','operation'):
                    bad=deepcopy(w);rows=bad['institutional_access_rules'];rule=next(x for x in rows if x['operation']=='CARE')
                    if mutation=='removed':rows.remove(rule)
                    elif mutation=='widen':rule.pop('target_recipient_ref')
                    elif mutation=='retarget':rule['target_recipient_ref']='controller'
                    elif mutation=='duplicate':rows.append(deepcopy(rule))
                    elif mutation=='operation':rule['operation']='WORK'
                    else:rule['effective_from']=1
                    before=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'PARTICULAR_RECIPIENT_RULE_SOURCE_DIVERGENCE'):evaluate_material_conjunction(bad,'giver','home','CARE',recipient_ref='controller')
                    self.assertEqual(bad,before)
                for mutation in ('unknown','wrong','dual','retroactive','reuse'):
                    bad=deepcopy(w);s=deepcopy(spec);s['positions']=[];rule=s['rules'][0];rule['id']+='-new'
                    if mutation=='unknown':rule['target_recipient_ref']='unknown'
                    elif mutation=='wrong':rule['operation']='WORK'
                    elif mutation=='dual':rule['target_object_ref']='fake'
                    elif mutation=='retroactive':rule['effective_from']=-1
                    else:rule['id']=spec['rules'][0]['id']
                    before=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'PARTICULAR_RECIPIENT_RULE_|STRUCTURAL_HISTORY_INVALID_RULE'):admit_authored_structural_history(bad,set(r.ledger.actors()),s)
                    self.assertEqual(bad,before)
            finally:r.close()

    def test_aggregate_course_for_one_person_is_not_a_course_for_another(self):
        with tempfile.TemporaryDirectory() as d:
            r,_,_=self.setup(Path(d)/'life',only_controller=True)
            try:
                for kind in ('QUALIFIED_REPRODUCTIVE_CARE','QUALIFIED_MATERIAL_FEEDING'):
                    ref=r.register_historical_routine_source({'kind':kind,'actor':'giver','location':'home','start_clock':0,'end_clock':4,'max_hours_per_active_day':1.,'description':'Bounded authored envelope, not permission to retarget a particular project'})['source_ref']
                    row={'kind':kind,'actor':'giver','recipient':'nadia','location':'home','source_ref':ref,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}
                    if kind=='QUALIFIED_MATERIAL_FEEDING':row.update(supply_origin='GIVER_HELD_FOOD',food_units_per_active_day=.5)
                    snap=(r.ledger.world(),r.ledger.actors());
                    with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_NO_PRACTICED_CARE_COURSE|PROVISION_NO_HISTORICAL_CARE_COURSE'):r.background(4,[row])
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

if __name__=='__main__':unittest.main()
