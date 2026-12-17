"""Actual retained branching material life: two funded histories, divergent later reach."""
from dataclasses import replace
import pytest
from C115_BECOMING_FORMATIONS import Proposal,episode_id,canonical,decode,key
from C124_FORWARD_RECIPIENT import Stage,Demand,Entrance,replay
from C133_TEMPORAL_FORMATION_RECIPIENT import Phase,Plan as TemporalPlan
from C134_PROFILE_TEMPORAL_PATH import TransitionRule
from C139_BRANCHING_PROFILE_LIFE import Edge,Plan,read
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_C124_FORWARD_RECIPIENT import material,source

def branches():
    initial,ad,_=material()
    good,blocked=initial.stages[0].proposals
    body=decode(good.packet);body['account']='controlled work funds care and retains one voucher'
    body['additions'][0]['yields']={'voucher':2}
    richer=Proposal(good.parent_id,canonical(body),'independent alternate resource reproduction premise')
    # Both feasible material models remain conditional: do not fabricate
    # gross-recipe/role receipts from the previous proposal.
    stage=Stage(initial.stages[0].parent_id,(good,richer))
    root=replace(initial,stages=(stage,))
    ad=(*ad,richer,stage,root)
    _,pairs=replay(root,admitted=ad)
    parents=sorted(((e,f) for e,f in pairs if 'work-care' in e.attained),
                   key=lambda ef:dict(ef[0].stock)['voucher'])
    assert [dict(e.stock)['voucher'] for e,f in parents]==[0,1]
    def extend(hist,parent,field,ad):
        proposals=[]
        for p in (good,blocked):
            body=decode(p.packet)
            body['new_resources']=[];body['retire']=list(field.rules)
            body['lineage']=[dict(before=['work-care-link'],after=['work-care-link'],
                 account='continuing independent material relation')]
            proposals.append(Proposal(episode_id(parent),canonical(body),'independent next formation premise'))
        st=Stage(episode_id(parent),tuple(proposals))
        successor=replace(hist,stages=(*hist.stages,st))
        return successor,(*ad,parent,*proposals,st,successor)
    second=[];third=[]
    for e,f in parents:
        h,ad=extend(root,e,f,ad);second.append(h)
        _,pairs=replay(h,admitted=ad)
        e,f=next((e,f) for e,f in pairs if 'work-care' in e.attained
                 and e.assumption_ids[-1]==key(h.stages[-1].proposals[0].packet))
        hh,ad=extend(h,e,f,ad);third.append(hh)
    return ((root,),tuple(second),tuple(third)),ad

