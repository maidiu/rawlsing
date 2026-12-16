"""Whole exact C83 inquiry receipts across original budgets and offers."""
from dataclasses import replace
from itertools import combinations
from time import perf_counter
from statistics import median
import json
import pytest
import C83_HISTORICAL_INQUIRY as new
import D49_BASELINE_C83 as old
from test_C83_HISTORICAL_INQUIRY import inputs
from C72_HISTORICAL_FORMATION import discover_history
from C67_MATERIAL_DISCOVERY import DiscoveryHold

# Reuse exactly the incumbent public classes; only the function implementation differs.
for name in ('Shift','FilingAccess','Inquiry','Counterhistory','Plan'):
    setattr(old,name,getattr(new,name))

@pytest.mark.parametrize('bound',[1,2,3])
@pytest.mark.parametrize('selected',[(),('after_debit',),('closing',),('after_debit','closing')])
def test_whole_receipt_parity(bound,selected):
    q,ad=inputs();h=replace(q.formation.intent,max_changes=bound);f=discover_history(h,admitted=(*ad,h))
    phases=() if not selected else (replace(q.phases[0],phases=selected),)
    q=replace(q,formation=f,phases=phases);ad=(*ad,h,f,q,*phases)
    for filings in (q.filings,q.filings[:1],()):
        x=replace(q,filings=filings);a=(*ad,x)
        for limits in ({},{'pair_budget':1},{'pair_budget':90},{'frontier_budget':2},{'package_budget':1}):
            assert new.plan(x,admitted=a,**limits)==old.plan(x,admitted=a,**limits)

def test_live_authority_and_exact_work(monkeypatch):
    q,ad=inputs();counts={}
    for mod in (old,new):
        tally={};counts[mod.__name__]=tally
        with monkeypatch.context() as mp:
            for k in ('_phase_band','_value'):
                orig=getattr(mod,k);tally[k]=0
                def wrapped(*args,_k=k,_orig=orig,**kwargs):
                    tally[_k]+=1;return _orig(*args,**kwargs)
                mp.setattr(mod,k,wrapped)
            result=mod.plan(q,admitted=ad)
            assert result==old.plan(q,admitted=ad) if mod is new else True
    assert counts[new.__name__]['_phase_band']<counts[old.__name__]['_phase_band']
    assert counts[new.__name__]['_value']<counts[old.__name__]['_value']
    with pytest.raises(DiscoveryHold):new.plan(q,admitted=tuple(v for v in ad if v!=q.phases[0]))
    print(counts)

if __name__=='__main__':
    q,ad=inputs(); out={}
    for mod in (old,new):
        times=[]; counts={}
        for k in ('_phase_band','_value'):
            orig=getattr(mod,k);counts[k]=0
            def wrapped(*args,_k=k,_orig=orig,**kw):counts[_k]+=1;return _orig(*args,**kw)
            setattr(mod,k,wrapped)
        for _ in range(3):
            a=perf_counter();r=mod.plan(q,admitted=ad);times.append(perf_counter()-a)
        out[mod.__name__]={'seconds':times,'median':median(times),'calls_per_plan':{k:n//3 for k,n in counts.items()},'visited':r.visited,'peak':r.peak,'state':r.state,'paths':q.formation.path_count}
    print(json.dumps(out,indent=2))
