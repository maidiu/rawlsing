"""H01-M1 R2: historically constituted new ends and recipient-bound plural acts.

The child begins with no form or project. The two antecedent operations occur
in the incumbent owner. The selected new undertaking is not an offered answer.
"""
import os
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.types import adult, newborn, blank_world, copy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment


def service(fn):
    return ValidatingSemanticService(CallbackLLMProvider(fn))


def target_options(packet, op, pid, target):
    return [x for x in packet['practical_options'] if x['operation']==op and
            x.get('project_id')==pid and x['world_request']['addressed_party_ref']==target]


class NewUndertaking(unittest.TestCase):
    def child_arm(self, db, mode, *, denial=False):
        phase={'stage':'signal'}
        content='The movement from a small call to the familiar warm nearness is something worth beginning again.'
        observed=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                aid=p['actor']['id']
                if aid=='mother':
                    if p.get('requesting_actor'):
                        return {'task':task,'action':'REFUSE' if denial else 'CARE'}
                    rows=target_options(p,'CARE','morning','nadia')
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='nadia':
                    if phase['stage']=='signal':return {'task':task,'action':'SIGNAL'}
                    rows=target_options(p,'SIGNAL','new_end','mother')
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                ex=p['experience']; observed.append((p['actor']['id'],copy(ex)))
                if (p['actor']['id']!='nadia' or phase['stage']!='care' or
                    ex.get('own_action')!='RECEIVED_CARE' or mode=='none'):
                    return {'task':task,'candidates':[]}
                prior=[e for e in p['recent_personally_lived_genesis_witnesses_analyst_only']
                    if e.get('actor_felt_attempt')=='SIGNAL']
                if len(prior)!=1:raise AssertionError('missing real signal ancestry')
                refs=[c['id'] for c in ex['perceived_cues'] if c.get('source_actor')=='mother']
                f={'id':'warm_nearness','kind':'RELATIONAL_INVESTMENT','content':content,
                    'cues':['mother'],'enables':['SIGNAL'],'access':'tacit',
                    'scope':{'counterpart':'mother'}}
                q={'kind':'ADD_FORM','form':f,'formation_basis':{'experience_ref':ex['ref'],
                    'cue_refs':refs,'prior_episode_refs':[prior[0]['id']],'source_form_refs':[]},
                    'new_undertaking':{'id':'new_end','object':'warm familiar nearness',
                       'motive':'a felt recurring possibility, not verbal knowledge',
                       'means':['SIGNAL'],'addressed_party_ref':'mother',
                       'expected_difference':{'feature':'renewed proximity and warmth','direction':'MORE',
                            'beneficiary_ref':'nadia','sign_tags':['care']}}}
                if mode=='severed':q['formation_basis']['prior_episode_refs']=[]
                if mode=='forged':q['formation_basis']['cue_refs']=['fake']
                if mode=='alien':q['new_undertaking']['addressed_party_ref']='father'
                if mode=='adult':f['access']='articulated'
                return {'task':task,'candidates':[q]}
            raise AssertionError(task)
        rt=ConstitutiveRuntime(str(db),semantic=service(policy))
        try:
            m=adult('mother','Mother');m['projects']=[{'id':'morning','object':'ordinary care',
                'means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]
            n=newborn('nadia','Nadia');n['body']['comfort']=.2
            # This child has no initial project, learned adult destination or
            # externally assigned first target. Other's own care is separate.
            f=adult('father','Father','workshop')
            unseen=adult('unseen','Unseen');unseen['body']['sensor']=.01
            rt.ledger.initialize(blank_world(),[m,n,f,unseen])
            self.assertEqual(rt.step('nadia')['attempt'],'SIGNAL')
            self.assertEqual(rt.ledger.actor('nadia')[1]['projects'],[])
            phase['stage']='care'
            before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            if mode in ('severed','forged','alien','adult'):
                with self.assertRaisesRegex(InvalidDevelopment,'H01_FORMATION_'):rt.step('mother')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                self.assertTrue(rt.verify()['valid']);return
            self.assertEqual(rt.step('mother')['status'],'PERFORMED')
            phase['stage']='later'
            n=rt.ledger.actor('nadia')[1]
            if mode=='formed':
                self.assertEqual(n['forms']['warm_nearness']['content'],content)
                self.assertEqual(n['forms']['warm_nearness']['access'],'tacit')
                self.assertEqual(n['projects'][0]['id'],'new_end')
                self.assertFalse(n['projects'][0].get('operational_history'))
                self.assertNotIn('new_end',{p['id'] for p in rt.ledger.actor('mother')[1]['projects']})
            else:self.assertFalse(n['projects'])
            rt.close();rt=ConstitutiveRuntime(str(db),semantic=service(policy))
            rt.step('father',requested_action='WAIT') # unrelated later clock; former cue gone
            self.assertFalse(any(c['kind']=='performed_care' for c in rt.see('nadia')['cues']))
            body=rt.ledger.actor('nadia')[1]['body']['comfort']
            mother_rest=rt.ledger.actor('mother')[1]['body']['rest']
            labor_before=len(rt.ledger.world()[1].get('social_reproductive_labor',[]))
            result=rt.step('nadia')
            self.assertEqual(result['attempt'],'SIGNAL' if mode=='formed' else 'WAIT')
            child=rt.ledger.actor('nadia')[1]
            if mode=='formed':
                self.assertEqual(child['projects'][0]['operational_history'][-1]['operation'],'SIGNAL')
                self.assertEqual(result['status'],'PARTIAL' if denial else 'PERFORMED')
                self.assertEqual(child['body']['comfort']>body,not denial)
                care_signs=[c for aid,e in observed if aid=='nadia' and e['own_action']=='SIGNAL'
                    for c in e['perceived_cues'] if c['kind']=='performed_care' and c.get('source_actor')=='mother']
                # M2 emits the actual independent response sign; R87 alone
                # may not. The joined test below requires its exact receipt.
                response_refs=rt.ledger.world()[1]['public_history'][-1].get('coactor_contribution_cue_refs',[])
                self.assertEqual({c['id'] for c in care_signs},set(response_refs))
                self.assertFalse(any(c['id'] in response_refs for aid,e in observed if aid=='unseen'
                    for c in e['perceived_cues']))
                if os.environ.get('H01_REQUIRE_M2_RESPONSE')=='1':
                    self.assertEqual(bool(response_refs),not denial)
                    labor=rt.ledger.world()[1]['social_reproductive_labor']
                    self.assertEqual(len(labor)-labor_before,int(not denial))
                    if not denial:
                        self.assertEqual((labor[-1]['giver'],labor[-1]['recipient']),('mother','nadia'))
                        self.assertGreater(mother_rest-rt.ledger.actor('mother')[1]['body']['rest'],.09)
                if not denial:self.assertGreater(len(rt.ledger.actor('mother')[1]['activity_history']),0)
            self.assertTrue(rt.verify()['valid'])
            return result,child
        finally:rt.close()

    def test_child_new_tacit_end_cold_and_independent_other(self):
        for mode in ('formed','none','severed','forged','alien','adult'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.child_arm(Path(d)/'life.db',mode)
        with tempfile.TemporaryDirectory() as d:
            self.child_arm(Path(d)/'life.db','formed',denial=True)

    def test_plural_care_exact_recipient_and_independent_expectations(self):
        for incompatible in (False,True):
            with self.subTest(incompatible=incompatible),tempfile.TemporaryDirectory() as d:
                def policy(task,p):
                    if task=='actor_attempt':return {'task':task,'action':'CARE','project_ids':['p','q']}
                    if task=='development':return {'task':task,'candidates':[]}
                    return {'task':task,'surface':'ordinary'}
                rt=ConstitutiveRuntime(str(Path(d)/'life.db'),semantic=service(policy))
                try:
                    a=adult('a','A');b=newborn('b','B');c=newborn('c','C');b['body']['comfort']=.2
                    a['projects']=[{'id':pid,'object':pid,'means':['CARE'],'status':'active',
                       'addressed_party_ref':target,'expected_difference':{'feature':pid,'direction':'MORE'}}
                       for pid,target in [('p','b'),('q','c' if incompatible else 'b')]]
                    rt.ledger.initialize(blank_world(),[a,b,c]);before=rt.ledger.actors()
                    if incompatible:
                        with self.assertRaisesRegex(ValueError,'PLURAL_CARE_INCOMPATIBLE_RECIPIENTS'):rt.step('a')
                        self.assertEqual(rt.ledger.actors(),before)
                    else:
                        out=rt.step('a');self.assertEqual(out['status'],'PERFORMED')
                        a=rt.ledger.actor('a')[1]
                        self.assertEqual({e['project_id'] for e in a['expectations']},{'p','q'})
                        self.assertEqual({e['project'] for e in a['activity_history']},{'p','q'})
                        self.assertGreater(rt.ledger.actor('b')[1]['body']['comfort'],before['b']['body']['comfort'])
                        self.assertLessEqual(rt.ledger.actor('c')[1]['body']['comfort'],before['c']['body']['comfort'])
                    self.assertTrue(rt.verify()['valid'])
                finally:rt.close()

    def test_invitation_filters_third_party_course_and_caller_cannot_bind_care(self):
        seen=[]
        def policy(task,p):
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'ordinary'}
            if p.get('requesting_actor'):
                seen.extend(p['practical_options']);return {'task':task,'action':'REFUSE'}
            return {'task':task,'action':'CARE'}
        with tempfile.TemporaryDirectory() as d:
            rt=ConstitutiveRuntime(str(Path(d)/'life.db'),semantic=service(policy))
            try:
                a=adult('a','A');a['projects']=[{'id':'third','object':'care for c','means':['CARE'],
                    'addressed_party_ref':'c','status':'active'}]
                rt.ledger.initialize(blank_world(),[a,newborn('b','B'),newborn('c','C')])
                before=rt.ledger.actors()
                with self.assertRaisesRegex(ValueError,'CARE_CALLER_CANNOT_SUPPLY_UNSELECTED_RECIPIENT'):
                    rt.step('a',target='b')
                self.assertEqual(rt.ledger.actors(),before)
                self.assertEqual(rt.step('b',requested_action='SIGNAL',target='a')['status'],'PARTIAL')
                self.assertFalse(any(o.get('project_id')=='third' for o in seen))
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()


if __name__=='__main__':unittest.main()
