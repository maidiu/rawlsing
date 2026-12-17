"""Incumbent Study-bound training, revision and validation cycle.

Only retained observed complete cases are used. Different declared frame IDs
and retained bases are necessary separation, not proof of independent samples.
Explicit state correspondence remains a premise, not semantic authority.
The cycle does not issue queries, perform measurements or create evidence.
"""
from dataclasses import dataclass
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,Request,align
from B86_FROZEN_CONTEXT_LAWS import freeze
from B87_CONTEXT_REFINEMENT import refine
from B89_REFINEMENT_RIVALS import compile
from B93_REFINEMENT_ASSESSMENT import assess,limits


@dataclass(frozen=True)
class CompleteFrame:
    name: str
    rows: tuple
    observed_n: int


def _roles(features,extras,block,exposure,outcome,domains):
    roles=tuple(features)+tuple(extras)+(block,exposure,outcome)
    if (not features or not extras or len(set(roles))!=len(roles) or set(domains)!=set(roles)
        or any(type(a) is not str or not a for a in roles)): raise ValueError('distinct exact cycle roles required')
    return roles


def _options(options,allowed):
    q=dict(options or {})
    if set(q)-set(allowed): raise ValueError('cycle option outside declared phase')
    return q


def cycle(frames,axes,features,extras,block,exposure,outcome,domains,exposed,positive,*,
          training_options,revision_options,grammar_options=None,method='FIXED',assessment_options=None,proof_options=None):
    """Pure complete-count operation, also used by the retained owner adapter."""
    features,extras,axes=map(tuple,(features,extras,axes)); roles=_roles(features,extras,block,exposure,outcome,domains)
    if type(frames) is not tuple or len(frames)!=6 or any(type(f) is not CompleteFrame or type(f.name) is not str or not f.name for f in frames) or len({f.name for f in frames})!=6:
        raise ValueError('six distinct declared complete-count frames required')
    train_opts=_options(training_options,('max_order','scope_budget','minimum_gain','cell_cap','work_cap'))
    revision_opts=_options(revision_options,('max_order','scope_budget','cell_cap','work_cap'))
    grammar_opts=_options(grammar_options,('scope_cap','rival_budget'))
    aa,bb=limits(method,assessment_options,proof_options)
    # Validate and project all inputs; no validation outcome is supplied to
    # either nomination stage. Declared phase IDs are permanently distinct.
    inputs=[]
    for f in frames:
        rows,n=align(f.rows,axes,roles,domains)
        if type(f.observed_n) is not int or n!=f.observed_n: raise ValueError('complete-case denominator changed')
        inputs.append((rows,n))
    def pair(i):
        a,n=inputs[i]; b,m=inputs[i+1]
        return (frames[i].name,frames[i+1].name),a,b,dict(left_n=n,right_n=m)
    names,a,b,ns=pair(0); d={k:domains[k] for k in features+(block,exposure,outcome)}
    tr=freeze(names,a,b,roles,features,block,exposure,outcome,d,exposed,positive,**ns,**train_opts)
    base=dict(phase_frames=tuple(tuple(f.name for f in frames[i:i+2]) for i in (0,2,4)),observed_complete_case_n=tuple(n for _,n in inputs),training=tr,
              grade='SIX_DECLARED_COMPLETE_CASE_FRAMES_NOT_INDEPENDENT_SAMPLING_OR_CAUSATION')
    if tr['law'] is None: return dict(base,status='NO_STABLE_NOMINATION',revision=None,grammar=None,validation=None)
    p=tr['law']; names,a,b,ns=pair(2); d={k:domains[k] for k in p.context+extras+(block,exposure,outcome)}
    rev=refine(p,names,a,b,roles,extras,block,d,**ns,**revision_opts)
    compiled=compile(p,rev['proposals'],**grammar_opts)
    if compiled['grammar'] is None: return dict(base,status='HELD_GRAMMAR',revision=rev,grammar=compiled,validation=None)
    g=compiled['grammar']; names,a,b,ns=pair(4); va=g.contexts+(exposure,outcome); d=dict(g.domains)
    l,n=align(a,roles,va,d); r,m=align(b,roles,va,d)
    if (n,m)!=(ns['left_n'],ns['right_n']): raise AssertionError('validation projection lost observed cases')
    result=assess(g,(dict(l),dict(r)),va,d,p.exposed,p.positive,(n,m),method=method,assessment_options=aa,proof_options=bb)
    return dict(base,status='ASSESSED' if result['status']=='ASSESSED' else 'HELD_VALIDATION',revision=rev,grammar=compiled,validation=result)


def receive(source,panel,source_pin,frame_names,requests,features,extras,block,exposure,outcome,domains,exposed,positive,**options):
    """Read six incumbent retained frames, align explicitly, then revalidate all.

    No denominator or frame count may be supplied in place of owner evidence.
    All five correspondences are tied to the first frame's exact scientific pin.
    The adapter never calls acquire/issue/learn; it uses only the retained reader.
    """
    from mastra.inquiry import Study
    from mastra.families import Held
    if type(source) is not Study or type(requests) is not tuple or len(requests)!=5 or type(frame_names) is not tuple or len(frame_names)!=6 or any(type(n) is not str or not n for n in frame_names) or len(set(frame_names))!=6:
        raise ValueError('six distinct named incumbent retained frames required')
    roles=_roles(features,extras,block,exposure,outcome,domains); panel=tuple(panel)
    read=source._scientific_panel(panel)
    if read[0]!=source_pin: raise Held('source scientific pin changed')
    rows,n=align(read[1],panel,roles,domains); frames=[CompleteFrame(frame_names[0],rows,n)]
    readings=[(source,panel,read)]; seen={source.basis_ref}; crosswalks=[]
    for name,q in zip(frame_names[1:],requests):
        if type(q) is not Request or type(q.study) is not Study or q.study is source or q.study.basis_ref in seen: raise Held('distinct retained bases required')
        seen.add(q.study.basis_ref); r=q.study._scientific_panel(q.panel); x=q.correspondence
        if type(x) is not Correspondence or x.source_pin!=source_pin or x.target_pin!=r[0]: raise Held('changed correspondence grounds')
        rows,n=align(r[1],q.panel,roles,domains,x); frames.append(CompleteFrame(name,rows,n)); readings.append((q.study,q.panel,r)); crosswalks.append(x)
    result=cycle(tuple(frames),roles,features,extras,block,exposure,outcome,domains,exposed,positive,**options)
    if any(s._scientific_panel(p)!=r for s,p,r in readings): raise Held('changed refinement cycle evidence')
    return dict(result,owner_pins=tuple(r[0] for _,_,r in readings),correspondences=tuple(crosswalks),
        grade='INCUMBENT_RETAINED_COMPLETE_CASE_REFINEMENT_CYCLE_NOT_TOTAL_ELIGIBILITY_OR_CAUSATION')
