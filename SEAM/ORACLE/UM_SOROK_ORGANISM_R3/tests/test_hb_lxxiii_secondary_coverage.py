"""R84 secondary-context discriminator with controlled qualified receipts."""
import unittest
import test_hb_lxx_ingredient_coverage as baseline
use=baseline.use


class SecondaryCoverage(baseline.IngredientCoverage):
    def test_r84_secondary_unknown_does_not_occupy_known_contrast(self):
        q=self.read([use('base','shared rest'),use('unknown threat',other='c'),
                     use('known threat','apprehension','c'),use('expression','different expression')])
        self.assertEqual(set(q),{'base','known threat','expression'})

    def test_unknown_only_secondary_retained_and_no_backfill(self):
        q=self.read([use('base','shared rest'),use('unknown threat',other='c'),
                     use('expression','different expression')])
        self.assertEqual(set(q),{'base','unknown threat','expression'})
        self.assertEqual(q['unknown threat']['historical_ingredient']['semantic_substance_at_exercise_status'],
                         'UNRECORDED_LEGACY_USE')
        self.assertNotIn('semantic_substance_at_exercise',q['unknown threat']['historical_ingredient'])

    def test_two_known_meanings_in_secondary_context_remain_distinct(self):
        q=self.read([use('base','shared rest'),use('unknown threat',other='c'),
                     use('known threat','apprehension','c'),use('known resistance','resistance','c')])
        self.assertEqual(set(q),{'base','known threat','known resistance'})

    def test_secondary_unknown_when_spare_capacity(self):
        q=self.read([use('base','shared rest'),use('unknown threat',other='c'),
                     use('known threat','apprehension','c')])
        self.assertEqual(set(q),{'base','unknown threat','known threat'})
        self.assertNotIn('semantic_substance_at_exercise',q['unknown threat']['historical_ingredient'])


if __name__=='__main__':unittest.main()
