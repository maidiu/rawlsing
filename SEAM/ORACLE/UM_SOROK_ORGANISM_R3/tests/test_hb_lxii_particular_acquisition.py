"""Bounded retrieval court, controlling exact downstream source predicates."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import particular_expectation as h, expectation_afterlife as ea


def exp(i,other='b',tag='speech',valid=True):
    return {'id':str(i),'actor':'a','project_id':'talk','origin_event':'origin-'+str(i),'state':'STILL_PENDING',
            'anticipated_difference':{'sign_tags':[tag]},h.KEY:{'actor':'a','project_ref':'talk','recipient_ref':other},
            'valid':valid,'affective_organizations':[{'id':'aff-'+str(i),'depth':1,'origin_event_ref':'aff-event-'+str(i),
                'basis':{'current_experience_ref':'exp-'+str(i),'current_cue_ref':'sign-'+str(i)}}]}


class HBAcquisitionRetention(unittest.TestCase):
    def setUp(self):
        self.calls=[]
        def evidence(x):return [{'source_actor':c['source_actor'],'tags':c['tags']} for c in x.get('perceived_cues',[]) if c.get('qualified')]
        def current(a,e,x,event,sign):
            self.calls.append(e['id']);return {'exact_sign':sign} if e['valid'] else None
        def private(a,e,f,r):
            self.calls.append(f['id']);return {'parent':f['id']} if e['valid'] else None
        for k,fn in (('evidence_signs',evidence),('current_basis',current),('_private_affect_basis',private)):
            p=patch.object(h,k,side_effect=fn);p.start();self.addCleanup(p.stop)

    def test_old_direct_or_indirect_source_precedes_global_cut(self):
        a={'id':'a','expectations':[exp('old')]+[exp(i,other='c') for i in range(2000)]}
        x={'actor':'a','perceived_cues':[{'id':'new','source_actor':'b','tags':['speech'],'qualified':True}]}
        before=deepcopy(a);self.assertEqual(h.receipt_relevant_expectations(a,x),[a['expectations'][0]])
        rows=ea.source_qualified_appraisal_candidates(a,x,'now')
        self.assertEqual([q['expectation_ref'] for q in rows],['old']);self.assertEqual(self.calls,['old'])
        self.assertEqual(a,before)
        self.calls.clear();x['perceived_cues'][0]['qualified']=False
        self.assertEqual(ea.source_qualified_appraisal_candidates(a,x,'now'),[]);self.assertEqual(self.calls,[])

    def test_qualified_reserve_and_unused_budget(self):
        a={'id':'a','expectations':[exp('old'),exp('invalid',valid=False)]+[{k:v for k,v in exp('g'+str(i)).items() if k!=h.KEY} for i in range(20)]}
        x={'actor':'a','perceived_cues':[{'id':'new','source_actor':'b','tags':['speech'],'qualified':True}]}
        rows=ea.source_qualified_appraisal_candidates(a,x,'now')
        self.assertEqual(len(rows),8);self.assertIn('old',[q['expectation_ref'] for q in rows])
        self.assertNotIn('invalid',[q['expectation_ref'] for q in rows]);self.assertEqual(self.calls,['invalid','old'])
        x['perceived_cues'][0]['qualified']=False;rows=ea.source_qualified_appraisal_candidates(a,x,'now')
        self.assertEqual([q['expectation_ref'] for q in rows],['g'+str(i) for i in range(8)])
        a['expectations']=[exp(i) for i in range(20)];x['perceived_cues'][0]['qualified']=True
        self.assertEqual([q['expectation_ref'] for q in ea.source_qualified_appraisal_candidates(a,x,'now')],[str(i) for i in range(19,11,-1)])

    def test_private_exact_selected_old_source_not_same_other_or_tag(self):
        a={'id':'a','projects':[{'id':'talk','status':'active'}],'expectations':[exp('old')]+[exp(i) for i in range(2000)]}
        rec={'event_ref':'now','experience_ref':'ex-now','location':'shop','clock':7,'comparison_sources':[{'option':{
            'memory_event_ref':'aff-event-old','memory_experience_ref':'exp-old','received_event_memory':{'source_actor':'b','event_ref':'aff-event-old','sign_ref':'sign-old'}}}]}
        a['memories']=[{'private_rehearsals':[rec]}]
        x={'actor':'a','own_action':'WAIT','status':'PERFORMED','participated':True,'ref':'ex-now','location':'shop','clock':7}
        before=deepcopy(a);self.assertEqual(h.particular_private_affect_offers(a,x,'now'),[{'parent':'aff-old'}]);self.assertEqual(self.calls,['aff-old']);self.assertEqual(a,before)
        self.calls.clear();rec['comparison_sources'][0]['option']['received_event_memory']['source_actor']='c'
        self.assertEqual(h.particular_private_affect_offers(a,x,'now'),[]);self.assertEqual(self.calls,[])
        rec['comparison_sources'][0]['option']['received_event_memory']['source_actor']='b';a['projects'][0]['status']='ended'
        self.assertEqual(h.particular_private_affect_offers(a,x,'now'),[])


if __name__=='__main__':unittest.main()
