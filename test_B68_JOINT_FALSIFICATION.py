from fractions import Fraction as F
from itertools import product
from B66_FROZEN_TRANSFER import Frozen,Hypothesis
from B68_JOINT_FALSIFICATION import joint


def freeze():
    hs=tuple(Hypothesis((),(('A',v),),('PARTITION',(('A',),),()),F(4,5),F(1,2),1,10,8,3,3) for v in (0,1))
    return Frozen('source','digest',(('A',(0,1)),),hs)


def run(rs,**kw):
    return joint(freeze(),'target',rs,('a',),{'A':('a',((0,0),(1,1)))},eligible_n=sum(n for _,n in rs),**kw)


def test_individually_possible_jointly_impossible():
    r=run([((None,),5)])
    assert r['complete'] and not r['all_replicate_possible'] and not r['all_full_better_possible']
    assert all(x['bounds'].upper.rate==1 for x in r['independent']['results'])
    assert {v[0][0] for v in r['conclusions']}=={('REPLICATE','REVERSE'),('REVERSE','REPLICATE')}
    assert r['frontier_size']==6


def test_exact_counts_and_witness_replay():
    r=run([((0,),2),((1,),1),((None,),3)])
    for _,(state,allocs) in r['conclusions']:
        replay=[0]*len(state)
        for (s,n),a in zip(r['groups'],allocs):
            assert sum(a)==n
            for i in range(len(state)): replay[i]+=sum(k*v[i] for k,v in zip(a,s))
        assert tuple(replay)==state and state[0]==state[2]==6 and state[1]+state[3]==6
    assert ('ZERO','ZERO') in {v[0][0] for v in r['conclusions']}


def test_caps_do_not_claim_exclusion():
    for opts,reason in [({'signature_cap':1},'SIGNATURE_CAP'),({'work_cap':2},'WORK_CAP'),({'state_cap':2},'STATE_CAP')]:
        r=run([((None,),5)],**opts); assert not r['complete'] and r['hold']==reason
        assert 'all_replicate_possible' not in r


def test_undefined_condition_distinguished():
    h=Hypothesis((('A',1),),(('B',1),),('PARTITION',(('B',),),()),F(3,4),F(1,2),1,4,3,3,3)
    f=Frozen('source','digest',(('A',(0,1)),('B',(0,1))),(h,))
    r=joint(f,'target',[((None,None),2)],('a','b'),{a:(a.lower(),((0,0),(1,1))) for a in 'AB'},eligible_n=2)
    assert {k[0] for k,v in r['conclusions']}=={('UNDEFINED',),('REPLICATE',),('REVERSE',),('ZERO',)}
    assert r['all_replicate_possible'] and r['all_reverse_possible']
