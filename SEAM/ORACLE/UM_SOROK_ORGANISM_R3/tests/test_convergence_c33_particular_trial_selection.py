"""H45: exact trial identities must survive an offline selector.

This isolated consumer court uses distinct producer-shaped alternatives, not
an assertion that a native current world has issued two simultaneous offers.
"""
import itertools,unittest
from um_sorok_organism.prospective_horizon import select_bounded_exploratory_trial
from um_sorok_organism.types import copy

def trial(ref,operation='SIGNAL',*,end='end',offer=None,contrast=False):
    row={'trial_id':ref,'possible_end_ref':end,'operation':operation}
    if offer is not None:
        row.update(selected_offer_option_ref='option:'+offer,
                   selected_human_food_offer_ref=offer,offered_by_ref='visitor')
    if contrast:row['recognized_open_means_contrast']=True
    return row

def option(*rows,**kw):
    return {'action':rows[0]['operation'],'possible_end_trials':list(rows),**kw}

class ParticularTrialSelection(unittest.TestCase):
    def test_nonfungible_material_alternatives_and_permutations(self):
        generic=trial('generic');a=trial('actual-a',offer='a');b=trial('actual-b',offer='b')
        for rows in ((generic,a,b),(a,b),(generic,a)):
            for order in itertools.permutations(rows):
                self.assertIsNone(select_bounded_exploratory_trial([option(*order)]))
        for row in (generic,a,b):
            self.assertEqual(select_bounded_exploratory_trial([option(row)])['possible_end_trial_id'],row['trial_id'])
        self.assertIsNone(select_bounded_exploratory_trial([option(a,copy(a))]))
        self.assertIsNone(select_bounded_exploratory_trial([option(a,{**b,'trial_id':a['trial_id']})]))
        self.assertIsNone(select_bounded_exploratory_trial([option({**a,'trial_id':None})]))

    def test_unique_contrast_preserved_without_arbitrary_particular_choice(self):
        familiar=trial('familiar','REST');new=trial('new','SIGNAL',contrast=True)
        for order in itertools.permutations([option(familiar),option(new)]):
            self.assertEqual(select_bounded_exploratory_trial(list(order))['possible_end_trial_id'],'new')
        offered=trial('new-offer','SIGNAL',offer='a',contrast=True)
        self.assertIsNone(select_bounded_exploratory_trial([option(familiar),option(new,offered)]))
        self.assertIsNone(select_bounded_exploratory_trial([option(familiar),option(new,trial('unresolved-other','SIGNAL',offer='b'))]))
        self.assertIsNone(select_bounded_exploratory_trial([option(new),option(trial('different','REST',end='other'))]))
        self.assertIsNone(select_bounded_exploratory_trial([option(new,psychodynamic_status='UNRESOLVED_CONTRADICTION')]))
        self.assertIsNone(select_bounded_exploratory_trial([option(new,preproject_recruitment={'status':'ACQUIRED_NONPROJECT_WITHHOLD'})]))
        self.assertIsNone(select_bounded_exploratory_trial([option(new,project_courses=[{'project_id':'p'}])]))
