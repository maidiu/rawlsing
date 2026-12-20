"""Actual actor-selected artifact circulation through the H07 world owner."""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.constitution import actor_access, materialize, compose
import test_h07_m2_artifact_circulation as m2


class ActorArtifactActivity(unittest.TestCase):
    def runtime(self, db, stage):
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='actor_attempt':
                aid=p['actor']['id']; op=stage.get(aid,'REST')
                if op=='RAW':return {'task':task,'action':'ACCEPT_ARTIFACT_LOAN'}
                if op=='FORGED':return {'task':task,'practical_option_id':'fabricated'}
                options=[a for a in p['practical_options'] if
                         a.get('grounds_status')=='ACTOR_ACCESSIBLE_ARTIFACT_CUSTODY_COURSE'
                         and a['operation']==op
                         and a['world_request']['addressed_party_ref']==stage.get('target')]
                if options:
                    self.assertEqual(len(options),1)
                    return {'task':task,'practical_option_id':options[0]['option_id']}
                if op in ('REST','WAIT'):return {'task':task,'action':op}
                return {'task':task,'action':'WAIT'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))

    def options(self,rt,aid,op,*,actor=None,world=None):
        world=world if world is not None else rt.ledger.world()[1]
        actor=actor if actor is not None else rt.ledger.actor(aid)[1]
        return [a for opt in compose(materialize(actor,world),actor_access(actor,world)).candidate_actions
                for a in opt.get('practical_alternatives',[]) if a['operation']==op]

    def test_own_selected_loan_carry_return_and_nonacceptance(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life.db';stage={};rt=self.runtime(db,stage)
            try:
                obj=m2.ArtifactCirculation().init(rt)
                stage.update(teacher='OFFER_ARTIFACT_LOAN',target='boarder')
                off=rt.step('teacher');self.assertEqual(off['attempt'],'OFFER_ARTIFACT_LOAN');self.assertEqual(off['status'],'PERFORMED')
                self.assertEqual(rt.ledger.world()[1]['material_objects'][obj]['possessor'],'hall_board')
                self.assertFalse(self.options(rt,'other','ACCEPT_ARTIFACT_LOAN'))
                self.assertEqual(len(self.options(rt,'boarder','ACCEPT_ARTIFACT_LOAN')),1)
                # Refusing to take up the option is not inferred refusal or assent.
                stage.update(boarder='WAIT');rt.step('boarder')
                self.assertEqual(rt.ledger.world()[1]['material_objects'][obj]['possessor'],'hall_board')
                self.assertEqual(len(self.options(rt,'boarder','ACCEPT_ARTIFACT_LOAN')),1)
                stage.update(boarder='ACCEPT_ARTIFACT_LOAN',target='teacher')
                a=rt.step('boarder');self.assertEqual(a['attempt'],'ACCEPT_ARTIFACT_LOAN');self.assertEqual(a['status'],'PERFORMED')
                self.assertEqual(rt.ledger.world()[1]['material_objects'][obj]['possessor'],'boarder')
                self.assertEqual({a['world_request']['addressed_party_ref'] for a in self.options(rt,'boarder','CARRY_ARTIFACT')},{'home'})
                # A source-qualified receipt is necessary even with objective title/custody intact.
                old=deepcopy(rt.ledger.actor('boarder')[1]);old['evidence_paths']=[p for p in old['evidence_paths'] if p.get('own_action')!='ACCEPT_ARTIFACT_LOAN']
                self.assertFalse(self.options(rt,'boarder','CARRY_ARTIFACT',actor=old))
                stage.update(boarder='REST');rt.step('boarder')
                stage.update(boarder='CARRY_ARTIFACT',target='home')
                c=rt.step('boarder');self.assertEqual(c['attempt'],'CARRY_ARTIFACT');self.assertEqual(c['status'],'PERFORMED')
                self.assertEqual(rt.ledger.world()[1]['material_objects'][obj]['location'],'home')
                self.assertEqual(rt.ledger.world()[1]['material_objects'][obj]['owner'],'hall_board')
                self.assertFalse(self.options(rt,'boarder','RETURN_ARTIFACT_LOAN'))
                self.assertFalse(rt.ledger.actor('boarder')[1]['cultural_reference_practices'])
            finally:rt.close()
            rt=self.runtime(db,stage)
            try:
                stage.update(boarder='REST');rt.step('boarder')
                stage.update(boarder='CARRY_ARTIFACT',target='hall');self.assertEqual(rt.step('boarder')['status'],'PERFORMED')
                stage.update(boarder='RETURN_ARTIFACT_LOAN',target='teacher');self.assertEqual(rt.step('boarder')['status'],'PERFORMED')
                o=rt.ledger.world()[1]['material_objects'][obj]
                self.assertEqual(o['possessor'],o['owner']);self.assertEqual(o['location'],'hall')
                self.assertEqual([r['kind'] for r in o['custody_history']],['OFFER_ARTIFACT_LOAN','ACCEPT_ARTIFACT_LOAN','CARRY_ARTIFACT','CARRY_ARTIFACT','RETURN_ARTIFACT_LOAN'])
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_missing_receipt_ineligible_and_unissued_binding(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life.db';stage={};rt=self.runtime(db,stage)
            try:
                obj=m2.ArtifactCirculation().init(rt,duration=4)
                stage.update(teacher='OFFER_ARTIFACT_LOAN',target='boarder');rt.step('teacher')
                # Even an actual addressed offer is not an actor-accessible option
                # for a person who neither senses it now nor has its receipt.
                a=deepcopy(rt.ledger.actor('boarder')[1]);a['body']['sensor']=.01;a['evidence_paths']=[]
                self.assertFalse(self.options(rt,'boarder','ACCEPT_ARTIFACT_LOAN',actor=a))
                a=deepcopy(rt.ledger.actor('boarder')[1]);a['evidence_paths']=[]
                w=deepcopy(rt.ledger.world()[1]);w['cues']=[c for c in w['cues'] if c.get('kind')!='performed_offer_artifact_loan']
                self.assertFalse(self.options(rt,'boarder','ACCEPT_ARTIFACT_LOAN',actor=a,world=w))
                self.assertFalse(self.options(rt,'other','ACCEPT_ARTIFACT_LOAN'))
                for invalid,regex,kw in [('RAW','ARTIFACT_CUSTODY_EXACT_ACTOR_OPTION_REQUIRED',{}),('FORGED','UNKNOWN_OR_AMBIGUOUS_PRACTICAL_OPTION_ID',{}),('ACCEPT_ARTIFACT_LOAN','ARTIFACT_CUSTODY_CANNOT_BE_EXTERNALLY_REBOUND',{'object_ref':obj})]:
                    stage.update(boarder=invalid,target='teacher');before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
                    with self.assertRaisesRegex(ValueError,regex):rt.step('boarder',**kw)
                    self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                rt.background(5,[])
                self.assertFalse(self.options(rt,'boarder','ACCEPT_ARTIFACT_LOAN'))
                stage.update(boarder='ACCEPT_ARTIFACT_LOAN',target='teacher')
                self.assertEqual(rt.step('boarder')['attempt'],'WAIT')
                self.assertEqual(rt.ledger.world()[1]['material_objects'][obj]['possessor'],'hall_board')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
