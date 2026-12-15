"""Actual retained C6 -> exact receiver pins -> common historical policy."""
from dataclasses import replace
import pytest
from mastra.field import Field,Activity,Record
from mastra.families import Event,match,Held
from mastra.participation import Correspondence,Participation
from mastra.horizon import Notice
from mastra import recipient as r
from C26_INTERPENETRATION import Binding,Conjunction
from C30_JOINED_READER import assemble
from C31_HORIZON_PARTICIPATION import Premise,describe
from compound_profile_recipient import ProfileBinding
from c6_provision_replay import PinnedEntrance
from C39_PROFILE_POLICY import PolicyProfilePremise,prepare,read
from C33_BLOCK_LAW import Information
from test_actual_retained_compound import fixture


def policy(e,out,news):
    s=e.s;basis=s.evidence()[0]; arms=[];bindings=[]
    owner,q=r._resolve(s,e.finding)
    for i in range(2):
        a=Field('work',str(i),3,{'hours':1,'income':0},(
            Activity('entry',0,('p',),'arrival'),
            Activity('a',2,('p','firm'),'work permit',uses={'hours':1},yields={'income':1},admitted=i==0,veto=('firm',)),
            Activity('apply',3,('p','office'),'income recognized',requires={'income':1})))
        b=Field('care',str(i),3,{'time':1,'pay':0},(
            Activity('b',2,('person','bureau'),'care permit',uses={'time':1},yields={'pay':1},admitted=i==1,veto=('bureau',)),))
        x=Binding(a.scope,(('hours','hour'),('income','income')),(('entry','entry'),('a','a'),('apply','apply')),(('p','p'),('firm','firm'),('office','office')),(),'work identity')
        y=Binding(b.scope,(('time','hour'),('pay','income')),(('b','b'),),(('person','p'),('bureau','bureau')),(),'care identity')
        c=Conjunction('joint',str(i),3,(x,y),'matched resources and bearers')
        rec=Record(a.scope,0,(('entry',True),),'baseline')
        def model(f,act,role,k,extra=()):
            return Correspondence(basis,f.scope,((k,s.refs[k],s.meanings[k]),),(Participation(act,role,match(**{k:r.canonical_json('1')}),'baseline profile '+k),*extra),'common modeled frame')
        anchor=Participation('apply','p',Event(('Y',),frozenset((r.canonical_json(v),) for v in ('0','1'))),'explicit prospective bearer')
        m,n=model(a,'a','p','Y',(anchor,)),model(b,'b','person','P')
        j=assemble(s,(a,b),c,((rec,()),(None,())),(m,n),admitted=(c,x,y,rec,m,n));arms.append(j)
        bindings.append(ProfileBinding(r.Situated('p',j.field.scope,q.ref,'explicit source crosswalk',('0','0'),('apply',)),'apply','common prospective profile premise'))
    notices=(Notice(news,'office','independent public notice',('A','B')),)
    p=Premise(tuple(map(describe,arms)),basis,tuple((k,'office') for k in ('entry','a','b','apply')),notices,0,'matched acts and jurisdiction','same bearer','fixed modeled baseline profile')
    entries=tuple(PinnedEntrance(p,p.ref,0) for p,_ in out.recipient.alternatives[0].provision.entrances)
    spec=PolicyProfilePremise(p,tuple(bindings),entries,'same hypothetical profile across all arms, not actor identity')
    admitted=(spec,p,*notices,*bindings,*(a.history.record for a in arms),*(a.correspondence for a in arms))
    demands={'service':(('a',),('b',))}
    planned=prepare(s,e.finding,arms,spec,demands,admitted=admitted)
    admitted=(*admitted,planned,*(c.policy for c in planned.candidates),*(m for c in planned.candidates for m in c.models))
    return arms,planned,admitted,demands


