import unittest
from copy import deepcopy
from um_sorok_organism.recurrence_context import attach_recurrence_context, _key


class RecurrencePacketBudget(unittest.TestCase):
    def test_optional_context_never_blocks_incumbent(self):
        packet={'historical_psychodynamic_context':{'currents':[]},'other':'é'*32}
        original=deepcopy(packet);h=[{'evidence':'actual'}]
        enriched=attach_recurrence_context(packet,h)
        self.assertEqual(packet,original)
        self.assertEqual(enriched['historical_psychodynamic_context']['qualified_local_recurrence_hypotheses'],h)
        size=len(_key(enriched).encode('utf-8'))
        self.assertEqual(attach_recurrence_context(packet,h,raw_cap=size),enriched)
        self.assertIs(attach_recurrence_context(packet,h,raw_cap=size-1),packet)
        self.assertIs(attach_recurrence_context(packet,[]),packet)
        self.assertIs(attach_recurrence_context(enriched,h),enriched)
        self.assertIs(attach_recurrence_context({'other':'x'},h).__class__,dict)


if __name__=='__main__':unittest.main()
