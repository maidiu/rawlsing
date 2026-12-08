"""Separate ordinary cultural acts, consent, competing time and continuity."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_occasions import POLICY,OFFER,ACCEPT,DECLINE,CANCEL,history,next_boundary
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.types import canonical
from test_h50_m2_material_afterlife import lifecycle_fixture
from test_h43_m2_produced_cultural_life import geometry,produced,FORM
from test_h42_m2_dependent_care import do
from test_h37_m2_food_production_household import semantic


def fixture():
    w,p=lifecycle_fixture(25)
    w['ordinary_occasion_charters']={k:{'id':k,'policy':POLICY,'source_ref':'private-occasion-'+k,'site':'workshop',
        'activity':activity,'participants':['father','neighbor','mother'],'places':1,'start':start,'end':end}
        for k,activity,start,end in [('song','SING',14,22),('quiet','REST',15,23),('later','REST',30,36)]}
    return w,p


def invite(r,actor,other,program):
    if do(r,actor,OFFER,other,program)['status']!='PERFORMED':raise RuntimeError('FIXTURE_OFFER_FAILED')
    return r.ledger.world()[1]['ordinary_occasion_history'][-1]['id']

class OrdinaryOccasions(unittest.TestCase):
    def test_absence_partial_realization_and_later_rest(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,p=fixture();r.ledger.initialize(w,p);n=NeighborEncounter(r,'visitor',mii_module=mii)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');obj=produced(r)
                geometry(n,p);n.contribute('enter','MOVE',destination='workshop')
                o=invite(r,'father','neighbor','song');w=r.ledger.world()[1]
                self.assertTrue(any(c.get('ordinary_occasion_offer_ref')==o for c in actor_access(r.ledger.actor('neighbor')[1],w).cues))
                self.assertFalse(any(c.get('ordinary_occasion_offer_ref')==o for c in actor_access(r.ledger.actor('mother')[1],w).cues))
                self.assertNotIn('private-occasion-song',canonical(n.private_surface(n.new_private_profile())))
                self.assertEqual(do(r,'neighbor',ACCEPT,'father',o)['status'],'PERFORMED')
                self.assertEqual(do(r,'father','SING',obj=o)['status'],'BLOCKED')
                dep=n.contribute('leave','LEAVE');w=r.ledger.world()[1];start=w['clock'];self.assertEqual(next_boundary(w,100)['at'],14)
                with self.assertRaisesRegex(ValueError,'SPLIT_AT_ORDINARY_OCCASION'):r.background(15-start,[])
                r.background(14-start,[])
                self.assertEqual(do(r,'father','SING',obj=o)['status'],'PERFORMED')
                self.assertEqual(do(r,'father','SING',obj=o)['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor','MOVE',obj='home')['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','SING',obj=o)['status'],'BLOCKED')
                w=r.ledger.world()[1];pub=deepcopy(w['public_history']);human=deepcopy(w['neighbor_user_events']);r.background(22-w['clock'],[])
                w=r.ledger.world()[1];_,_,_,closed,acts=history(w);self.assertEqual(closed[o]['unrepresented_participants'],['neighbor']);self.assertEqual(list(acts[o]),['father'])
                self.assertEqual(w['public_history'],pub);self.assertEqual(w['neighbor_user_events'],human)
                self.assertTrue(any(closed[o]['id'] in q.get('ordinary_occasion_elapsed_refs',[]) for q in w['historical_periods']))
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                n.contribute('return','MOVE',destination='workshop')
                self.assertEqual(do(r,'neighbor','MOVE',obj='workshop')['status'],'PERFORMED')
                self.assertEqual(do(r,'mother','MOVE',obj='workshop')['status'],'PERFORMED')
                q=invite(r,'mother','neighbor','later');self.assertEqual(do(r,'neighbor',ACCEPT,'mother',q)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                # Independent material expiry at 26 can precede later occasion.
                if w['clock']<26:r.background(26-w['clock'],[])
                w=r.ledger.world()[1]
                if w['clock']<30:r.background(30-w['clock'],[])
                self.assertEqual(do(r,'neighbor','REST',obj=q)['status'],'PERFORMED');self.assertEqual(do(r,'mother','REST',obj=q)['status'],'PERFORMED')
                w=r.ledger.world()[1];r.background(36-w['clock'],[]);w=r.ledger.world()[1];_,_,_,closed,acts=history(w)
                self.assertEqual(closed[q]['unrepresented_participants'],[]);self.assertEqual(set(acts[q]),{'mother','neighbor'});self.assertFalse(w['material_objects'][obj]['visible'])
                self.assertTrue(r.verify()['valid'])
                for defect in ('event','receipt','charter','elapsed'):
                    bad=deepcopy(w)
                    if defect=='event':bad['public_history']=[x for x in bad['public_history'] if x.get('ordinary_occasion_ref')!=o]
                    elif defect=='receipt':bad['ordinary_occasion_history']=[x for x in bad['ordinary_occasion_history'] if x['id']!=o]
                    elif defect=='charter':bad['ordinary_occasion_charters']['song']['end']=25
                    else:bad['ordinary_occasion_history']=[x for x in bad['ordinary_occasion_history'] if x['id']!=closed[q]['id']]
                    with self.subTest(defect=defect),self.assertRaises(ValueError):history(bad)
            finally:r.close()
    def test_competing_reservation_decline_cancel_no_inferred_act(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();p[2]['location']='workshop';r.ledger.initialize(w,p)
                o=invite(r,'father','neighbor','song');self.assertEqual(do(r,'mother',ACCEPT,'father',o)['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor',ACCEPT,'father',o)['status'],'PERFORMED')
                q=invite(r,'mother','neighbor','quiet');self.assertEqual(do(r,'neighbor',ACCEPT,'mother',q)['status'],'BLOCKED')
                self.assertEqual(do(r,'father',CANCEL,obj=o)['status'],'PERFORMED');self.assertEqual(do(r,'neighbor',ACCEPT,'mother',q)['status'],'PERFORMED')
                self.assertEqual(do(r,'mother',CANCEL,obj=q)['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','REST',obj=q)['status'],'BLOCKED')
                s=invite(r,'father','neighbor','song');self.assertEqual(do(r,'neighbor',DECLINE,'father',s)['status'],'PERFORMED')
                t=invite(r,'mother','father','later');w=r.ledger.world()[1];r.background(30-w['clock'],[])
                _,_,accepted,closed,acts=history(r.ledger.world()[1]);self.assertEqual(set(accepted),{o,q});self.assertEqual(closed[s]['operation'],DECLINE);self.assertEqual(closed[t]['operation'],'WINDOW_ELAPSED');self.assertFalse(acts);self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_flexible_independent_counterproposal_and_disjoint_reservations(self):
        from um_sorok_organism.ordinary_occasions import FLEX_POLICY,window_request
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();p[2]['location']='workshop'
                w['ordinary_occasion_charters']['song'].update(policy=FLEX_POLICY,start=10,end=28)
                r.ledger.initialize(w,p)
                self.assertEqual(do(r,'father',OFFER,'neighbor',window_request('quiet',16,20))['status'],'BLOCKED')
                self.assertEqual(do(r,'father',OFFER,'neighbor',window_request('song',9,15))['status'],'BLOCKED')
                o=invite(r,'father','neighbor',window_request('song',12,16))
                self.assertEqual(do(r,'neighbor',DECLINE,'father',o)['status'],'PERFORMED')
                q=invite(r,'neighbor','father',window_request('song',18,22))
                self.assertEqual(do(r,'father',ACCEPT,'neighbor',q)['status'],'PERFORMED')
                conflict=invite(r,'mother','neighbor',window_request('song',19,24))
                self.assertEqual(do(r,'neighbor',ACCEPT,'mother',conflict)['status'],'BLOCKED')
                self.assertEqual(do(r,'mother',CANCEL,obj=conflict)['status'],'PERFORMED')
                z=invite(r,'mother','neighbor',window_request('song',23,27))
                self.assertEqual(do(r,'neighbor',ACCEPT,'mother',z)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(next_boundary(w,100)['at'],18)
                self.assertEqual(history(w)[1][q]['start'],18)
                r.background(18-w['clock'],[])
                self.assertEqual(do(r,'father','SING',obj=q)['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','SING',obj=q)['status'],'PERFORMED')
                w=r.ledger.world()[1];r.background(22-w['clock'],[])
                w=r.ledger.world()[1];r.background(23-w['clock'],[])
                self.assertEqual(do(r,'mother','SING',obj=z)['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','SING',obj=z)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                _,offers,accepted,closed,acts=history(w)
                self.assertEqual(closed[o]['operation'],DECLINE)
                self.assertEqual(set(accepted),{q,z})
                self.assertEqual(set(acts[q]),{'father','neighbor'})
                self.assertEqual(set(acts[z]),{'mother','neighbor'})
                bad=deepcopy(w)
                next(x for x in bad['ordinary_occasion_history'] if x['id']==q)['start']=17
                with self.assertRaises(ValueError):history(bad)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_flexible_capacity_is_simultaneous_not_total_intersections(self):
        from um_sorok_organism.ordinary_occasions import _reserved,FLEX_POLICY,available_window_requests,offer_terms
        w,_=fixture();p=w['ordinary_occasion_charters']['song'];p.update(policy=FLEX_POLICY,places=2,start=10,end=30)
        def offer(actor,other,start,end):return {'actor':actor,'other':other,'start':start,'end':end,'program':'song'}
        old={'one':offer('a','b',12,16),'two':offer('c','d',16,20)};accepted=dict.fromkeys(old,True)
        proposed=offer('e','f',14,18)
        self.assertFalse(_reserved(p,proposed,old,accepted,{},1))
        old['two']['start']=15
        self.assertTrue(_reserved(p,proposed,old,accepted,{},1))
        self.assertFalse(_reserved(p,proposed,old,accepted,{'two':True},1))
        self.assertTrue(_reserved(p,offer('a','f',14,18),old,accepted,{},1))
        refs=available_window_requests(p,15,[[17,22],[False,22],[17,31]])
        terms=[offer_terms({'song':p},ref)[1:] for ref in refs]
        self.assertIn((17,22),terms);self.assertGreater(len(terms),1)
        self.assertTrue(all(17<=start<end<=30 for start,end in terms))
        self.assertEqual(available_window_requests(p,29),[])

    def test_institutional_closure_blocks_participation_not_prior_agreement(self):
        from um_sorok_organism.institutional_lifecycle import POLICY as LIFE_POLICY
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();w['ordinary_occasion_charters']['song'].update(start=4,end=8)
                w['institutional_lifecycle_charters']={'workshop':{'id':'closure','policy':LIFE_POLICY,
                    'source_ref':'authored-institutional-change','controller':'workshop_steward','operations':['SING'],
                    'restrict_entry':False,'restrict_supply':False,'transitions':[{'id':'pause','clock':4,'state':'SUSPENDED'},
                    {'id':'resume','clock':6,'state':'OPERATING'}]}}
                r.ledger.initialize(w,p);o=invite(r,'father','neighbor','song');self.assertEqual(do(r,'neighbor',ACCEPT,'father',o)['status'],'PERFORMED')
                r.background(2,[]);self.assertEqual(do(r,'father','SING',obj=o)['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor','WORK')['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','SING',obj=o)['status'],'PERFORMED')
                self.assertEqual(do(r,'father','SING',obj=o)['status'],'PERFORMED')
                w=r.ledger.world()[1];_,_,_,closed,acts=history(w)
                self.assertEqual(closed[o]['unrepresented_participants'],[]);self.assertEqual(set(acts[o]),{'father','neighbor'})
                self.assertEqual(w['accounts']['neighbor'],.5+.25);self.assertEqual(len(w['ordinary_occasion_history']),5)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
