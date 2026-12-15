import unittest
from copy import deepcopy
from um_sorok_organism.recurrence_context import recurrent_context, recurrence_across_perceived_company


def row(i, config='x', *, actor='a', location='home', operation='REST', company=(), both=True):
    sources = [{'family':'PRESSURE','receipt_ref':f'p{i}','receipt_digest':f'pd{i}',
                'configuration':[config]}]
    if both:
        sources.append({'family':'COACTIVATION','receipt_ref':f'c{i}','receipt_digest':f'cd{i}',
                        'configuration':['same-pair']})
    return {'actor':actor,'event_ref':f'e{i}','experience_ref':f'x{i}','episode_ref':f'ep{i}',
            'episode_digest':f'ed{i}','clock':i,'location':location,'operation':operation,
            'perceived_company':list(company),'sources':sources}


class RecurrenceContextCourt(unittest.TestCase):
    def test_prior_recurrence_and_current_perturbation(self):
        rows=[row(1),row(5),row(10),row(11,'y'),row(12,'y')]
        before=deepcopy(rows)
        r,=recurrent_context(rows,'a','e12',12)
        self.assertFalse(r['current_matches'])
        self.assertEqual(r['sampled_prior_support_count'],3)
        self.assertEqual([q['clock'] for q in r['prior_support']],[1,5,10])
        self.assertEqual([q['clock'] for q in r['prior_qualified_contrasts']],[11])
        self.assertEqual(rows,before)
        self.assertEqual(recurrent_context(list(reversed(rows)),'a','e12',12),[r])
        rows[-1]=row(12)
        self.assertTrue(recurrent_context(rows,'a','e12',12)[0]['current_matches'])

    def test_no_clock_or_duplicate_reinforcement(self):
        self.assertEqual(recurrent_context([row(1),row(2),row(3),row(1000)],'a','e1000',1000),[])
        base=[row(1),row(5),row(10),row(12)]
        for extra in (row(1),{**row(4),'episode_ref':'ep5'},{**row(4),'clock':5},
                      {**row(4),'event_ref':'e5'},row(12)):
            self.assertEqual(recurrent_context(base+[extra],'a','e12',12),[])
        # Two source families are still only one historical occasion.
        self.assertEqual(recurrent_context([row(1),row(10),row(12)],'a','e12',12),[])

    def test_scope_and_missing_evidence(self):
        base=[row(1),row(5),row(10),row(12)]
        for change in ({'actor':'b'},{'location':'work'},{'operation':'WORK'},{'company':('b',)}, {'both':False}):
            r=base[:];r[1]=row(5,**change)
            self.assertEqual(recurrent_context(r,'a','e12',12),[])
        malformed=deepcopy(base);malformed[1]['sources']=[]
        self.assertEqual(recurrent_context(malformed,'a','e12',12),[])
        self.assertEqual(recurrent_context(base,'a','e12',13),[])
        future=base+[row(100)]
        self.assertEqual(recurrent_context(future,'a','e12',12),recurrent_context(base,'a','e12',12))

    def test_actual_company_variation_is_not_general_social_invariance(self):
        rows=[row(1,company=('b',)),row(4,company=('b','c')),
              row(10,company=('b',)),row(12,company=('b','c')),
              row(15,'different',company=('b','c')),row(20,company=('b',))]
        before=deepcopy(rows)
        r,=recurrence_across_perceived_company(rows,'a','e20',20)
        self.assertEqual(r['company_variation']['company_fields'],[['b'],['b','c']])
        self.assertEqual(r['company_variation']['sampled_matching_counts'],[2,2])
        self.assertEqual([q['clock'] for q in r['prior_support']],[1,4,10,12])
        self.assertEqual([q['clock'] for q in r['prior_qualified_contrasts']],[15])
        self.assertEqual(rows,before)
        self.assertEqual(recurrence_across_perceived_company(list(reversed(rows)),'a','e20',20),[r])
        for j in (0,1,2,3):
            self.assertEqual(recurrence_across_perceived_company(rows[:j]+rows[j+1:],'a','e20',20),[])
        for change in ({'location':'work'},{'operation':'WORK'},{'company':('b',)},{'both':False}):
            bad=rows[:];bad[1]=row(4,**change)
            self.assertEqual(recurrence_across_perceived_company(bad,'a','e20',20),[])
        self.assertEqual(recurrence_across_perceived_company(rows+[row(4,company=('b','c'))],'a','e20',20),[])
        self.assertEqual(recurrence_across_perceived_company(rows[:-1]+[row(20,'different',company=('b',))],'a','e20',20),[])

    def test_company_variation_preserves_incomparable_receipt_coverage(self):
        rows=[row(1,company=('b',)),row(4,company=('b','c')),
              row(10,company=('b',)),row(12,company=('b','c')),
              row(15,'different',company=('b','c'),both=False),row(20,company=('b',))]
        r,=recurrence_across_perceived_company(rows,'a','e20',20)
        self.assertEqual(r['prior_qualified_contrasts'],[])
        self.assertEqual([q['clock'] for q in r['prior_incomparable_observations']],[15])

    def test_bounded_support_and_multiple_hypotheses(self):
        rows=[row(i,'x' if i%2 else 'y') for i in range(1,40)]+[row(40,'z')]
        out=recurrent_context(rows,'a','e40',40)
        self.assertEqual(len(out),2)
        for r in out:
            self.assertEqual(len(r['prior_support']),4)
            self.assertEqual(len(r['prior_qualified_contrasts']),2)
            self.assertFalse(r['current_matches'])
            self.assertEqual(len({q['event_ref'] for q in r['prior_support']}),4)


if __name__=='__main__':unittest.main()
