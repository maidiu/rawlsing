"""C12: one person's acquired cross-setting productive purpose makes
another person's material possibility reproducible. Neither access nor
recipient formation is transmitted from the producer's psyche.
Controlled authored charter and callback; actual owner-settled history.
"""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,exercised_formation_source_rows
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction,temporal_material_gate_boundaries
from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND

class ReproducedOtherPossibility(unittest.TestCase):
    def test_cross_setting_production_renewal_and_recipient_development(self):
        rows=[]
        with tempfile.TemporaryDirectory() as d:
            for formed,adapt,admit in ((True,True,True),(True,True,False),(True,False,False),(False,True,False)):
                with self.subTest(formed=formed,adapt=adapt,admit=admit):
                    rows.append(self.arm(Path(d)/f'{formed}-{adapt}-{admit}.db',formed,adapt,admit))
        self.assertEqual(len(rows),4)
        self.assertEqual([x['renewed'] for x in rows],[True,True,False,False])
        self.assertEqual([x['later'] for x in rows],['PRACTICE','WAIT','WAIT','WAIT'])
        self.assertEqual(rows[0]['before'],rows[1]['before'])
        self.assertEqual(rows[0]['after'],rows[1]['after'])
        print('C12_REPRODUCED_OTHER_POSSIBILITY',rows,flush=True)

    def arm(self,db,formed,adapt,admit):
        ctl={'phase':'home_form','support':'MAKE_SPACE','offers':[]}
        def select(p,project,op):
            qs=[q for q in p.get('practical_options',[]) if q.get('project_id')==project and q['operation']==op
                and not q.get('invited_actor_refs')]
            self.assertEqual(len(qs),1,(project,op,qs))
            return {'task':'actor_attempt','practical_option_id':qs[0]['option_id']}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            aid=p['actor']['id'];phase=ctl['phase']
            if task=='actor_attempt':
                if aid=='teacher' and p.get('requesting_actor'):
                    return {'task':task,'action':ctl['support']}
                if aid=='worker':
                    if phase in ('home_form','home_exercise'):return select(p,'morning','CARE')
                    if phase=='first_station':return select(p,'work','MAKE_OBJECT')
                    if phase=='replacement':
                        cs=[c for o in p['options'] if o['action']=='MAKE_OBJECT' for c in o.get('project_courses',[])
                            if c['project_id']=='new_work' and 'FORM_LINK:new_work_form' in c.get('recruitment_basis',[])]
                        if cs:return select(p,'new_work','MAKE_OBJECT')
                if aid=='nadia':
                    if phase in ('initial_practice','renewed_practice'):return select(p,'movement','PRACTICE')
                    if phase=='later':
                        cs=[c for o in p['options'] if o['action']=='PRACTICE' for c in o.get('project_courses',[])
                            if c['project_id']=='return_practice' and 'FORM_LINK:my_practice' in c.get('recruitment_basis',[])]
                        if cs:return select(p,'return_practice','PRACTICE')
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            ex=p['experience'];cs=[]
            if aid=='worker' and phase=='home_form':
                cues=[q['id'] for q in ex['perceived_cues'] if q['kind']=='performed_care' or q.get('source_actor')=='nadia']
                cs=[{'kind':'ADD_FORM','form':{'id':'home_care','kind':'RELATIONAL_INVESTMENT',
                    'content':'Leaving a moment for someone else to use what I have made possible.',
                    'cues':['nadia'],'enables':['CARE'],'scope':{'locations':['home'],'counterpart':'nadia'}},
                    'formation_basis':{'experience_ref':ex['ref'],'cue_refs':cues,'prior_episode_refs':[],'source_form_refs':[]},
                    'activity_refs':['morning']}]
            if aid=='worker' and phase=='first_station':
                offers=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='home_care']
                ctl['offers']=deepcopy(offers)
                if formed:
                    q,=offers
                    signs=[q for q in ex['perceived_cues'] if q.get('kind')=='performed_make_object' and q.get('source_actor')=='worker']
                    self.assertTrue(signs);sign=signs[-1]
                    cue='make_object' if 'make_object' in sign.get('tags',[]) else sign['kind']
                    if 'material_object' in sign.get('tags',[]):cue='material_object'
                    # Unlike a momentary performed-operation sign, actual co-presence
                    # of the institutional participant is a locally received cue
                    # that can recur after intervening activity and cold reopening.
                    presence,=[q for q in ex['perceived_cues'] if q.get('kind')=='coactor_present' and q.get('source_actor')=='teacher']
                    cs=[{'kind':'ADD_FORM','form':{'id':'new_work_form','kind':'MEDIATOR',
                        'content':'Make further usable things for another person.',
                        'cues':[cue,'teacher'],'enables':['MAKE_OBJECT'],'scope':{'locations':['hall']}},
                        'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id'],presence['id']],
                            'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':['home_care'],
                            'exercised_form_source_refs':['home_care']},
                        'new_undertaking':{'id':'new_work','object':'Further usable things',
                            'motive':'Leave another person real usable material','means':['MAKE_OBJECT'],'priority':.9}}]
            if aid=='nadia' and phase=='renewed_practice' and admit and ex.get('status')=='PERFORMED':
                sign,=[q for q in ex['perceived_cues'] if q['kind']=='performed_practice' and q.get('source_actor')=='nadia']
                presence,=[q for q in ex['perceived_cues'] if q['kind']=='coactor_present' and q.get('source_actor')=='teacher']
                cs=[{'kind':'ADD_FORM','form':{'id':'my_practice','kind':'MEDIATOR',
                    'content':'Return to this bodily practice in the hall.',
                    'cues':['teacher'],'enables':['PRACTICE'],'scope':{'locations':['hall']}},
                    'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id'],presence['id']],
                        'prior_episode_refs':[],'source_form_refs':[]},
                    'new_undertaking':{'id':'return_practice','object':'Further movement practice',
                        'motive':'Return to movement','means':['PRACTICE'],'priority':.9}}]
            return {'task':task,'candidates':cs}

        def runtime():return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        r=runtime()
        def w():return r.ledger.world()[1]
        def a(aid):return r.ledger.actor(aid)[1]
        def act(aid,op,status='PERFORMED',**kw):
            x=r.step(aid,requested_action=op,**kw);self.assertEqual(x['status'],status,x);return x
        def gate():return evaluate_material_conjunction(w(),'nadia','hall','PRACTICE')['decision']
        def openings():return [q for q in w()['positioned_material_records'] if q['kind']==PRACTICE_OPENING_KIND]
        try:
            world=blank_world();world['institutions']['hall_board']['members']=['teacher']
            world['sites']['hall'].update(access='public',stock=10,material_use_grants=['worker','boarder'])
            c={'id':'hall:practice','source_ref':'fiction:c12-reproductive-station','duration_ticks':90,
                'concurrent_places':1,'material_minimum_condition':.55}
            if adapt:c['reassign_station_within_place']=True
            world['institutions']['hall_board']['practice_opening_procedure']=c
            worker=adult('worker','Worker');worker['body'].update(rest=.99,nutrition=.95)
            worker['projects']=[{'id':'morning','object':'ordinary care','means':['CARE'],'addressed_party_ref':'nadia','status':'active'},
                                {'id':'work','object':'ordinary production','means':['MAKE_OBJECT'],'status':'active'}]
            n=newborn('nadia','Nadia');n['body'].update(motor=.45,rest=1.,nutrition=.95,comfort=.2)
            n['projects']=[{'id':'movement','object':'ordinary movement practice','means':['PRACTICE','SING'],'status':'active'}]
            teacher=adult('teacher','Teacher','hall');teacher['projects']=[{'id':'culture','object':'cultural activity','means':['MAKE_SPACE'],'status':'active'}]
            boarder=adult('boarder','Boarder','hall')
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':c['source_ref'],'positions':[],
                'rules':[{'id':'station-practice','operation':'PRACTICE','location':'hall','source_ref':c['source_ref'],
                'effective_from':0,'effective_until':None,'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':c['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
            people=[worker,n,teacher,boarder];admit_authored_structural_history(world,{x['id'] for x in people},spec)
            r.ledger.initialize(world,people,source_seals=[('hall_charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':c})])
            self.assertEqual(r.step('worker')['status'],'PERFORMED')
            ctl['phase']='home_exercise';self.assertEqual(r.step('worker')['status'],'PERFORMED')
            self.assertTrue(exercised_formation_source_rows(a('worker'),a('worker')['forms']['home_care'],'home',w()['clock']+1))
            ctl['phase']='quiet'
            for aid in ('worker','nadia','teacher','boarder'):
                if w()['positions'][aid]!='hall':act(aid,'MOVE',object_ref='hall')
            act('worker','REST');act('worker','REST')
            self.assertNotIn('home_care',{q['id'] for q in r.situated('worker')['recruited']})
            ctl['phase']='first_station';x=r.step('worker')
            self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','PERFORMED'))
            first,=w()['material_objects'];self.assertEqual(w()['sites']['hall']['stock'],8)
            self.assertTrue(ctl['offers']);self.assertEqual('new_work_form' in a('worker')['forms'],formed)
            if formed:
                f=a('worker')['forms']['new_work_form'];self.assertTrue(historical_form_standing(a('worker'),f))
                b=f['historical_formation'];self.assertEqual(b['cross_setting_exercised_formation_receipt']['location'],'hall')
                self.assertEqual(b['exercised_formation_uses'][0]['location'],'home')
            self.assertNotIn('new_work_form',a('nadia')['forms'])
            ctl['phase']='quiet';act('nadia','INSPECT',object_ref=first)
            act('nadia','SING',target='teacher',object_ref=first);original,=deepcopy(openings())
            self.assertEqual(gate(),'PERMITTED_BY_ALL_RULES')
            ctl['phase']='initial_practice';x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
            frozen=(r.ledger.world(),r.ledger.actors());r.close();r=runtime()
            self.assertEqual(frozen,(r.ledger.world(),r.ledger.actors()))
            if formed:
                self.assertTrue(historical_form_standing(a('worker'),a('worker')['forms']['new_work_form']))
                self.assertIn('new_work_form',{q['id'] for q in r.situated('worker')['recruited']})
            ctl['phase']='replacement';x=r.step('worker')
            self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT' if formed else 'WAIT','PERFORMED'))
            second=None
            if formed:
                second,=set(w()['material_objects'])-{first}
                self.assertEqual((w()['material_objects'][second]['maker'],w()['material_objects'][second]['owner']),('worker','hall_board'))
                self.assertEqual(w()['sites']['hall']['stock'],6)
                self.assertTrue(exercised_formation_source_rows(a('worker'),a('worker')['forms']['new_work_form'],'hall',w()['clock']+1))
            else:self.assertEqual(set(w()['material_objects']),{first})
            self.assertEqual(openings(),[original])
            ctl['phase']='quiet'
            if second:act('nadia','INSPECT',object_ref=second)
            else:act('nadia','WAIT')
            now=w()['clock'];bounds=temporal_material_gate_boundaries(w(),'nadia','hall','PRACTICE',now,now+30)
            if gate()!='BLOCKED':
                boundary=next(q['at'] for q in bounds if q['after_decision']=='BLOCKED')
                r.background(boundary-now,[])
            self.assertEqual(gate(),'BLOCKED')
            for aid in ('nadia','teacher','boarder'):act(aid,'REST')
            before=a('nadia')['body']['motor'];act('nadia','PRACTICE','BLOCKED')
            self.assertEqual(a('nadia')['body']['motor'],before)
            if second:
                act('boarder','REPAIR',object_ref=second)
                self.assertEqual(w()['sites']['hall']['stock'],5)
                self.assertEqual(gate(),'BLOCKED')
                ctl['support']='REFUSE';act('nadia','SING','PARTIAL',target='teacher',object_ref=second)
                self.assertEqual(openings(),[original])
                ctl['support']='MAKE_SPACE';act('nadia','SING',target='teacher',object_ref=second)
            renewed=formed and adapt
            self.assertEqual(gate(),'PERMITTED_BY_ALL_RULES' if renewed else 'BLOCKED')
            rows=openings();self.assertEqual(rows[0],original);self.assertEqual(len(rows),2 if renewed else 1)
            if renewed:
                self.assertEqual(rows[1]['replaces_opening_ref'],original['id'])
                self.assertEqual(rows[1]['effective_until'],original['effective_until'])
                self.assertEqual(rows[1]['station_object_ref'],second)
            ctl['phase']='renewed_practice'
            x=r.step('nadia') if renewed else act('nadia','PRACTICE','BLOCKED')
            self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED' if renewed else 'BLOCKED'))
            after=a('nadia')['body']['motor'];self.assertAlmostEqual(after-before,.008 if renewed else 0.)
            self.assertEqual('my_practice' in a('nadia')['forms'],admit)
            self.assertNotIn('new_work_form',a('nadia')['forms']);self.assertNotIn('my_practice',a('worker')['forms'])
            if admit:
                f=a('nadia')['forms']['my_practice'];self.assertTrue(historical_form_standing(a('nadia'),f))
                self.assertEqual(f['historical_formation']['source_form_refs'],[])
            frozen=(r.ledger.world(),r.ledger.actors());r.close();r=runtime()
            self.assertEqual(frozen,(r.ledger.world(),r.ledger.actors()))
            ctl['phase']='later';x=r.step('nadia')
            self.assertEqual(x['attempt'],'PRACTICE' if admit else 'WAIT')
            self.assertEqual(x['status'],'PERFORMED')
            self.assertAlmostEqual(a('nadia')['body']['motor']-after,.008 if admit else 0.)
            self.assertTrue(r.verify()['valid'])
            return {'formed':formed,'adapt':adapt,'admit':admit,'renewed':renewed,'before':before,'after':after,
                    'later':x['attempt'],'later_motor':a('nadia')['body']['motor'],'stock':w()['sites']['hall']['stock']}
        finally:r.close()

if __name__=='__main__':unittest.main()
