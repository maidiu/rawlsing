"""Actual owner forward counterhistory: C99 -> C115/121/123 -> Study -> C6.
Controlled generated B08 source, not original survey or a person.
"""
from dataclasses import replace
from fractions import Fraction
import pytest
from C67_MATERIAL_DISCOVERY import (Resource,RecipeDomain,Ledger,Premise,discover,DiscoveryHold)
from C115_BECOMING_FORMATIONS import roots,Proposal,canonical,episode_id,key,compile_field
from C121_FORMATION_ACCESS import Binding,Evidence,Plan as Access
from C95_SITUATED_ACCESS_REVISION import Answer
from C123_FORMATION_RECIPES import ResourceMap,PracticeMap,Plan as Recipe
from C124_FORWARD_RECIPIENT import Stage,History,Demand,Entrance,read,replay

def material(*,resolved=False):
    from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture
    from C94_SITUATED_REPRODUCTION import prepare,receive,dependencies
    q,ad=fixture(True if resolved else None);prep=prepare(q,admitted=ad);ad=(*ad,*dependencies(prep))
    root=receive(prep,admitted=ad,withdrawals=((),),warrant='controlled root');ad=(*ad,root)
    pairs=roots(root,admitted=ad)
    parent,field=next((e,f) for e,f in pairs
                      if ((not e.unresolved and 'work-care' in e.attained) if resolved
                          else 'common-work:other' in e.unresolved))
    ad=(*ad,parent)
    resource=Resource('credit','unit','household')
    ds=tuple(RecipeDomain(k,resource.key,(0,1),(0,1),'controlled range') for k in ('labor','care'))
    premise=Premise('controlled','regime',4,(resource,),ds,'controlled gross recipe')
    ledger=Ledger('joint','regime',1,'credit',(('labor',1),('care',1)),2,1,2,
                  (0,0),(0,0),'controlled ledger','complete census')
    ad=(*ad,resource,*ds,premise,ledger);discovery=discover(premise,(ledger,),admitted=ad)
    ad=(*ad,discovery)
    ps=[];aps=[];rps=[]
    for blocked in (False,True):
        def activity(k,offset,parties,uses,yields):
            return dict(key=k,offset=offset,parties=parties,veto=[],uses=uses,yields=yields,
                        requires={},burdens={'worker':1},excludes=[])
        debit={'voucher':1}; credit={'voucher':1}
        work=activity('labor',0,['worker'],debit if blocked else {},{} if blocked else credit)
        care=activity('care',1,['worker','household:child'],{} if blocked else debit,credit if blocked else {})
        claims={k:dict(bearer=b,alternatives=[['labor','care']] if k=='work-care' else
                     [['care']] if k=='child' else []) for k,b,_ in parent.claims}
        edit=dict(account='reversed material dependence' if blocked else 'work funds care',
            carry=[],retire=list(field.rules),additions=[work,care],new_resources=['voucher'],
            claims=claims,relations=[dict(key='work-care-link',kind='provision',
                bearers=['worker','household:child'],controllers=[],activities=['labor','care'],
                resources=['voucher'])],
            lineage=[dict(before=[],after=['work-care-link'],account='modeled emergence')],
            trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},repetitions={},
                         needs_met=[],needs_unmet=[],relations_exercised=[]))
        p=Proposal(episode_id(parent),canonical(edit),'independently admitted controlled alternative')
        ad=(*ad,p);f,_,_,_=compile_field(parent,field,p,admitted=ad)
        bindings=[];ev=[]
        for k,a in f.rules.items():
            cells=tuple((k,a.at,'participant',b) for b in a.parties)
            binding=Binding(k,cells,'controlled exact dated roles');bindings.append(binding)
            for c in cells:
                answer=Answer(*c,True,'controlled availability','same dated role')
                e=Evidence(f.scope,answer,'controlled role correspondence')
                ev.append(e);ad=(*ad,answer,e)
        access=Access(episode_id(parent),key(p.packet),f.scope,tuple(bindings),tuple(ev),'controlled role law')
        rm=ResourceMap('voucher','credit','unit','household','controlled same unit/account')
        pm=tuple(PracticeMap(k,k,'controlled practice correspondence') for k in ('labor','care'))
        recipe=Recipe(episode_id(parent),key(p.packet),f.scope,discovery,(rm,),pm,'controlled recipe correspondence')
        ad=(*ad,*bindings,access,rm,*pm,recipe);ps.append(p);aps.append(access);rps.append(recipe)
    stage=Stage(episode_id(parent),tuple(ps),tuple(aps),tuple(rps))
    history=History(root,(stage,),'conditional forward history')
    return history,(*ad,stage,history),ledger

