"""Actual cumulative observation challenge is distinct from modeled possibility."""
from dataclasses import replace
from types import SimpleNamespace as N
import pytest
from C124_FORWARD_RECIPIENT import material_histories,material_path_clear
from C129_FORWARD_PROFILE_STAFFING import _qualify,Witness
from C67_MATERIAL_DISCOVERY import DiscoveryHold

def controlled_family(monkeypatch,prior='CONTRADICTED',terminal='COMPATIBLE'):
    import C124_FORWARD_RECIPIENT as owner
    monkeypatch.setattr(owner,'episode_id',lambda e:e.id)
    monkeypatch.setattr(owner,'key',lambda packet:packet)
    def ep(k,p):return N(id=k,assumption_ids=('earlier',p))
    a,other,b=ep('a','p'),ep('other','q'),ep('b','r')
    def obs(parent,source):
        return N(parent_id=parent,kind='closing_stock',key='voucher',lo=1,hi=1,
                 source=source,correspondence='same material unit')
    one=obs('root','old independent observation')
    two=obs('a','later independent observation')
    first=N(parent_id='root',proposals=(N(packet='p'),N(packet='q')),observations=(one,))
    second=N(parent_id='a',proposals=(N(packet='r'),),observations=(two,))
    def value(s):return (s,(0,),(0,) if s=='CONTRADICTED' else (), (0,) if s=='UNRESOLVED' else ())
    return N(state='COMPLETE_BOUNDED_FORWARD_HISTORY',history=N(stages=(first,second)),
             levels=((),(a,other),(b,)),material_readings=((('a',value(prior)),('other',value('CONTRADICTED'))),
                     (('b',value(terminal)),)))

def test_prior_challenge_survives_compatible_terminal_and_raw_support(monkeypatch):
    import C129_FORWARD_PROFILE_STAFFING as staffing
    monkeypatch.setattr(staffing,'episode_id',lambda e:e.id)
    e=N(id='b',schedule=('work',),controllers=(),unresolved=(),prior_unresolved=(),
        access_contingent=False,lifetime_burdens=(('worker',2),))
    demand=N(activities=('work',),withdrawn=())
    for prior in ('COMPATIBLE','CONTRADICTED','UNRESOLVED'):
        fam=controlled_family(monkeypatch,prior)
        path=dict(material_histories(fam))['b']
        assert path[0][3]=='a' and path[1][3]=='b'
        assert tuple(v[4] for v in path)==(prior,'COMPATIBLE')
        assert path[0][5][0][5]=='old independent observation'
        assert material_path_clear(path) is (prior=='COMPATIBLE')
        lo,hi,qualified,ws,n=_qualify((e,),(('table',),),lambda *args:True,('profile',),
                   demand,'MAPPED_RECIPE_COMPATIBLE',budget=1,material_paths={'b':path})
        assert lo is hi is True and qualified is (prior=='COMPATIBLE') and n==1
        assert ws[0].material_history==path and ws[0].qualified_without_unresolved_history is qualified
    fam=controlled_family(monkeypatch,'COMPATIBLE')
    fam.history.stages[0].observations=()
    fam.material_readings=((('a',('COMPATIBLE',(),(),())),('other',('COMPATIBLE',(),(),()))),
                           fam.material_readings[1])
    path=dict(material_histories(fam))['b']
    assert path[0][4]=='NO_INDEPENDENT_MATERIAL_CHALLENGE' and material_path_clear(path)

def test_cumulative_census_and_middle_index_preserve_observation_provenance(monkeypatch):
    fam=controlled_family(monkeypatch)
    path=dict(material_histories(fam))['b']
    for fault in ('missing','duplicate','wrong-parent','wrong-proposal'):
        g=controlled_family(monkeypatch)
        if fault=='missing':g.material_readings=(g.material_readings[0][:1],g.material_readings[1])
        if fault=='duplicate':g.material_readings=(g.material_readings[0]+g.material_readings[0],g.material_readings[1])
        if fault=='wrong-parent':g.history.stages[1].parent_id='foreign'
        if fault=='wrong-proposal':g.levels[1][0].assumption_ids=('unbound',)
        with pytest.raises(DiscoveryHold):material_histories(g)
    from C136_CONTINUING_PROFILE_LIFE import _MiddleIndex
    w=Witness('b',('table',),('work',),(),(),False,'MAPPED_RECIPE_COMPATIBLE',(),False,path)
    different=replace(w,material_history=dict(material_histories(controlled_family(monkeypatch,'COMPATIBLE')))['b'])
    ix=_MiddleIndex([N(earlier_staffing=(w,)),N(earlier_staffing=(different,))],[10000])
    assert ix.members is not None and list(ix.matches((w,),2))==[(0,(w,))]
    bad=replace(w,material_history=([],))
    ix=_MiddleIndex([N(earlier_staffing=(bad,))],[10000])
    assert ix.members is None and list(ix.matches((bad,),1))==[(0,(bad,))]

