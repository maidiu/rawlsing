"""Actual C170/C173/C124 sibling reconstruction, generated callback only."""
from dataclasses import replace
from C115_BECOMING_FORMATIONS import canonical,episode_id
from C124_FORWARD_RECIPIENT import replay
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C170_MATERIAL_SEMANTIC_ORIGINATION import originate,receive
from C173_MATERIAL_HISTORY_CONTINUATION import Frontier,prepare_frontier
from C183_RETAINED_MATERIAL_PORTFOLIO import Portfolio,record_offer,record_resolution,read
from test_C178_ACTUAL_STRUCTURAL_MATERIAL_COMPARISON import joint_fixture


def test_actual_sibling_continuations_retained_without_selection():
    _,_,fabric,comparison,_,admitted=joint_fixture()
    history=comparison.bindings[0].demand.history
    _,pairs=replay(history,admitted=admitted)
    pairs=pairs[:2];assert len(pairs)==2
    plans=tuple(Plan(fabric.snapshot_digest,episode_id(e),f.scope,()) for e,f in pairs)
    frontier=Frontier(history,plans,'Generated sibling reconstruction')
    admitted+=(*plans,frontier,*(e for e,f in pairs))
    requests={o.parent_id:o.request for o in prepare_frontier(fabric,frontier,admitted=admitted)['opportunities']}
    events=[];frames=[];root_admitted=admitted
    for parent,field in pairs:
        request=requests[episode_id(parent)];admitted+=(request,)
        def edit(reverse):
            def activity(k,offset,parties,uses,yields):
                return dict(key=k,offset=offset,parties=parties,veto=[],uses=uses,yields=yields,
                            requires={},burdens={'worker':1},excludes=[])
            return dict(account='generated sibling material reconstruction',carry=[],retire=list(field.rules),
                additions=[activity('labor',int(reverse),['worker'],{}, {'voucher':1}),
                           activity('care',int(not reverse),['worker','household:child'],{'voucher':1},{})],new_resources=[],
                claims={k:dict(bearer=b,alternatives=[list(path) for path in paths]) for k,b,paths in parent.claims},
                trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},repetitions={},needs_met=[],needs_unmet=[],relations_exercised=[]),
                relations=[dict(key='work-care-link',kind='generated dependency',bearers=['worker','household:child'],controllers=[],activities=['labor','care'],resources=['voucher'])],
                lineage=[dict(before=[r[0] for r in parent.relations],after=['work-care-link'],account='generated reorganization')])
        conjecture=originate(parent,field,fabric,request,lambda _:canonical(dict(formations=[dict(name='work first',edit=edit(False)),dict(name='care first',edit=edit(True))])),admitted=admitted)
        proposals=tuple(replace(p,warrant='independent generated edit') for _,p in conjecture.alternatives)
        admitted+=(conjecture,*proposals)
        offer=record_offer(fabric,frontier,conjecture,admitted=admitted,warrant='retained offer');admitted+=(offer,)
        events.append(offer);frames.append((fabric,admitted,()))
        inquiry=receive(parent,field,fabric,conjecture,proposals,admitted=admitted);admitted+=(inquiry,)
        resolution=record_resolution(fabric,offer,proposals,admitted=admitted,warrant='retained reception')
        assert resolution.candidate is not None
        admitted+=(resolution,resolution.stage,resolution.candidate)
        events.append(resolution);frames.append((fabric,admitted,()))
    portfolio=Portfolio(history,tuple(events),'generated plural continuation');admitted+=(portfolio,)
    report=read(portfolio,tuple(frames),root_admitted=root_admitted,admitted=admitted)
    assert report['branches'][0]['children']==(1,2)
    assert all(v['state']=='COMPLETE_BOUNDED_FORWARD_HISTORY' for v in report['branches'])
    assert report['selected'] is report['actual_history'] is report['issued'] is None
    live=tuple(x for x in admitted if x!=events[-1].candidate)
    assert read(portfolio,tuple(frames),root_admitted=root_admitted,admitted=live)['branches'][2]['state']=='CANDIDATE_NOT_CURRENTLY_ADMITTED'
