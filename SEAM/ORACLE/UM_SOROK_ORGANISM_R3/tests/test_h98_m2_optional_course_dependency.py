"""Legacy inspection and care histories do not require the detached M1 consumer."""
import builtins
import unittest
from unittest.mock import patch
import test_reproduced_food_power_r18 as r18
import test_h71_m2_care_time_statement as h71


class OptionalCourseDependency(unittest.TestCase):
    def test_incumbent_notice_and_care_history_without_prospective_imports(self):
        original=builtins.__import__
        def incumbent_import(name,*args,**kwargs):
            if name.rsplit('.',1)[-1] in ('prospective_course_statement','release_course_election','prospective_course_selection'):
                raise ModuleNotFoundError('DETACHED_PROSPECTIVE_CONSUMER_UNAVAILABLE')
            return original(name,*args,**kwargs)
        with patch('builtins.__import__',side_effect=incumbent_import):
            for cls,method in [(r18.R18JoinedRuntime,'test_live_concession_enactment_requires_actual_inspection_and_payment'),
                               (h71.CareTimeStatement,'test_release_history_and_private_inquiry')]:
                result=unittest.TestResult();cls(method).run(result)
                self.assertEqual(result.testsRun,1)
                self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
