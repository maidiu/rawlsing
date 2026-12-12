"""HA XXXI–XXXII: a personally inspected name can precede a first visit.

The public inscription is not the independent route or admission rule.
Controlled callbacks elect issued options and may decline formation.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,blank_world,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.practical_difference import familiar_destination_rows
from um_sorok_organism.practical_inquiry import (
    PUBLIC_DESTINATION_GROUND,public_destination_terms,_public_destination_receipt_matches,
    public_destination_option,public_destination_alternatives,qualifies_public_destination_selection,
    own_move_arrival_event)

NOTICE='public-direction'
NEXT_NOTICE='hall-direction'

class PublicDestinationLocal(unittest.TestCase):
    def test_words_and_exact_receipt(self):
        self.assertEqual(public_destination_terms(['inspect','public_notice','destination:hall','destination:hall']),['hall'])
        for words in (None,[],['destination:hall'],['inspect','public_notice','destination:../hall'],
                      ['inspect','public_notice','destination:hall/other'],['inspect','public_notice','destination:'],
                      ['inspect','public_notice','destination:hall room']):
            self.assertEqual(public_destination_terms(words),[])
        n={'id':NOTICE,'public':True,'location':'home','effective_from':0,'effective_until':3,
           'public_terms':['destination:hall']}
        s={'id':'sign','kind':'performed_inspect','private_to':'a','source_actor':'a','clock':4,
           'location':'home','public_notice_ref':NOTICE,'tags':['inspect','public_notice','destination:hall']}
        e={'event_ref':'ev','public_notice_ref':NOTICE,'received_cue_ref':'sign','inspected_at_clock':4,
           'public_words_available':s['tags'][:]}
        e['id']=stable_id('encountered_public_notice',{'actor':'a','event':'ev','notice':NOTICE,'received_cue':'sign'})
        self.assertTrue(_public_destination_receipt_matches('a',e,s,n))
        for key,value in [('source_actor','b'),('private_to','b'),('clock',3),('location','hall'),('tags',[])]:
            self.assertFalse(_public_destination_receipt_matches('a',e,{**s,key:value},n))
        for key,value in [('public',False),('effective_until',2),('public_terms',['destination:other'])]:
            self.assertFalse(_public_destination_receipt_matches('a',e,s,{**n,key:value}))
        for key,value in [('id','fake'),('public_words_available',[]),('private_statement_not_public_content',True)]:
            self.assertFalse(_public_destination_receipt_matches('a',{**e,key:value},s,n))
        source={'clock':4,'destination_ref':'hall','exposure_ref':e['id']}
        q=public_destination_option('a',5,'home',source)
        self.assertEqual(q['world_request'],{'operation':'MOVE','addressed_party_ref':None,'material_object_ref':'hall'})
        self.assertIsNone(public_destination_option('a',3,'home',source))
        self.assertIsNone(public_destination_option('a',5,'hall',source))
        self.assertNotEqual(q,public_destination_option('a',6,'home',source))

    def test_separate_arrival_event(self):
        ev={'actor':'a','action':'MOVE','status':'PERFORMED','object_ref':'hall',
            'clock':4,'primary_occurrence_cue_ref':'d','own_arrival_cue_ref':'r'}
        d={'id':'d','kind':'performed_move','source_actor':'a','clock':4,'location':'home'}
        a={'id':'r','kind':'performed_move','source_actor':'a','private_to':'a','clock':4,
           'location':'hall','modality':'visual','tags':['move','arrival'],
           'departure_occurrence_cue_ref':'d'}
        def read(ev=ev,d=d,a=a):
            return own_move_arrival_event({'cues':[d,a]},{'id':'a'},ev,'home','hall')
        self.assertEqual(read()['primary_occurrence_cue_ref'],'r')
        self.assertEqual(ev['primary_occurrence_cue_ref'],'d')
        for key,val in [('status','BLOCKED'),('actor','b'),('object_ref','home'),
                        ('own_arrival_cue_ref','d'),('clock',5)]:
            self.assertIsNone(read(ev={**ev,key:val}))
        for key,val in [('source_actor','b'),('location','hall'),('clock',3)]:
            self.assertIsNone(read(d={**d,key:val}))
        for key,val in [('private_to','b'),('source_actor','b'),('location','home'),
                        ('clock',3),('modality','auditory'),('tags',['move']),
                        ('departure_occurrence_cue_ref','other')]:
            self.assertIsNone(read(a={**a,key:val}))
        self.assertIsNone(own_move_arrival_event({'cues':[d,a,a]},{'id':'a'},ev,'home','hall'))

class PublicDestinationNative(unittest.TestCase):
    def test_unread_decline_block_arrive_and_form(self):
        offered=[]
        for mode in ('unread','decline','blocked','arrive','form','unreceived'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode,offered)
        self.assertEqual(offered,[offered[0]]*len(offered))

    def arm(self,db,mode,offered):
        state={'choose':None,'formations':[],'notice':NOTICE,'allow_form':True}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                rows=p.get('historically_possible_public_destination_arrivals',[])
                state['formations'].extend(deepcopy(rows))
                if mode=='form' and rows and state['allow_form']:
                    return {'task':task,'candidates':[{'kind':'ADD_FORM',
                        'form':{'id':'arrival-meaning','kind':'MEDIATOR',
                            'content':'The place named on the notice has now been encountered.',
                            'cues':['move'],'enables':[],'scope':{'locations':['hall']},'access':'tacit'},
                        'formation_basis':rows[0]['formation_basis']}]}
                return {'task':task,'candidates':[]}
            if task!='actor_attempt':raise AssertionError(task)
            rows=[q for q in p['practical_options'] if q.get('grounds_status')==state['choose']]
            if state['choose']=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE':
                rows=[q for q in rows if q['world_request']['material_object_ref']==state['notice']]
            self.assertLessEqual(len(rows),1)
            return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        def actor():return r.ledger.actor('a')[1]
        def world():return r.ledger.world()[1]
        def choices(a=None):
            a=actor() if a is None else a;w=world();e=actor_access(a,w)
            return public_destination_alternatives(w,a,e)
        try:
            w=blank_world();w['sites']['hall']['access']='controlled' if mode=='blocked' else 'public'
            if mode=='unreceived':
                w['sites']['hall']['ordinary_environment']={'source_ref':'dark hall','origin_clock':0,
                    'phases':[{'ticks':20,'light':'dark','sound_path':'audible'},
                              {'ticks':20,'light':'dark','sound_path':'audible'}]}
            w['public_notices']=[{'id':NOTICE,'location':'home','public':True,'effective_from':0,
                'public_terms':['destination:hall'],'public_text':'The hall is a named destination.'},
                {'id':NEXT_NOTICE,'location':'hall','public':True,'effective_from':0,
                 'public_terms':['destination:workshop'],'public_text':'The workshop is a named destination.'}]
            w['sites']['workshop']['access']='public'
            r.ledger.initialize(w,[adult('a','A')])
            self.assertFalse(choices())
            if mode=='unread':
                self.assertEqual(r.step('a')['attempt'],'WAIT');self.assertFalse(choices());return
            state['choose']='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'
            x=r.step('a');self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
            a=actor();w=world();e=actor_access(a,w)
            self.assertFalse(familiar_destination_rows(materialize(a,w),e))
            rows=choices();self.assertEqual(len(rows),1)
            self.assertTrue(any(o['action']=='MOVE' for o in compose(materialize(a,w),e).candidate_actions))
            row=rows[0];offered.append(row)
            self.assertTrue(qualifies_public_destination_selection(w,a,e,'MOVE',row,row['option_id'],[],None,None))
            for field in ('notice_exposures','evidence_paths','participation_history','lived_genesis_episodes'):
                cut=deepcopy(a);cut[field]=[];self.assertFalse(choices(cut))
            if mode=='decline':
                state['choose']=None;self.assertEqual(r.step('a')['attempt'],'WAIT')
                self.assertEqual(world()['positions']['a'],'home');self.assertFalse(state['formations']);return
            state['choose']=PUBLIC_DESTINATION_GROUND
            self.assertEqual(r.plan('a').object_ref,'hall')
            for kwargs in ({'object_ref':'hall'},{'object_ref':'workshop'},{'target':'b'}):
                with self.assertRaisesRegex(ValueError,'PUBLIC_DESTINATION_CANNOT_BE_EXTERNALLY_REBOUND'):r.plan('a',**kwargs)
                with self.assertRaisesRegex(ValueError,'PUBLIC_DESTINATION_CANNOT_BE_EXTERNALLY_REBOUND'):r.step('a',**kwargs)
            x=r.step('a');success=mode!='blocked'
            self.assertEqual((x['attempt'],x['status']),('MOVE','PERFORMED' if success else 'BLOCKED'))
            self.assertEqual(world()['positions']['a'],'hall' if success else 'home')
            self.assertEqual(len(state['formations']),int(success and mode!='unreceived'))
            w=world();event=w['public_history'][-1]
            if success:
                self.assertNotEqual(event['primary_occurrence_cue_ref'],event['own_arrival_cue_ref'])
                self.assertIsNotNone(own_move_arrival_event(w,actor(),event,'home','hall'))
                path=next(p for p in reversed(actor()['evidence_paths']) if p.get('own_action')=='MOVE')
                self.assertEqual(event['own_arrival_cue_ref'] in path['received_cue_refs'],mode!='unreceived')
            else:self.assertNotIn('own_arrival_cue_ref',event)
            a=actor();self.assertEqual('arrival-meaning' in a['forms'],mode=='form')
            if mode=='form':
                from um_sorok_organism.historical_formation import historical_form_standing
                self.assertTrue(historical_form_standing(a,a['forms']['arrival-meaning']))
                cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('own_action')!='INSPECT']
                self.assertFalse(historical_form_standing(cut,a['forms']['arrival-meaning']))
            self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
            snap=(world(),r.ledger.actors())
        finally:r.close()
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            self.assertEqual(snap,(world(),r.ledger.actors()));self.assertTrue(r.verify()['valid'])
            # No second site's public words before actual local inspection.
            # Continuing life uses the existing public-information and MOVE
            # owners, even if no optional arrival meaning formed earlier.
            if mode in ('arrive','form','unreceived'):
                from um_sorok_organism.world import visible_notice_alternatives
                a=actor();w=world();e=actor_access(a,w)
                self.assertFalse(any(q['world_request']['material_object_ref']=='workshop' for q in choices()))
                present=[q for q in visible_notice_alternatives(w,a,e)
                         if q['world_request']['material_object_ref']==NEXT_NOTICE]
                self.assertEqual(len(present),int(mode!='unreceived'))
                if mode!='unreceived':
                    state['allow_form']=False;state['notice']=NEXT_NOTICE
                    state['choose']='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'
                    x=r.step('a');self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                    rows=choices();new=[q for q in rows if q['world_request']['material_object_ref']=='workshop']
                    self.assertEqual(len(new),1)
                    self.assertEqual(new[0]['received_destination_source']['notice_ref'],NEXT_NOTICE)
                    state['choose']=PUBLIC_DESTINATION_GROUND
                    x=r.step('a');self.assertEqual((x['attempt'],x['status']),('MOVE','PERFORMED'))
                    self.assertEqual(world()['positions']['a'],'workshop')
                    self.assertEqual(len(state['formations']),2)
                    self.assertEqual('arrival-meaning' in actor()['forms'],mode=='form')
                    self.assertFalse(actor()['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()

if __name__=='__main__':unittest.main()
