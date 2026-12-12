"""HA IX: join H223 to the ordinary pre-inhibition recruitment field.

Controlled actor policy, not a live LLM or empirical motivation law.
Injected preceding acts establish the earlier material course explicitly.
"""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.psychodynamics import enact_currents
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

OP='DELIVER_HOUSEHOLD_FOOD'
KIND='OWN_LIVED_HOUSEHOLD_PURCHASE_CONTINUATION'

class OwnCargoRecruitment(unittest.TestCase):
    def test_qualified_possibility_decline_and_actual_elected_delivery(self):
        for mode in ('no_affect','root_only','reconstitute'):
            with self.subTest(mode=mode):
                self._course(mode)

    def _course(self,mode):
        form=mode!='no_affect'
        with TemporaryDirectory() as d:
            db=Path(d)/'life'
            state={'elect':False,'seen':[],'form':form,'reconstitute':False,'offered':[]}
            def model(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                if task=='development':
                    offers=[b for b in p.get('historically_possible_lived_affects',[])
                            if b.get('source_kind')=='OWN_SELECTED_HOUSEHOLD_COURSE']
                    if offers:state['offered'].extend(deepcopy(offers))
                    roots=[b for b in offers if b.get('object_affect_ref') is None]
                    dependent=[b for b in offers if b.get('object_affect_ref') is not None]
                    if state['reconstitute'] and len(dependent)==1:
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':dependent[0],
                            'affect_name':'ambivalence','personal_sense':'The earlier satisfaction has become mixed with weariness.',
                            'course_orientation':'WITHHOLD'}]}
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':roots[0],
                        'affect_name':'satisfaction','personal_sense':'Having brought something home myself.',
                        'course_orientation':'NO_DIRECT_TENDENCY'}] if roots and state['form'] else []}
                if task=='actor_attempt':
                    rows=[q for q in p.get('practical_options',[])
                          if q.get('grounds_status')==KIND]
                    state['seen']=deepcopy(rows)
                    if state['elect'] and p['actor']['id']=='mother' and len(rows)==1:
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                raise AssertionError(task)
            svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w,people=household_world()
                # H39's fixture closes home→workshop at clock 12. This
                # continuing-life court intentionally holds that route open
                # across both purchase courses; independent closure belongs
                # to the separate H230 comparison, not an accidental fixture.
                for edge in w['ordinary_route_network']['edges']:edge['last_clock']=1000
                for a in people:
                    if a['id']=='mother':a['projects']=[]
                r.ledger.initialize(w,people)
                def step(who,op,obj=None):
                    return r.step(who,requested_action=op,object_ref=obj)
                def projection(a=None):
                    w=r.ledger.world()[1]
                    a=r.ledger.actor('mother')[1] if a is None else a
                    e=actor_access(a,w)
                    return e,compose(materialize(a,w),e)
                def recruited(s):
                    return [o for o in s.candidate_actions if o['action']==OP]
                self.assertFalse(recruited(projection()[1]))
                for who,op,obj in [('father','WORK',None),('father','MOVE','home'),
                    ('father','CONTRIBUTE_HOUSEHOLD_CASH','household'),
                    ('mother','MOVE','workshop'),('mother','BUY_HOUSEHOLD_FOOD','household')]:
                    self.assertEqual(step(who,op,obj)['status'],'PERFORMED')
                self.assertFalse(recruited(projection()[1]))
                self.assertEqual(step('mother','MOVE','home')['status'],'PERFORMED')
                a=r.ledger.actor('mother')[1]
                e,s=projection()
                self.assertIn(OP,e.affordances)
                self.assertEqual(len(recruited(s)),1)
                self.assertFalse(a['projects'])
                self.assertIn('PERSONALLY_QUALIFIED_OWN_CARGO_POSSIBILITY',recruited(s)[0]['basis'])
                cut=deepcopy(a);cut['evidence_paths']=[]
                self.assertNotIn(OP,projection(cut)[0].affordances)
                self.assertFalse(recruited(projection(cut)[1]))
                foreign=r.ledger.actor('father')[1]
                self.assertNotIn(OP,projection(foreign)[0].affordances)
                # Controlled seam: an existing WITHHOLD reaches the ordinary
                # current owner BEFORE practical binding; no formed history
                # is claimed for this deliberately synthetic test current.
                def withhold(c,access,active,candidates,**kw):
                    self.assertTrue(any(q['action']==OP for q in candidates))
                    active={**active,'test-withhold':{'id':'test-withhold','tendencies':[
                        {'action':OP,'polarity':'WITHHOLD','cue_terms':[]}]}}
                    return enact_currents(c,access,active,candidates,**kw)
                with patch('um_sorok_organism.constitution.enact_currents',side_effect=withhold):
                    self.assertFalse(recruited(projection()[1]))
                before=r.ledger.world()[1]['sites']['home']['food']
                self.assertEqual(r.step('mother')['attempt'],'WAIT')
                self.assertEqual(len(state['seen']),1)
                self.assertEqual(r.ledger.world()[1]['sites']['home']['food'],before)
                state['elect']=True
                snapshot=(r.ledger.world(),r.ledger.actors())
                for kwargs in ({'target':'father'},{'object_ref':'household'},{'object_ref':'wrong'}):
                    with self.assertRaisesRegex(ValueError,'HOUSEHOLD_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                        r.plan('mother',**kwargs)
                    with self.assertRaisesRegex(ValueError,'HOUSEHOLD_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                        r.step('mother',**kwargs)
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snapshot)
                self.assertEqual(r.plan('mother').object_ref,'household')
                x=r.step('mother')
                self.assertEqual(x['attempt'],OP)
                self.assertEqual(x['status'],'PERFORMED')
                self.assertEqual(r.ledger.world()[1]['sites']['home']['food'],before+1)
                self.assertFalse(r.ledger.actor('mother')[1]['projects'])
                self.assertFalse(recruited(projection()[1]))
                from um_sorok_organism.household_reproduction import personally_lived_selected_cargo_courses
                w=r.ledger.world()[1];a=r.ledger.actor('mother')[1]
                rows=personally_lived_selected_cargo_courses(w,a,'household')
                self.assertEqual(len(rows),1)
                self.assertEqual(rows[0]['option_ref'],state['seen'][0]['option_id'])
                from um_sorok_organism.expectation_afterlife import lived_affect_standing
                from um_sorok_organism.household_reproduction import qualified_household_cargo_course_refs
                self.assertEqual(len(state['offered']),1)
                self.assertEqual(state['offered'][0]['own_household_cargo_course'],rows[0])
                forms=[f for f in a['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')
                       =='OWN_SELECTED_HOUSEHOLD_COURSE']
                self.assertEqual(len(forms),int(form))
                if form:
                    self.assertTrue(lived_affect_standing(materialize(a,w),forms[0]))
                    self.assertIn(rows[0]['id'],qualified_household_cargo_course_refs(w,a))
                    cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths']
                                                          if p.get('own_action')!='BUY_HOUSEHOLD_FOOD']
                    self.assertFalse(lived_affect_standing(cut,forms[0]))
                    # Separate world qualification: local actor history is not
                    # destroyed by a missing objective public occurrence.
                    altered=deepcopy(w)
                    altered['public_history']=[e for e in altered['public_history']
                                               if e.get('action')!='BUY_HOUSEHOLD_FOOD']
                    # Existing owner treats divergence as an adverse invalid world,
                    # not as a valid alternative history.
                    with self.assertRaisesRegex(ValueError,'HOUSEHOLD_ACTUAL_OWN_OCCURRENCE_DIVERGENCE'):
                        qualified_household_cargo_course_refs(altered,a)
                    projected=materialize(a,w)
                    projected.qualified_household_cargo_course_refs=[]
                    self.assertFalse(lived_affect_standing(projected,forms[0]))
                # Standing survives exhaustion of the cargo; it is not an
                # instruction to deliver a nonexistent second unit.
                cut=deepcopy(a)
                for path in cut['evidence_paths']:
                    path.pop('selected_own_cargo_course_analytic_only',None)
                self.assertFalse(personally_lived_selected_cargo_courses(w,cut,'household'))
                cut=deepcopy(a)
                cut['evidence_paths']=[p for p in cut['evidence_paths']
                                       if p.get('own_action')!='BUY_HOUSEHOLD_FOOD']
                self.assertFalse(personally_lived_selected_cargo_courses(w,cut,'household'))
                cut=deepcopy(a)
                for path in cut['evidence_paths']:
                    if 'selected_own_cargo_course_analytic_only' in path:
                        path['selected_own_cargo_course_analytic_only']['own_purchase_refs']=['wrong']
                self.assertFalse(personally_lived_selected_cargo_courses(w,cut,'household'))
                self.assertFalse(personally_lived_selected_cargo_courses(
                    w,r.ledger.actor('father')[1],'household'))
                self.assertTrue(r.verify()['valid'])
                snap=(r.ledger.world(),r.ledger.actors())
                retained=deepcopy(forms)
            finally:r.close()
            # Cold continuation: identical earlier material and psychic
            # history, then a fresh ordinary course. No compulsory valuation
            # on the second delivery and no synthetic recollection.
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                state['form']=False
                state['reconstitute']=mode=='reconstitute'
                for who in ('father','mother'):
                    for _ in range(2):
                        self.assertEqual(step(who,'REST')['status'],'PERFORMED')
                for who,op,obj in [('father','MOVE','workshop'),('father','WORK',None),
                    ('father','MOVE','home'),('father','CONTRIBUTE_HOUSEHOLD_CASH','household'),
                    ('mother','MOVE','workshop'),('mother','BUY_HOUSEHOLD_FOOD','household'),
                    ('mother','MOVE','home')]:
                    self.assertEqual(step(who,op,obj)['status'],'PERFORMED')
                before=r.ledger.world()[1]['sites']['home']['food']
                w=r.ledger.world()[1];a=r.ledger.actor('mother')[1]
                e,s=projection()
                self.assertEqual(e.own_cargo_household_refs,['household'])
                if form:
                    fid=retained[0]['id']
                    self.assertIn(fid,[f['id'] for f in s.recruited])
                    # Alter ONLY the supplied current access in a detached
                    # composition comparison, not the world or actual history.
                    # A foreign same-operation cue cannot seed this valuation.
                    foreign=replace(e,own_cargo_household_refs=['other-household'],
                        received_household_delivery_refs=[],cues=e.cues+[{
                            'id':'fixture-foreign-sign','kind':'performed_deliver_household_food',
                            'tags':['deliver_household_food'],'source_actor':'father'}])
                    self.assertNotIn(fid,[f['id'] for f in compose(materialize(a,w),foreign).recruited])
                    absent=replace(e,own_cargo_household_refs=[],received_household_delivery_refs=[])
                    self.assertNotIn(fid,[f['id'] for f in compose(materialize(a,w),absent).recruited])
                x=r.step('mother')
                self.assertEqual(x['attempt'],OP)
                self.assertEqual(x['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actor('mother')[1]
                self.assertEqual(w['sites']['home']['food'],before+1)
                self.assertEqual(len(personally_lived_selected_cargo_courses(w,a,'household')),2)
                self.assertEqual(len(state['offered']),3 if form else 2)
                typed=[b for b in state['offered'] if b.get('object_affect_ref') is not None]
                self.assertEqual(len(typed),int(form))
                if form:self.assertEqual(typed[0]['object_affect_ref'],retained[0]['id'])
                self.assertFalse(a['projects'])
                later=[f for f in a['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')
                       =='OWN_SELECTED_HOUSEHOLD_COURSE']
                recursive=mode=='reconstitute'
                self.assertEqual(len(later),len(retained)+int(recursive))
                self.assertEqual([f for f in later if f['id'] in {q['id'] for q in retained}],retained)
                if recursive:
                    second=next(f for f in later if f['id']!=retained[0]['id'])
                    rec=second['lived_affect']
                    self.assertEqual(rec['depth'],2)
                    self.assertEqual(rec['basis']['object_affect_ref'],retained[0]['id'])
                    self.assertTrue(rec['basis']['earlier_household_affect_recruited_not_exclusive_cause'])
                    self.assertEqual(second['enables'],[])
                    self.assertEqual(second.get('tendencies',[]),[])
                    self.assertTrue(lived_affect_standing(materialize(a,w),second))
                    cut=deepcopy(a);cut['forms'].pop(retained[0]['id'])
                    self.assertFalse(lived_affect_standing(cut,second))
                    cut=deepcopy(a)
                    ev=rec['basis']['current_event_ref']
                    for path in cut['evidence_paths']:
                        if path['event']==ev:
                            path['pre_event_affective_recruitment_analytic_only']=[]
                    self.assertTrue(lived_affect_standing(cut,retained[0]))
                    self.assertFalse(lived_affect_standing(cut,second))
                    cut=deepcopy(a)
                    for path in cut['evidence_paths']:
                        if path['event']==ev:path.pop('selected_own_cargo_course_analytic_only',None)
                    self.assertTrue(lived_affect_standing(cut,retained[0]))
                    self.assertFalse(lived_affect_standing(cut,second))
                if form:
                    self.assertTrue(lived_affect_standing(materialize(a,w),retained[0]))
                    # Fresh actual same-kind performed sign, not an old cue
                    # or a mandate to continue. The standing affect can be
                    # recruited into the now independently constituted field.
                    self.assertIn(retained[0]['id'],[f['id'] for f in projection()[1].recruited])
                self.assertFalse(recruited(projection()[1]))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

if __name__=='__main__':unittest.main()
