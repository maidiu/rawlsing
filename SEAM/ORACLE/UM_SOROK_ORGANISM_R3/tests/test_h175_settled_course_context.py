"""H175: an ordinary occasion may depend on actual material reproduction,
not the intention, nominal process, or the child's inferred experience."""
from copy import deepcopy
import unittest
from tests.test_material_provisioning_r16 import family,process
from um_sorok_organism.ordinary_life import passage,LIVED_COURSE_POLICY,settled_course_effect
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

class SettledContext(unittest.TestCase):
    def scenario(self,stock):
        w,a=family(include_sibling=True)
        w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
        w['sites']['home']['food']=stock
        p=passage(w,a,2,[process(w,a,'mother','nadia',days=2,units=.5),
                         process(w,a,'father','sibling',days=2,units=.5)])
        ref=next(q['id'] for q in w['material_provisioning_periods'] if q['recipient']=='nadia')
        q={'kind':'RECENT_SETTLED_COURSE_EFFECT','actor_ref':'nadia','period_ref':p['id'],
           'role':'PROVISION_RECEIVED','effect_ref':ref,'max_age':1,'minimum':.001}
        proposal={'offer_id':'ordinary-opening','at_world_clock':w['clock'],'location':'home',
                  'kind':'ordinary_contact','tags':['ordinary'],'description':'A song from the next room.',
                  'required_actor_locations':{'nadia':'home'},'required_context':[q]}
        return w,a,proposal

    def test_actual_provision_not_claim_and_actor_specificity(self):
        w,a,p=self.scenario(12);before=deepcopy((w,a))
        v=qualify_contingent_world_notice(w,a,p)
        self.assertEqual(v['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
        basis=v['qualified_context_analyst_only'][0]['basis']
        self.assertGreater(basis['quantity'],0)
        self.assertEqual(basis['settled_metric'],'actual_recipient_nutrition_gain')
        self.assertEqual((w,a),before)
        for field,value in [('actor_ref','sibling'),('effect_ref','invented'),
                            ('role','PROVISION_GIVEN'),('period_ref','invented'),('minimum',1000)]:
            bad=deepcopy(p);bad['required_context'][0][field]=value
            self.assertEqual(qualify_contingent_world_notice(w,a,bad)['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
        w0,a0,p0=self.scenario(0)
        self.assertEqual(qualify_contingent_world_notice(w0,a0,p0)['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
        passage(w,a,2,[]);p['at_world_clock']=w['clock']
        self.assertEqual(qualify_contingent_world_notice(w,a,p)['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')

    def test_source_severance_and_invalid_predicate(self):
        w,a,p=self.scenario(12);q=p['required_context'][0]
        bad=deepcopy(w);bad['material_provisioning_periods'][0]['actual_recipient_nutrition_gain']=99
        with self.assertRaises(ValueError):qualify_contingent_world_notice(bad,a,p)
        for value in (0,-1,True,float('nan')):
            invalid=deepcopy(p);invalid['required_context'][0]['minimum']=value
            with self.assertRaisesRegex(ValueError,'INVALID_SETTLED_COURSE'):
                qualify_contingent_world_notice(w,a,invalid)
        self.assertFalse(a['nadia']['forms'])
        self.assertIsNone(settled_course_effect(w,q['period_ref'],'nadia','PROVISION_RECEIVED',q['effect_ref'],'workshop'))
