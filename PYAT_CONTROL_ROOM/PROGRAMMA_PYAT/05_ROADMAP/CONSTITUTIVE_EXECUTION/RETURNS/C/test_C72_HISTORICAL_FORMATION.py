from dataclasses import replace
from itertools import product
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C72_HISTORICAL_FORMATION import GateEvidence, Epoch, HistoryIntent, discover_history, terminal_states
from test_C67_MATERIAL_DISCOVERY import setup
from test_C69_CONTROL_CONSTITUTION import gate


def fixture():
    p,row,ad=setup();g,ds,ga=gate();epochs=[];all_ad=[*ad,*ga]
    for tick in (1,2,3):
        r=replace(row,key=f'ledger-{tick}',tick=tick)
        # Two unambiguous authorization regimes; middle date remains plural.
        decisions=[replace(d,key=f'{d.key}-{tick}',tick=tick) for d in ds]
        if tick!=2:
            for actor in g.actors:
                decisions.append(replace(ds[0],key=f'{actor}-{tick}',tick=tick,
                                         available=(actor,),authorized=tick==3))
        # Gross reproduction also changes: solo care consumes 2 initially,
        # then produces 2; middle ledger contains only net-neutral joint census.
        rows=[r]
        if tick!=2:
            rows.append(replace(r,key=f'solo-{tick}',occurrences=(('care',1),),
                                after_debit=2 if tick==1 else 4,closing=2 if tick==1 else 6))
        ge=GateEvidence(g,tuple(decisions));ep=Epoch(tick,p,tuple(rows),(ge,),'independently dated')
        epochs.append(ep);all_ad.extend((*rows,*decisions,ge,ep))
    h=HistoryIntent(p.site,tuple(epochs),2,'same units/practices/controllers','bounded product hypothesis')
    return h,(*all_ad,h)


def test_formation_graph_matches_brute_force_and_does_not_select():
    h,ad=fixture();f=discover_history(h,admitted=ad)
    assert f.state=='COMPATIBLE_BOUNDED_FORMATIONS' and f.minimum_changes==1
    assert [len(x) for x in f.states]==[1,36,1]
    assert f.path_count==36
    for max_c in (0,1,2):
        q=replace(h,max_changes=max_c);r=discover_history(q,admitted=(*ad,q))
        oracle=[seq for seq in product(*f.states) if sum(a!=b for a,b in zip(seq,seq[1:]))<=max_c]
        if not oracle:assert r.state=='NO_HISTORY_WITHIN_CHANGE_BOUND';continue
        assert r.path_count==len(oracle)
        assert terminal_states(r,admitted=(*ad,q,r))==tuple(dict.fromkeys(s[-1] for s in oracle))
    assert discover_history(h,admitted=ad,state_budget=1).state=='UNSEARCHED'
    assert discover_history(h,admitted=ad,edge_budget=1).state=='UNSEARCHED'
    with pytest.raises(DiscoveryHold):terminal_states(f,admitted=ad)
    with pytest.raises(DiscoveryHold):terminal_states(f,admitted=tuple(x for x in (*ad,f) if x!=h.epochs[1].gates[0].decisions[0]))
