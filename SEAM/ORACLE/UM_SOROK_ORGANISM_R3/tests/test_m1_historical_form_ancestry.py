"""Direct historical ancestry depth and shared-source read economy.

These are controlled graph courts, not claims of 420 actually lived episodes.
The separately joined M1 histories exercise native formation and reentry.
"""
from copy import deepcopy
import sys
import unittest
from unittest.mock import patch

from um_sorok_organism import historical_formation as h
from um_sorok_organism.types import adult


def graph(n=420):
    a=adult('a','A')
    for i in range(n):
        fid='f'+str(i)
        refs=[] if i==0 else ['f'+str(i-1)]
        if i>=2:refs.append('f'+str(i-2))
        a['forms'][fid]={'id':fid,'actor':'a','kind':'PRACTICE','content':'source',
            'origin':[],'historical_formation':{'source_form_refs':refs}}
    return a


class HistoricalFormAncestry(unittest.TestCase):
    def test_native_direct_ancestry_depth_and_counterfactual_severance(self):
        a=graph();tip=a['forms']['f419'];saved=deepcopy(a)
        previous=sys.getrecursionlimit()
        try:
            sys.setrecursionlimit(300)
            self.assertTrue(h.historical_form_standing(a,tip))
            cut=deepcopy(a);cut['forms'].pop('f210')
            self.assertFalse(h.historical_form_standing(cut,tip))
            cycle=deepcopy(a);cycle['forms']['f0']['historical_formation']['source_form_refs']=['f419']
            self.assertFalse(h.historical_form_standing(cycle,tip))
            self.assertFalse(h.historical_form_standing(a,tip,seen=frozenset({'f210'})))
            self.assertEqual(a,saved)
        finally:sys.setrecursionlimit(previous)

    def test_read_once_and_copied_root_not_authorized_by_identity(self):
        a=graph(64);counts={}
        def local(owner,f):
            self.assertIs(owner,a)
            counts[f['id']]=counts.get(f['id'],0)+1
            return f.get('actor')=='a'
        with patch.object(h,'_local_historical_form_standing',local):
            reader=h.historical_form_standing_reader(a)
            self.assertTrue(reader(a['forms']['f63']))
            self.assertTrue(all(reader(f) for f in a['forms'].values()))
            self.assertEqual(counts,{k:1 for k in a['forms']})
            forged=deepcopy(a['forms']['f63']);forged['actor']='b'
            self.assertFalse(reader(forged))
            self.assertEqual(counts['f63'],2)
        # New snapshot never borrows the old call-local completed set.
        cut=deepcopy(a);cut['forms'].pop('f4')
        self.assertFalse(h.historical_form_standing_reader(cut)(cut['forms']['f63']))

    def test_duplicate_missing_and_aliased_source_ref_refuse(self):
        for refs,alias in [(['f0','f0'],False),(['absent'],False),(['f0'],True)]:
            with self.subTest(refs=refs,alias=alias):
                a=graph(2);a['forms']['f1']['historical_formation']['source_form_refs']=refs
                if alias:a['forms']['f0']['id']='other'
                self.assertFalse(h.historical_form_standing(a,a['forms']['f1']))
