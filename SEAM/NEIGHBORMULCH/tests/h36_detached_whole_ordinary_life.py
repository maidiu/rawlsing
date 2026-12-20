"""Detached M1 selector: an ordinary material world through separate life histories.

Controlled semantic proposals, actual native choices and independent settlement.
No synthetic visitor psychology, enjoyment measurement, or implied live model.
"""
from pathlib import Path
import tempfile,unittest
from copy import deepcopy
import test_h36_m2_ordinary_material_life as owner
from um_sorok_organism.types import canonical
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_objects import ordinary_object_state
from neighbor_runtime import NeighborEncounter
import mii

FORM='particular-blue-material-interest'
TERM='material_surface:hue:blue'
PRIVATE='A blue face appearing is worth turning things over again, not a duty.'

class WholeOrdinaryLife(unittest.TestCase):
    def course(self,db,mode):
        phase={'value':'home-rest'};selected=[];actual_receipts=[]
        def pick(task,p,op,ref=None,target=None):
            opts=[q for q in p['practical_options'] if q['operation']==op
                and (ref is None or q['world_request'].get('material_object_ref')==ref)
                and (target is None or q['world_request'].get('addressed_party_ref')==target)]
            if ref is not None:
                if len(opts)!=1:raise AssertionError((op,ref,target,opts))
                selected.append((p['actor']['id'],op,ref,target))
                return {'task':task,'practical_option_id':opts[0]['option_id']}
            if op in [x['action'] for x in p['options']]:return {'task':task,'action':op}
            return {'task':task,'action':'WAIT'}
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary moment.'}
            who=p.get('actor',{}).get('id');stage=phase['value']
            if task=='actor_attempt':
                if who=='a':
                    if stage=='home-rest':return pick(task,p,'REST')
                    if stage=='work':return pick(task,p,'WORK')
                    if stage=='adult-turn':return pick(task,p,'TURN_OBJECT','other')
                    if stage=='bring-home':return pick(task,p,'CARRY_OBJECT','other','home')
                    if stage=='meal':return pick(task,p,'EAT')
                if who=='child':
                    if stage=='first-play':return pick(task,p,'TURN_OBJECT','tile')
                    if stage=='second-play':
                        active={q['id'] for q in p['situated']['recruited']}
                        if FORM in active:return pick(task,p,'TURN_OBJECT','other')
                return {'task':task,'action':'WAIT'}
            if task=='development':
                ex=p['experience'];actual_receipts.append((who,ex['own_action'],ex['status']))
                if who=='child' and stage=='first-play' and mode!='abstain' and ex['own_action']=='TURN_OBJECT':
                    refs=[c['id'] for c in ex['perceived_cues'] if c.get('kind')=='performed_turn_object' and TERM in c.get('tags',[])]
                    if refs:return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':FORM,'kind':'MEDIATOR','content':PRIVATE,'cues':[TERM],'enables':['TURN_OBJECT'],'scope':{}},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':refs,'prior_episode_refs':[],'source_form_refs':[]}}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        r,n=owner.build(db,cb,prehistory_days=80)
        try:
            self.assertGreaterEqual(r.ledger.actor('child')[1]['body']['motor'],.20);self.assertEqual(r.ledger.actor('child')[1]['age_days'],80)
            self.assertEqual(n.independent_actor_beat('a')['attempt'],'REST')
            # Actual authored visitor changes the object's physical placement,
            # not the child's psychology or subsequent choice.
            n.contribute('arrange','PLACE_OBJECT',target_object_ref='tile',destination='shelf')
            phase['value']='first-play';first=n.independent_actor_beat('child');self.assertEqual((first['attempt'],first['status']),('TURN_OBJECT','PERFORMED'))
            c=r.ledger.actor('child')[1];self.assertEqual(FORM in c['forms'],mode!='abstain')
            if mode!='abstain':self.assertTrue(historical_form_standing(c,c['forms'][FORM]))
            n.contribute('carry-first-away','CARRY_OBJECT',target_object_ref='tile',destination='workshop');n.contribute('depart','LEAVE')
            # Research-injected trip only, explicitly not independent route choice.
            r.step('a',requested_action='MOVE',object_ref='workshop')
            phase['value']='work';work=n.independent_actor_beat('a');self.assertEqual((work['attempt'],work['status']),('WORK','PERFORMED'))
            phase['value']='adult-turn'
            if mode!='unmatched':self.assertEqual(n.independent_actor_beat('a')['attempt'],'TURN_OBJECT')
            phase['value']='bring-home';result=n.independent_actor_beat('a');self.assertEqual((result['attempt'],result['status']),('CARRY_OBJECT','PERFORMED'))
            w=r.ledger.world()[1];self.assertEqual(w['positions']['a'],'home');self.assertEqual(w['accounts']['a'],.25)
            self.assertEqual(w['sites']['workshop']['stock'],7)
            self.assertEqual(ordinary_object_state(w,owner.obj(r,'other'))['location'],'home')
            # Actual ordinary reproduction and time continue offscreen. No
            # narrated human activity or retrospective sensory access.
            phase['value']='meal';meal=n.independent_actor_beat('a');self.assertEqual((meal['attempt'],meal['status']),('EAT','PERFORMED'));r.background(2,processes=[])
            r.close();r=ConstitutiveRuntime(str(db),semantic=owner.service(cb));n=NeighborEncounter(r,'visitor',mii_module=mii)
            phase['value']='second-play';result=n.independent_actor_beat('child')
            expected='TURN_OBJECT' if mode=='formed' else 'WAIT';self.assertEqual((result['attempt'],result['status']),(expected,'PERFORMED'))
            w=r.ledger.world()[1];o=owner.obj(r,'other');self.assertEqual(ordinary_object_state(w,o)['face'],0 if mode in ('formed','unmatched') else 1)
            n.contribute('return','MOVE',destination='home');n.contribute('look','LOOK',target_object_ref='other')
            self.assertNotIn(PRIVATE,canonical(n.private_surface(n.new_private_profile(),command='look',target='other')))
            self.assertNotIn(PRIVATE,canonical(r.ledger.actor('a')[1]));self.assertNotIn('visitor',r.ledger.actors())
            self.assertEqual(r.ledger.actor('child')[1]['projects'],[]);self.assertTrue(r.verify()['valid'])
            print('WHOLE ORDINARY LIFE',mode,'later',result['attempt'],'wage',w['accounts']['a'],'object face',ordinary_object_state(w,o)['face'],'selected',selected,flush=True)
        finally:r.close()
    def test_material_livelihood_and_child_curiosity_interconstitute(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('formed','abstain','unmatched'):
                with self.subTest(mode=mode):self.course(Path(d)/mode,mode)
