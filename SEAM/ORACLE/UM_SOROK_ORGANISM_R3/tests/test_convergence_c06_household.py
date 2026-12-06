"""C06 actual H24 psychic reconstitution x H25 particular recipient gate.

Controlled sourcefree R65 household; authored gate, no clinical or live-model
claim. Same policy in both branches; neither private meaning nor donation
confers permission to feed a particular person.
"""
import tempfile, unittest, shutil
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from test_contradictory_life_campaign_r65 import setup, options, selection, forms
from test_h25_m2_particular_reproduction import establish_rule

class HouseholdConjunction(unittest.TestCase):
    def test_reconstitution_and_independent_recipient_opening(self):
        ctl={'stage':'care','partition':False,'formed':False,'blocked':False}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            aid=p['actor']['id'];stage=ctl['stage']
            if task=='actor_attempt':
                if p.get('requesting_actor') is not None:return {'task':task,'action':'REFUSE'}
                if aid=='controller' and stage=='sanction':
                    return selection(task,options(p,'SANCTION_PANTRY_ACCESS','enforce')[0])
                if aid=='giver':
                    if stage=='care':return selection(task,options(p,'CARE','care_controller')[0])
                    if stage in ('blocked','feed'):return selection(task,options(p,'FEED','feed_child')[0])
                    if stage=='later':
                        if 'frustrated' in forms(p['situated']):
                            return selection(task,options(p,'CONTRIBUTE_FOOD_COMMONS')[0])
                        return selection(task,options(p,'CARE','care_controller')[0])
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development');out=[]
            if aid=='giver':
                if stage=='care':
                    if not ctl['formed']:
                        out.append({'kind':'ADD_FORM','form':{'id':'caring','kind':'RELATIONAL_INVESTMENT','cues':['controller'],'enables':['CARE']}})
                        ctl['formed']=True
                    out+=p.get('historically_possible_care_practices',[])
                if stage=='blocked' and not ctl['blocked']:
                    out.append({'kind':'ADD_FORM','form':{'id':'frustrated','kind':'RELATIONAL_INVESTMENT','cues':['performed_feed'],'enables':['ORIENT']}})
                    out.extend({'kind':'LINK_FORMS','source':'caring','target':'frustrated','relation':rel,'contexts':[]} for rel in ('RECRUITS','SUPPORTS'))
                    ctl['blocked']=True
                if stage=='sanction' and ctl['partition']:
                    q=next(x for x in p['historically_possible_care_authority_revaluations'] if x['lived_care_authority_basis']['previous_situated_relation']=='RECRUITS')
                    out.append({'kind':'REVALUE_RELATION','relation_id':q['relation_id'],'lived_care_authority_basis':q['lived_care_authority_basis'],'new_relation':'QUARANTINES_FROM','interpretive_hypothesis':'This obstruction need not settle all my care.'})
                if stage=='feed':out+=p.get('historically_possible_commons_provisioning_reorganizations',[])
            return {'task':task,'candidates':out}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def runtime(db):return ConstitutiveRuntime(str(db),semantic=svc)
        def w(rt):return rt.ledger.world()[1]
        def a(rt,aid):return rt.ledger.actor(aid)[1]
        def step(rt,aid,stage=None,**kw):
            if stage is not None:ctl['stage']=stage
            return rt.step(aid,**kw)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);base=root/'base.db';rt=runtime(base)
            try:
                src=setup(rt)
                for _ in range(2):
                    self.assertEqual(step(rt,'giver','care')['status'],'PERFORMED')
                    step(rt,'giver','quiet',requested_action='REST')
                step(rt,'controller','quiet',requested_action='INSPECT',object_ref=src['notice_ref'])
                self.assertEqual(step(rt,'controller',requested_action='INSTALL_PANTRY_GATE')['status'],'PERFORMED')
                self.assertEqual(step(rt,'giver','blocked')['status'],'BLOCKED')
                initial_block=deepcopy(a(rt,'giver')['material_dependency_encounters'][-1])
                step(rt,'giver','quiet',requested_action='MOVE',object_ref='workshop')
                self.assertEqual(step(rt,'giver',requested_action='BUY_FOOD')['status'],'PERFORMED')
                step(rt,'giver',requested_action='MOVE',object_ref='home')
                step(rt,'giver',requested_action='REST')
                step(rt,'controller',requested_action='REST')
                self.assertEqual(step(rt,'controller',requested_action='MAINTAIN_PANTRY_GATE')['status'],'PERFORMED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            rows=[];matched=None
            for partition in (False,True):
                with self.subTest(partition=partition):
                    db=root/f'{partition}.db';shutil.copyfile(base,db);rt=runtime(db);ctl['partition']=partition
                    try:
                        self.assertEqual(step(rt,'controller','sanction')['status'],'PERFORMED')
                        m=(w(rt),a(rt,'giver')['body'],a(rt,'nadia'))
                        if matched is None:matched=deepcopy(m)
                        else:self.assertEqual(m,matched)
                        choice=step(rt,'giver','later')
                        self.assertEqual((choice['attempt'],choice['status']),('CARE' if partition else 'CONTRIBUTE_FOOD_COMMONS','PERFORMED'))
                        step(rt,'giver','quiet',requested_action='REST')
                        held=w(rt)['holdings']['giver']['food'];commons=w(rt)['sites']['home']['mutual_aid_food']
                        self.assertEqual((held,commons),(1.,0.) if partition else (0.,1.))
                        opening=w(rt)['clock']+2
                        establish_rule(rt,'FEED','nadia',opening)
                        before=len(w(rt).get('material_feeding_events',[]))
                        refused=step(rt,'giver','feed')
                        self.assertEqual((refused['attempt'],refused['status']),('FEED','BLOCKED'))
                        self.assertEqual(len(w(rt).get('material_feeding_events',[])),before)
                        self.assertEqual((w(rt)['holdings']['giver']['food'],w(rt)['sites']['home']['mutual_aid_food']),(held,commons))
                        # No direct body or history writes; actual ordinary time
                        # crosses the independently authored opening.
                        while w(rt)['clock']<opening:step(rt,'giver','quiet',requested_action='REST')
                        snap=(w(rt),rt.ledger.actors());rt.close();rt=runtime(db)
                        self.assertEqual((w(rt),rt.ledger.actors()),snap)
                        nutrition=a(rt,'nadia')['body']['nutrition']
                        fed=step(rt,'giver','feed')
                        self.assertEqual((fed['attempt'],fed['status']),('FEED','PERFORMED'))
                        self.assertGreater(a(rt,'nadia')['body']['nutrition'],nutrition)
                        self.assertEqual(len(w(rt)['material_feeding_events']),before+1)
                        receipt=w(rt)['material_feeding_events'][-1]
                        self.assertEqual(receipt['recipient'],'nadia')
                        self.assertEqual(receipt['objective_particular_recipient_gate_readset'],['fiction:recipient:nadia:FEED'])
                        actual=a(rt,'giver')['performed_feeding_events'][-1]
                        self.assertEqual(actual['material_food_source'],'GIVER_HELD_FOOD' if partition else 'MUTUAL_AID_FOOD')
                        project=next(x for x in a(rt,'giver')['projects'] if x['id']=='feed_child')
                        self.assertEqual(bool(project.get('commons_provisioning_basis')),not partition)
                        if not partition:
                            basis=project['commons_provisioning_basis']
                            self.assertEqual(basis['blocked_event_ref'],initial_block['event_ref'])
                            self.assertEqual(basis['blocked_feeding_ref'],initial_block['id'])
                            history=a(rt,'giver')['material_dependency_encounters']
                            self.assertIn(initial_block,history)
                            self.assertTrue(any(x['clock']>initial_block['clock'] for x in history))
                            self.assertEqual(project['means'],['FEED','CONTRIBUTE_FOOD_COMMONS'])
                        self.assertTrue(rt.verify()['valid'])
                        rows.append({'partition':partition,'choice':choice['attempt'],'closed':refused['status'],'open':fed['status'],'source':actual['material_food_source']})
                    finally:rt.close()
            self.assertEqual(len(rows),2)
            print('C06_HOUSEHOLD',rows,flush=True)