def test_actual_branching_forest_preserves_independent_material_futures(tmp_path,monkeypatch):
    import A20_TEMPORAL_JOINT_COURT as a
    import temporal_method_candidate as incumbent
    monkeypatch.setattr(a,'C',incumbent);monkeypatch.setattr(a.t,'CAND',incumbent)
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra import recipient as r
    from C35_TARGET_FAMILY import capture
    import C129_FORWARD_PROFILE_STAFFING as local
    from mastra.participation import Participation
    from mastra.families import Event
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA
    layers,ad=branches();scope,ts=a.scope((0,1,2,3),2)
    time3,ts3=a.t._time('C140-third',30)
    scope2={**scope,'left_time':scope['right_time'],'right_time':time3}
    entries=tuple(Entrance(k,'C140-conditional-forest',0) for k in (ENTRY_PARENT,ENTRY_NADIA))
    ad=(*ad,*entries);studies=[];findings=[];phases=[];profiles=[];workspaces=[]
    for i,(histories,mode,time) in enumerate(zip(layers,('ALIGNED','OPPOSED','ALIGNED'),
                                (scope['left_time'],scope['right_time'],time3))):
        path=tmp_path/str(i);path.mkdir()
        economy=acquire(path,mode,edition_suffix='-C140-'+str(i))
        s=study(economy);s.learn('XWYZ');s.learn('XWPQ')
        acquired,_,_=issue_followup(economy);s.acquired.append(acquired);s.learn('XWYP')
        finding,qref,sl=source(s,'XWYP');economy['path'].unlink()
        studies.append(s);findings.append(finding);workspaces.append(r._resolve(s,finding)[0].joint_workspace(qref))
        snap=capture(s);axes=tuple((k,s.refs[k],s.meanings[k]) for k in finding.question.axes)
        axis=next(x for x in snap.axes if x.name=='Y')
        event=Event(('Y',),frozenset((v,) for v in axis.states))
        links=tuple(Participation(k,b,event,'controlled local modeled participation')
                    for k,b in (('labor','worker'),('care','worker'),('care','household:child')))
        ad=(*ad,snap,*links);phase_rows=[];profile_rows=[]
        for hist in histories:
            demand=Demand(hist,'worker',qref,finding.receipt.ref,sl,('0','0'),('labor','care'),
                          'controlled common local crosswalk',warrant='conditional continuing need')
            phase=Phase(demand,snap,time,axes,'independently admitted modeled cut date')
            _,pairs=replay(hist,admitted=ad)
            bindings=tuple(local.Binding(sc,links,'controlled exact modeled profile correspondence')
                           for sc in dict.fromkeys(f.scope for _,f in pairs))
            pp=local.Plan(demand,snap,'work-care','worker',axes,bindings,'conditional local staffing')
            ad=(*ad,demand,phase,*bindings,pp);phase_rows.append(phase);profile_rows.append(pp)
        phases.append(tuple(phase_rows));profiles.append(tuple(profile_rows))
    edge_layers=[];registries=[]
    for i,(scope_i,times,indexes) in enumerate(((scope,ts,((0,0),(0,1))),
                                    (scope2,(ts[1],ts3),((0,0),(1,1))))):
        _,p,registry=a.qualify(*workspaces[i:i+2],scope_i,times,
                               fail=('instrument_release_and_route',) if i==0 else ())
        ad=(*ad,p);registries.append(registry);edges=[]
        for x,y in indexes:
            temporal=TemporalPlan(phases[i][x],phases[i+1][y],2,scope_i['population_ref'],p,
                                  'conditional adjacent material date correspondence')
            rule=TransitionRule(temporal,profiles[i][x],profiles[i+1][y],'worker',None,
                                'explicit open fictional development, no observed trajectory')
            ad=(*ad,temporal,rule);edges.append(Edge(x,y,rule))
        edge_layers.append(tuple(edges))
    plan=Plan(tuple(profiles),tuple(edge_layers),'controlled plural material life possibilities')
    owner=local.read;calls=[]
    def counted(s,f,q,**kw):
        calls.append(q);return owner(s,f,q,**kw)
    monkeypatch.setattr(local,'read',counted)
    def run(**kw):
        return read(tuple(studies),tuple(findings),plan,admitted=(*ad,plan),
                    entrances=entries,registries=tuple(registries),**kw)
    with pytest.raises(DiscoveryHold):run(local_budget=4)
    assert not calls
    out=run()
    assert calls==[q for layer in profiles for q in layer]
    assert out.state=='PARTIAL_UNSEARCHED_MATERIAL_FRONTIER'
    assert [leaf.route for leaf in out.leaves]==[(0,0,0),(0,1,1)]
    assert all(leaf.chain.paths for leaf in out.leaves)
    assert out.pairs[0][0].base.profile_readings[0] is out.pairs[0][1].base.profile_readings[0]
    expected=set()
    for i,edges in enumerate(plan.edges):
        for j,row in enumerate(out.locals[i]):
            offered={e.parent for e in edges if e.left==j}
            expected.update((i,j,episode_id(e)) for e in row.base.family.levels[-1] if episode_id(e) not in offered)
    assert {(x.cut,x.plan_index,x.episode) for x in out.unsearched}==expected and expected
    left,rich=out.pairs[0]
    assert 'BLOCKED_IN_MODEL' in {t.successor_material for t in left.base.transitions}
    assert {t.successor_material for t in rich.base.transitions}=={'CONTINGENT'}
    assert all(p.base.temporal['movement'] is None for p in out.pairs[0])
    for leaf in out.leaves:
        index=leaf.route[1];parent=plan.edges[0][index].parent
        assert all(path.nodes[0][0]==parent and path.dated_progression
                   and path.grade=='CONDITIONAL_HISTORY_UNRESOLVED' for path in leaf.chain.paths)
    assert out.selected is out.trajectory_probability is out.individual_transition is None
    assert all(s.calls==0 for s in studies)
