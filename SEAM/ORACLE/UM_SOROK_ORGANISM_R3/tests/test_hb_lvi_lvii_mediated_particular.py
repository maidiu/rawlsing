"""HB LVI/LVII component courts with constructed actor-local sources.

Actual native comparison source witness is isolated under a controlled mock;
not a joined lifetime, empirical memory law or autonomous LLM experiment.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from test_hb_liv_particular_expectation import make_course,receipt,appraise,option
from test_hb_lv_particular_affect import prepared,admit_fixture
from um_sorok_organism import particular_expectation as h
from um_sorok_organism.types import stable_id,digest


def indirect(other='b',event='e1',**changes):
    changes.setdefault('lexical_acquisition_route','AUDIBLE_NOT_ADDRESSED_TO_SELF')
    e,p=receipt(other,event,**changes)
    p[h.INDIRECT_KEY]=h.indirect_signs(e)
    return e,p


def private_fixture():
    a,e,x,p=prepared();b,=h.particular_affect_bases(a,e,x,'e2')
    parent=admit_fixture(a,e,b,'APPROACH')
    opts=[{'actor':'a','location':'workshop','memory_ref':'m2',
           'memory_event_ref':'e2','memory_experience_ref':'ex-e2','rehearsal_id':'r2',
           'historical_received_cue_refs':['sign-e2'],'affect_ref':None,
           'received_event_memory':{'event_ref':'e2','sign_ref':'sign-e2','source_actor':'b'}},
          {'actor':'a','location':'workshop','memory_ref':'m1',
           'memory_event_ref':'e1','memory_experience_ref':'ex-e1','rehearsal_id':'r1',
           'historical_received_cue_refs':['sign-e1'],'affect_ref':None}]
    rec={'id':stable_id('private_rehearsal',{'actor':'a','event':'e3','option':'r2'}),
         'actor':'a','event_ref':'e3','experience_ref':'ex-e3','clock':4,'location':'workshop',
         'memory_ref':'m2','imagined_content':'Wanting company need not be a demand.',
         'realization_mode':'ACTOR_LIMITED_SELF_LANGUAGE','not_public_speech_or_verified_reason':True,
         'comparison_sources':[{'option':q,'test_source_digest':digest(q)} for q in opts]}
    a['memories']=[{'id':'m2','private_rehearsals':[rec]}, {'id':'m1'}]
    a['evidence_paths'].append({'event':'e3','experience_ref':'ex-e3','own_action':'WAIT',
        'selected_project_refs':[],'private_comparison_analytic_only':['r2','r1'],
        'private_comparison_realization_analytic_only':'ACTOR_LIMITED_SELF_LANGUAGE',
        'private_language_product_analytic_only':{'comparison_ref':rec['id'],'product_digest':digest(rec)},
        'received_cue_refs':[]})
    a['lived_genesis_episodes']=[{'id':stable_id('personally_lived_genesis_episode',
        {'actor':'a','event':'e3','experience':'ex-e3'}),'actor':'a','event_ref':'e3',
        'experience_ref':'ex-e3','clock':4,'location':'workshop','actor_felt_attempt':'WAIT',
        'unfinished_own_activity':False,'selected_project_refs':[]}]
    ex={'actor':'a','ref':'ex-e3','location':'workshop','clock':4,'own_action':'WAIT',
        'status':'PERFORMED','participated':True,'perceived_cues':[]}
    return a,e,parent,rec,ex


def component_source_witness(owner,aid,q,*,product_validator=None):
    if aid!='a' or q.get('actor')!=aid or not any(m['id']==q['memory_ref'] for m in owner['memories']):
        return None
    return {'option':q,'test_source_digest':digest(q)}


class HBIndirect(unittest.TestCase):
    def test_overheard_is_evidence_not_reply(self):
        a,e=make_course();x,p=indirect()
        self.assertEqual(h.received_signs(x),[])
        self.assertTrue(appraise(a,e,x,p))
        b=e['appraisal_history'][0]['particular_address_appraisal_basis']
        self.assertTrue(b['indirect_evidence_not_a_direct_reply'])
        self.assertEqual(b['sign']['evidence_kind'],'IDENTIFIED_NONADDRESSED_LEXICAL_OCCURRENCE')
        self.assertNotIn('spoken_text',b['sign'])
        opts=[option(),option('c'),option(None)]
        h.annotate_options(a,opts)
        self.assertTrue(opts[0]['particular_address_appraisals'][0]['indirect_evidence_not_a_direct_reply'])
        self.assertTrue(all('particular_address_appraisals' not in q for q in opts[1:]))
        for cut in ('record','tags','source','hash','kind','duplicate','mislabeled'):
            c=deepcopy(a);p=c['evidence_paths'][-1]
            if cut=='record':p.pop(h.INDIRECT_KEY)
            if cut=='tags':p['lived_affect_signs_analytic_only'][0]['tags']=['work']
            if cut=='source':p['lived_affect_signs_analytic_only'][0]['source_actor']='c'
            if cut=='hash':p[h.INDIRECT_KEY][0]['utterance_text_hash']='changed'
            if cut=='kind':p[h.INDIRECT_KEY][0]['evidence_kind']='unknown'
            if cut=='duplicate':p[h.SIGN_KEY]=deepcopy(p[h.INDIRECT_KEY])
            if cut=='mislabeled':p[h.SIGN_KEY]=p.pop(h.INDIRECT_KEY)
            self.assertIsNone(h.latest_appraisal(c,c['expectations'][0]),cut)
        for changes in ({'source_actor':None},{'source_actor':'a'},{'utterance_text_hash':'bad'},
                        {'kind':'heard_voice'},{'kind':'coactor_present'},{'lexical_acquisition_route':'OWN_ADDRESSED_SPEECH'}):
            y,_=indirect(**changes);self.assertEqual(h.indirect_signs(y),[])
        a,e=make_course();x,p=indirect(other='c',words='B has time now.')
        self.assertFalse(appraise(a,e,x,p))  # not an independently qualified report about B

    def test_indirect_receipt_retention_only_for_existing_relevant_course(self):
        a,e=make_course();x,p=indirect()
        self.assertEqual(h.retained_indirect_signs(a,x),h.indirect_signs(x))
        # No arbitrary chronological cutoff; unrelated recent life is not
        # evidence that this earlier particular anticipation ceased to exist.
        a['expectations'] += [{'id':str(i),'actor':'a','project_id':'other'} for i in range(300)]
        self.assertEqual(h.retained_indirect_signs(a,x),h.indirect_signs(x))
        y,_=indirect(other='c');self.assertEqual(h.retained_indirect_signs(a,y),[])
        y,_=indirect(kind='performed_work',tags=['work'],modality='visual')
        self.assertEqual(h.retained_indirect_signs(a,y),[])
        self.assertEqual(h.retained_indirect_signs({'id':'a','expectations':[]},x),[])
        self.assertEqual(h.retained_indirect_signs(a,{**x,'actor':'c'}),[])
        y,_=receipt();self.assertEqual(h.retained_indirect_signs(a,y),[])

    def test_visible_act_and_mixed_affective_afterlife(self):
        a,e=make_course();a['projects']=[{'id':'talk','status':'active'}]
        e['anticipated_difference']['sign_tags'].append('work')
        a['evidence_paths'][0]['anticipated_difference_analytic_only']=deepcopy(e['anticipated_difference'])
        x,p=indirect(kind='performed_work',tags=['work'],modality='visual')
        self.assertTrue(appraise(a,e,x,p,'MEANING_UNRESOLVED'))
        self.assertEqual(e['appraisal_history'][0]['particular_address_appraisal_basis']['sign']['evidence_kind'],
                         'PERSONALLY_RECEIVED_VISIBLE_ACTIVITY_SIGN')
        x,p=receipt(event='e2');x['location']='home';p['particular_address_receipt_location_analytic_only']='home'
        a['evidence_paths'].append(p)
        b,=h.particular_affect_bases(a,e,x,'e2')
        self.assertTrue(b['particular_address_appraisal_basis']['indirect_evidence_not_a_direct_reply'])
        self.assertNotIn('indirect_evidence_not_a_direct_reply',b['particular_address_current_basis'])
        f=admit_fixture(a,e,b,'APPROACH');self.assertTrue(h.particular_affect_stands(a,e,f))
        y,_=indirect(kind='performed_work',tags=['work'],modality='auditory')
        self.assertEqual(h.indirect_signs(y),[])


class HBPrivate(unittest.TestCase):
    def setUp(self):
        p=patch('um_sorok_organism.reflective_regulation._comparison_source_witness',side_effect=component_source_witness)
        p.start();self.addCleanup(p.stop)

    def test_private_actual_comparison_optional_contradiction_no_site_transfer(self):
        a,e,parent,rec,ex=private_fixture();before=deepcopy(a)
        b,=h.particular_private_affect_offers(a,ex,'e3')
        self.assertEqual(a,before);self.assertEqual(b['object_affect_ref'],parent['id'])
        self.assertIsNone(b['current_cue_ref']);self.assertEqual(b['location'],'home')
        self.assertEqual(b['particular_private_comparison_basis']['private_location'],'workshop')
        q=option();h.annotate_affects(a,[q],'home')
        self.assertEqual(len(q['particular_address_affective_organizations']),1)
        child=admit_fixture(a,e,b,'WITHHOLD');child['depth']=2
        self.assertTrue(h.particular_affect_stands(a,e,child))
        self.assertEqual(h.particular_private_affect_offers(a,ex,'e3'),[])
        opts=[option(),option('c')]
        h.annotate_affects(a,opts,'home')
        self.assertEqual([f['course_orientation'] for f in opts[0]['particular_address_affective_organizations']],
                         ['APPROACH','WITHHOLD'])
        self.assertNotIn('particular_address_affective_organizations',opts[1])
        h.annotate_affects(a,opts,'workshop')
        self.assertTrue(all('particular_address_affective_organizations' not in q for q in opts))
        for cut in ('parent','parent_meaning','receipt','memory','record','product','interval','source_order','depth'):
            c=deepcopy(a);ec=c['expectations'][0];ch=ec['affective_organizations'][-1]
            if cut=='parent':ec['affective_organizations'].pop(0)
            if cut=='parent_meaning':ec['affective_organizations'][0]['personal_sense']='changed parent'
            if cut=='receipt':c['evidence_paths'][2].pop(h.SIGN_KEY)
            if cut=='memory':c['memories'].pop(1)
            if cut=='record':c['memories'][0]['private_rehearsals'][0]['imagined_content']='changed'
            if cut=='product':c['evidence_paths'][-1].pop('private_language_product_analytic_only')
            if cut=='interval':c['lived_genesis_episodes'][0]['unfinished_own_activity']=True
            if cut=='source_order':c['evidence_paths'][2:]=reversed(c['evidence_paths'][2:])
            if cut=='depth':ch['depth']=3
            self.assertFalse(h.particular_affect_stands(c,ec,ch),cut)
        self.assertTrue(h.particular_affect_stands(a,e,child))

    def test_no_own_interval_no_private_formation(self):
        a,e,parent,rec,ex=private_fixture()
        for change in ({'status':'BLOCKED'},{'actor':'b'},{'participated':False},
                       {'own_action':'REST'},{'clock':5},{'location':'home'}):
            self.assertEqual(h.particular_private_affect_offers(a,{**ex,**change},'e3'),[])
        a['memories'][0]['private_rehearsals']=[]
        self.assertEqual(h.particular_private_affect_offers(a,ex,'e3'),[])


if __name__=='__main__':unittest.main()
