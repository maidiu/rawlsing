"""Independent commons: distinct uses, actual stock contention and continuing care.

This sourcefree arrangement is a particular fictional condition, not a
universal moral priority, native food right or person's conscious intention.
"""
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from um_sorok_organism.material_conjunction import admit_authored_structural_history,commons_reserve_model,COMMONS_RESERVE_POLICY
from um_sorok_organism.material_provisioning import (commons_draw_available,current_feeding_sources,settle_selected_self_meal,_allocate_commons_with_reserve)
from um_sorok_organism.routine_sources import acquired_routine_processes


def install_reserve(rt,units=1):
    v,w=rt.ledger.world();ref='fiction:commons-reserve'
    spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':ref,'positions':[],'rules':[],
          'commons_reproductive_reserve':{'home':{'source_ref':ref,'policy':COMMONS_RESERVE_POLICY,'reserved_units':units}}}
    rt.ledger.seal_source(ref,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
    v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
    rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_COMMONS_RESERVE',None,{'not_actor_experience':True,'source_ref':ref})
    return spec

class CommonsReserve(unittest.TestCase):
    def runtime(self,db,ctl):
        def policy(task,p):
            aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                if ctl.get('acquire') and aid=='other':
                    for offer in p.get('historically_possible_recurrent_routines',[]):
                        if offer['basis']['operation']=='EAT':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':offer['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if p.get('requesting_actor') is not None:return {'task':task,'action':'FEED' if aid=='giver' else 'WAIT'}
                op=ctl.get(aid,'WAIT');project={'EAT':'meal','FEED':'care','CONTRIBUTE_FOOD_COMMONS':'pool'}.get(op)
                if project:
                    rows=[x for x in p.get('practical_options',[]) if x.get('project_id')==project and x['operation']==op]
                    rows=[x for x in rows if x.get('selected_self_meal_source') in (None,'MUTUAL_AID_FOOD') and x.get('selected_feeding_source') in (None,'MUTUAL_AID_FOOD')]
                    selected=[x for x in rows if x.get('selected_self_meal_source')=='MUTUAL_AID_FOOD' or x.get('selected_feeding_source')=='MUTUAL_AID_FOOD']
                    rows=selected or rows
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':op} if op in ('WAIT','REST') else {'task':task,'action':'WAIT'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
    def seed(self,r,stock=12,other_food=0,pantry=0):
        w=blank_world();w['sites']['home']['food']=pantry;w['holdings']={'donor':{'food':stock},'other':{'food':other_food}}
        g=adult('giver','Giver');g['projects']=[{'id':'care','object':'feed the child','addressed_party_ref':'child','means':['CARE','FEED'],'status':'active'}]
        o=adult('other','Other');o['projects']=[{'id':'meal','object':'eat','means':['EAT'],'status':'active'}]
        d=adult('donor','Donor');d['projects']=[{'id':'pool','object':'contribute to the shared store','means':['CONTRIBUTE_FOOD_COMMONS'],'status':'active'}]
        n=newborn('child','Child');n['body']['nutrition']=.45
        for a in (g,o,d):a['body']['rest']=1.
        r.ledger.initialize(w,[g,o,d,n])
    def stock(self,r):return r.ledger.world()[1]['sites']['home']['mutual_aid_food']
    def contribute(self,r,ctl,n):
        ctl['donor']='CONTRIBUTE_FOOD_COMMONS'
        for _ in range(n):
            result=r.step('donor');self.assertEqual((result['attempt'],result['status']),('CONTRIBUTE_FOOD_COMMONS','PERFORMED'),result)
            r.step('donor',requested_action='REST')
        ctl['donor']='WAIT'
    def test_same_actual_contribution_different_independent_use(self):
        for reserve in (False,True):
            with self.subTest(reserve=reserve),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';ctl={};r=self.runtime(db,ctl)
                try:
                    self.seed(r);self.contribute(r,ctl,2)
                    if reserve:install_reserve(r)
                    self.assertEqual(self.stock(r),2);ctl['other']='EAT'
                    self.assertEqual(r.step('other')['status'],'PERFORMED');self.assertEqual(self.stock(r),1)
                    # Requested EAT tests actual settlement even if an option is not offered.
                    x=r.step('other',requested_action='EAT');self.assertEqual(x['status'],'BLOCKED' if reserve else 'PERFORMED',x)
                    self.assertEqual(self.stock(r),int(reserve));before=r.ledger.actor('child')[1]['body']['nutrition']
                    ctl['giver']='FEED';feed=r.step('child',requested_action='SIGNAL',target='giver')
                    self.assertEqual(feed['status'],'PERFORMED' if reserve else 'PARTIAL',feed)
                    self.assertEqual(self.stock(r),0)
                    if reserve:self.assertGreater(r.ledger.actor('child')[1]['body']['nutrition'],before)
                    else:self.assertLessEqual(r.ledger.actor('child')[1]['body']['nutrition'],before)
                    self.contribute(r,ctl,2);self.assertEqual(self.stock(r),2)
                    frozen=(r.ledger.world(),r.ledger.actors());self.assertTrue(r.verify()['valid'])
                finally:r.close()
                r=self.runtime(db,ctl)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),frozen)
                    x=r.step('other');self.assertEqual((x['attempt'],x['status']),('EAT','PERFORMED'),x);self.assertEqual(self.stock(r),1)
                    self.assertEqual(len(r.ledger.world()[1]['food_commons_history']),4)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
    def test_acquired_self_meal_and_care_compete_over_compressed_pool(self):
        for reserve in (False,True):
            with self.subTest(reserve=reserve),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';ctl={'acquire':True};r=self.runtime(db,ctl)
                try:
                    self.seed(r);self.contribute(r,ctl,7);ctl['other']='EAT'
                    for _ in range(3):
                        x=r.step('other');self.assertEqual((x['attempt'],x['status']),('EAT','PERFORMED'),x)
                    self.assertEqual(self.stock(r),4)
                    own,=[p for p in acquired_routine_processes(r.ledger.world()[1]) if p['kind']=='QUALIFIED_SELF_MEAL'];self.assertEqual(own['supply_origin'],'MUTUAL_AID_FOOD')
                    if reserve:install_reserve(r,2)
                    clock=r.ledger.world()[1]['clock'];ref=r.register_historical_routine_source({'kind':'QUALIFIED_MATERIAL_FEEDING','actor':'giver','location':'home','start_clock':clock,'end_clock':clock+4,'max_hours_per_active_day':1.,'description':'Bounded continuing care envelope; not individual meal choices'})['source_ref']
                    feed={'kind':'QUALIFIED_MATERIAL_FEEDING','actor':'giver','recipient':'child','location':'home','source_ref':ref,'supply_origin':'MUTUAL_AID_FOOD','hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}
                    r.background(4,[{**own,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'},feed]);w=r.ledger.world()[1]
                    meal=w['material_self_meal_periods'][-1];care=w['material_provisioning_periods'][-1]
                    self.assertEqual((meal['consumed_food_units'],care['consumed_food_units']),(1.33333,2.66667) if reserve else (2.,2.));self.assertEqual(self.stock(r),0)
                    if reserve:
                        self.assertEqual(meal['uncovered_due_to_reserved_allocation_units'],.66667)
                        self.assertEqual(meal['uncovered_due_to_material_shortage_units'],2.)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
    def test_selected_source_and_recipient_rights_remain_independent(self):
        from test_h25_m2_particular_reproduction import establish_rule
        with tempfile.TemporaryDirectory() as d:
            ctl={};r=self.runtime(Path(d)/'life',ctl)
            try:
                self.seed(r,other_food=1,pantry=2);self.contribute(r,ctl,2);install_reserve(r)
                ctl['other']='EAT';x=r.step('other');self.assertEqual((x['attempt'],x['status']),('EAT','PERFORMED'),x)
                w=r.ledger.world()[1];self.assertEqual(w['holdings']['other']['food'],1);self.assertEqual(w['sites']['home']['food'],2);self.assertEqual(self.stock(r),1)
                self.assertNotIn('objective_commons_reserve_basis',str(w['public_history']))
                # Once the selected source is unavailable, a direct stale
                # source request cannot silently spend private or pantry food.
                snap=deepcopy(w);result=settle_selected_self_meal(w,'other','home','MUTUAL_AID_FOOD','ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE')
                self.assertEqual(result[0],'BLOCKED');self.assertEqual(w,snap)
                self.assertNotIn('MUTUAL_AID_FOOD',current_feeding_sources(w,'other','home',self_meal=True))
                self.assertIn('MUTUAL_AID_FOOD',current_feeding_sources(w,'giver','home'))
                clock=w['clock'];establish_rule(r,'FEED','child',clock+2)
                x=r.step('child',requested_action='SIGNAL',target='giver');self.assertEqual(x['status'],'PARTIAL');self.assertEqual(self.stock(r),1)
                r.step('other',requested_action='EAT');self.assertEqual(r.ledger.world()[1]['holdings']['other']['food'],0);self.assertEqual(self.stock(r),1)
                x=r.step('child',requested_action='SIGNAL',target='giver');self.assertEqual(x['status'],'PERFORMED');self.assertEqual(self.stock(r),0)
                w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],2)
                self.assertEqual(w['material_feeding_events'][-1]['objective_commons_reserve_basis']['reserved_units'],1)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_scope_pins_and_simultaneous_nulls(self):
        with tempfile.TemporaryDirectory() as d:
            r=self.runtime(Path(d)/'life',{})
            try:
                self.seed(r);spec=install_reserve(r,2);w=r.ledger.world()[1]
                for arm in ('remove','alter','unsourced_site','duplicate'):
                    bad=deepcopy(w)
                    if arm=='remove':bad['sites']['home'].pop('commons_reproductive_reserve')
                    elif arm=='alter':bad['sites']['home']['commons_reproductive_reserve']['reserved_units']=1
                    elif arm=='unsourced_site':bad['sites']['workshop']['commons_reproductive_reserve']=deepcopy(bad['sites']['home']['commons_reproductive_reserve'])
                    snap=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'COMMONS_RESERVE_'):
                        if arm=='duplicate':admit_authored_structural_history(bad,set(r.ledger.actors()),spec)
                        else:commons_reserve_model(bad,'workshop' if arm=='unsourced_site' else 'home')
                    self.assertEqual(bad,snap)
                model=commons_reserve_model(w,'home');claims=[{'id':'self','requested_units':'4','self_meal':True},{'id':'feed','requested_units':'0.5'}]
                f=lambda p,q:dict((c['id'],x) for c,x in _allocate_commons_with_reserve(Decimal(p),q,model))
                self.assertEqual(f(3,claims),{'self':Decimal(1),'feed':Decimal('.5')});self.assertEqual(f(3,claims),f(3,list(reversed(claims))))
                self.assertEqual(f(1,claims[:1]),{'self':Decimal(0)})
                self.assertEqual(f(0,claims),{'self':Decimal(0),'feed':Decimal(0)})
                # No actual stock or grant is created by a reserve policy.
                self.assertEqual(commons_draw_available(w,'home',self_meal=True),0)
                self.assertEqual(current_feeding_sources(w,'other','home',self_meal=True),[])
                snap=deepcopy(w);self.assertEqual(settle_selected_self_meal(w,'other','home','MUTUAL_AID_FOOD','ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE')[0],'BLOCKED');self.assertEqual(w,snap)
            finally:r.close()
if __name__=='__main__':unittest.main()