def test_actual_two_stage_material_observation_and_compatible_later_recipe(tmp_path):
    from test_C124_FORWARD_RECIPIENT import material,source
    from test_C133_TEMPORAL_FORMATION_RECIPIENT import second_stage
    from C115_BECOMING_FORMATIONS import episode_id,key,compile_field
    from C117_COMPOUND_FORMATION_INQUIRY import MaterialObservation
    from C121_FORMATION_ACCESS import Binding as RoleBinding,Evidence,Plan as Access
    from C95_SITUATED_ACCESS_REVISION import Answer
    from C124_FORWARD_RECIPIENT import Stage,Demand,Entrance,replay
    from C129_FORWARD_PROFILE_STAFFING import Binding,Plan,read
    from C35_TARGET_FAMILY import capture
    from mastra.participation import Participation
    from mastra.families import Event
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA
    h,ad,_=material(resolved=True)
    h2,ad=second_stage(h,ad)
    _,pairs=replay(h,admitted=ad)
    parent,field=next((e,f) for e,f in pairs if episode_id(e)==h2.stages[-1].parent_id)
    assert not parent.unresolved and not parent.prior_unresolved and not parent.access_contingent
    first=h.stages[0];next_stage=h2.stages[-1]
    aps=[];recipes=[]
    for p,recipe in zip(next_stage.proposals,first.recipe_plans):
        f,_,_,_=compile_field(parent,field,p,admitted=ad)
        bindings=[];evidence=[]
        for k,a in f.rules.items():
            cells=tuple((k,a.at,'participant',b) for b in a.parties)
            binding=RoleBinding(k,cells,'independent later dated role law');bindings.append(binding)
            for c in cells:
                answer=Answer(*c,True,'controlled later availability','same dated role')
                ev=Evidence(f.scope,answer,'controlled later role correspondence')
                evidence.append(ev);ad=(*ad,answer,ev)
        access=Access(episode_id(parent),key(p.packet),f.scope,tuple(bindings),tuple(evidence),
                      'independent later role law')
        rec=replace(recipe,parent_id=episode_id(parent),proposal_id=key(p.packet),scope=f.scope,
                    warrant='independently admitted later gross recipe correspondence')
        ad=(*ad,*bindings,access,rec);aps.append(access);recipes.append(rec)
    later_obs=MaterialObservation(episode_id(parent),'closing_stock','voucher',0,0,
                        'controlled later observation','same modeled closing-stock unit')
    final=replace(next_stage,access_plans=tuple(aps),recipe_plans=tuple(recipes),observations=(later_obs,))
    old_good=MaterialObservation(first.parent_id,'closing_stock','voucher',0,0,
                        'controlled earlier zero observation','same modeled closing-stock unit')
    old_bad=replace(old_good,lo=1,hi=1,source='controlled contrary earlier observation')
    stages=tuple(replace(first,observations=(o,)) for o in (old_good,old_bad))
    histories=tuple(replace(h,stages=(st,final)) for st in (*stages,first))
    ad=(*ad,later_obs,old_good,old_bad,final,*stages,*histories)
    families=tuple(replay(x,admitted=ad)[0] for x in histories)
    assert all(x.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' for x in families)
    assert families[0].levels==families[1].levels==families[2].levels
    assert all(x.recipe_readings==families[0].recipe_readings for x in families)
    assert all(r.state=='MAPPED_RECIPE_COMPATIBLE' for r in families[0].recipe_readings[-1])
    bad_ad=tuple(x for x in ad if x!=old_bad)
    with pytest.raises(DiscoveryHold):replay(histories[1],admitted=bad_ad)
    econ=acquire(tmp_path,'ALIGNED',edition_suffix='-C145')
    s=study(econ);s.learn('XWYZ');s.learn('XWPQ')
    s.acquired.append(issue_followup(econ,targets=tuple('XWYP'))[0]);s.learn('XWYP')
    finding,qref,sl=source(s,'XWYP');econ['path'].unlink()
    snap=capture(s);axis=next(a for a in snap.axes if a.name=='Y')
    event=Event(('Y',),frozenset((v,) for v in axis.states))
    links=tuple(Participation(k,b,event,'controlled local role/profile')
                 for k,b in (('labor','worker'),('care','worker'),('care','household:child')))
    _,pairs=replay(histories[0],admitted=ad)
    bindings=tuple(Binding(sc,links,'independent modeled profile correspondence')
                    for sc in dict.fromkeys(f.scope for _,f in pairs))
    entrances=tuple(Entrance(k,'C145-continuing',0) for k in (ENTRY_PARENT,ENTRY_NADIA))
    ad=(*ad,snap,*links,*bindings,*entrances)
    out=[]
    for hist in histories:
        demand=Demand(hist,'worker',qref,finding.receipt.ref,sl,('0','0'),('labor','care'),
                      'controlled local claimant correspondence',warrant='conditional continuing course')
        plan=Plan(demand,snap,'work-care','worker',tuple((k,s.refs[k],s.meanings[k]) for k in finding.question.axes),
                  bindings,'conditional local profile support')
        out.append(read(s,finding,plan,admitted=(*ad,demand,plan),entrances=entrances))
    a,b,c=out
    assert all(x.state=='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING' for x in out)
    def raw(x):
        return tuple((p.scope,p.entrance_ref,p.profile,p.lower,p.upper,
                      tuple((w.episode,w.table,w.schedule) for w in p.witnesses)) for p in x.profiles)
    assert raw(a)==raw(b)==raw(c)
    assert any(p.qualified_lower for p in a.profiles)
    assert not any(p.qualified_lower for p in b.profiles)
    assert [p.qualified_lower for p in a.profiles]==[p.qualified_lower for p in c.profiles]
    assert all(w.material_history[0][4]=='CONTRADICTED' and w.material_history[-1][4]=='COMPATIBLE'
               and not w.qualified_without_unresolved_history
               for p in b.profiles for w in p.witnesses)
    assert any(w.qualified_without_unresolved_history for p in a.profiles for w in p.witnesses)
    assert s.calls==0 and capture(s)==snap
