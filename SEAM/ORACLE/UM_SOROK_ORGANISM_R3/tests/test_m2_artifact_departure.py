"""Actual loan carriage obeys the same reproductive and residential limits as travel."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.ordinary_mobility import POLICY,CARE_POLICY,SUPERVISION_POLICY,route_available
from um_sorok_organism.household_reproduction import POLICY as HOUSEHOLD_POLICY
from um_sorok_organism.residential_tenure import POLICY as RESIDENCE_POLICY
from tests.test_h05_m2_institutional_practice import InstitutionalPractice


def fixture(*,supervised=False,tenure=False):
    w=blank_world();w['sites']['hall'].update(access='public',stock=8,material_use_grants=['teacher'])
    w['institutions']['hall_board'].update(members=['teacher'],artifact_loan_charter={
        'id':'hall-loan','source_ref':'fictional:loan','duration_ticks':60,
        'lenders':['teacher'],'destinations':['hall','home']})
    w['institutions']['transport_board']={'kind':'DECLARED_TRANSPORT_SERVICE'}
    w['accounts'].update(boarder=1.,transport_board=0.)
    w['ordinary_route_network']={'source_ref':'fictional:street','policy':POLICY,'edges':[
        {'id':'hall-home','origin':'hall','destination':'home','first_clock':0,'last_clock':100,
         'modes':['ACTOR','OBJECT'],'fare':{'source_ref':'fictional:fare','provider':'transport_board','amount':.25}}]}
    people=[adult('teacher','Teacher','hall'),adult('boarder','Boarder','hall'),
            newborn('nadia','Nadia','hall')]
    if supervised:
        w['dependent_mobility_authorities']={'nadia':{'id':'fictional-care','source_ref':'fictional:care',
            'policy':CARE_POLICY,'caregivers':['boarder','teacher'],'max_age_days':365,'first_clock':0,'last_clock':100,
            'supervised_departure':{'policy':SUPERVISION_POLICY,'max_care_age_beats':4}}}
    if tenure:
        w['accounts'].update({'household-purse':0.,'housing-coop':0.})
        w['institutions']['housing-coop']={'residential_sites':['home']}
        w['household_reproduction_charters']={'household':{'id':'household','policy':HOUSEHOLD_POLICY,
            'source_ref':'fictional:household','site':'home','purse':'household-purse',
            'members':['teacher','nadia'],'contributors':['teacher'],'shoppers':['teacher'],'markets':['workshop'],
            'cash_unit':.25,'standing_interval':3,'standing_count':4}}
        w['residential_tenure_terms']={'home-tenure':dict(id='home-tenure',policy=RESIDENCE_POLICY,
            source_ref='fictional:housing',household='household',site='home',office='hall',provider='housing-coop',
            visitors=[],application_from=0,application_through=100,duration=24,interval=8,rent=.25)}
    return w,people


class ArtifactDeparture(unittest.TestCase):
    def test_loan_does_not_substitute_for_actual_care_release_or_residential_access(self):
        for arm in ('no_care','actual_care','unrestricted','residentially_excluded'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                db=Path(d)/'life';r=InstitutionalPractice().runtime(db)
                try:
                    w,p=fixture(supervised=arm in ('no_care','actual_care'),tenure=arm=='residentially_excluded')
                    r.ledger.initialize(w,p)
                    def step(a,op,**kw):return r.step(a,requested_action=op,**kw)['status']
                    self.assertEqual(step('teacher','MAKE_OBJECT'),'PERFORMED')
                    obj=next(iter(r.ledger.world()[1]['material_objects']))
                    self.assertEqual(step('teacher','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=obj),'PERFORMED')
                    self.assertEqual(step('boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=obj),'PERFORMED')
                    self.assertEqual(step('boarder','REST'),'PERFORMED')
                    if arm=='actual_care':
                        self.assertEqual(step('teacher','CARE',target='nadia'),'PERFORMED')
                    else:
                        self.assertEqual(step('teacher','REST'),'PERFORMED')
                    before=deepcopy(r.ledger.world()[1]);allowed=arm in ('actual_care','unrestricted')
                    self.assertEqual(step('boarder','CARRY_ARTIFACT',target='home',object_ref=obj),'PERFORMED' if allowed else 'BLOCKED')
                    after=r.ledger.world()[1];artifact=after['material_objects'][obj]
                    self.assertEqual(artifact['owner'],'hall_board');self.assertEqual(artifact['possessor'],'boarder')
                    self.assertEqual(after['positions']['nadia'],'hall')
                    self.assertEqual(after['positions']['boarder'],'home' if allowed else 'hall')
                    self.assertEqual(artifact['location'],'home' if allowed else 'hall')
                    self.assertEqual(after['accounts']['boarder'],before['accounts']['boarder']-(.25 if allowed else 0))
                    self.assertEqual(after['accounts']['transport_board'],.25 if allowed else 0)
                    if allowed:
                        crossing=after['ordinary_mobility_history'][-1]
                        self.assertEqual(crossing['mode'],'OBJECT')
                        self.assertEqual(crossing['fare_settlement']['amount'],.25)
                        self.assertEqual(len(artifact['custody_history']),3)
                        if arm=='actual_care':
                            care=after['social_reproductive_labor'][-1]['id']
                            self.assertEqual(crossing['care_release'][0]['care_ref'],care)
                            bad=deepcopy(after);bad['social_reproductive_labor']=[]
                            with self.assertRaisesRegex(ValueError,'CARE_RELEASE_ACTUAL_CARE_DIVERGENCE'):
                                route_available(bad,'hall','home','ACTOR')
                        else:self.assertNotIn('care_release',crossing)
                    else:
                        self.assertFalse(after.get('ordinary_mobility_history'))
                        self.assertEqual(artifact,before['material_objects'][obj])
                        self.assertEqual(after['material_claims'],before['material_claims'])
                    self.assertTrue(r.verify()['valid']);snap=(after,r.ledger.actors())
                finally:r.close()
                r=InstitutionalPractice().runtime(db)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
