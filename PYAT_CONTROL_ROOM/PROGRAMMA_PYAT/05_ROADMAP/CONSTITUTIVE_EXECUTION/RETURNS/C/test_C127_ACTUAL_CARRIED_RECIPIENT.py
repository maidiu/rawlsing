"""Actual retained C110 nonempty carried receipt -> C126/C98/C6 counterhistory.
Generated B08 fixture only. D89's previous work-care court remains unchanged.
"""
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C35_TARGET_FAMILY import capture
from C73_RELATIONAL_POSITIONS import fields
from C75_PARTICIPATION_BRIDGE import prepare as bridge_prepare
from C80_COMMON_COHORT_CONTRAST import Query,Comparison
from C93_SITUATED_OPPORTUNITIES import prepare as opportunities,dependencies as root_dependencies
from C94_SITUATED_REPRODUCTION import prepare as courses,receive as course_receive,dependencies as course_dependencies
from C95_SITUATED_ACCESS_REVISION import Answer,Batch,prepared_dependencies,resolve
from C97_SITUATED_PARTICIPATION import Condition,Search,prepare,receive,dependencies
from C102_COHORT_DISTRIBUTION import Request
from C103_CONDITIONAL_COHORT import Request as Conditional,read as conditional_read
from C104_JOINT_INQUIRY import Inquiry,Question,Receipt
from C107_JOINED_ACCESS import prepare as joined_prepare,revised_components,_scope_transport
from C108_RECONSTRUCTION import Plan as AccessPlan
from C110_JOINT_REGENERATION import Plan,advance,JointHold
from C126_RECEIPT_CONDITIONED_RECIPIENT import read,COMPLETE
from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture
from test_C110_ACTUAL_RETAINED_COURT import _retained_finding
from test_C102_RETAINED_ACQUISITION import retained_study
from mastra.families import match,Held,Event

LIMITS=dict(check_budget=2000000,package_budget=4096,join_budget=4096)

def problem(owner):
    # The actual C99 field has an independently provided elder claim with
    # the work:care:other:elder course, unlike D89's worker-only claim.
    source,ad=fixture(None)
    elder=next(n for n in source.needs if n.key=='elder')
    source=replace(source,needs=(elder,));ad=(*ad,source)
    p=courses(source,admitted=ad);ad=(*ad,*course_dependencies(p))
    snapshot=capture(owner);axes={a.name:a for a in snapshot.axes}
    conditions=tuple(Condition(k,t,'worker',tick,tick,('worker',),
        match(**{k:axes[k].states[-1]}),((k,axes[k].ref,axes[k].reading),),
        'controlled institutional role correspondence',component)
        for k,t,tick,component in (('Y','labor',6,'work'),('P','assist',7,'household')))
    # C97 and C75 require an independently bound claimant on EVERY
    # alternative. The elder is the beneficiary, not a worker. This
    # full-domain requirement is deliberately neutral about elder repertoire.
    conditions+= (Condition('elder-profile','assist','beneficiary',7,7,('work:elder',),
        Event(('P',),frozenset((v,) for v in axes['P'].states)),
        (('P',axes['P'].ref,axes['P'].reading),),
        'controlled elder claimant participation, no measured role inference','work'),)
    search=Search(p,snapshot,conditions,1,(('Y',),('P',),('Y','P')),((),('company',)),'controlled frame')
    ad=(*ad,snapshot,*conditions,search);prepared=prepare(owner,search,admitted=ad)
    ad=(*ad,*dependencies(prepared));intent=receive(owner,prepared,admitted=ad,warrant='controlled source correspondence')
    ad=(*ad,intent);bridge=bridge_prepare(owner,intent,admitted=ad)
    ad=(*ad,bridge,*(m for _,_,m in bridge.correspondence))
    queries=(Query('base',('elder',),1,(),'elder provision'),
             Query('withdrawn',('elder',),1,('company',),'elder provision under withdrawal'))
    comp=Comparison(bridge,queries,'controlled finite law')
    ad=(*ad,*queries,comp)
    pos=course_receive(bridge.intent.derivation.search.courses,admitted=ad,
                        withdrawals=intent.withdrawals,warrant='controlled material course')
    ad=(*ad,pos);request=Request(comp,pos,'controlled joint inquiry');ad=(*ad,request)
    conditional=Conditional(request,'fixed constitution');ad=(*ad,conditional)
    raw=conditional_read(owner,conditional,admitted=ad,table_budget=2048,package_budget=512,pair_budget=512)
    assert raw.state=='COMPLETE_BOUNDED_CONDITIONAL_COHORT'
    unknown=tuple((scope,k) for scope,_,keys in raw.views for k in keys)
    questions=tuple(Question('emp'+str(i),'empirical',a,'controlled offered counts')
                    for i,a in enumerate(intent.offers))
    questions+=tuple(Question('acc'+str(i),'access',k,'controlled offered access')
                     for i,k in enumerate(unknown))
    inquiry=Inquiry(conditional,questions,'controlled actual retained inquiry')
    ad=(*ad,*questions,inquiry)
    root=intent.joined;work=next(c for c in root.components if c.identities.component=='work')
    answer=Answer('labor',6,'worker','other',False,'controlled dated work denial','exact same role')
    batch=Batch(work.terminal,(answer,),'independent access revision');ad=(*ad,answer,batch)
    joined=joined_prepare(owner,inquiry,admitted=ad,batches=(('work',batch),))
    assert joined.state=='COMPLETE_BOUNDED_JOINED_ROLE_RELATIONS'
    ad=(*ad,joined,*joined.relations)
    revision=dict(joined.revisions)['work'];ad=(*ad,*prepared_dependencies(revision))
    after=opportunities(revision.search,admitted=ad);ad=(*ad,*root_dependencies(after))
    resolved=resolve(revision,after,admitted=ad);ad=(*ad,resolved)
    warrant='controlled reconstructed joined field'
    regenerated=(('work',after),)
    components=revised_components(owner,joined,regenerated,admitted=ad,warrant=warrant)
    ad=(*ad,*components,*(c.terminal for c in components))
    maps=tuple(_scope_transport(fields(a.terminal,admitted=ad),fields(b.terminal,admitted=ad))
               for a,b in zip(root.components,components))
    historical=root.historical_compatibility
    if historical is not None:
        rows=tuple(replace(row,choices=tuple(replace(q,scope=m[q.scope]) for q,m in zip(row.choices,maps)))
                   for row in historical.rows)
        historical=replace(historical,rows=rows,warrant='controlled transported lineage')
        ad=(*ad,historical)
    revised_root=replace(root,components=components,historical_compatibility=historical,warrant=warrant)
    ad=(*ad,revised_root)
    access=AccessPlan(joined,regenerated,revised_root,warrant)
    return access,(*ad,access),inquiry,answer

