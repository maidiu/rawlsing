"""Matched cultural source, actual trial, distinct later takeup and project recruitment."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from unittest.mock import patch
from um_sorok_organism.development import admit,InvalidDevelopment
from um_sorok_organism.inference_lab_admission import _issued_from_packet,_recorded_issued
from tests.test_h122_open_ordinary_life import habitat
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref

class OrdinaryTakeup(unittest.TestCase):
    def arm(self,db,mode):
        stage={'action':'WAIT','notice':False,'trial':False,'takeup':False,'recruit':False}
        issued=[];takeups=[];selected=[];takeup_packets=[];admissions=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='actor_attempt':
                if stage['recruit']:
                    options=[q for q in p.get('practical_options',[]) if q.get('project_id') and q['operation']=='SING'
                             and q.get('world_request',{}).get('addressed_party_ref') is None
                             and q.get('world_request',{}).get('material_object_ref') is None]
                    if options:
                        q=options[0];selected.append(q)
                        return {'task':task,'action':'SING','practical_option_id':q['option_id']}
                    return {'task':task,'action':'WAIT'}
                if stage['trial']:
                    rows=[q for q in p.get('possible_end_trials',[]) if q.get('ordinary_course_basis_ref')]
                    if rows:return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                    return {'task':task,'action':'WAIT'}
                return {'task':task,'action':stage['action']}
            if task=='development':
                if p.get('actor',{}).get('id')!='a':return {'task':task,'candidates':[]}
                if stage['notice']:
                    bases=p.get('historically_possible_ordinary_course_ends',[])
                    if bases:
                        q=bases[0];issued.append(q)
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Explore singing again','possible_means':['SING'],
                            'cue_terms':['sing'],'perceived_cue_ref':q['perceived_cue_ref'],
                            'ordinary_course_end_basis':q}]}
                if stage['takeup']:
                    rows=p.get('historically_possible_ordinary_course_takeups',[])
                    takeups.extend(rows)
                    if rows:takeup_packets.append(deepcopy(p))
                    if rows and mode=='accept':return {'task':task,'candidates':[rows[0]]}
                    if mode=='forge':
                        row={'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':end_id[0],'means':['SING'],
                            'later_perceived_cue_ref':None,'ordinary_course_takeup_basis':{'invented':True}}
                        return {'task':task,'candidates':[row]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        end_id=[]
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            r.ledger.initialize(habitat(),[adult(a,a.upper()) for a in ('a','b','c')])
            r.background(4);r.step('a',requested_action='SING',object_ref=drop_in_ref('evening'))
            stage.update(action='SING',notice=True);r.step('a');stage['notice']=False
            self.assertTrue(issued)
            a=r.ledger.actor('a')[1];end_id.append(next(q['id'] for q in a['possible_ends'] if q.get('ordinary_course_end_basis')))
            if mode!='no_trial':
                stage['trial']=True;self.assertEqual(r.step('a')['attempt'],'SING');stage['trial']=False
            self.assertFalse(r.ledger.actor('a')[1]['projects'])
            stage['takeup']=True
            if mode=='unrelated':stage['action']='WAIT'
            if mode=='forge':
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                try:r.step('a')
                except ValueError:self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                else:self.assertFalse(r.ledger.actor('a')[1]['projects'])
                self.assertTrue(r.verify()['valid']);return
            def capture(actor,experience,event,candidates,**kwargs):
                if kwargs.get('issued_ordinary_course_takeups'):
                    admissions.append((deepcopy(actor),deepcopy(experience),event,deepcopy(candidates),deepcopy(kwargs)))
                return admit(actor,experience,event,candidates,**kwargs)
            with patch('um_sorok_organism.runtime.admit',side_effect=capture):
                r.step('a')
            if mode=='accept':
                self.assertEqual(len(admissions),1)
                raw,experience,event,candidates,kwargs=admissions[0]
                self.assertEqual(kwargs['issued_ordinary_course_takeups'],takeups)
                before=deepcopy(raw);bad=deepcopy(kwargs);bad['issued_ordinary_course_takeups']=[]
                with self.assertRaisesRegex(InvalidDevelopment,'ORDINARY_COURSE_TAKEUP_NO_QUALIFIED_LATER_COURSE'):
                    admit(raw,experience,event,candidates,**bad)
                self.assertEqual(raw,before)
                packet=takeup_packets[0];issuer=_issued_from_packet(packet)
                self.assertEqual(issuer['issued_ordinary_course_takeups'],takeups)
                self.assertEqual(_recorded_issued({'issued_psychological_evidence':issuer},packet),issuer)
                missing=deepcopy(issuer);missing.pop('issued_ordinary_course_takeups')
                with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):
                    _recorded_issued({'issued_psychological_evidence':missing},packet)
                empty=deepcopy(packet);empty.pop('historically_possible_ordinary_course_takeups')
                self.assertEqual(_recorded_issued({'issued_psychological_evidence':missing},empty),_issued_from_packet(empty))
            self.assertEqual(bool(takeups),mode not in ('no_trial','unrelated'))
            a=r.ledger.actor('a')[1]
            self.assertEqual(bool(a['projects']),mode=='accept')
            stage['takeup']=False
            self.assertTrue(r.verify()['valid'])
            snap=(r.ledger.world(),r.ledger.actors())
        finally:r.close()
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
            stage['recruit']=True
            result=r.step('a')
            self.assertEqual(result['attempt'],'SING' if mode=='accept' else 'WAIT')
            self.assertEqual(bool(selected),mode=='accept')
            if mode=='accept':
                a=r.ledger.actor('a')[1];p=a['projects'][0]
                self.assertEqual(selected[0]['project_id'],p['id'])
                self.assertTrue(p['takeup_evidence']['ordinary_course_takeup_basis']['prior_trial_ref'])
                e=next(q for q in a['possible_ends'] if q['id']==end_id[0])
                self.assertEqual(e['status'],'TAKEN_UP_AS_PRACTICAL_PROJECT')
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_actual_recruitment_not_automatic_or_retroactive(self):
        with TemporaryDirectory() as d:
            for mode in ('accept','abstain','no_trial','unrelated','forge'):
                with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)
