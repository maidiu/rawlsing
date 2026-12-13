"""MINE-B R75 repair: actual candidate readers, controlled source predicates."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import particular_expectation as h


def exp(i,project='talk',other='b',state='ACTOR_INTERPRETS_SUPPORTED',site='home',valid=True):
    return {'id':str(i),h.KEY:{'project_ref':project,'recipient_ref':other},'state':state,'valid':valid,
            'affective_organizations':[{'id':'aff-'+str(i),'valid':valid,'basis':{'location':site}}]}


def option(project='talk',other='b',op='SPEAK',bound=True):
    return {'project_id':project,'score':.4,'world_request':{'operation':op,'addressed_party_ref':other,'material_object_ref':None},
            'binding_status':'EXACT_CURRENT_VOLUNTARY_SPEECH_ADDRESS' if bound else 'UNBOUND_PARTY_NOT_PRESENT'}


class HBParticularRetention(unittest.TestCase):
    def setUp(self):
        self.apps=[];self.affs=[]
        def appraisal(a,e):
            self.apps.append(e['id'])
            if not e['valid']:return None
            return {'event':'event-'+e['id'],'perceived_cue_ref':'sign-'+e['id'],'particular_address_appraisal_basis':{}}
        def affect(a,e,f):
            self.affs.append(e['id']);return f['valid']
        for key,fn in (('latest_appraisal',appraisal),('particular_affect_stands',affect)):
            p=patch.object(h,key,side_effect=fn);p.start();self.addCleanup(p.stop)

    def test_unrelated_accumulation_does_not_erase_or_qualify(self):
        for n in (0,255,256,300,2000):
            a={'expectations':[exp('old')]+[exp(i,'unrelated',str(i),'STILL_PENDING') for i in range(n)]}
            before=deepcopy(a);q=option();self.apps.clear();self.affs.clear()
            h.annotate_options(a,[q]);h.annotate_affects(a,[q],'home')
            self.assertEqual([v['expectation_ref'] for v in q['particular_address_appraisals']],['old'])
            self.assertEqual([v['id'] for v in q['particular_address_affective_organizations']],['aff-old'])
            self.assertEqual((self.apps,self.affs),(['old'],['old']));self.assertEqual(a,before)
            self.assertEqual(q['score'],.4)

    def test_per_course_budget_and_source_filter_before_cap(self):
        a={'expectations':[exp(i) for i in range(20)]+[exp('c-old',other='c')]+[exp('bad',valid=False),exp('wrong-site',site='shop')]}
        qs=[option(),option(other='c'),option(other='d'),option(project='else'),option(bound=False)]
        h.annotate_options(a,qs);h.annotate_affects(a,qs,'home')
        self.assertEqual([v['expectation_ref'] for v in qs[0]['particular_address_appraisals']],list(map(str,range(9,20)))+['wrong-site'])
        self.assertEqual([v['id'] for v in qs[0]['particular_address_affective_organizations']],['aff-'+str(i) for i in range(12,20)])
        self.assertEqual([v['expectation_ref'] for v in qs[1]['particular_address_appraisals']],['c-old'])
        self.assertEqual([v['id'] for v in qs[1]['particular_address_affective_organizations']],['aff-c-old'])
        self.assertTrue(all('particular_address_appraisals' not in q and 'particular_address_affective_organizations' not in q for q in qs[2:]))
        self.assertNotIn('wrong-site',self.affs)
        self.assertNotIn('0',self.apps);self.assertNotIn('0',self.affs)

    def test_stale_annotation_cleared_and_no_offered_course_no_checks(self):
        a={'expectations':[exp('old')]};q=option()
        h.annotate_options(a,[q]);h.annotate_affects(a,[q],'home')
        h.annotate_affects(a,[q],'shop');self.assertNotIn('particular_address_affective_organizations',q)
        q['binding_status']='UNBOUND_PARTY_NOT_PRESENT';self.apps.clear();self.affs.clear()
        h.annotate_options(a,[q]);h.annotate_affects(a,[q],'home')
        self.assertNotIn('particular_address_appraisals',q);self.assertNotIn('particular_address_affective_organizations',q)
        self.assertEqual((self.apps,self.affs),([],[]))


if __name__=='__main__':unittest.main()
