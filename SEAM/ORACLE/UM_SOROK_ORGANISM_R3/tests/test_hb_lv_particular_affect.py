"""HB LV first-order particular affect court with constructed receipts."""
import unittest
from copy import deepcopy
from test_hb_liv_particular_expectation import make_course,receipt,appraise,option
from um_sorok_organism import particular_expectation as h
from um_sorok_organism.types import stable_id


def prepared():
    a,e=make_course();a['projects']=[{'id':'talk','status':'active'}]
    x,p=receipt();appraise(a,e,x,p)
    x,p=receipt(event='e2',words='I have a few minutes.');x['location']='home'
    p['particular_address_receipt_location_analytic_only']='home';a['evidence_paths'].append(p)
    return a,e,x,p


def admit_fixture(a,e,b,orientation='NO_DIRECT_TENDENCY'):
    aff={'id':stable_id('activity_affect',{'actor':a['id'],'basis':b}),'actor':a['id'],
         'expectation_ref':e['id'],'project_ref':e['project_id'],'origin_event_ref':b['current_event_ref'],
         'basis':deepcopy(b),'depth':1,'affect_name':'qualified hesitation',
         'personal_sense':'The remembered refusal and the later address have a different significance now.',
         'course_orientation':orientation}
    e.setdefault('affective_organizations',[]).append(aff)
    return aff


class HBParticularAffect(unittest.TestCase):
    def test_optional_distinct_encounter_and_orientations(self):
        a,e,x,p=prepared();before=deepcopy(a)
        b,=h.particular_affect_bases(a,e,x,p['event']);self.assertEqual(a,before)
        self.assertEqual(b['actor_appraisal'],'ACTOR_INTERPRETS_DISAPPOINTED')
        self.assertEqual(b['current_cue_ref'],'sign-e2');self.assertEqual(b['appraisal_cue_ref'],'sign-e1')
        q=option();h.annotate_affects(a,[q],'home');self.assertNotIn('particular_address_affective_organizations',q)
        for direction in ('APPROACH','WITHHOLD','NO_DIRECT_TENDENCY'):
            c=deepcopy(a);ec=c['expectations'][0];aff=admit_fixture(c,ec,b,direction)
            self.assertTrue(h.particular_affect_stands(c,ec,aff));self.assertEqual(h.particular_affect_bases(c,ec,x,p['event']),[])
            opts=[option(),option('c'),option(None),option(op='WORK'),option(pid='else')]
            h.annotate_affects(c,opts,'home');self.assertEqual(opts[0]['particular_address_affective_organizations'][0]['course_orientation'],direction)
            self.assertTrue(all('particular_address_affective_organizations' not in q for q in opts[1:]))
            self.assertTrue(all(q['score']==.4 for q in opts))
            h.annotate_affects(c,opts,'workshop');self.assertTrue(all('particular_address_affective_organizations' not in q for q in opts))

    def test_source_and_context_refusals(self):
        a,e,x,p=prepared()
        for cut in ('origin','prior','current','location','clock_order','inactive','wrong_actor','wrong_sign','latest_pending'):
            c=deepcopy(a);ec=c['expectations'][0];xc=deepcopy(x)
            if cut=='origin':c['evidence_paths'][0].pop(h.PATH_KEY)
            if cut=='prior':c['evidence_paths'][1].pop(h.SIGN_KEY)
            if cut=='current':c['evidence_paths'][2].pop(h.SIGN_KEY)
            if cut=='location':xc['location']='else'
            if cut=='clock_order':c['evidence_paths'][1:]=reversed(c['evidence_paths'][1:])
            if cut=='inactive':c['projects'][0]['status']='dormant'
            if cut=='wrong_actor':xc['actor']='c'
            if cut=='wrong_sign':xc['perceived_cues'][0]['source_actor']='c'
            if cut=='latest_pending':ec['state']='STILL_PENDING'
            self.assertEqual(h.particular_affect_bases(c,ec,xc,p['event']),[],cut)
        self.assertEqual(h.particular_affect_bases(a,e,x,'e1'),[])
        self.assertEqual(len(h.particular_affect_bases(a,e,x,'e2')),1)

    def test_cold_affect_standing_not_erased_by_later_appraisal(self):
        a,e,x,p=prepared();b,=h.particular_affect_bases(a,e,x,p['event'])
        aff=admit_fixture(a,e,b,'WITHHOLD')
        x,p=receipt(event='e3',words='I am glad to see you.');self.assertTrue(appraise(a,e,x,p,'ACTOR_INTERPRETS_SUPPORTED'))
        self.assertTrue(h.particular_affect_stands(a,e,aff))
        q=option();h.annotate_options(a,[q]);h.annotate_affects(a,[q],'home')
        self.assertEqual(q['particular_address_appraisals'][0]['state'],'ACTOR_INTERPRETS_SUPPORTED')
        self.assertEqual(q['particular_address_affective_organizations'][0]['course_orientation'],'WITHHOLD')
        for cut in ('origin','prior','current','current_place','identity','forged_depth','forged_context','forged_sign','prior_appraisal'):
            c=deepcopy(a);ec=c['expectations'][0];ac=ec['affective_organizations'][0]
            if cut=='origin':c['evidence_paths'][0].pop(h.PATH_KEY)
            if cut=='prior':c['evidence_paths'][1].pop(h.SIGN_KEY)
            if cut=='current':c['evidence_paths'][2].pop(h.SIGN_KEY)
            if cut=='current_place':c['evidence_paths'][2]['particular_address_receipt_location_analytic_only']='else'
            if cut=='identity':ac['id']='forged'
            if cut=='forged_depth':ac['depth']=2
            if cut=='forged_context':ac['basis'][h.KEY]['recipient_ref']='c'
            if cut=='forged_sign':ac['basis']['particular_address_current_basis']['sign']['ref']='forged'
            if cut=='prior_appraisal':ec['appraisal_history'].pop(0)
            self.assertFalse(h.particular_affect_stands(c,ec,ac),cut)
            q=option();h.annotate_affects(c,[q],'home');self.assertNotIn('particular_address_affective_organizations',q)
        self.assertTrue(h.particular_affect_stands(a,e,aff))


if __name__=='__main__':unittest.main()
