import unittest
from um_sorok_organism.comparison_reserve import complete_distinct_roster


def q(i, event, valid=True, **fields):
    return {'id':i,'memory_event_ref':event,'valid':valid,**fields}


class ComparisonReserveCourt(unittest.TestCase):
    def test_incumbent_typed_family_untouched(self):
        rows=[q(i,'recent') for i in range(12)]+[q(20,'old',operative_self_object={'ref':'self'})]
        def unused():
            raise AssertionError('unnecessary tail read')
            yield
        self.assertIs(complete_distinct_roster(rows,unused(),lambda r:r['valid']),rows)

    def test_rescue_without_expanding_full_roster(self):
        for n in (12,20,52):
            rows=[q(i,'recent') for i in range(n)]
            older=q(100,'old')
            result=complete_distinct_roster(rows,iter([q(90,'old',False),older]),lambda r:r['valid'])
            self.assertEqual(result,rows[:-1]+[older])
            self.assertEqual(len(rows),n)

    def test_empty_and_bounded_null(self):
        a,b=q(1,'one'),q(2,'two')
        self.assertEqual(complete_distinct_roster([],iter([a,b]),lambda r:r['valid']),[a,b])
        self.assertEqual(complete_distinct_roster([],iter([a,a]),lambda r:r['valid']),[])
        rows=[a]
        tail=[q(i,'two',False) for i in range(64)]+[b]
        self.assertEqual(complete_distinct_roster(rows,iter(tail),lambda r:r['valid']),[])
        self.assertEqual(complete_distinct_roster(rows,iter(tail[1:]),lambda r:r['valid']),[a,b])


if __name__=='__main__':unittest.main()
