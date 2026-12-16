"""Exact C72 transition identity and attempted-pair budget conservation."""
from dataclasses import replace,asdict
from statistics import median
from time import perf_counter
import json
import pytest
import C72_HISTORICAL_FORMATION as c
import D35_BASELINE_C72 as b
from C67_MATERIAL_DISCOVERY import Resource,RecipeDomain,Premise,Ledger,DiscoveryHold
from test_C69_CONTROL_CONSTITUTION import gate
from test_C72_HISTORICAL_FORMATION import fixture


def translate(h,ad):
    epochs=[];extra=[]
    for e in h.epochs:
        gs=tuple(b.GateEvidence(g.premise,g.decisions) for g in e.gates)
        ep=b.Epoch(e.tick,e.material,e.ledgers,gs,e.warrant)
        epochs.append(ep);extra.extend((*gs,ep))
    p=b.HistoryIntent(h.site,tuple(epochs),h.max_changes,h.correspondence,h.product_warrant)
    return p,(*ad,*extra,p)


def compare(h,ad,**limits):
    p,aa=translate(h,ad)
    baseline=b.discover_history(p,admitted=aa,**limits)
    candidate=c.discover_history(h,admitted=ad,**limits)
    assert asdict(baseline)==asdict(candidate)
    return candidate


def stress(resources=2,epochs=5,changes=0):
    rs=tuple(Resource(f'resource-{i}','hour',f'account-{i}') for i in range(resources))
    ds=tuple(RecipeDomain(k,r.key,(0,2),(0,2),'independent modeled finite recipe domain') for r in rs for k in ('care','work'))
    g,decisions,ga=gate();g=replace(g,as_of=epochs);decisions=tuple(replace(d,premise=g) for d in decisions);ga=(*ga,g,*decisions);p=Premise(g.site,g.regime,epochs,rs,ds,'same qualified relation at each date')
    ad=[*rs,*ds,p,*ga]; es=[]
    for t in range(1,epochs+1):
        rows=tuple(Ledger(f'{r.key}-{t}',g.regime,t,r.key,(('care',1),('work',1)),4,2,4,(0,0),(0,0),'generated measured phases','complete modeled occurrence census') for r in rs)
        dec=tuple(replace(d,key=f'{d.key}-{t}',tick=t) for d in decisions)
        ge=c.GateEvidence(g,dec);e=c.Epoch(t,p,rows,(ge,),'dated independent modeled evidence')
        es.append(e);ad.extend((*rows,*dec,ge,e))
    h=c.HistoryIntent(g.site,tuple(es),changes,'stable typed identities across dates','bounded conjunction')
    return h,(*ad,h)

@pytest.mark.parametrize('changes',[0,1,2,3])
@pytest.mark.parametrize('budget',[1,35,36,37,72,73,100000])
def test_exact_receipt_and_cutoff(changes,budget):
    h,ad=fixture();h=replace(h,max_changes=changes)
    compare(h,(*ad,h),edge_budget=budget)


def test_large_saturated_graph_conserves_all_terminal_histories():
    h,ad=stress();f=compare(h,ad,state_budget=4096,edge_budget=1000000)
    n=len(f.states[0]);assert n>=100
    assert f.path_count==n and all(len(e)==n for e in f.edges)
    assert c.terminal_states(f,admitted=(*ad,f))==f.states[-1]
    for cutoff in ((len(h.epochs)-1)*n*n-1,(len(h.epochs)-1)*n*n):
        q=compare(h,ad,edge_budget=cutoff)
        assert q.state==('UNSEARCHED' if cutoff==(len(h.epochs)-1)*n*n-1 else 'COMPATIBLE_BOUNDED_FORMATIONS')


def test_live_independent_dated_ledger_withdrawal():
    h,ad=fixture();f=c.discover_history(h,admitted=ad)
    with pytest.raises(DiscoveryHold):c.terminal_states(f,admitted=tuple(v for v in (*ad,f) if v!=h.epochs[1].ledgers[0]))


def measure():
    rows=[]
    for nr,ne in ((1,8),(2,6)):
        h,ad=stress(nr,ne);p,aa=translate(h,ad);results=[]
        for name,m,x,a in [('old',b,p,aa),('new',c,h,ad)]:
            times=[]
            for _ in range(3):
                t=perf_counter();f=m.discover_history(x,admitted=a,edge_budget=1000000);times.append(perf_counter()-t)
            data=asdict(f)
            if name=='old':expected=data
            else:assert data==expected
            results.append(dict(version=name,seconds=times,median=median(times),states=[len(v) for v in f.states],edges=[len(v) for v in f.edges],paths=f.path_count,state=f.state))
        rows.append(dict(resources=nr,epochs=ne,results=results))
    print(json.dumps(rows,indent=2))
if __name__=='__main__':measure()
