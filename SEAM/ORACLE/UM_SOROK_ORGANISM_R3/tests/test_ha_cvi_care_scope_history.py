"""Historical care-source scope is not its present recruitment scope."""
from copy import deepcopy
import unittest
from um_sorok_organism.relational_metabolism import (
    _care_scope_at_event as scope_at,
    _care_target_constitution_basis as constitution_at,
)
from um_sorok_organism.types import digest


def fixture():
    paths=[{'event':e,'experience_ref':'x-'+e} for e in ('origin','refunction','revision','relocated','revision2','now')]
    a={'id':'a','evidence_paths':paths}
    f={'id':'f','actor':'a','kind':'PRACTICE','origin':['origin'],'evidence':{'experience_ref':'x-origin'},
       'enables':['FEED'],'content':'a particular acquired feeding practice',
       'scope':{'locations':['home'],'counterpart':'child'}}
    a['forms']={'f':f}
    return a,f


def revise(a,f,event,new):
    """Controlled records in the incumbent actual scope writer's shape."""
    f.setdefault('prior_scopes',[]).append({'scope':deepcopy(f.get('scope',{})),'event':event,
        'scope_present':'scope' in f,'new_scope':deepcopy(new),'experience_ref':'x-'+event})
    f['scope']=deepcopy(new)
    f.setdefault('changes',[]).append({'actor':a['id'],'event':event,'experience_ref':'x-'+event})


class HistoricalCareScope(unittest.TestCase):
    def test_historical_digest_and_current_scope_are_distinct(self):
        a,f=fixture();old=digest(constitution_at(a,f,'refunction'))
        first={'locations':['nursery'],'counterpart':'child2'}
        revise(a,f,'revision',first)
        mid=digest(constitution_at(a,f,'relocated'))
        revise(a,f,'revision2',{'locations':['garden']})
        before=deepcopy(a)
        self.assertEqual(old,digest(constitution_at(a,f,'refunction')))
        self.assertEqual(mid,digest(constitution_at(a,f,'relocated')))
        self.assertEqual(scope_at(a,f,'now'),(True,{'locations':['garden']}))
        self.assertNotEqual(old,mid)
        self.assertEqual(a,before)
        f['content']='different meaning'
        self.assertNotEqual(old,digest(constitution_at(a,f,'refunction')))

    def test_temporal_identity_and_chain_cuts(self):
        for name in ('duplicate_path','unknown_cut','same_event','wrong_experience','no_change','broken_chain','reversed','wrong_actor','modeled_unanchored'):
            a,f=fixture();revise(a,f,'revision',{'locations':['nursery']});revise(a,f,'revision2',{'locations':['garden']})
            cut='refunction'
            if name=='duplicate_path':a['evidence_paths'].append(deepcopy(a['evidence_paths'][2]))
            elif name=='unknown_cut':cut='missing'
            elif name=='same_event':cut='revision'
            elif name=='wrong_experience':f['prior_scopes'][0]['experience_ref']='forged'
            elif name=='no_change':f['changes'].pop(0)
            elif name=='broken_chain':f['prior_scopes'][0]['new_scope']={'locations':['elsewhere']}
            elif name=='reversed':f['prior_scopes'].reverse()
            elif name=='wrong_actor':f['changes'][0]['actor']='other'
            elif name=='modeled_unanchored':f['changes'].append({'type':'AGGREGATE_MODELED_SCOPE_GENERALIZATION'})
            before=deepcopy(a)
            self.assertIsNone(constitution_at(a,f,cut),name)
            self.assertEqual(a,before)

    def test_absence_and_legacy_distinction(self):
        a,f=fixture();f.pop('scope');old=digest(constitution_at(a,f,'refunction'))
        revise(a,f,'revision',{'locations':['nursery']})
        self.assertEqual(scope_at(a,f,'refunction'),(True,None))
        self.assertEqual(old,digest(constitution_at(a,f,'refunction')))
        a,f=fixture();old=digest(constitution_at(a,f,'refunction'))
        revise(a,f,'revision',{'locations':['nursery']})
        for k in ('new_scope','experience_ref','scope_present'):f['prior_scopes'][0].pop(k)
        self.assertEqual(old,digest(constitution_at(a,f,'refunction')))


class NativeWriterShape(unittest.TestCase):
    def test_actual_admit_records_scope_cut(self):
        from um_sorok_organism.development import admit
        a,f=fixture();old=digest(constitution_at(a,f,'refunction'))
        new={'locations':['nursery'],'counterpart':'child2'}
        admit(a,{'actor':'a','ref':'x-revision','participated':True},'revision',
              [{'kind':'CHANGE_RECRUITMENT_SCOPE','form_id':'f','new_scope':new}])
        f=a['forms']['f']
        self.assertEqual(f['scope'],new)
        self.assertEqual(old,digest(constitution_at(a,f,'refunction')))
        self.assertIsNone(constitution_at(a,f,'revision'))


if __name__=='__main__':unittest.main()