def test_actual_retained_profile_policy(tmp_path):
    e=fixture(tmp_path,'ALIGNED');out=e.read();s=e.s
    arms,plan,ad,demands=policy(e,out,1)
    result=read(s,e.finding,arms,plan,demands,minimum=1,admitted=ad,robust_budget=8)
    by_ref={g.packet_ref:g for g in result.recipient}
    grades={tuple(c['candidate_state'] for c in p.material()['hypothetical_joint_configuration'])[-2:]:by_ref[p.ref].support for p,_ in out.recipient.alternatives[0].provision.entrances}
    assert grades=={('0','0'):'IMPOSSIBLE',('1','1'):'ALL_COHORTS'}
    assert all(g.material_guaranteed_roles==1 for g in result.recipient)
    assert all(g.robust_support==('ONE_POLICY_ALL_COHORTS' if g.support=='ALL_COHORTS' else 'NO_ONE_POLICY') for g in result.recipient)
    default=read(s,e.finding,arms,plan,demands,minimum=1,admitted=ad)
    assert all(g.robust_support is None for g in default.recipient)
    late,lp,la,d=policy(e,out,3)
    blocked=read(s,e.finding,late,lp,d,minimum=1,admitted=la,robust_budget=8)
    assert all(g.material_guaranteed_roles==0 and g.support=='IMPOSSIBLE' and g.robust_support=='NO_ONE_POLICY' for g in blocked.recipient)
    withdrawn=read(s,e.finding,arms,plan,demands,minimum=1,admitted=ad,withdrawn=('firm',),robust_budget=8)
    assert all(g.material_guaranteed_roles==0 and g.support=='IMPOSSIBLE' and g.robust_support=='NO_ONE_POLICY' for g in withdrawn.recipient)
    assert s.calls==1 and not e.e['path'].exists()
    with pytest.raises(Held,match='unadmitted derived policy'):
        read(s,e.finding,arms,plan,demands,minimum=1,admitted=ad[:-1])
    with pytest.raises(Held,match='overbudget'):
        read(s,e.finding,arms,plan,demands,minimum=1,admitted=ad,packet_budget=1)


def test_actual_opposed_retained_profiles_have_no_secure_course(tmp_path):
    e=fixture(tmp_path,'OPPOSED',recorded=True);out=e.read();s=e.s
    arms,plan,ad,demands=policy(e,out,1)
    result=read(s,e.finding,arms,plan,demands,minimum=1,admitted=ad,robust_budget=8)
    assert all(g.material_guaranteed_roles==1 and g.support=='IMPOSSIBLE' and g.robust_support=='NO_ONE_POLICY' for g in result.recipient)
    assert len(result.recipient)==2 and s.calls==1 and not e.e['path'].exists()


def test_c39_actual_retained_common_policy_is_separate_and_cold(tmp_path):
    e=fixture(tmp_path,'ALIGNED');out=e.read();s=e.s
    arms,plan,ad,demands=policy(e,out,1)
    specs=tuple((c.packet_ref,Information(c.policy,(('common',('Y',)),),
                                        0,('office',),'prospective public baseline'))
                for c in plan.candidates)
    admitted=(*ad,*(spec for _,spec in specs))
    result=read(s,e.finding,arms,plan,demands,minimum=1,admitted=admitted,
                offers=(('Y',),),robust_budget=32,information_by_packet=specs)
    grades={g.packet_ref:g for g in result.recipient}
    research=dict(result.research)
    for ref,g in grades.items():
        assert g.robust_support==research[ref].robust.conclusion
        assert not hasattr(g,'information') and not hasattr(g,'policy')
        if g.support=='ALL_COHORTS':
            assert g.robust_support=='ONE_POLICY_ALL_COHORTS'
            assert tuple(x.offers for x in research[ref].information.minimal)==((),)
        else:
            assert g.support=='IMPOSSIBLE'
            assert g.robust_support=='NO_ONE_POLICY'
            assert not research[ref].information.minimal
    plain=read(s,e.finding,arms,plan,demands,minimum=1,admitted=ad)
    assert all(g.robust_support is None for g in plain.recipient)
    assert [g.support for g in plain.recipient]==[g.support for g in result.recipient]
    ref,spec=specs[0]
    with pytest.raises(Held,match='unadmitted or unmatched'):
        read(s,e.finding,arms,plan,demands,minimum=1,admitted=ad,
             offers=(('Y',),),robust_budget=32,information_by_packet=((ref,spec),))
    late=replace(spec,available_at=1)
    with pytest.raises(Held,match='unadmitted or late'):
        read(s,e.finding,arms,plan,demands,minimum=1,admitted=(*ad,late),
             offers=(('Y',),),robust_budget=32,information_by_packet=((ref,late),))
    with pytest.raises(Held,match='unadmitted or unmatched'):
        read(s,e.finding,arms,plan,demands,minimum=1,admitted=admitted,
             offers=(('Y',),),robust_budget=32,information_by_packet=((ref,spec),(ref,spec)))
    assert s.calls==1 and not e.e['path'].exists()
