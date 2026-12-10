"""Personally accessible material means can replenish the body before a named end."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_vulnerability import REPLENISH_POLICY,support_access
from um_sorok_organism.constitution import actor_access
from test_h47_m2_bodily_livelihood import exposed_household

class SituatedBodilySupport(unittest.TestCase):
    def test_independent_material_presence_and_actual_own_selection(self):
        selected={'op':'USE_BODILY_SUPPORT'};seen=[]
        def cb(task,p):
            if task=='actor_attempt':
                seen.append(deepcopy(p['practical_options']))
                for q in p['practical_options']:
                    if q.get('operation')==selected['op'] and q.get('grounds_status')=='ACTOR_LOCAL_PRESENT_BODILY_SUPPORT':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for visible in (True,False):
                r=ConstitutiveRuntime(str(Path(d)/str(visible)),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w,p=exposed_household();c=w['sites']['workshop']['bodily_support'];c.update(policy=REPLENISH_POLICY,illness_relief_per_use=0.,replenishment={'rest':.55,'comfort':.3})
                    if visible:c['publicly_present']=True
                    a=next(x for x in p if x['id']=='father');a['body'].update(rest=.04,comfort=.3,illness=0.);a['projects']=[];w['accounts']['father']=.5
                    r.ledger.initialize(w,p);w=r.ledger.world()[1];a=r.ledger.actor('father')[1];rows=support_access(w,a,'workshop');self.assertEqual(bool(rows),visible)
                    if visible:
                        self.assertNotIn('source_ref',rows[0]);self.assertNotIn('stock',rows[0]);self.assertNotIn('unit_price',rows[0]);self.assertEqual(rows[0]['support_kinds'],['comfort','rest'])
                        before=r.ledger.world()
                        with self.assertRaisesRegex(ValueError,'BODILY_SUPPORT_CANNOT_BE_EXTERNALLY_REBOUND'):r.step('father',object_ref='foreign-resource')
                        self.assertEqual(r.ledger.world(),before)
                    x=r.step('father');self.assertEqual((x['attempt'],x['status']),('USE_BODILY_SUPPORT','PERFORMED') if visible else ('WAIT','PERFORMED'))
                    self.assertEqual(bool([q for q in seen[-1] if q.get('grounds_status')=='ACTOR_LOCAL_PRESENT_BODILY_SUPPORT']),visible)
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['recovery_stock'],0. if visible else 1.)
                    self.assertEqual(support_access(w,r.ledger.actor('father')[1],'workshop'),[]);self.assertFalse(r.ledger.actor('father')[1]['projects'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
