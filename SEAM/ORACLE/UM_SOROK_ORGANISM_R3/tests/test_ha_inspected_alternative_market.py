"""HA XXVI–XXVII: personally encountered public words can open a new course.

The institution's promise and actual purchasing power remain independent.
Native joined course is deliberately separate from the local words court.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.household_reproduction import (
    NOTICE_MARKET_GROUND,_market_notice_words_match,household_practical_alternatives,
    qualifies_own_purchase_selection,personally_lived_household_purchase_reorganizations,
    personally_lived_selected_alternative_market_purchases,_alternative_market_option,
    PROCUREMENT_INQUIRY_GROUND,_procurement_form_source,_procurement_inquiry_option,
    procurement_formed_inquiry_alternatives,possible_procurement_formed_inquiry_formations)
from um_sorok_organism.types import stable_id

BUY='BUY_HOUSEHOLD_FOOD'
DELIVER='DELIVER_HOUSEHOLD_FOOD'
NOTICE='hall-market-offer'
LATER_NOTICE='workshop-public-course'

class MarketWordsCourt(unittest.TestCase):
    def test_exact_public_words(self):
        n={'id':NOTICE,'location':'hall','public':True,'effective_from':3,
           'effective_until':8,'public_terms':['BUY_HOUSEHOLD_FOOD']}
        s={'id':'sign','public_notice_ref':NOTICE,'source_actor':'mother',
           'private_to':'mother','location':'hall','kind':'performed_inspect',
           'clock':9,'tags':['inspect','public_notice','BUY_HOUSEHOLD_FOOD']}
        e={'public_notice_ref':NOTICE,'received_cue_ref':'sign','inspected_at_clock':9,
           'event_ref':'ev','public_words_available':s['tags'][:]}
        e['id']=stable_id('encountered_public_notice',{'actor':'mother','event':'ev',
                       'notice':NOTICE,'received_cue':'sign'})
        def check(e=e,s=s,n=n,actor='mother',site='hall'):
            return _market_notice_words_match(e,s,n,actor,site)
        self.assertTrue(check())
        self.assertTrue(check(n={**n,'effective_until':None}))
        self.assertTrue(check(n={**n,'public_text':'A different promise.'}))
        for key,value in [('public',False),('location','home'),('id','other'),
                          ('effective_from',9),('effective_until',7),
                          ('public_terms',[]),('public_terms',['WORK']),
                          ('public_terms','BUY_HOUSEHOLD_FOOD'),('public_terms',[1])]:
            with self.subTest(domain='notice',key=key,value=value):
                self.assertFalse(check(n={**n,key:value}))
        for key,value in [('source_actor','father'),('private_to','father'),
                          ('location','home'),('kind','public_notice_visible'),
                          ('clock',8),('id','other'),('public_notice_ref','other'),('tags',[])]:
            with self.subTest(domain='sign',key=key):
                self.assertFalse(check(s={**s,key:value}))
        for key,value in [('public_words_available',[]),('public_notice_ref','other'),
                          ('received_cue_ref','other'),('inspected_at_clock',True),
                          ('event_ref','other'),('id','other'),
                          ('private_statement_not_public_content',True)]:
            with self.subTest(domain='exposure',key=key):
                self.assertFalse(check(e={**e,key:value}))
        self.assertFalse(check(actor='father'))
        self.assertFalse(check(site='home'))

    def test_as_of_source_choice(self):
        p={'id':'purchase','clock':2,'site':'workshop'}
        b={'id':'blocked','clock':4,'site':'workshop','own_status':'BLOCKED'}
        n={'notice_exposure_ref':'read','clock':6,'site':'hall'}
        args=('mother',8,'household','hall')
        def option(ps=[p],bs=[b],ns=[n],site='hall'):
            return _alternative_market_option(*args[:3],site,ps,bs,ns)
        base=option();self.assertIsNotNone(base)
        self.assertEqual(option(ps=[p,{'id':'later','clock':9,'site':'hall'}]),base)
        self.assertEqual(option(ns=[n,{'notice_exposure_ref':'later','clock':10,'site':'hall'}]),base)
        self.assertEqual(option(bs=[b,{**b,'id':'later','clock':9}]),base)
        self.assertIsNone(option(ps=[p,{'id':'intervening','clock':7,'site':'hall'}]))
        self.assertIsNone(option(bs=[{**b,'own_status':'PERFORMED'}]))
        self.assertIsNone(option(ns=[{**n,'clock':4}]))
        self.assertIsNone(option(ns=[{**n,'clock':9}]))
        self.assertIsNone(option(ns=[]))
        self.assertIsNone(option(bs=[]))
        self.assertIsNone(option(site='workshop'))
        self.assertIsNone(option(bs=[b,{**b,'id':'newer','clock':7,'own_status':'PERFORMED'}]))

    def test_procurement_form_source_exactness(self):
        q={'event_ref':'purchase-event','experience_ref':'purchase-ex','episode_ref':'purchase-ep',
           'perceived_cue_ref':'buy-sign','clock':8,'site':'hall'}
        c={'id':'course','purchase_receipt':q,'earlier_blocked_attempt_ref':'blocked',
           'notice_source':{'notice_ref':'old','episode_ref':'read-ep'}}
        e={'id':'blocked','episode_ref':'blocked-ep'}
        b={'actor':'mother','event':'purchase-event','experience_ref':'purchase-ex',
           'retained_prior_episode_dependency':True,'retained_current_receipt_dependency':True,
           'prior_episodes':[{'ref':'blocked-ep'},{'ref':'read-ep'}],
           'received_signs':[{'ref':'buy-sign'}],'activity_refs':[]}
        f={'id':'form','enables':[],'historical_formation':b}
        def source(f=f,c=c,e=e):return _procurement_form_source('mother',f,c,e)
        s=source();self.assertIsNotNone(s)
        for key,value in [('actor','father'),('event','another'),('experience_ref','other'),
                          ('retained_prior_episode_dependency',False),('retained_current_receipt_dependency',False),
                          ('prior_episodes',[{'ref':'blocked-ep'}]),('received_signs',[{'ref':'foreign'}]),
                          ('new_undertaking_ref','project'),('activity_refs',['project'])]:
            self.assertIsNone(source(f={**f,'historical_formation':{**b,key:value}}))
        self.assertIsNone(source(f={**f,'enables':['INSPECT']}))
        self.assertIsNone(source(f={**f,'tendencies':[{'action':'INSPECT'}]}))
        self.assertIsNone(source(c={**c,'earlier_blocked_attempt_ref':'other'}))
        base={'actor':'mother','as_of_clock':11,'operation':'INSPECT','project_id':None,
              'grounds_status':'ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE','notice_presence_ref':'public_notice_visible:new:11',
              'world_request':{'operation':'INSPECT','addressed_party_ref':None,'material_object_ref':'new'}}
        def option(s=s,b=base):return _procurement_inquiry_option('mother',11,'workshop',s,b)
        row=option();self.assertIsNotNone(row)
        self.assertEqual(row['world_request'],base['world_request'])
        self.assertNotIn('public_words_available',row)
        self.assertEqual(option(),row)
        self.assertIsNone(option(s={**s,'origin_clock':11}))
        self.assertIsNone(option(s={**s,'earlier_notice_ref':'new'}))
        for key,value in [('actor','father'),('as_of_clock',10),('operation','MOVE'),('project_id','p'),
                          ('grounds_status','UNISSUED'),('notice_presence_ref','forged')]:
            self.assertIsNone(option(b={**base,key:value}))
        self.assertIsNone(option(b={**base,'world_request':{**base['world_request'],'addressed_party_ref':'father'}}))

class AlternativeMarketCourse(unittest.TestCase):
    def test_actual_inspection_then_optional_alternative_purchase(self):
        options=[]
        for mode in ('unread','read_decline','read_unfunded','read_funded','read_funded_form'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode,options)
        # Funding changes after the same personal receipt; it is not part
        # of the option identity or semantic content.
        self.assertEqual(options[0],options[1])
        self.assertEqual(options[0],options[2])

    def arm(self,db,mode,options):
        state={'choose':None,'offers':[],'forms':[],'inquiries':[]}
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                if p['actor']['id']=='mother':
                    offers=p.get('historically_possible_household_purchase_reorganizations',[])
                    state['forms'].extend(deepcopy(offers))
                    if mode=='read_funded_form' and offers:
                        b=offers[0]['formation_basis']
                        return {'task':task,'candidates':[{'kind':'ADD_FORM',
                            'form':{'id':'procurement-meaning','kind':'MEDIATOR',
                                'content':'A public notice can matter when an ordinary arrangement changes.',
                                'cues':['public_notice'],'enables':[],
                                'scope':{'locations':['hall','workshop']},'access':'tacit'},
                            'formation_basis':b}]}
                    inquiries=p.get('historically_possible_procurement_formed_inquiries',[])
                    state['inquiries'].extend(deepcopy(inquiries))
                    if mode=='read_funded_form' and inquiries:
                        return {'task':task,'candidates':[{'kind':'ADD_FORM',
                            'form':{'id':'later-inquiry-meaning','kind':'MEDIATOR',
                                'content':'What is publicly written has to be considered in its own setting.',
                                'cues':['public_notice'],'enables':[],
                                'scope':{'locations':['workshop']},'access':'tacit'},
                            'formation_basis':inquiries[0]['formation_basis']}]}
                return {'task':task,'candidates':[]}
            if task!='actor_attempt':raise AssertionError(task)
            if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
            kind=state['choose']
            rows=[q for q in p['practical_options'] if q.get('grounds_status')==kind] if kind else []
            if kind=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE':
                rows=[q for q in rows if q['world_request']['material_object_ref']==NOTICE]
            if kind==NOTICE_MARKET_GROUND:state['offers']=deepcopy(rows)
            if kind==PROCUREMENT_INQUIRY_GROUND:
                rows=[q for q in rows if q['world_request']['material_object_ref']==LATER_NOTICE]
            self.assertLessEqual(len(rows),1)
            return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        r=ConstitutiveRuntime(str(db),semantic=svc)
        def world():return r.ledger.world()[1]
        def actor():return r.ledger.actor('mother')[1]
        def step(who,op,obj=None):
            return r.step(who,requested_action=op,object_ref=obj)
        def performed(who,op,obj=None):
            self.assertEqual(step(who,op,obj)['status'],'PERFORMED')
        def field(a=None):
            a=actor() if a is None else a;w=world();e=actor_access(a,w)
            return e,compose(materialize(a,w),e)
        def offered(a=None):
            a=actor() if a is None else a;e,s=field(a)
            return [q for o in s.candidate_actions if o['action']==BUY
                    for q in household_practical_alternatives(world(),a,e,o)
                    if q['grounds_status']==NOTICE_MARKET_GROUND]
        try:
            w,people=household_world()
            w['accounts']['father']=.25
            w['household_reproduction_charters']['household']['markets']=['workshop','hall']
            w['sites']['hall'].update(food=1,food_price=.25,access='public')
            w['accounts']['hall_board']=.25
            w.setdefault('public_notices',[]).append({'id':NOTICE,'location':'hall','public':True,
                'effective_from':0,'public_terms':['BUY_HOUSEHOLD_FOOD'],
                'public_text':'Household purchases may be attempted here.'})
            w['public_notices'].append({'id':LATER_NOTICE,'location':'workshop','public':True,
                'effective_from':0,'public_terms':['WORK'],'public_text':'Ask about the next work session.'})
            for edge in w['ordinary_route_network']['edges']:edge['last_clock']=1000
            for a in people:
                if a['id']=='mother':
                    a['projects']=[];a['body']['language']=.65
            r.ledger.initialize(w,people)
            for who,op,obj in [('father','WORK',None),('father','MOVE','home'),
                               ('father','CONTRIBUTE_HOUSEHOLD_CASH','household'),
                               ('mother','MOVE','workshop'),('mother',BUY,'household'),('mother','MOVE','home')]:
                performed(who,op,obj)
            state['choose']='OWN_LIVED_HOUSEHOLD_PURCHASE_CONTINUATION'
            self.assertEqual(r.step('mother')['attempt'],DELIVER)
            performed('father','WAIT');performed('mother','MOVE','workshop')
            state['choose']='OWN_LIVED_HOUSEHOLD_MARKET_PURCHASE_RECURRENCE'
            x=r.step('mother');self.assertEqual((x['attempt'],x['status']),(BUY,'BLOCKED'))
            performed('mother','MOVE','home');performed('mother','REST')
            performed('mother','MOVE','hall')
            self.assertFalse(offered()) # visible sign is not its words
            if mode=='unread':
                state['choose']=None;self.assertEqual(r.step('mother')['attempt'],'WAIT')
                self.assertFalse(offered())
                return
            state['choose']='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'
            x=r.step('mother');self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
            self.assertEqual(len(offered()),1)
            # The independent contribution is deliberately after inspection.
            performed('father','CONTRIBUTE_HOUSEHOLD_CASH','household') if mode in ('read_funded','read_funded_form') else performed('father','WAIT')
            a=actor();e,_=field();rows=offered();self.assertEqual(len(rows),1);row=rows[0]
            self.assertEqual(row['binding_status'],'RECEIVED_PUBLIC_OFFER_NOT_PRESENT_PURCHASING_POWER')
            self.assertTrue(qualifies_own_purchase_selection(world(),a,e,BUY,row,row['option_id'],[],None,None))
            for key in ('earlier_blocked_attempt_ref','notice_source'):
                forged={**row,key:'wrong'}
                self.assertFalse(qualifies_own_purchase_selection(world(),a,e,BUY,forged,row['option_id'],[],None,None))
            for field_name in ('notice_exposures','participation_history','lived_genesis_episodes'):
                cut=deepcopy(a);cut[field_name]=[]
                self.assertFalse(offered(cut))
            cut=deepcopy(a);cut['evidence_paths']=[q for q in cut['evidence_paths'] if q.get('own_action')!='INSPECT']
            self.assertFalse(offered(cut))
            self.assertFalse(a['projects'])
            if mode=='read_decline':
                state['choose']=None;self.assertEqual(r.step('mother')['attempt'],'WAIT')
                self.assertFalse(state['forms'])
                return
            options.append(row)
            state['choose']=NOTICE_MARKET_GROUND
            self.assertEqual(r.plan('mother').object_ref,'household')
            with self.assertRaisesRegex(ValueError,'HOUSEHOLD_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                r.plan('mother',object_ref='other')
            before=world()['sites']['hall']['food']
            x=r.step('mother');funded=mode in ('read_funded','read_funded_form')
            self.assertEqual((x['attempt'],x['status']),(BUY,'PERFORMED' if funded else 'BLOCKED'))
            self.assertEqual(world()['sites']['hall']['food'],before-int(funded))
            a=actor()
            paths=[q for q in a['evidence_paths'] if q.get('selected_own_market_notice_course_analytic_only')]
            self.assertEqual(len(paths),1)
            self.assertEqual(paths[0]['selected_own_market_notice_course_analytic_only'],state['offers'][0])
            self.assertEqual(len(personally_lived_household_purchase_reorganizations(world(),a,'household')),int(funded))
            self.assertEqual(len(state['forms']),2*int(funded))
            retained=personally_lived_selected_alternative_market_purchases(world(),a,'household')
            self.assertEqual(len(retained),int(funded))
            if funded:
                self.assertEqual(retained[0]['selected_option_ref'],row['option_id'])
                self.assertEqual(retained[0]['notice_source'],row['notice_source'])
                self.assertEqual([len(f['formation_basis']['prior_episode_refs']) for f in state['forms']],[2,1])
                cut=deepcopy(a);cut['notice_exposures']=[]
                self.assertFalse(personally_lived_selected_alternative_market_purchases(world(),cut,'household'))
                self.assertEqual(len(personally_lived_household_purchase_reorganizations(world(),cut,'household')),1)
                cut=deepcopy(a)
                for q in cut['evidence_paths']:q.pop('selected_own_market_notice_course_analytic_only',None)
                self.assertFalse(personally_lived_selected_alternative_market_purchases(world(),cut,'household'))
                self.assertEqual(len(personally_lived_household_purchase_reorganizations(world(),cut,'household')),1)
            self.assertFalse(a['projects'])
            self.assertTrue(r.verify()['valid']);snapshot=(world(),r.ledger.actors())
        finally:r.close()
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            self.assertEqual((world(),r.ledger.actors()),snapshot)
            self.assertEqual(personally_lived_selected_alternative_market_purchases(world(),actor(),'household'),retained)
            performed('mother','MOVE','home')
            self.assertEqual(personally_lived_selected_alternative_market_purchases(world(),actor(),'household'),retained)
            self.assertEqual(DELIVER in field()[0].affordances,funded)
            if mode=='read_funded_form':
                from um_sorok_organism.historical_formation import historical_form_standing
                from um_sorok_organism.world import visible_notice_alternatives
                performed('mother','REST');performed('mother','MOVE','workshop')
                a=actor();w=world();e=actor_access(a,w)
                from dataclasses import asdict
                def choices(a):
                    e=actor_access(a,w);s=asdict(compose(materialize(a,w),e))
                    return procurement_formed_inquiry_alternatives(w,a,e,s,visible_notice_alternatives(w,a,e))
                self.assertTrue(historical_form_standing(a,a['forms']['procurement-meaning']))
                self.assertIn('INSPECT',e.affordances)
                self.assertTrue(visible_notice_alternatives(w,a,e,ordinary_only=True))
                self.assertIn('INSPECT',[q['action'] for q in compose(materialize(a,w),e).candidate_actions])
                blind=deepcopy(a);blind['body']['sensor']=0.
                blind_access=actor_access(blind,w)
                self.assertFalse(visible_notice_alternatives(w,blind,blind_access,ordinary_only=True))
                self.assertNotIn('INSPECT',blind_access.affordances)
                self.assertFalse(choices(blind))
                observed=choices(a)
                if len(observed)!=1:
                    from um_sorok_organism.household_reproduction import _procurement_form_sources
                    access=actor_access(a,w)
                    situated=asdict(compose(materialize(a,w),access))
                    # Diagnostic only: preserve the original positive and every
                    # hostile cut. Do not make a missing alternative succeed.
                    self.fail(repr({
                        'expected_choices':1,'actual_choices':len(observed),
                        'qualified_form_sources':_procurement_form_sources(w,a),
                        'recruited_form_ids':[f['id'] for f in situated['recruited']],
                        'inspect_survives':any(q['action']=='INSPECT' for q in situated['candidate_actions']),
                        'inspect_accessible':'INSPECT' in access.affordances,
                        'visible_notice_alternatives':visible_notice_alternatives(w,a,access),
                        'actor':a['id'],'clock':w['clock']}))
                cut=deepcopy(a);cut['forms'].pop('procurement-meaning')
                self.assertFalse(choices(cut))
                cut=deepcopy(a);cut['notice_exposures']=[]
                self.assertFalse(choices(cut))
                self.assertTrue(visible_notice_alternatives(w,cut,actor_access(cut,w)))
                state['choose']=None;self.assertEqual(r.step('mother')['attempt'],'WAIT')
                self.assertFalse(state['inquiries'])
                state['choose']=PROCUREMENT_INQUIRY_GROUND
                x=r.step('mother');self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                self.assertEqual(len(state['inquiries']),1)
                a=actor();f=a['forms']['later-inquiry-meaning']
                self.assertTrue(historical_form_standing(a,f))
                self.assertEqual(f['historical_formation']['source_form_refs'],['procurement-meaning'])
                cut=deepcopy(a);cut['forms'].pop('procurement-meaning')
                self.assertFalse(historical_form_standing(cut,f))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

if __name__=='__main__':unittest.main()
