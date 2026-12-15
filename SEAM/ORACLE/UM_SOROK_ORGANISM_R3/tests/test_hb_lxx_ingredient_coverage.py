"""Ingredient roster contrasts with controlled qualified upstream receipts."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf


def use(ref,meaning=None,other='b',site='home'):
    i={'exercise_use_ref':ref,'exercise_received_signs':[{'ref':'sign-'+ref,
        'source_actor':other,'kind':'performed_speak','tags':['speech']}],
        **({'semantic_substance_at_exercise':{'content':meaning}} if meaning is not None else
           {'semantic_substance_at_exercise_status':'UNRECORDED_LEGACY_USE'})}
    return {'id':ref,'episode_ref':'ep-'+ref,'location':site,'operation':'PRACTICE',
            'use_kind':'EXPLICIT_PROJECT_FREE_FORM_EXERCISE','ingredient':i}


class IngredientCoverage(unittest.TestCase):
    def setUp(self):
        for name,fn in (('_receiving_exercise',lambda *a:{'actor_felt_attempt':'REST'}),
                        ('historical_form_standing_reader',lambda a:lambda f:f.get('stands',True)),
                        ('_formation_ingredients',lambda a,f,*args,**kw:f['rows']),
                        ('_exercise_ingredient_offer',lambda a,f,u:deepcopy(u['ingredient']))):
            p=patch.object(hf,name,side_effect=fn);p.start();self.addCleanup(p.stop)

    def read(self,*groups):
        actor={'id':'a','forms':{str(i):{'id':str(i),'content':'present meaning',
               'historical_formation':{'event':'origin'},'rows':rows} for i,rows in enumerate(groups)}}
        x={'actor':'a','status':'PERFORMED','participated':True,'own_practical_selection':True,
           'location':'home','clock':20,'ref':'x'}
        before=deepcopy(actor);offers=hf.possible_exercised_formation_sources(actor,x,'e')
        self.assertEqual(actor,before);self.assertLessEqual(len(offers),8)
        return {q['historical_ingredient']['exercise_use_ref']:q for q in offers}

    def test_r81_known_contrast_not_displaced(self):
        q=self.read([use('base','care'),use('equal','care'),use('unknown'),
                     use('company','care','c'),use('changed','achievement')])
        self.assertEqual(set(q),{'base','company','changed'})

    def test_unknown_first_still_two_known_meanings(self):
        q=self.read([use('unknown'),use('recorded','care'),use('changed','achievement')])
        self.assertEqual(set(q),{'unknown','recorded','changed'})
        self.assertNotIn('semantic_substance_at_exercise',q['unknown']['historical_ingredient'])
        self.assertEqual(q['unknown']['meaning_hypothesis'],'present meaning')

    def test_distinct_context_without_meaning_is_real_contrast(self):
        q=self.read([use('base','care'),use('coverage'),use('other',other='c'),use('changed','achievement')])
        self.assertEqual(set(q),{'base','other','changed'})
        self.assertNotIn('semantic_substance_at_exercise',q['other']['historical_ingredient'])

    def test_legacy_only_and_recorded_equal(self):
        self.assertEqual(set(self.read([use('old'),use('same')])),{'old'})
        self.assertEqual(set(self.read([use('base','care'),use('same','care')])),{'base'})
        self.assertEqual(set(self.read([use('base','care'),use('unknown')])),{'base','unknown'})

    def test_secondary_context_unknown_does_not_displace_known_expression(self):
        for rows in ([use('base','care'),use('threat_unknown',other='c'),
                      use('threat','threat','c'),use('expression','achievement','d')],
                     [use('base','care'),use('threat','threat','c'),
                      use('threat_unknown',other='c'),use('expression','achievement','d')]):
            with self.subTest(rows=[u['id'] for u in rows]):
                q=self.read(rows)
                self.assertEqual(set(q),{'base','threat','expression'})

    def test_secondary_unknown_remains_when_capacity_available(self):
        q=self.read([use('base','care'),use('threat_unknown',other='c'),
                     use('threat','threat','c')])
        self.assertEqual(set(q),{'base','threat','threat_unknown'})
        self.assertNotIn('semantic_substance_at_exercise',q['threat_unknown']['historical_ingredient'])

    def test_global_budget_and_cross_setting(self):
        groups=[[use('base','care'),use('unknown')],
                [use('second','care'),use('different','achievement'),use('other','care','c')],
                [use('cross','care',site='shop')]]
        groups.extend([use('f'+str(i),'care')] for i in range(12))
        q=self.read(*groups);self.assertEqual(len(q),8)
        self.assertTrue({'different','other','cross'}<=q.keys())
        self.assertEqual(q['cross']['source_location'],'shop')
        self.assertNotIn('unknown',q)


if __name__=='__main__':unittest.main()
