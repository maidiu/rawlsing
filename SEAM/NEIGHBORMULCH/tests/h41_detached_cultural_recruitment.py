from pathlib import Path
from unittest.mock import patch
import tempfile,unittest
import test_h36_m2_ordinary_material_life as old
from test_h41_m2_shared_material_culture import habitat
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.historical_formation import historical_form_standing
from neighbor_runtime import NeighborEncounter
import mii

FORM='ordinary-mark-interest';TERM='material_surface:marked:yes'
class CulturalRecruitment(unittest.TestCase):
    def test_historical_cultural_activity_is_optional_and_not_shared_meaning(self):
        for mode in ('formed','abstain','different'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                phase={'v':'first'}
                def model(task,p):
                    if task=='actor_attempt':
                        if p['actor']['id']!='a':return {'task':task,'action':'WAIT'}
                        active={q['id'] for q in p['situated']['recruited']}
                        action='INSPECT' if phase['v']=='first' else 'MARK_OBJECT'
                        ref='tile' if phase['v'] in ('first','exercise') else 'other'
                        if phase['v']=='second' and FORM not in active:return {'task':task,'action':'WAIT'}
                        opts=[q for q in p['practical_options'] if q['operation']==action and q['world_request'].get('material_object_ref')==ref and (action=='INSPECT' or q['world_request'].get('addressed_party_ref')=='circle')]
                        return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                    if task=='development':
                        e=p['experience'];refs=[c['id'] for c in e['perceived_cues'] if c.get('kind')=='performed_mark_object' and TERM in c.get('tags',[])]
                        if phase['v']=='exercise' and p['actor']['id']=='a' and e['own_action']=='MARK_OBJECT' and refs and mode!='abstain':
                            return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':FORM,'kind':'MEDIATOR','content':'I find the possibility of adding a mark to a marked surface interesting.','cues':[TERM],'enables':['MARK_OBJECT'],'scope':{}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':refs,'prior_episode_refs':[],'source_form_refs':[]}}]}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                db=Path(d)/'life'
                with patch.object(old,'habitat',habitat):r,n=old.build(db,model,prehistory_days=80)
                try:
                    self.assertEqual(n.contribute('mark','MARK_OBJECT',target_object_ref='tile',destination='wave')['status'],'PERFORMED')
                    self.assertEqual(n.independent_actor_beat('a')['attempt'],'INSPECT')
                    phase['v']='exercise';self.assertEqual(n.independent_actor_beat('a')['attempt'],'MARK_OBJECT')
                    a=r.ledger.actor('a')[1];self.assertEqual(FORM in a['forms'],mode!='abstain')
                    if mode!='abstain':self.assertTrue(historical_form_standing(a,a['forms'][FORM]))
                    n.contribute('go','MOVE',destination='workshop')
                    if mode!='different':self.assertEqual(n.contribute('other-mark','MARK_OBJECT',target_object_ref='other',destination='dot')['status'],'PERFORMED')
                    n.contribute('leave','LEAVE');phase['v']='travel';r.step('a',requested_action='MOVE',object_ref='workshop');r.background(4,processes={});r.close()
                    r=ConstitutiveRuntime(str(db),semantic=old.service(model));n=NeighborEncounter(r,'visitor',mii_module=mii);phase['v']='second'
                    x=n.independent_actor_beat('a');self.assertEqual(x['attempt'],'MARK_OBJECT' if mode=='formed' else 'WAIT')
                    w=r.ledger.world()[1];o=w['material_objects']['other'];h=o.get('ordinary_handling_history',[]);self.assertEqual(len(h),2 if mode=='formed' else 1 if mode=='abstain' else 0)
                    if mode=='formed':self.assertEqual(o['ordinary_state']['marks'][0],['dot','circle'])
                    self.assertEqual(r.ledger.actor('a')[1]['projects'],[{'id':'livelihood','object':'earn a living','means':['WORK'],'status':'active'},{'id':'meal','object':'nourish own body','means':['EAT'],'status':'active'}]);self.assertNotIn(FORM,r.ledger.actor('b')[1]['forms']);self.assertTrue(r.verify()['valid'])
                finally:r.close()
