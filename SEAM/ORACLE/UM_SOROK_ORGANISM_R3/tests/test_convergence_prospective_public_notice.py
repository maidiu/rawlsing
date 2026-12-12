"""Present posting on an already continuing ledger, not rewritten genesis."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.practical_inquiry import (
    POSTED_DESTINATION_POLICY,PUBLIC_DESTINATION_GROUND,public_destination_alternatives)
from um_sorok_organism.constitution import actor_access


class ProspectivePublicNotice(unittest.TestCase):
    def test_late_posting_and_independent_inspection(self):
        for blocked in (False,True):
            with self.subTest(blocked=blocked),TemporaryDirectory() as d:
                stage={'choose':None}
                def policy(task,p):
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options'] if q.get('grounds_status')==stage['choose']]
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if stage['choose'] and rows else {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w=blank_world();w['sites']['hall']['access']='controlled' if blocked else 'public'
                    r.ledger.initialize(w,[adult('a','A')])
                    r.step('a');before=r.ledger.world()[1];people=r.ledger.actors()
                    self.assertFalse(before['public_notices'])
                    spec={'policy':POSTED_DESTINATION_POLICY,'source_ref':'independent fictional publisher',
                          'at_world_clock':before['clock'],'id':'later-post','location':'home',
                          'public_text':'A hall is named here.','public_terms':['destination:hall'],
                          'effective_until':None}
                    for bad in ({**spec,'at_world_clock':before['clock']-1},
                                {**spec,'public_terms':['own_wage_statement']},
                                {**spec,'location':'missing'}):
                        with self.assertRaises(ValueError):r.post_sourcefree_destination_notice(bad)
                    self.assertEqual(r.ledger.world()[1],before)
                    out=r.post_sourcefree_destination_notice(spec);self.assertEqual(out['status'],'POSTED_SOURCEFREE')
                    w=r.ledger.world()[1];a=r.ledger.actor('a')[1]
                    self.assertEqual(r.ledger.actors(),people)
                    self.assertEqual(w['clock'],before['clock'])
                    self.assertEqual(w['public_history'],before['public_history'])
                    self.assertEqual(w['cues'],before['cues'])
                    self.assertEqual(w['sites'],before['sites'])
                    self.assertFalse(public_destination_alternatives(w,a,actor_access(a,w)))
                    self.assertEqual(r.post_sourcefree_destination_notice(spec)['status'],'ALREADY_POSTED')
                    with self.assertRaises(ValueError):r.post_sourcefree_destination_notice({**spec,'public_text':'different'})
                    self.assertEqual(r.ledger.world()[1],w)
                    r.step('a') # independently decline inspection
                    w=r.ledger.world()[1];a=r.ledger.actor('a')[1]
                    self.assertFalse(public_destination_alternatives(w,a,actor_access(a,w)))
                    stage['choose']='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'
                    out=r.step('a');self.assertEqual((out['attempt'],out['status']),('INSPECT','PERFORMED'))
                    stage['choose']=PUBLIC_DESTINATION_GROUND
                    out=r.step('a');self.assertEqual((out['attempt'],out['status']),('MOVE','BLOCKED' if blocked else 'PERFORMED'))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
