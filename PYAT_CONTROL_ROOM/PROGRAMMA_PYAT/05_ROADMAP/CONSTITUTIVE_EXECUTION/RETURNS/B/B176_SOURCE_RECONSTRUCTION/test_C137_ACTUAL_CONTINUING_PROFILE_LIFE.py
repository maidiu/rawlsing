"""Actual 3 independent retained waves; C136 reads each local cut once."""
from dataclasses import replace
import pytest
from C124_FORWARD_RECIPIENT import Demand,Entrance,replay
from C133_TEMPORAL_FORMATION_RECIPIENT import Phase,Plan as TemporalPlan
from C134_PROFILE_TEMPORAL_PATH import TransitionRule
from C136_CONTINUING_PROFILE_LIFE import Plan,read
from test_C133_TEMPORAL_FORMATION_RECIPIENT import second_stage
from test_C124_FORWARD_RECIPIENT import material,source

def test_three_live_retained_waves_and_one_local_read_per_cut(tmp_path,monkeypatch):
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
    h,ad,_=material();h2,ad=second_stage(h,ad);h3,ad=second_stage(h2,ad)
    scope,ts=a.scope((0,1,2,3),2)
    time3,ts3=a.t._time('C137-third',30)
    scope2={**scope,'left_time':scope['right_time'],'right_time':time3}
    entries=tuple(Entrance(k,'C137-conditional-life',0) for k in (ENTRY_PARENT,ENTRY_NADIA))
    ad=(*ad,*entries);studies=[];findings=[];phases=[];profiles=[];workspaces=[];economies=[]
    for i,(hist,mode,time) in enumerate(zip((h,h2,h3),('ALIGNED','OPPOSED','ALIGNED'),
                            (scope['left_time'],scope['right_time'],time3))):
        path=tmp_path/str(i);path.mkdir()
        e=acquire(path,mode,edition_suffix='-C137-'+str(i))
        s=study(e);s.learn('XWYZ');s.learn('XWPQ')
        acquired,_,_=issue_followup(e);s.acquired.append(acquired);s.learn('XWYP')
        finding,qref,sl=source(s,'XWYP');e['path'].unlink()
        dem=Demand(hist,'worker',qref,finding.receipt.ref,sl,('0','0'),('labor','care'),
                   'controlled local role crosswalk',warrant='conditional continuing need')
        snap=capture(s);axes=tuple((k,s.refs[k],s.meanings[k]) for k in finding.question.axes)
        phase=Phase(dem,snap,time,axes,'controlled material cut date')
        axis=next(x for x in snap.axes if x.name=='Y')
        event=Event(('Y',),frozenset((v,) for v in axis.states))
        links=tuple(Participation(k,b,event,'controlled local modeled participation')
                    for k,b in (('labor','worker'),('care','worker'),('care','household:child')))
        _,pairs=replay(hist,admitted=ad)
        bindings=tuple(local.Binding(sc,links,'controlled role/profile correspondence')
                       for sc in dict.fromkeys(f.scope for _,f in pairs))
        plan=local.Plan(dem,snap,'work-care','worker',axes,bindings,'controlled local profile plan')
        ad=(*ad,dem,snap,phase,*links,*bindings,plan)
        studies.append(s);findings.append(finding);phases.append(phase);profiles.append(plan);economies.append(e)
        workspaces.append(r._resolve(s,finding)[0].joint_workspace(qref))
    rules=[];registries=[]
    for i,(s,times) in enumerate(((scope,ts),(scope2,(ts[1],ts3)))):
        _,p,registry=a.qualify(*workspaces[i:i+2],s,times,
                             fail=('instrument_release_and_route',) if i==0 else ())
        temporal=TemporalPlan(phases[i],phases[i+1],2,s['population_ref'],p,
                              'controlled adjacent temporal material use')
        rule=TransitionRule(temporal,profiles[i],profiles[i+1],'worker',None,
                           'explicit open hypothetical development, no observation of trajectory')
        rules.append(rule);registries.append(registry);ad=(*ad,p,temporal,rule)
    plan=Plan(tuple(rules),'controlled continuing fictional life')
    actual_read=local.read;calls=[]
    def counted(s,f,q,**kw):
        calls.append(q)
        return actual_read(s,f,q,**kw)
    monkeypatch.setattr(local,'read',counted)
    def run():
        return read(tuple(studies),tuple(findings),plan,admitted=(*ad,plan),entrances=entries,
                    registries=tuple(registries))
    out=run()
    assert calls==profiles
    assert out.state=='COMPLETE_BOUNDED_CONDITIONAL_LIFE_PATHS' and out.paths
    assert out.pairs[0].base.temporal['state']=='NONCOMPARABLE__NO_MOVEMENT'
    assert out.pairs[1].base.temporal['state']=='OBSERVED_RAW_JOINT_REDISTRIBUTION'
    assert out.pairs[0].base.profile_readings[1] is out.pairs[1].base.profile_readings[0]
    assert all(len(p.nodes)==len(p.staffings)==3 and len(p.transitions)==2 for p in out.paths)
    assert all(p.grade=='CONDITIONAL_HISTORY_UNRESOLVED' for p in out.paths)
    assert all(w.episode==p.nodes[i][0] for p in out.paths for i,rows in enumerate(p.staffings) for w in rows)
    assert out.individual_transition is out.trajectory_probability is out.selected is None
    assert all(s.calls==0 for s in studies)
    # Revocation of the middle retained source cannot be hidden by reuse of
    # the successful earlier operation.
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralAlgebraError
    middle=economies[1]['resolver'];old=middle.record
    try:
        middle.record=replace(old,currentness='REVOKED')
        with pytest.raises((ValueError,WorkloadAdmissionError,S04GeneralAlgebraError)):run()
    finally:middle.record=old
