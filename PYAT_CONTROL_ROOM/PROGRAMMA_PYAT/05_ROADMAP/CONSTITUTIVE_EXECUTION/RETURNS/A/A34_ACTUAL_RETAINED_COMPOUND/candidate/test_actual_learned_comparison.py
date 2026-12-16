"""Generated actual retained origin discovery and live I07 dated target models.
No pooled observations, inferred practice, causal truth or actor admission.
"""
from dataclasses import replace
from fractions import Fraction as F
from time import perf_counter
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study
from mastra.field import Field, Activity, Record
from mastra.families import Basis, Bound, Event, Held, match
from mastra.participation import Correspondence, Participation, PracticeAnalogy
from C35_TARGET_FAMILY import Axis, Clock, Map, Source, Premise as TargetPremise, capture, bind_native
from C41_PRACTICE_CHANGE import Arm, AxisMap, Premise, DiscoverySpec, OriginSpec, Identity, Menu, Pattern, prepare_learned, read_learned
from test_D17_native_target_family import relation_bundle
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_source_relations import SourceRelationResolver, SourceRelationError
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError

CODES=tuple(canonical_json(str(i)) for i in (0,1))


def origin(path,mode,suffix):
    path.mkdir();e=acquire(path,mode,edition_suffix=suffix);s=study(e)
    s.learn(('X','Y'))
    cold,_,_=issue_followup(e,targets=('Y','P'));s.acquired.append(cold)
    s.learn(('Y','P'));e['path'].unlink()
    return s,e


def target(pair,epoch,practice_report):
    """Two explicit full-coverage hypotheses. No measured overlap or pairing."""
    b=Basis('hypothetical '+epoch,epoch,'modeled finite counts','admitted coding and full coverage',('modeled-frame-'+epoch,16))
    axes=(Axis('pos','pos:'+epoch,'modeled resource position',CODES),
          Axis('R','report:'+epoch,'modeled reported orientation',CODES),
          Axis('B','outcome:'+epoch,'second reported orientation',CODES),
          Axis('A','practice:'+epoch,'independent modeled practice', (0,1)),
          Axis('left','left:'+epoch,'modeled source membership',(0,1)),
          Axis('right','right:'+epoch,'modeled source membership',(0,1)))
    studies={k:s for k,(s,e) in zip(('left','right'),pair)}
    refs=tuple(e['src']['universe'].ref for s,e in pair)
    source_maps={'X':'pos','Y':'R','P':'B'}
    sources=tuple(Source(k,capture(s),k,tuple(Map(a,t,tuple((v,v) for v in CODES),'explicit generated same-code correspondence') for a,t in source_maps.items()),'hypothetical full coverage, not measured linkage',Clock(capture(s).basis.time,epoch,'explicit independent modeled clock')) for k,s in studies.items())
    # This is an independently stipulated target-law condition, not an
    # inferred equivalence of observed report and actual practice.
    constraint=Bound(b,'externally stipulated practice/report contrast',Event(('A','R'),frozenset((a,CODES[a if practice_report=='SAME' else 1-a]) for a in (0,1))),F(1),F(1))
    premise=TargetPremise(b,axes,sources,(constraint,),'explicit hypothetical 16-member target, independent of observed universe')
    kw,_,_=relation_bundle(premise,refs);current=[kw['resolver']()];kw['resolver']=lambda:current[0]
    f,receipt=bind_native(studies,premise,**kw)
    return f,current,receipt


def material(f,epoch,tick):
    field=Field('site',epoch,2,{'stock':2},(
        Activity('work',1,('p',),'separate modeled record of work',uses={'stock':1}),
        Activity('other',1,('q',),'separate modeled record of nonwork',uses={'stock':1})))
    rec=Record(field.scope,1,(('work',True),('other',True)),'admitted independent dated modeled record')
    m=Correspondence(f.premise.basis,field.scope,(('A',f.refs['A'],f.meanings['A']),),(
        Participation('work','p',match(A=1),'explicit model of practiced activity'),
        Participation('other','q',match(A=0),'explicit independent alternative')),'hypothetical practice assignment')
    maps=(AxisMap('pos',tuple(zip(CODES,(0,1))),'exact pos coding'),AxisMap('A',((0,0),(1,1)),'practice coding'),AxisMap('R',tuple(zip(CODES,(0,1))),'report coding'))
    return field,Arm(capture(f),rec,m,tick,maps,'explicit dated scope')


