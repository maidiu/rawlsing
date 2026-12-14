"""Dynamic reporting through the existing native course and lived-affect owners.
Controlled sourcefree fixture; no retrospective experience or actor-world shortcut.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.types import blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from um_sorok_organism.prospective_course_statement import (DESK_POLICY,notice_ref,own_course_rows,
    post_sourcefree_own_course_desk,qualified_material_course_refs,material_course_scope,world_material_course_standing)
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from tests.test_convergence_adult_compression_entrance import service

class NewCourseDesk(unittest.TestCase):
    def test_posting_is_current_world_only_idempotent_and_bound(self):
        w=blank_world();w['clock']=10
        spec={'policy':DESK_POLICY,'source_ref':'new service','site':'workshop','at_world_clock':10}
        old=deepcopy(w)
        for delta in ({'policy':'other'},{'site':'missing'},{'at_world_clock':9},{'at_world_clock':True},{'source_ref':''}):
            with self.subTest(delta=delta),self.assertRaises(ValueError):post_sourcefree_own_course_desk(w,{**spec,**delta})
            self.assertEqual(w,old)
        self.assertEqual(post_sourcefree_own_course_desk(w,spec)['status'],'POSTED_SOURCEFREE')
        self.assertEqual(w['clock'],10);self.assertEqual(w['accounts'],old['accounts']);self.assertEqual(w['cues'],old['cues'])
        self.assertFalse(w.get('prospective_policy_period_records'))
        snap=deepcopy(w);w['clock']=11
        self.assertEqual(post_sourcefree_own_course_desk(w,spec)['status'],'ALREADY_POSTED')
        self.assertEqual(w,{**snap,'clock':11})
        for field in ('id','notice_digest','spec'):
            cut=deepcopy(w);cut['posted_own_course_desks'][0][field]='forged'
            with self.subTest(field=field),self.assertRaises((ValueError,TypeError,AttributeError)):
                own_course_rows(cut,'a','workshop',11)
        cut=deepcopy(w);cut['sites']['workshop'].pop('prospective_course_statement_posting_ref')
        with self.assertRaises(ValueError):own_course_rows(cut,'a','workshop',11)
        cut=deepcopy(w);cut['public_notices'][0]['effective_from']=0
        with self.assertRaises(ValueError):own_course_rows(cut,'a','workshop',11)
        self.assertFalse(own_course_rows(w,'a','workshop',11))

    def test_native_new_reporting_does_not_retroactively_release_old_periods(self):
        # Existing unrelated desk causes earlier policy records to be retained.
        # The new local desk must NOT report them as its historical service.
        for mode in ('none','broad','particular'):
            take=mode!='none'
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                original=service();phase={'name':'quiet'};offers=[];chosen=[]
                def cb(task,p):
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK']
                        if phase['name'] in ('inspect','again'):
                            self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                    if task=='development' and phase['name']=='inspect':
                        rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']=='OWN_MATERIAL_COURSE_RESULT']
                        offers.extend(deepcopy(rows))
                        broad=[q for q in rows if 'acquisition_relation' not in q['own_material_course_scope']]
                        particular=[q for q in rows if 'acquisition_relation' in q['own_material_course_scope']]
                        self.assertEqual(len(broad),1);self.assertEqual(len(particular),1)
                        self.assertEqual(broad[0]['own_material_course_source'],particular[0]['own_material_course_source'])
                        if take:
                            basis=(particular if mode=='particular' else broad)[0]
                            chosen.append(basis);return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':basis,
                                'affect_name':'A limited return','personal_sense':'The work brings some means, not necessarily all that was due.',
                                'course_orientation':'APPROACH'}]}
                    return original.proposal(task,p)
                svc=ValidatingSemanticService(CallbackLLMProvider(cb))
                a=construct_parent('parent','Parent',{'answers':{'q':'yes'}},svc);a['location']='workshop'
                w=blank_world();w['sites']['home']['prospective_course_statement_notice_ref']=notice_ref('home')
                w['public_notices']=[{'id':notice_ref('home'),'location':'home','public':True,'origin_rule_ref':'home','public_text':'Own statements.','public_terms':['own_course_inquiry']}]
                db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[a]);r.background(2,[],electing_actor_ids=['parent']);w=r.ledger.world()[1]
                    self.assertEqual(len(own_course_rows(w,'parent','workshop',w['clock'])),1)
                    r.post_sourcefree_own_course_desk({'policy':DESK_POLICY,'source_ref':'new workshop service','site':'workshop','at_world_clock':w['clock']})
                    w=r.ledger.world()[1];self.assertFalse(own_course_rows(w,'parent','workshop',w['clock']))
                    r.background(2,[],electing_actor_ids=['parent']);w=r.ledger.world()[1]
                    rows=own_course_rows(w,'parent','workshop',w['clock']);self.assertEqual(len(rows),1);self.assertEqual(rows[0]['start_clock'],2)
                    self.assertFalse(qualified_material_course_refs(w,r.ledger.actor('parent')[1]))
                    phase['name']='inspect';self.assertEqual(r.step('parent')['status'],'PERFORMED');phase['name']='quiet'
                    a=r.ledger.actor('parent')[1];w=r.ledger.world()[1];src=offers[0]['own_material_course_source']
                    self.assertTrue(world_material_course_standing(w,a,src));self.assertEqual(src['statement']['course'],rows[0])
                    fs=[f for f in a['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('own_material_course_source')==src]
                    self.assertEqual(len(fs),int(take))
                    if take:
                        f=fs[0];self.assertEqual(f['lived_affect']['basis'],chosen[0])
                        self.assertTrue(lived_affect_standing(materialize(a,w),f))
                        bad=deepcopy(w);bad['prospective_policy_period_records']=[]
                        self.assertFalse(lived_affect_standing(materialize(a,bad),f))
                    r.background(2,[]);a=r.ledger.actor('parent')[1];w=r.ledger.world()[1]
                    if take:self.assertNotIn(f['id'],{x['id'] for x in compose(materialize(a,w),actor_access(a,w)).recruited})
                    phase['name']='again';self.assertEqual(r.step('parent')['status'],'PERFORMED');a=r.ledger.actor('parent')[1];w=r.ledger.world()[1]
                    if take:self.assertIn(f['id'],{x['id'] for x in compose(materialize(a,w),actor_access(a,w)).recruited})
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid']);r.close()

    def test_reported_material_scope_not_arbitrary_delivery_or_boolean(self):
        row={'operation':'BUY_FOOD','status':'ELECTED_AND_ALLOCATED','own_material_delivery':{'requested_food_units':2.,'purchased_food_units':0.}}
        self.assertEqual(material_course_scope(row,'market'),{'location':'market','operation':'BUY_FOOD','quantity_kind':'purchased_food_units'})
        for value in (True,-1.,3.,float('inf'),float('nan')):
            bad=deepcopy(row);bad['own_material_delivery']['purchased_food_units']=value
            self.assertIsNone(material_course_scope(bad,'market'))
        self.assertIsNone(material_course_scope({**row,'status':'ELECTED_BUT_WITHHELD'},'market'))
