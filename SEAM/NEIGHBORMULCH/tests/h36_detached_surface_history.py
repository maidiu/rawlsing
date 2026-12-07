"""Detached M1 actor-access seam: acquired ordinary curiosity, not a reward."""
from pathlib import Path
import tempfile,unittest
import test_h36_m2_material_exploration as owner
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.types import canonical
from neighbor_runtime import NeighborEncounter
import mii

FORM='surface-interest';TERM='material_surface:hue:blue'
class SurfaceHistory(unittest.TestCase):
    def arm(self,db,mode):
        ctl={'phase':'first'}
        def cb(task,p):
            if task=='actor_attempt':
                if p['actor']['id']!='a':return {'task':task,'action':'WAIT'}
                if ctl['phase']=='first':ref='first'
                elif ctl['phase']=='second':
                    active={q['id'] for q in p['situated']['recruited']}
                    if FORM not in active:return {'task':task,'action':'WAIT'}
                    ref='second'
                else:return {'task':task,'action':'WAIT'}
                options=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==ref]
                if options:return {'task':task,'practical_option_id':options[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                ex=p['experience']
                if (ctl['phase']=='first' and p['actor']['id']=='a' and ex['own_action']=='INSPECT' and mode!='abstain'):
                    refs=[c['id'] for c in ex['perceived_cues'] if c.get('kind')=='performed_inspect' and TERM in c.get('tags',[])]
                    if refs:return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':FORM,'kind':'MEDIATOR','content':owner.PREFERENCE,'cues':[TERM],'enables':['INSPECT'],'scope':{}},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':refs,'prior_episode_refs':[],'source_form_refs':[]}}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        # Match the later objective surface except for one hue; the original is identical.
        original=owner.world_fixture
        def fixture():
            w=original()
            if mode=='different':w['material_objects']['second']['surface_features']['hue']='red'
            return w
        owner.world_fixture=fixture
        try:r,n,sem=owner.build(db,cb)
        finally:owner.world_fixture=original
        try:
            self.assertEqual(n.independent_actor_beat('a')['attempt'],'INSPECT');a=r.ledger.actor('a')[1];self.assertEqual(FORM in a['forms'],mode!='abstain')
            if mode!='abstain':self.assertTrue(historical_form_standing(a,a['forms'][FORM]))
            ctl['phase']='travel';n.contribute('leave','LEAVE');r.step('a',requested_action='MOVE',object_ref='workshop');r.close()
            r=ConstitutiveRuntime(str(db),semantic=sem);n=NeighborEncounter(r,'visitor',mii_module=mii);ctl['phase']='second'
            active={q['id'] for q in r.situated('a')['recruited']};self.assertEqual(FORM in active,mode=='formed')
            result=n.independent_actor_beat('a');self.assertEqual(result['attempt'],'INSPECT' if mode=='formed' else 'WAIT')
            self.assertEqual(r.ledger.actor('a')[1]['projects'],[])
            if mode=='formed':
                cues=[q for q in r.ledger.world()[1]['cues'] if q.get('kind')=='performed_inspect' and q.get('source_actor')=='a'];self.assertEqual(cues[-1]['material_surface_features']['pattern'],'spotted')
                self.assertEqual(cues[-1]['material_object_ref'],'second')
            n.contribute('return','MOVE',destination='workshop');self.assertNotIn(owner.PREFERENCE,canonical(n.private_surface(n.new_private_profile())));self.assertNotIn(owner.PREFERENCE,canonical(r.ledger.actor('b')[1]));self.assertTrue(r.verify()['valid'])
            print('H36 historical',mode,result['attempt'],result['status'],flush=True)
        finally:r.close()
    def test_lived_appearance_becomes_optional_cross_object_recruitment(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('formed','abstain','different'):
                with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)
