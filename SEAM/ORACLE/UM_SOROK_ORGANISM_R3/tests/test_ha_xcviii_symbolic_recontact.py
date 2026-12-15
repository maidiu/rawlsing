"""Recontact allocation, controlled exact standing; not a native history."""
from copy import deepcopy
import unittest
from um_sorok_organism.slow_recurrence import _bounded_symbolic_targets,symbolic_recontact_reserve

FURTHER='ACTUALLY_FORMED_SYMBOLIC_PARTICIPATION'


def row(ref,clock,further=False):
    return {'form_ref':ref,'origin_clock':clock,**({'source_kind':FURTHER} if further else {})}


def connection(ref,targets,clock=11,**basis):
    return {'id':ref,'actor':'a','historical_formation':{'source_form_refs':targets,
                'symbolic_recognition_basis':{'location':'home','words_digest':'exact','clock':clock,**basis}}}


class SymbolicRecontact(unittest.TestCase):
    def setUp(self):
        self.rows=[row('fnew',10,True),row('r1',9),row('r2',8),row('r3',7),row('rold',3),row('fold',2,True)]
        self.roster=_bounded_symbolic_targets(self.rows,4,None)

    def reserve(self,forms,**kw):
        return symbolic_recontact_reserve({'id':'a','forms':forms},self.rows,self.roster,'home',20,'exact',lambda f:f.get('standing',True),**kw)

    def test_exact_old_connection_displaces_same_family(self):
        self.assertEqual([q['form_ref'] for q in self.roster],['fnew','r1','r2','r3'])
        for target,expected in [('fold',['r1','r2','r3','fold']),('rold',['fnew','r1','r2','rold'])]:
            f=connection('m',[target]);before=deepcopy(f);rows=deepcopy(self.rows)
            self.assertEqual([q['form_ref'] for q in self.reserve({'m':f})],expected)
            self.assertEqual(f,before);self.assertEqual(self.rows,rows)
        self.assertEqual([q['form_ref'] for q in self.reserve({'m':connection('m',['fold']), 'n':connection('n',['rold'],clock=12)})],['fnew','r1','r2','rold'])

    def test_unqualified_and_absent_history_retains_original(self):
        f=connection('m',['fold'])
        for forms in [{},{'m':connection('m',['missing'])},{'m':connection('m',['fnew'])},
                      {'m':connection('m',['fold'],location='away')},{'m':connection('m',['fold'],words_digest='different')},
                      {'m':connection('m',['fold'],clock=20)},{'m':{**f,'standing':False}},
                      {'m':{**f,'actor':'other'}},{'m':{**f,'id':'other'}},{'m':{**f,'lifecycle':'ENDED'}}]:
            self.assertEqual(self.reserve(forms),self.roster)
        self.assertIs(self.reserve({'m':f},limit=1),self.roster)
        # Historical standing's selected-only reader remains distinct.
        self.assertEqual(_bounded_symbolic_targets([self.rows[-1]],4,{'fold'}),[self.rows[-1]])


if __name__=='__main__':unittest.main()
