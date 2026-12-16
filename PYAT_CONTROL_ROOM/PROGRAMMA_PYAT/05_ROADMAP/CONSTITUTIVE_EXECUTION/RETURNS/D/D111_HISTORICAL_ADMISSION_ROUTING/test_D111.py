"""Operation-local routing across historical candidates; all law validations retained."""
from pathlib import Path
from time import perf_counter
from statistics import median
import gc
import test_D110 as d110
from records_more import history as h,lineage as l,role as r
P=Path(__file__).parent

def load(version):
    fields,counts=d110.load('D110')
    if version=='D111':
        exec((P/'c72_helpers_D111.py').read_text(),h.__dict__)
        exec((P/'c72_post_D111.py').read_text(),h.__dict__)
        l.discover_history=r.discover_history=h.discover_history
    return fields,counts

def run(version,p,ad,seed=2,width=4,windows=3,**kw):
    return d110.prior.run('post',p,ad,seed,width,windows,loaded=load(version),**kw)

def court():
    load('D110');n=0
    for seed in range(10):
        p,ad=d110.d.fixture(2+seed%2,seed,wide=seed%3==0)
        for budgets in (None,{'node_budget':1},{'opportunity_budget':1},{'collision_budget':1}):
            a,ac=run('D110',p,ad,seed,2+seed%3,2,budgets=budgets);b,bc=run('D111',p,ad,seed,2+seed%3,2,budgets=budgets);assert a==b and ac==bc;n+=1
    p,ad=d110.d.fixture(3)
    for drop in ('formation','ledger','access','binding'):
        a,ac=run('D110',p,ad,drop=drop);b,bc=run('D111',p,ad,drop=drop);assert a==b and ac==bc and a[-1][0]=='held';n+=1
    print(n,'composed value, hold and all-counter comparisons',flush=True)
    n=0
    for seed in range(12):
        p,ad=d110.d.fixture(2+seed%2,seed,wide=seed%4==0,contradict=seed%5==0,changed=seed%3==0)
        for limits in (None,{'material_limits':{'budget':1}},{'gate_limits':{'actor_budget':1}},{'state_budget':1},{'edge_budget':1},{'material_limits':{'alternative_budget':1}},{'gate_limits':{'node_budget':1}},{'gate_limits':{'bad':1}}):
            outs=[]
            for v in ('D110','D111'):
                _,c=load(v)
                try:out=l.receive(p,admitted=ad,history_limits=limits)
                except (d110.d.DiscoveryHold,TypeError) as e:out=('held',type(e).__name__,str(e))
                outs.append((out,c))
            assert outs[0]==outs[1];n+=1
    p,ad=d110.d.fixture(3);intent=p.candidates[-1];epoch=intent.epochs[0];continuity=intent.continuities[0]
    drops=(intent,epoch,continuity,continuity.resources[0],epoch.gates[0],epoch.ledgers[0],epoch.gates[0].decisions[0])
    for drop in drops:
        revoked=tuple(x for x in ad if x!=drop);outs=[]
        for v in ('D110','D111'):
            _,c=load(v)
            try:out=h._history_family(p.candidates,admitted=revoked,history_limits=None,reader=h.discover_history)
            except d110.d.DiscoveryHold as e:out=('held',str(e))
            outs.append((out,c))
        assert outs[0]==outs[1] and outs[0][0][0]=='held';n+=1
    for carrier in (list(ad),ad):
        outs=[]
        for v in ('D110','D111'):
            _,c=load(v);outs.append((h._history_family(p.candidates,admitted=carrier,history_limits=None,reader=h.discover_history),c))
        assert outs[0]==outs[1];n+=1
    print(n,'historical family budget, contradiction, direct revoked-admission and carrier comparisons',flush=True)

def bench():
    for n,trials in ((3,4),(4,2)):
        load('D110');p,ad=d110.d.fixture(n);expected=None;times=[[],[]]
        for trial in range(trials):
            for i in ((0,1) if trial%2==0 else (1,0)):
                loaded=load(('D110','D111')[i]);gc.collect();start=perf_counter();out,c=d110.prior.run('post',p,ad,2,4,3,loaded=loaded);times[i].append(perf_counter()-start)
                if expected is None:expected=(out,c)
                assert (out,c)==expected;del out,c
        print('composed',len(p.candidates),'lineages',len(expected[0][1].assignments),'assignments; balanced',trials,'trials',*[round(median(v),6) for v in times], 'raw',times,'counters',expected[1],flush=True)

if __name__=='__main__':court();bench()
