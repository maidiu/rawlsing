"""Receipt-bound contextual comparison through the incumbent Study reader.

The count projection is descriptive complete-case evidence. Explicit state
correspondence is a premise, not semantic equivalence or sampling authority.
No partial-response ingress, issuance, or alternative evidence owner.
"""
from collections import defaultdict
from dataclasses import dataclass
from B79_RELATIONAL_TRANSFER import compare
from B80_COMPOSITION_DISCOVERY import discover


@dataclass(frozen=True)
class Correspondence:
    source_pin: tuple
    target_pin: tuple
    roles: tuple  # (source axis, target axis, ((target state, source state),...))
    warrant: str # separately supplied, not authenticated by this operation


def align(rows,axes,roles,domains,correspondence=None):
    axes,roles=tuple(axes),tuple(roles)
    if (len(set(axes))!=len(axes) or not roles or len(set(roles))!=len(roles)
        or set(domains)!=set(roles)): raise ValueError('exact role grammar required')
    d={a:tuple(domains[a]) for a in roles}
    if any(not v or len(set(v))!=len(v) or any(type(x) not in (int,str) for x in v) for v in d.values()): raise ValueError('exact state domains required')
    if correspondence is None:
        if not set(roles)<=set(axes): raise ValueError('absent source role')
        spec=tuple((a,a,tuple((v,v) for v in d[a])) for a in roles)
    else:
        if type(correspondence) is not Correspondence or not isinstance(correspondence.warrant,str) or not correspondence.warrant.strip(): raise ValueError('explicit correspondence premise required')
        spec=correspondence.roles
        if type(spec) is not tuple or len(spec)!=len(roles) or tuple(x[0] for x in spec)!=roles: raise ValueError('complete ordered role correspondence required')
    names=tuple(b for _,b,_ in spec)
    if len(set(names))!=len(names) or not set(names)<=set(axes): raise ValueError('aliased or absent target role')
    maps=[]
    for a,b,pairs in spec:
        if type(pairs) is not tuple or any(type(x) is not tuple or len(x)!=2 or any(type(v) not in (int,str) for v in x) for x in pairs): raise ValueError('typed state correspondence required')
        lookup=dict(pairs)
        if len(lookup)!=len(pairs) or len(set(lookup.values()))!=len(pairs) or set(lookup.values())!=set(d[a]): raise ValueError('bijective state correspondence required')
        maps.append((axes.index(b),lookup))
    out=defaultdict(int); n=0
    for row,c in rows:
        if len(row)!=len(axes) or type(c) is not int or c<0: raise ValueError('invalid count cell')
        if not c: continue
        key=[]
        for i,m in maps:
            v=row[i]
            if type(v) not in (int,str) or v not in m: raise ValueError('unmapped complete-case state')
            key.append(m[v])
        out[tuple(key)]+=c; n+=c
    if not n: raise ValueError('empty complete-case frame')
    return tuple(out.items()),n

@dataclass(frozen=True)
class Request:
    study: object
    panel: tuple
    correspondence: Correspondence


def receive(source,panel,source_pin,requests,roles,domains,exposure,outcome,exposed,positive,*,
            context=None,features=None,block=None,options=None,target_cap=32):
    """Use exact retained evidence and revalidate every source after the batch.

    Either a supplied context comparison (B79), or training-block context
    origination (B80). Only exact complete-case counts; B81--84 remain separate
    modeled inquiry pending independently qualified partial-response ingress.
    """
    from mastra.inquiry import Study
    from mastra.families import Held
    panel,roles=tuple(panel),tuple(roles)
    if (type(source) is not Study or type(requests) is not tuple or not requests
        or type(target_cap) is not int or not 1<=len(requests)<=target_cap): raise ValueError('finite incumbent Study batch required')
    if (context is None)==(features is None) or (features is None)!=(block is None): raise ValueError('choose one contextual operation')
    ctx=None if context is None else tuple(context); fs=None if features is None else tuple(features)
    needed=(ctx if fs is None else fs+(block,))+(exposure,outcome)
    if roles!=needed: raise ValueError('ordered exact science roles required')
    opts=dict(options or {})
    if set(opts)&{'left_n','right_n'}: raise ValueError('complete-case denominators belong to owner')
    read=source._scientific_panel(panel)
    if read[0]!=source_pin: raise Held('source scientific pin changed')
    base,n=align(read[1],panel,roles,domains); readings=[]; result=[]; seen={source.basis_ref}
    for q in requests:
        if type(q) is not Request or type(q.study) is not Study or q.study is source or q.study.basis_ref in seen: raise Held('distinct retained bases required')
        seen.add(q.study.basis_ref)
        r=q.study._scientific_panel(q.panel); x=q.correspondence
        if type(x) is not Correspondence or x.source_pin!=source_pin or x.target_pin!=r[0]: raise Held('changed correspondence grounds')
        target,m=align(r[1],q.panel,roles,domains,x)
        assessment=(compare(base,target,roles,ctx,exposure,outcome,domains,exposed,positive,left_n=n,right_n=m,**opts)
            if ctx is not None else discover(base,target,roles,fs,block,exposure,outcome,domains,exposed,positive,left_n=n,right_n=m,**opts))
        readings.append((q.study,q.panel,r)); result.append(dict(source_pin=source_pin,target_pin=r[0],correspondence=x,
            observed_complete_case_n=(n,m),assessment=assessment))
    if source._scientific_panel(panel)!=read or any(s._scientific_panel(p)!=r for s,p,r in readings): raise Held('changed contextual comparison evidence')
    return dict(comparisons=tuple(result),grade='RETAINED_COMPLETE_CASE_CONTEXTUAL_COMPARISON_NOT_TOTAL_ELIGIBILITY_OR_CAUSATION')