def source(study,axes):
    from mastra import recipient as r
    panel=study.panels[tuple(axes)]
    q=study._question(tuple(axes)[-2:],(panel.receipt.ref,),Fraction(1,2))
    finding=study.investigate(q,require_observed=True)
    product,query=r._resolve(study,finding)
    targets=tuple(map(r.exact_ref,query.target_refs))
    sl=product.joint_workspace(query.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0')))).ref
    return finding,query.ref,sl

def test_forward_formation_actual_retained_c6_and_independent_acquisition(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study as make_study
    from B125_SEMANTIC_ORIGINATION import originate,read_cut,compile_rivals
    from B126_SEMANTIC_CONTINUATION import adjudicate
    from test_B128_SEMANTIC_BRIDGE import hypotheses
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA
    from mastra.families import Held
    from C35_TARGET_FAMILY import capture
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    economy=acquire(tmp_path,'OPPOSED',edition_suffix='-C124')
    study=make_study(economy);study.learn('XWYZ');study.learn('XWPQ')
    hist,ad,ledger=material()
    family,pairs=replay(hist,admitted=ad);assert family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY'
    assert len({f.scope for _,f in pairs})==2
    before=capture(study)
    entries=tuple(Entrance(x,'C124-forward',0) for x in (ENTRY_PARENT,ENTRY_NADIA))
    def recipient(axes):
        finding,qref,sl=source(study,axes)
        dem=Demand(hist,'worker',qref,finding.receipt.ref,sl,('0','0'),('labor','care'),
                   'controlled independent worker-source crosswalk',warrant='modeled demand')
        bound=(*ad,dem,*entries)
        # Bind exact new formation roles independently of survey opinions.
        # This controlled court supplies neutral full-domain profiles; the
        # actual C6 candidate is constrained through the same-bearer solver.
        from C129_FORWARD_PROFILE_STAFFING import Binding,Plan,read as profile_read
        from mastra.participation import Participation
        from mastra.families import Event
        snap=capture(study);axis=next(a for a in snap.axes if a.name=='Y')
        all_y=Event(('Y',),frozenset((v,) for v in axis.states))
        links=tuple(Participation(k,b,all_y,'controlled independent role/profile premise')
                    for k,b in (('labor','worker'),('care','worker'),('care','household:child')))
        bindings=tuple(Binding(scope,links,'controlled forward claimant correspondence')
                       for scope in dict.fromkeys(f.scope for _,f in pairs))
        plan=Plan(dem,snap,'work-care','worker',
                  tuple((k,study.refs[k],study.meanings[k]) for k in finding.question.axes),
                  bindings,'controlled finite source/profile premise')
        profile=profile_read(study,finding,plan,admitted=(*bound,snap,*links,*bindings,plan),entrances=entries)
        assert profile.state=='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING' and not profile.held
        out=profile.base
        states={c.scope:c.material.state for c in out.cases}
        assert any(p.upper for p in profile.profiles if states[p.scope]=='FEASIBLE')
        assert all(not p.upper for p in profile.profiles if states[p.scope]=='BLOCKED_IN_MODEL')
        assert all(not p.qualified_lower for p in profile.profiles)
        assert all(w.earlier_unresolved and not w.qualified_without_unresolved_history
                   for p in profile.profiles for w in p.witnesses)
        assert out.state=='COMPLETE_BOUNDED_FORWARD_RECIPIENT' and len(out.cases)==2
        assert {c.material.state for c in out.cases}=={'FEASIBLE','BLOCKED_IN_MODEL'}
        assert len({(c.empirical_source,c.source_law) for c in out.cases})==1
        assert all(c.recipe_state=='MAPPED_RECIPE_COMPATIBLE' for c in out.cases)
        assert all(c.historical_access_contingent and not c.usable_without_unresolved_history for c in out.cases)
        for c in out.cases:
            assert c.histories and all(e.prior_unresolved for e in c.histories)
            for ent,p in c.provisions:
                assert p.entrances and p.material==c.material
        return out,dem,bound,finding
    old,dem,bound,finding=recipient('XWYZ')
    assert capture(study)==before
    cut=read_cut(study);orig=originate(study,budget=48,bridge_budget=64)
    sig=next(x for x in orig['signals'] if x.get('kind')=='UNOBSERVED_BRIDGE' and set(x['scope'])=={'Y','P'})
    rivals=compile_rivals(hypotheses(sig,cut['domains']),cut['domains'],(sig,))['rivals']
    science=adjudicate(study,rivals,authorized_offers=(('Y','P'),),timeout_ms=10000)
    assert all(x['status']=='UNRESOLVED_COMPATIBLE_LAWS' for x in science['rivals'])
    # Actual retained generated follow-up product, separate from modeled Field.
    study.acquired.append(issue_followup(economy,targets=tuple('XWYP'))[0]);study.learn('XWYP')
    economy['path'].unlink()
    revised=adjudicate(study,rivals,timeout_ms=10000)
    assert revised['grade']=='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY'
    assert [x['status'] for x in revised['rivals']]==['PREDICTION_CONTRADICTED','PREDICTION_SURVIVES']
    new,_,_,_=recipient('XWYP')
    assert {c.scope:c.histories for c in old.cases}=={c.scope:c.histories for c in new.cases}
    assert {c.scope:c.material for c in old.cases}=={c.scope:c.material for c in new.cases}
    assert new.cases[0].empirical_source!=old.cases[0].empirical_source
    assert study.calls==0
    with pytest.raises(DiscoveryHold):read(study,finding,dem,admitted=tuple(x for x in bound if x!=ledger),entrances=entries)
    resolver=study.acquired[-1]._resolver;record=resolver.record
    resolver.record=replace(record,currentness='REVOKED')
    try:
        with pytest.raises((Held,WorkloadAdmissionError)):
            source(study,'XWYP')
    finally:resolver.record=record