def learned_read(origins,targets,fields,arms):
    p=Premise(tuple(arms),'explicit distinct-date modeled comparison, no linked persons')
    specs=[]
    for o,f,field,arm in zip(origins,targets,fields,arms):
        panel=o.panels[('Y','P')]
        analogy=PracticeAnalogy(panel.axes,panel.receipt.ref,tuple(o.meanings[k] for k in panel.axes),'P',
            (('Y','R',f.refs['R'],f.meanings['R']),),arm.snapshot.basis,field.scope,(('work','p'),),
            'admitted generated report-based rival necessary condition; not a practice fact')
        specs.append(DiscoverySpec(analogy,8))
    ad=(p,*specs,*(x.analogy for x in specs),*(a.record for a in arms),*(a.model for a in arms))
    prep,ds=prepare_learned(origins,targets,fields,p,tuple(specs),admitted=ad)
    assert prep.disposition=='CANDIDATES_FOR_EXTERNAL_ADMISSION'
    assert tuple(d.rivals[0].counts for d in ds)==((8,0,8),(8,0,8))
    left,right=(row[0] for row in prep.candidates)
    assert left.model.links[0].profile.cells=={(CODES[1],)}
    assert right.model.links[0].profile.cells=={(CODES[0],)}
    identity=Identity(left.name,right.name,'DISTINCT','explicitly admitted distinct rival conditions')
    menu=Menu(p,prep.candidates,(identity,),'admitted bounded learned pair')
    admitted=(*ad,prep,menu,identity,left,right,left.model,right.model)
    def read(**kw):return read_learned(origins,targets,fields,prep,menu,admitted=kw.pop('admitted',admitted),**kw)
    return read,prep,ds,ad,admitted



def reciprocal_read(origins,targets,fields,arms):
    p=Premise(tuple(arms),'explicit modeled comparative chronology; no longitudinal respondent linkage')
    rows=[];ad=[p,*(a.record for a in arms),*(a.model for a in arms)]
    for f,field,arm in zip(targets,fields,arms):
        row=[]
        for i,o in enumerate(origins):
            panel=o.panels[('Y','P')]
            a=PracticeAnalogy(panel.axes,panel.receipt.ref,tuple(o.meanings[k] for k in panel.axes),'P',
                (('Y','R',f.refs['R'],f.meanings['R']),),arm.snapshot.basis,field.scope,(('work','p'),),
                'separately admitted generated origin-to-dated-target practice analogy')
            spec=DiscoverySpec(a,8);x=OriginSpec(i,spec);row.append(x);ad.extend((a,spec,x))
        rows.append(tuple(row))
    prep,discoveries=prepare_learned(origins,targets,fields,p,tuple(rows),admitted=ad)
    assert len(discoveries)==4 and tuple(map(len,prep.candidates))==(2,2)
    identities=tuple(Identity(a.name,b.name,'SAME' if i==j else 'DISTINCT',
                     'independently admitted identity of generated necessary-profile hypotheses')
                     for i,a in enumerate(prep.candidates[0]) for j,b in enumerate(prep.candidates[1]))
    menu=Menu(p,prep.candidates,identities,'both origin hypotheses tested at each date')
    admitted=(*ad,prep,menu,*identities,*(c for row in prep.candidates for c in row),*(c.model for row in prep.candidates for c in row))
    def read(**kw):return read_learned(origins,targets,fields,prep,menu,admitted=kw.pop('admitted',admitted),**kw)
    return read,prep,discoveries,admitted


