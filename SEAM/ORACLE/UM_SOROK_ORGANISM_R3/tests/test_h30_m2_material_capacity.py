"""Public agreement cannot multiply a scarce, independently produced means."""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.institutional_reproduction import finite_hall_state, practice_opening_predicate
from um_sorok_organism.material_conjunction import admit_authored_structural_history
import test_h28_m2_reproductive_station_succession as station_fixture

class MaterialCapacity(unittest.TestCase):
    def initialize(self,r,stock,*,exclusive=True):
        w=blank_world();b=w['institutions']['hall_board'];b['members']=['teacher']
        b['petition_procedure'].update(public_window_ticks=30,source_ref='fiction:material-capacity',posted_at=['hall'])
        w['sites']['hall'].update(stock=stock,admitted=['teacher','adult','nadia','boarder'],material_use_grants=['teacher','boarder'])
        c={'id':'hall:practice','source_ref':'fiction:material-capacity','duration_ticks':70,'concurrent_places':1,
           'material_minimum_condition':.40,'reassign_station_within_place':True,
           'collective_capacity':{'procedure_ref':b['petition_procedure']['id'],'extra_places':1}}
        if exclusive:c['exclusive_material_stations']=True
        b['practice_opening_procedure']=c
        n=newborn('nadia','Nadia');n['body'].update(motor=.45,language=.4)
        people=[n,adult('adult','Adult'),adult('teacher','Teacher'),adult('boarder','Boarder')]
        for a in people:
            a['body'].update(rest=1.,nutrition=.95)
            a['projects']=[{'id':'practice','object':'ordinary cultural activity','means':['SING','PRACTICE','SIGN_HALL_PETITION','MAKE_SPACE','MAKE_OBJECT','REPAIR'],'status':'active'}]
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':c['source_ref'],'positions':[],'rules':[
            {'id':'practice-capacity','operation':'PRACTICE','location':'hall','source_ref':c['source_ref'],'effective_from':0,'effective_until':None,
             'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':c['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
        admit_authored_structural_history(w,{a['id'] for a in people},spec)
        r.ledger.initialize(w,people,source_seals=[('charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':c,'petition':b['petition_procedure']})])
        for a in people: self.f.act(r,a['id'],'MOVE',object_ref='hall')

    def test_actual_quorum_material_shortage_and_renewal(self):
        self.f=station_fixture.ReproductiveStationSuccession()
        for stock,produce,repair in ((2,True,False),(4,False,False),(4,True,True),(4,True,False)):
            with self.subTest(stock=stock,produce=produce,repair=repair),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';ctl={'support':'MAKE_SPACE'};r=self.f.runtime(db,ctl)
                f=self.f; w=lambda:f.w(r)
                try:
                    self.initialize(r,stock)
                    first=f.make(r,'teacher');f.act(r,'adult','INSPECT',object_ref=first);f.sing(r,'adult',first)
                    original=deepcopy(f.rows(w())[0]);f.act(r,'nadia','SIGN_HALL_PETITION');f.act(r,'boarder','SIGN_HALL_PETITION')
                    policy=finite_hall_state(w())['active'];self.assertIsNotNone(policy)
                    f.act(r,'nadia','INSPECT',object_ref=first);f.sing(r,'nadia',first)
                    self.assertEqual(f.rows(w()),[original]);f.act(r,'nadia','PRACTICE','BLOCKED')
                    # Same quorum, independent maker's choice and scarce stock vary.
                    if repair:
                        before_condition=w()['material_objects'][first]['condition']
                        f.act(r,'boarder','REPAIR',object_ref=first)
                        self.assertGreater(w()['material_objects'][first]['condition'],before_condition)
                    available=produce and stock-2-int(repair)>=2
                    if available:second=f.make(r,'boarder')
                    elif produce:f.act(r,'boarder','MAKE_OBJECT','BLOCKED')
                    else:f.act(r,'boarder','WAIT')
                    self.assertEqual(w()['sites']['hall']['stock'],stock-2-int(repair)-2*available)
                    if available:
                        f.act(r,'nadia','INSPECT',object_ref=second);ctl['support']='REFUSE';f.sing(r,'nadia',second,'PARTIAL')
                        self.assertEqual(f.rows(w()),[original]);ctl['support']='MAKE_SPACE';f.sing(r,'nadia',second)
                        self.assertEqual(f.rows(w())[1]['collective_policy_ref'],policy['id'])
                        self.assertEqual(w()['material_objects'][second]['maker'],'boarder')
                        self.assertEqual(w()['material_objects'][second]['owner'],'hall_board')
                    before=r.ledger.actor('nadia')[1]['body']['motor'];f.act(r,'nadia','PRACTICE','PERFORMED' if available else 'BLOCKED');after=r.ledger.actor('nadia')[1]['body']['motor']
                    self.assertAlmostEqual(after-before,.008 if available else 0)
                    self.assertEqual(f.rows(w())[0],original);self.assertEqual(f.gate(w(),'adult'),'PERMITTED_BY_ALL_RULES')
                    if available:
                        # Reassignment cannot seize the incumbent's actual station.
                        rows=deepcopy(f.rows(w()));f.sing(r,'nadia',first);self.assertEqual(f.rows(w()),rows)
                        # Sever actual production witness, not just a name/hash.
                        bad=deepcopy(w());bad['material_claims']=[x for x in bad['material_claims'] if x.get('object_ref')!=second]
                        with self.assertRaisesRegex(ValueError,'PRACTICE_OPENING_NO_EXACT_STATION_BASIS'):f.gate(bad)
                    snap=(r.ledger.world(),r.ledger.actors());r.close();r=f.runtime(db,ctl)
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                    print('H30 stock',stock,'maker chooses production',produce,'competing repair',repair,'quorum',policy['objective_signer_refs'],'stock remaining',w()['sites']['hall']['stock'],'motor',before,after,flush=True)
                finally:r.close()

    def test_exclusive_vs_shared_station_and_actual_release(self):
        self.f=station_fixture.ReproductiveStationSuccession();f=self.f
        for exclusive in (False,True):
            with self.subTest(exclusive=exclusive),tempfile.TemporaryDirectory() as d:
                ctl={'support':'MAKE_SPACE'};r=f.runtime(Path(d)/'life',ctl)
                w=lambda:f.w(r)
                try:
                    self.initialize(r,4,exclusive=exclusive)
                    first=f.make(r,'teacher');f.act(r,'adult','INSPECT',object_ref=first);f.sing(r,'adult',first)
                    f.act(r,'nadia','SIGN_HALL_PETITION');f.act(r,'boarder','SIGN_HALL_PETITION')
                    f.act(r,'nadia','INSPECT',object_ref=first);f.sing(r,'nadia',first)
                    self.assertEqual(f.gate(w(),'nadia'),'BLOCKED' if exclusive else 'PERMITTED_BY_ALL_RULES')
                    if exclusive:
                        second=f.make(r,'boarder');f.act(r,'adult','INSPECT',object_ref=second);f.sing(r,'adult',second)
                        # Actual new station reassigns the same existing place, not its tenure.
                        rows=deepcopy(f.rows(w()));self.assertEqual(rows[1]['replaces_opening_ref'],rows[0]['id'])
                        self.assertEqual(rows[1]['effective_until'],rows[0]['effective_until'])
                        # Released station is now an actual lawful alternative, without another production.
                        self.assertEqual(w()['sites']['hall']['stock'],0.)
                        f.sing(r,'nadia',first);self.assertEqual(f.gate(w(),'nadia'),'PERMITTED_BY_ALL_RULES')
                        self.assertEqual(f.rows(w())[2]['station_object_ref'],first)
                    f.act(r,'nadia','PRACTICE');self.assertTrue(r.verify()['valid'])
                    print('H30 station allocation',exclusive,'retained grants',len(f.rows(w())),flush=True)
                finally:r.close()

    def test_exclusivity_requires_material_finite_collective_charter(self):
        w=blank_world();w['institutions']['hall_board']['practice_opening_procedure']={'id':'x','source_ref':'x','duration_ticks':2,'exclusive_material_stations':True}
        with self.assertRaisesRegex(ValueError,'PRACTICE_OPENING_UNQUALIFIED_EXCLUSIVE_STATIONS'):
            practice_opening_predicate(w,'nadia','hall',{'procedure_ref':'x'})

if __name__=='__main__':unittest.main()
