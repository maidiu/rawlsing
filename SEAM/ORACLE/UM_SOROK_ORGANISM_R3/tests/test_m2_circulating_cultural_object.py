"""Cross-setting circulation becomes an interpersonal cultural opportunity, not a destiny."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import newborn
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.world import SHARED_ENCOUNTER_POLICY
from um_sorok_organism.ordinary_route_interruptions import FARE_REVISION_POLICY
from tests.test_m2_artifact_departure import fixture


class CirculatingCulturalObject(unittest.TestCase):
    def test_actual_carriage_can_open_a_new_personal_cultural_history(self):
        for arm in ('fare_block','silent','decline','acquire'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'stage':'ordinary','obj':None};spoken=[]
                def choose(task,p):
                    if task=='expression':
                        if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                            self.assertEqual(p['actor_accessible']['selected_present_material_object']['material_object_ref'],state['obj'])
                            return {'task':task,'speech':'This piece came from the hall.','material_reference_realized':True}
                        return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':
                        rows=p.get('historically_possible_cultural_references',[])
                        return {'task':task,'candidates':rows[:1] if arm=='acquire' and p['actor']['id']=='child' else []}
                    if task!='actor_attempt':raise AssertionError(task)
                    aid=p['actor']['id'];op=state.get(aid,'WAIT')
                    if op=='SPEAK':
                        rows=[q for q in p.get('addressed_lexical_options',[]) if q.get('grounds_status')=='OWN_LIVED_OBJECT_MEETS_PRESENT_OTHER'
                              and q['world_request']['addressed_party_ref']=='child']
                        spoken.extend(deepcopy(rows))
                        if rows and arm!='silent':return {'task':task,'practical_option_id':rows[0]['option_id'],'speech_intent':'Say something about this piece.'}
                    elif op=='INSPECT':
                        rows=[q for q in p.get('practical_options',[]) if q.get('operation')=='INSPECT'
                              and q.get('world_request',{}).get('material_object_ref')==state['obj']]
                        preferred=[q for q in rows if q.get('grounds_status')=='UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE']
                        if rows:return {'task':task,'practical_option_id':(preferred or rows)[0]['option_id']}
                    else:
                        rows=[q for q in p.get('practical_options',[]) if q.get('operation')==op
                              and q.get('grounds_status')=='ACTOR_ACCESSIBLE_ARTIFACT_CUSTODY_COURSE'
                              and q['world_request']['addressed_party_ref']==state.get('target')]
                        if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                svc=ValidatingSemanticService(CallbackLLMProvider(choose));db=str(Path(d)/'life')
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w,people=fixture(supervised=True)
                    next(a for a in people if a['id']=='boarder')['location']='home'
                    child=newborn('child','Child');child['body'].update(sensor=.8,motor=.4);people.append(child)
                    w['accounts']['boarder']=.5
                    w['ordinary_route_network']['edges'].append({'id':'home-hall','origin':'home','destination':'hall',
                        'first_clock':0,'last_clock':100,'modes':['ACTOR']})
                    r.ledger.initialize(w,people);cash=sum(w['accounts'].values())
                    def step(a,op,**kw):return r.step(a,requested_action=op,**kw)['status']
                    self.assertEqual(step('boarder','REST'),'PERFORMED')
                    self.assertEqual(step('boarder','MOVE',object_ref='hall'),'PERFORMED')
                    self.assertEqual(step('teacher','MAKE_OBJECT'),'PERFORMED')
                    obj=state['obj']=next(iter(r.ledger.world()[1]['material_objects']))
                    state.update(teacher='OFFER_ARTIFACT_LOAN',target='boarder')
                    self.assertEqual(r.step('teacher')['status'],'PERFORMED')
                    state.update(boarder='ACCEPT_ARTIFACT_LOAN',target='teacher')
                    self.assertEqual(r.step('boarder')['status'],'PERFORMED')
                    self.assertEqual(step('boarder','INSPECT',object_ref=obj),'PERFORMED')
                    self.assertEqual(step('teacher','CARE',target='nadia'),'PERFORMED')
                    now=r.ledger.world()[1]['clock']
                    if arm=='fare_block':
                        self.assertEqual(r.post_sourcefree_carrier_fare_revision({'policy':FARE_REVISION_POLICY,
                            'source_ref':'later-fare','at_world_clock':now,'effective_clock':now,'route_ref':'hall-home',
                            'provider':'transport_board','prior_fare_source_ref':'fictional:fare','amount':.75})['status'],'POSTED_SOURCEFREE')
                    self.assertEqual(step('boarder','REST'),'PERFORMED')
                    state.update(boarder='CARRY_ARTIFACT',target='home')
                    x=r.step('boarder');self.assertEqual(x['attempt'],'CARRY_ARTIFACT')
                    self.assertEqual(x['status'],'BLOCKED' if arm=='fare_block' else 'PERFORMED')
                    now=r.ledger.world()[1]['clock'];before=deepcopy(r.ledger.actors())
                    self.assertEqual(r.post_sourcefree_shared_encounter_field({'policy':SHARED_ENCOUNTER_POLICY,
                        'source_ref':'home-room','site':'home','at_world_clock':now,'from_clock':now,'through_clock':now+10,
                        'hearing':True,'visual':True,'sound_path':'audible','light':'lit','sightline':'unobstructed'})['status'],'POSTED_SOURCEFREE')
                    self.assertEqual(r.ledger.actors(),before)
                    state.update(boarder='SPEAK')
                    x=r.step('boarder');self.assertEqual((x['attempt'],x['status']),
                        ('WAIT' if arm in ('fare_block','silent') else 'SPEAK','PERFORMED'))
                    self.assertEqual(bool(spoken),arm!='fare_block')
                    child=r.ledger.actor('child')[1]
                    self.assertEqual(len(child['cultural_demonstrations']),int(arm in ('decline','acquire')))
                    self.assertFalse(child['cultural_reference_practices'])
                    state.update(child='INSPECT')
                    x=r.step('child');self.assertEqual((x['attempt'],x['status']),
                        ('WAIT' if arm=='fare_block' else 'INSPECT','PERFORMED'))
                    child=r.ledger.actor('child')[1];w=r.ledger.world()[1]
                    self.assertEqual(len(child['cultural_reference_practices']),int(arm=='acquire'))
                    self.assertEqual(child['body']['language'],0.)
                    self.assertEqual(w['material_objects'][obj]['owner'],'hall_board')
                    self.assertEqual(w['material_objects'][obj]['location'],'hall' if arm=='fare_block' else 'home')
                    self.assertEqual(w['accounts']['boarder'],.5 if arm=='fare_block' else .25)
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertEqual(w['positions']['nadia'],'hall')
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
