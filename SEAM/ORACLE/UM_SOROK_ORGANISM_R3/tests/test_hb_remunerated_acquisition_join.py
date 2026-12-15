"""Equal apparent paid work, distinct actual acquisition: controlled owner port."""
from copy import deepcopy
import unittest
from um_sorok_organism.historical_work_care import (
    _remunerated_work_care_world_receipt as join,
    _remunerated_world_basis as wrap,
    _remunerated_local_basis as unwrap,
    _remunerated_receipt_shape as stands,
)


def fixture(v):
    a={'id':'a'};money={'paid':.25,'due':.25,'unpaid':0.};site='home'
    w={'operation':'SING','clock':4,'target':None,'location':site,'own_sign_ref':'song','project_ref':'p',
       'singing_course_context':{'kind':'REMUNERATED_SINGING','regime_ref':'venue'},'received_payment_amounts':{'received_sign_ref':'payment',**money}}
    c={'operation':'CARE','clock':5,'target':'child','location':site,'own_sign_ref':'care','project_ref':'q'}
    b={'id':'local','actor':'a','work':w,'care':c}
    world={'public_history':[{'actor':'a','action':'SING','status':'PERFORMED','clock':4,'target':None,'primary_occurrence_cue_ref':'song','own_contribution_payment_cue_ref':'payment','material_claim_ref':1},
        {'actor':'a','action':'CARE','status':'PERFORMED','clock':5,'target':'child','primary_occurrence_cue_ref':'care'}],
        'material_claims':[{'actual_acquired_contribution_basis':{'regime_ref':'venue','project_ref':'p'}}]}
    source={'worker':'a','clock':4,'site':site,'claim_index':1,'work_sign_ref':'song','payment_sign_ref':'payment','amounts':money,
        **{k:k+'-'+v for k in ('claim_digest','practice_ref','dose_ref','period_ref','allocation_ref','contract_ref')}}
    return world,a,b,source


def read(f):return join(*f[:3],history=lambda *args:f[3])


class AcquisitionJoin(unittest.TestCase):
    def test_equal_payment_distinct_acquisition(self):
        x=fixture('one');y=fixture('two');before=deepcopy(x)
        p=read(x);q=read(y)
        self.assertEqual(x,before);self.assertEqual(p['contribution']['amounts'],q['contribution']['amounts'])
        self.assertNotEqual(p,q);a=wrap(x[2],p);b=wrap(y[2],q)
        self.assertNotEqual(a['id'],b['id']);self.assertEqual(unwrap(a),x[2])
        self.assertTrue(stands(a,x[2]))
        for field in ('objective_remunerated_acquisition','local_source_ref'):
            cut=deepcopy(a);cut.pop(field);self.assertFalse(stands(cut,x[2]))
        cut=deepcopy(a);cut['objective_remunerated_acquisition']['contribution']['practice_ref']='forged'
        self.assertFalse(stands(cut,x[2]))

    def test_source_cuts(self):
        for name in ('duplicate','care','claim','project','regime','payment','received_amount','foreign','source','site','work_sign'):
            f=fixture('one')
            if name=='duplicate':f[0]['public_history'].append(deepcopy(f[0]['public_history'][0]))
            elif name=='care':f[0]['public_history'][1]['target']='other'
            elif name=='claim':f[0]['material_claims']=[]
            elif name=='project':f[0]['material_claims'][0]['actual_acquired_contribution_basis']['project_ref']='other'
            elif name=='regime':f[0]['material_claims'][0]['actual_acquired_contribution_basis']['regime_ref']='other'
            elif name=='payment':f[0]['public_history'][0]['own_contribution_payment_cue_ref']='other'
            elif name=='received_amount':f[2]['work']['received_payment_amounts']['paid']=.1
            elif name=='foreign':f[1]['id']='other'
            elif name=='source':f=(*f[:3],None)
            elif name=='site':f[3]['site']='other'
            elif name=='work_sign':f[3]['work_sign_ref']='other'
            self.assertIsNone(read(f),name)


if __name__=='__main__':unittest.main()
