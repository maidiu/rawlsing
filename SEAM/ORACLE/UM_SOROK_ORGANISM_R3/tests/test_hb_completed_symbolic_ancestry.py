"""Actual ancestry dispatcher with controlled specialist receipt validators.

No native lifetime or autonomous semantic generation is asserted here.
"""
from collections import Counter
from copy import deepcopy
from unittest.mock import patch
import unittest
from um_sorok_organism import historical_formation as h


def graph(n):
    a={'id':'a','forms':{'p0':{'id':'p0','actor':'a','historical_formation':{'source_form_refs':[]}}}}
    for i in range(1,n+1):
        m,p,old=f'm{i}',f'p{i}',f'p{i-1}'
        a['forms'][m]={'id':m,'actor':'a','historical_formation':{'source_form_refs':[old],
                    'symbolic_recognition_basis':{}}}
        a['forms'][p]={'id':p,'actor':'a','historical_formation':{'source_form_refs':[m,old],
                    'symbolic_participation_basis':{}}}
    return a


def controlled_local(calls):
    def local(owner,node,*,source_stands=None):
        calls[node['id']]+=1
        if node.get('actor')!=owner['id'] or node.get('bad_receipt'):return False
        f=node['historical_formation'];refs=f['source_form_refs']
        if 'symbolic_recognition_basis' in f:
            return source_stands(owner['forms'][refs[0]])
        if 'symbolic_participation_basis' in f:
            return source_stands(owner['forms'][refs[0]]) and source_stands(owner['forms'][refs[1]]) and source_stands(owner['forms'][refs[0]])
        return True
    return local


class CompletedSymbolicAncestry(unittest.TestCase):
    def test_production_dispatcher_depth_and_exact_source_cuts(self):
        a=graph(1500);before=deepcopy(a);calls=Counter()
        with patch.object(h,'_local_historical_form_standing',controlled_local(calls)):
            reader=h.historical_form_standing_reader(a)
            self.assertTrue(reader(a['forms']['p1500']))
            self.assertTrue(all(reader(f) for f in a['forms'].values()))
            self.assertEqual(len(calls),3001)
            self.assertTrue(all(v==1 for v in calls.values()))
        self.assertEqual(a,before)
        for cut in ('missing','duplicate','alias','cycle','foreign','bad','excluded'):
            with self.subTest(cut=cut):
                b=graph(10);seen=frozenset()
                if cut=='missing':b['forms'].pop('p3')
                elif cut=='duplicate':b['forms']['p3']['historical_formation']['source_form_refs']=['m3','m3']
                elif cut=='alias':b['forms']['p3']['id']='alien'
                elif cut=='cycle':b['forms']['p0']['historical_formation']['source_form_refs']=['p10']
                elif cut=='foreign':b['forms']['p3']['actor']='other'
                elif cut=='bad':b['forms']['m3']['bad_receipt']=True
                else:seen=frozenset({'p3'})
                with patch.object(h,'_local_historical_form_standing',controlled_local(Counter())):
                    self.assertFalse(h.historical_form_standing(b,b['forms']['p10'],seen=seen))

    def test_direct_completed_witness_and_copied_root(self):
        a=graph(3);calls=Counter();orig=controlled_local(calls)
        def local(owner,node,*,source_stands=None):
            if node['id']=='p3':
                self.assertTrue(source_stands(owner['forms']['m3']))
                self.assertFalse(source_stands(owner['forms']['p0']))
                self.assertFalse(source_stands(deepcopy(owner['forms']['m3'])))
                self.assertFalse(source_stands(node))
            return orig(owner,node,source_stands=source_stands)
        with patch.object(h,'_local_historical_form_standing',local):
            reader=h.historical_form_standing_reader(a)
            self.assertTrue(reader(a['forms']['p3']))
            bad=deepcopy(a['forms']['p3']);bad['bad_receipt']=True
            self.assertFalse(reader(bad))
        a=graph(3);a['forms']['p3']['bad_receipt']=True
        with patch.object(h,'_local_historical_form_standing',controlled_local(Counter())):
            reader=h.historical_form_standing_reader(a)
            good=deepcopy(a['forms']['p3']);good.pop('bad_receipt')
            self.assertTrue(reader(good));self.assertFalse(reader(a['forms']['p3']))


if __name__=='__main__':unittest.main()