def complete(old,new,plan,ad):
    for _ in range(96):
        step=advance(old,new,plan,admitted=ad,**LIMITS)
        if not step.pending:return step,ad
        # Controlled fixture admits the exact derived objects, not native facts.
        ad=(*ad,*step.pending)
    pytest.fail('unresolved actual C110 stage budget')

def test_actual_carried_receipt_changes_same_qualified_course_not_source(tmp_path,monkeypatch):
    from B08_ECONOMY_FIXTURE import issue_followup,Resolver
    from rawlsing_next.pre553_saved_durable_delivery import open_country_product
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    from mastra.test_cycle import study as make_study
    from C98_SITUATED_RETAINED_FAMILY import (Search as Retained,prepare as retained_prepare,
        dependencies as retained_dependencies,bind,bound_dependencies,Entrance,entrances)
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE
    economy,old=retained_study(tmp_path)
    access,ad,inquiry,answer=problem(old)
    fresh=issue_followup(economy,targets=tuple('XWYP'))[0]
    # Independent resolver custody on each live retained Study, same exact source.
    old_resolver=old.cold._resolver;old_record=old_resolver.record
    independent=Resolver(old_record);cold=old.cold
    newcold=open_country_product(cold._closure.root_path,expected_root=cold._question_root(),
        expected_release_ref=cold._closure.release_identities[0].release_ref,country_receipt=economy['receipt'],
        workload=cold._workload,resolver=independent,host=cold._host,purpose=cold._purpose)
    new=make_study(dict(economy,cold=newcold));new.learn('XWYZ');new.learn('XWPQ');new.acquired.append(fresh);new.learn('XWYP')
    assert old.cold._resolver is not new.cold._resolver
    economy['path'].unlink()
    snapshot=capture(new);ad=(*ad,snapshot)
    # Two opposed, separately admitted modeled receipt sets. The first is
    # discharged by the exact C95 answer; the second remains unresolved in
    # the constitution and must survive both transport stages.
    retired=next(q for q in inquiry.questions if q.kind=='access' and q.target[-1]=='common-work:other')
    residual=next(q for q in inquiry.questions if q.kind=='access' and q.target[-1]=='work:care:other:elder')
    settled=Receipt(inquiry,retired,False,'controlled exact denial','same dated role')
    outputs={};first_bound=None;first_finding=None
    for value in (True,False):
        carried=Receipt(inquiry,residual,value,'controlled independent residual receipt '+str(value),'same scoped grant')
        plan=Plan(access,snapshot,(settled,carried),'controlled joint reconstruction')
        full=(*ad,settled,carried,plan)
        final,full=complete(old,new,plan,full)
        assert final.state in COMPLETE and not final.conflicts
        assert final.discharged==((settled,False),) and len(final.carried)==1
        assert final.carried[0][0]==carried and len(final.empirical_step.carried)==1
        intent=final.empirical_step.inquiry.base.base.comparison.prepared.intent
        cp=intent.derivation.search.courses
        finding,qref,sl=_retained_finding(new,'XWYP')
        search=Retained(cp,'elder',qref,finding.receipt.ref,('0','0'),
            'controlled elder-course source correspondence; no individual profile linkage',sl,(),intent.withdrawals,
            'controlled retained recipient')
        full=(*full,search);p=retained_prepare(search,admitted=full)
        assert p.state=='COMPLETE_BOUNDED_RETAINED_COURSES'
        full=(*full,*retained_dependencies(p));b=bind(new,finding,p,admitted=full)
        full=(*full,*bound_dependencies(b));by_entrance={}
        for entrance in (ENTRY_PARENT,ENTRY_NADIA):
            e=Entrance(entrance,'C127-carried-elder',0);bound=(*full,e)
            specs=entrances(b,e,admitted=bound);bound=(*bound,*specs)
            from C128_PROFILE_COURSE_RECIPIENT import Correspondence,read as profile_read
            profile_spec=Correspondence(b,'elder','work:elder',finding.receipt.ref,
                    tuple((k,new.refs[k],new.meanings[k]) for k in finding.question.axes),
                    'controlled hypothetical claimant profile, not respondent identity')
            profile=profile_read(old,new,plan,finding,b,profile_spec,
                    admitted=(*bound,profile_spec),entrance=e,c6=specs,**LIMITS)
            assert profile.state=='COMPLETE_BOUNDED_PROFILE_STAFFING'
            relevant=[x for x in profile.profiles if not x.withdrawn and 'work:care:other:elder' in x.course]
            assert relevant and (any(x.upper for x in relevant) is value)
            out=profile.receipt_conditioned
            assert out.state=='COMPLETE_BOUNDED_RECEIPT_CONDITIONED_COURSES'
            assert out.profile_conditioned_support is None and out.selected is out.probability is None
            target=[x for x in out.support if not x.withdrawn and 'work:care:other:elder' in x.course]
            assert target and all(x.upper is value for x in target)
            for _,_,reading in out.retained.results:
                for c in reading.cases:
                    assert c.provision.entrances and not c.provision.withheld
                    for packet,world in c.provision.entrances:
                        assert packet.material()['world_or_actor_issuer'] is None
                        assert world.step['state']==HELD_WORLD_STATE and not world.step['cells']
            by_entrance[entrance]=out
            if value and entrance==ENTRY_PARENT:
                first_bound=(plan,b,bound,e,specs,carried,profile_spec);first_finding=finding
        outputs[value]=by_entrance
    # Identical constitution, finding and raw source law; only the separately
    # received residual grant constraints change. No profile renormalization.
    def raw_signature(out):
        return tuple((path,w,tuple((c.field_scope,c.empirical_source,c.law,c.material,
            tuple(packet.ref for packet,_ in c.provision.entrances)) for c in row.cases))
            for path,w,row in out.retained.results)
    for entrance in (ENTRY_PARENT,ENTRY_NADIA):
        assert raw_signature(outputs[True][entrance])==raw_signature(outputs[False][entrance])
    plan,b,bound,e,specs,carried,profile_spec=first_bound
    with pytest.raises((JointHold,DiscoveryHold)):
        read(old,new,plan,first_finding,b,admitted=tuple(x for x in bound if x!=carried),
             entrance=e,c6=specs,**LIMITS)
    wrong=replace(settled,value=True);conflict=replace(plan,receipts=(wrong,carried))
    out=advance(old,new,conflict,admitted=(*bound,wrong,conflict),**LIMITS)
    assert out.state=='INCONSISTENT_ACCESS_RECEIPT' and out.empirical_step is None
    # Old-only revocation after C110 completes but before the C126 result:
    # the current new retained finding and C98 read remain valid.
    import C98_SITUATED_RETAINED_FAMILY as retained_owner
    original_read=retained_owner.read;seen=[]
    def revoke_after_c98(*args,**kwargs):
        got=original_read(*args,**kwargs);seen.append('actual C98 read')
        old_resolver.record=replace(old_record,currentness='REVOKED')
        return got
    try:
        with monkeypatch.context() as m:
            m.setattr(retained_owner,'read',revoke_after_c98)
            with pytest.raises((Held,JointHold,DiscoveryHold,WorkloadAdmissionError)):
                read(old,new,plan,first_finding,b,admitted=bound,entrance=e,c6=specs,**LIMITS)
        assert seen==['actual C98 read']
    finally:old_resolver.record=old_record
    # Second fault occurs AFTER successful C126 and actual profile solve,
    # so its old-source closure cannot rely on C126's completed guard.
    import C128_PROFILE_COURSE_RECIPIENT as profile_owner
    original_project=profile_owner._project;seen=[]
    def revoke_after_profile(*args,**kwargs):
        got=original_project(*args,**kwargs);seen.append('actual profile projection')
        old_resolver.record=replace(old_record,currentness='REVOKED')
        return got
    try:
        with monkeypatch.context() as m:
            m.setattr(profile_owner,'_project',revoke_after_profile)
            with pytest.raises((Held,JointHold,DiscoveryHold,WorkloadAdmissionError)):
                profile_owner.read(old,new,plan,first_finding,b,profile_spec,
                    admitted=(*bound,profile_spec),entrance=e,c6=specs,**LIMITS)
        assert seen
    finally:old_resolver.record=old_record
    assert capture(new)==snapshot and old.calls==new.calls==0
