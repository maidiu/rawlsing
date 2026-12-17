"""Actual retained C139/C143/C155 reader; source-local account variation without path duplication."""
import json
from dataclasses import replace
import pytest
from C115_BECOMING_FORMATIONS import episode_id,decode
from C124_FORWARD_RECIPIENT import Demand,Entrance,replay
from C133_TEMPORAL_FORMATION_RECIPIENT import Phase,Plan as TemporalPlan
from C134_PROFILE_TEMPORAL_PATH import TransitionRule
from C139_BRANCHING_PROFILE_LIFE import Edge,Plan
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_C140_ACTUAL_BRANCHING_PROFILE_LIFE import branches,source

def test_actual_screened_branching_forest(tmp_path,monkeypatch):
    import A20_TEMPORAL_JOINT_COURT as a
    import temporal_method_candidate as incumbent
    monkeypatch.setattr(a,'C',incumbent);monkeypatch.setattr(a.t,'CAND',incumbent)
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer
    from B125_SEMANTIC_ORIGINATION import encode
    from test_B128_SEMANTIC_BRIDGE import hypotheses
    from C141_FRONTIER_FORMATION_CONTINUATION import Plan as OriginPlan,originate
    from C143_SCREENED_FORMATION_RECIPIENT import Request
    from C117_COMPOUND_FORMATION_INQUIRY import ScopedAssociation
    from C155_SCREENED_BRANCHING_LIFE import Binding as ScreenBinding,read as screened_forest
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
    ad=(*ad,*entries);studies=[];findings=[];phases=[];profiles=[];workspaces=[];lineages=[]
    def science_transport(q):
        x=json.loads(q['prompt'].split('\nPacket:\n',1)[1])
        if x['previous_rivals']:packet=dict(rivals=[],reason='Retain local rivals')
        else:
            g=next(v for v in x['configurations'] if v.get('kind')=='UNOBSERVED_BRIDGE'
                   and set(v['scope'])=={'Y','P'})
            packet=hypotheses(g,{k:x['roles'][k]['states'] for k in ('Y','P')})
        return dict(text=json.dumps(packet),model='generated-test-transport',usage=None)
    for i,(histories,mode,time) in enumerate(zip(layers,('ALIGNED','OPPOSED','ALIGNED'),
                                (scope['left_time'],scope['right_time'],time3))):
        path=tmp_path/str(i);path.mkdir()
        economy=acquire(path,mode,edition_suffix='-C140-'+str(i))
        s=study(economy);s.learn('XWYZ');s.learn('XWPQ')
        if i<2:
            model=ModelProposer(science_transport,model='fixture',provider='test',series='C156-science-'+str(i),
                  authorize=lambda d:'generated-only-test-decision',receipt_sink=lambda x:None,max_calls=2)
            result=s.pursue_semantic_science(model,rounds=2,authorized_offers=(('Y','P'),),
                  issuer=lambda q:issue_followup(economy,targets=q)[0],jobs=1,scan_budget=48,bridge_budget=64,
                  higher_budget=0,max_signals=32,timeout_ms=10000)
            lineages.append(result['history'])
            assert len(result['history'])==2 and len(result['history'][-1]['active'])==2
        if tuple('XWYP') not in s.panels:
            s.acquired.append(issue_followup(economy,targets=tuple('XWYP'))[0]);s.learn('XWYP')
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
    ad=(*ad,plan);bindings=[];grants_by_cut={};entered=[]
    # Rich branch only: two independently originated normalized account
    # menus at different local scientific sources. The poor sibling remains
    # explicitly unscreened, but its modeled life is not deleted.
    for cut in (1,2):
        edge=next(e for e in plan.edges[cut-1] if e.right==1)
        previous=profiles[cut-1][edge.left];recipient=profiles[cut][edge.right]
        stage=recipient.demand.history.stages[-1]
        origin=OriginPlan(previous.demand.history,previous.snapshot,encode(lineages[cut-1]),
                          (edge.parent,),'controlled independent scientific-material inquiry',
                          timeout_ms=10000,normalized=True)
        def material_transport(q):
            x=json.loads(q['prompt'].split('\nPacket:\n',1)[1])
            ids=tuple(v['id'] for v in x['empirical']['frozen_rivals'])
            assert x['material']['parent']==edge.parent and len(ids)==2
            entered.append((cut,edge.parent,ids))
            return dict(text=json.dumps(dict(formations=[
                    dict(name=n,edit=decode(p.packet)) for n,p in zip(('F1','F2'),stage.proposals)],
                associations=[dict(rival_id=ids[j],formation_name=n,rationale='controlled local explanation '+str(j))
                              for j,n in ((0,'F1'),(1,'F1'),(0,'F2'))])),
                model='generated-test-transport',usage=None)
        bank=[]
        model=ModelProposer(material_transport,model='fixture',provider='test',series='C156-material-'+str(cut),
                authorize=lambda d:'generated-only-test-decision',receipt_sink=bank.append,max_calls=1)
        ad=(*ad,origin)
        result=originate(studies[cut-1],origin,model,admitted=ad)
        joint=next(v.joint for v in result.opportunities if v.parent==edge.parent)
        assert joint is not None and model.attempts==1 and bank
        grants=tuple(ScopedAssociation(joint,replace(e,warrant='independently admitted local account'))
                     for e in joint.associations)
        req=Request(origin,joint,stage,recipient,stage.observations,(),
                    'controlled exact adjacent recipient correspondence',grants)
        binding=ScreenBinding(cut,1,req)
        grants_by_cut[cut]=grants;bindings.append(binding)
        ad=(*ad,joint,*grants,req,binding)
    assert len(entered)==2
    owner=local.read;calls=[]
    def counted(s,f,q,**kw):
        calls.append(q);return owner(s,f,q,**kw)
    monkeypatch.setattr(local,'read',counted)
    def run(admission=ad,screen_bindings=tuple(bindings),**kw):
        return screened_forest(tuple(studies),tuple(findings),plan,admitted=admission,
                    bindings=screen_bindings,entrances=entries,registries=tuple(registries),**kw)
    with pytest.raises(DiscoveryHold):run(local_budget=4)
    assert not calls
    combined=run();out=combined.forest
    assert combined.state=='COMPLETE_BOUNDED_PATH_EVIDENCE'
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
    screens=dict(combined.screens)
    assert set(screens)=={(1,1),(2,1)}
    assert all(s.local is out.locals[k[0]][k[1]] for k,s in screens.items())
    assert all(len(s.screened.formations)==2 and len(s.screened.accounts)==3 for s in screens.values())
    assert screens[1,1].screened.empirical!=screens[2,1].screened.empirical
    rich=[p for p in combined.paths if out.leaves[p.leaf].route[1]==1 and not p.stopped]
    poor=[p for p in combined.paths if out.leaves[p.leaf].route[1]==0 and not p.stopped]
    assert rich and poor
    assert all(p.state=='ALL_OFFERED_SUCCESSOR_SCREENS_RETAINED' for p in rich)
    assert all(p.state=='PARTIAL_OR_HELD_SUCCESSOR_SCREENING' for p in poor)
    for p in rich:
        for row in p.nodes[1:]:
            screen=screens[row.cut,row.index]
            assert screen.episodes[row.screened_episode_index].episode==row.episode
            for j,js in row.witness_indices:
                assert all(screen.local.profiles[j].witnesses[k].episode==row.episode for k in js)
    assert any(len(screens[1,1].episodes[p.nodes[1].screened_episode_index].accounts)==2 for p in rich)
    before=tuple(s.calls for s in studies)
    calls.clear()
    # Earlier account withdrawal changes exactly that screen; later source
    # account law, common middle witness and all modeled paths stay.
    reduced=tuple(v for v in ad if v!=grants_by_cut[1][0])
    again=run(reduced);later=dict(again.screens)
    assert calls==[q for layer in profiles for q in layer]
    assert again.paths==combined.paths
    assert again.forest==combined.forest
    assert len(later[1,1].screened.accounts)==2 and len(later[2,1].screened.accounts)==3
    assert later[2,1].screened.relation==screens[2,1].screened.relation
    assert again.selected is again.trajectory_probability is again.actor_state_transition is None
    assert tuple(s.calls for s in studies)==before and len(entered)==2
    with pytest.raises(DiscoveryHold):
        run(screen_bindings=(bindings[0],bindings[0]))