def test_actual_dated_retained_learned_comparison(tmp_path):
    t=perf_counter()
    pairs=tuple(tuple(origin(tmp_path/(epoch+'-'+k),mode,'-'+epoch+'-'+k) for k in ('left','right')) for epoch,mode in [('before','ALIGNED'),('after','OPPOSED')])
    roots=tuple(s.cold._question_root() for pair in pairs for s,e in pair)
    refs=tuple(e['src']['universe'].ref for pair in pairs for s,e in pair)
    assert len(set(roots))==len(set(refs))==4
    assert all(not e['path'].exists() for pair in pairs for s,e in pair)
    origins=tuple(pair[0][0] for pair in pairs)
    targets=[];currents=[];receipts=[];fields=[];arms=[]
    for i,(pair,epoch,relation) in enumerate(zip(pairs,('before','after'),('SAME','OPPOSITE'))):
        f,current,receipt=target(pair,epoch,relation);targets.append(f);currents.append(current);receipts.append(receipt)
        field,arm=material(f,epoch,i);fields.append(field);arms.append(arm)
    assert targets[0].premise.basis.frame[0]!=targets[1].premise.basis.frame[0]
    read,prep,ds,ad,admitted=learned_read(origins,targets,fields,arms)
    result,latest=read()
    assert result.disposition=='CROSS_DATE_IDENTITY_UNRESOLVED'
    assert {x.identity for x in result.alternatives}=={'DISTINCT'}
    assert {x.comparison.pattern for x in result.alternatives}=={Pattern(False,False,False,True,False)}
    for x in result.alternatives:
        for (_,prefix,assignment),a in zip(x.comparison.arms,arms):
            assert prefix.occurred=={'work','other'} and assignment['p']!=assignment['q']
    with pytest.raises(Held,match='independent learned menu admission'):
        read(admitted=ad)
    # Stronger C44 court: every origin is actually tested at both dates.
    cross,crossprep,crossds,crossad=reciprocal_read(origins,targets,fields,arms)
    crossresult,crosslatest=cross()
    assert tuple(d.rivals[0].counts for d in crosslatest)==((8,0,8),)*4
    # The local discovery tests each candidate alone. Only the joined
    # comparison adds the independently bound practice requirement A=1.
    # All four local challenges pass, yet both wrong-date pairs are
    # jointly impossible with that unchanged baseline.
    assert tuple(d.rivals[0].conclusion for d in crosslatest)==('COMPATIBLE',)*4
    assert crossresult.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert {x.pair for x in crossresult.alternatives}=={(crossprep.candidates[0][0].name,crossprep.candidates[1][1].name)}
    assert {x.comparison.pattern for x in crossresult.alternatives}=={Pattern(False,False,False,True,False)}
    # An independently admitted origin correspondence is required even when
    # its profile happens to match a valid candidate in the receiving target.
    with pytest.raises(Held,match='unadmitted or duplicate discovery origin'):
        cross(admitted=tuple(a for a in crossad if a!=crossprep.specs[1][0]))
    # New explicitly scoped target premise, same retained source and material
    # record: remove the modeled compatibility of the after learned rule.
    changed,_,_=target(pairs[1],'after','SAME')
    _,new_arm=material(changed,'after',1)
    assert new_arm.record==arms[1].record and new_arm.model==arms[1].model
    negative,_,_,_,_=learned_read(origins,(targets[0],changed),fields,(arms[0],new_arm))
    rejected,_=negative()
    assert rejected.disposition=='NO_SURVIVING_HYPOTHESIS' and not rejected.alternatives
    assert rejected.baseline and all(w[1].occurred=={'work','other'} for w in rejected.baseline.arms)
    # The original one-origin menu is now exhausted, but reciprocal transfer
    # preserves the viable prior rule. No claim of rule change follows merely
    # from having learned distinct source-local profiles.
    retained,retprep,_,_=reciprocal_read(origins,(targets[0],changed),fields,(arms[0],new_arm))
    survived,_=retained()
    assert survived.disposition=='SAME_RULE_COMPATIBLE'
    assert {x.pair for x in survived.alternatives}=={(retprep.candidates[0][0].name,retprep.candidates[1][0].name)}
    assert {x.comparison.pattern for x in survived.alternatives}=={Pattern(False,False,False,False,False)}
    # Withdraw actual live native I07 supplier, then actual retained issuer.
    old=currents[1][0];currents[1][0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
    with pytest.raises(SourceRelationError):cross()
    currents[1][0]=old
    s=pairs[1][0][0];s.acquired[0]._resolver.record=replace(s.acquired[0]._resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):cross()
    assert all(s.calls==0 for pair in pairs for s,e in pair)
    print('actual four retained origins',len(roots),'two current I07 receipts',[r.receipt_hash for r in receipts], 'learned counts',[d.rivals[0].counts for d in latest], 'patterns',len(result.alternatives),'counterpremise',rejected.disposition,'reciprocal',crossresult.disposition,'counterpremise reciprocal',survived.disposition,'seconds',round(perf_counter()-t,3),flush=True)
