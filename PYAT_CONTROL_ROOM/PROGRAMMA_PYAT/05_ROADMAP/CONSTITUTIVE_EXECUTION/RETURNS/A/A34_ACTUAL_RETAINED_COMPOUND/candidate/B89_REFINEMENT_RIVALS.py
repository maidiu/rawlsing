"""Compile frozen coarse/refined contextual laws into shared B88 rival claims.

Whole-law bundles are atomic. A uniform fine-scale extension is a new rival,
not the parent's original aggregate assertion. Target frames cannot refit the
law or be declared as its own training/revision frames. No source authority.
"""
from dataclasses import dataclass
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,_frames
from B87_CONTEXT_REFINEMENT import Refinement
from B88_JOINT_CONTEXT_CONCLUSIONS import LocalScope,Rival,SIGNS,joint


@dataclass(frozen=True)
class Grammar:
    parent: FrozenLaw
    refinements: tuple
    contexts: tuple
    domains: tuple
    scopes: tuple
    rivals: tuple
    aliases: tuple
    held: tuple
    visited: int
    unvisited: int
    scope_cap: int
    rival_budget: int


def compile(parent,refinements,*,scope_cap=64,rival_budget=128):
    if (type(parent) is not FrozenLaw or type(refinements) is not tuple or any(type(v) is not Refinement or v.parent!=parent for v in refinements)
        or type(scope_cap) is not int or not 1<=scope_cap<=256 or type(rival_budget) is not int or not 1<=rival_budget<=1024): raise ValueError('bounded exact refinement family required')
    ids=tuple((v.digest,v.scope,v.revision_frames) for v in refinements)
    if len(set(ids))!=len(ids): raise ValueError('duplicate refinement identity')
    contexts=list(parent.context); domains=dict(parent.domains); exposure,outcome=parent.exposure,parent.outcome
    for v in refinements:
        if tuple(v.scope[:len(parent.context)])!=parent.context or len(set(v.scope))!=len(v.scope) or set(dict(v.domains))!=set(v.scope+(exposure,outcome)):
            raise ValueError('invalid refined scope')
        for a,d in v.domains:
            if a in domains and domains[a]!=d: raise ValueError('incompatible frozen role domains')
            domains[a]=d
        for a in v.scope:
            if a not in contexts: contexts.append(a)
    contexts=tuple(contexts); roles=contexts+(exposure,outcome)
    if set(domains)!=set(roles) or len(set(roles))!=len(roles): raise ValueError('invalid combined grammar')
    domains={a:domains[a] for a in roles}; index={}; scopes=[]; bundles=[]; held=[]
    class TooManyScopes(Exception): pass
    def get(scope,ctx):
        if len(scope)!=len(ctx) or any(type(v) not in (int,str) or v not in domains[a] for a,v in zip(scope,ctx)): raise ValueError('invalid frozen context state')
        d=dict(zip(scope,ctx)); cond=tuple((a,d[a]) for a in contexts if a in d)
        if cond not in index:
            if len(scopes)>=scope_cap: raise TooManyScopes
            index[cond]=len(scopes); scopes.append(LocalScope(f'local{len(scopes)}',cond))
        return index[cond]
    def law(name,scope,claims):
        if not claims: held.append((name,'NO_FROZEN_LOCAL_CLAIMS')); return ()
        values=tuple((get(scope,ctx),direction) for ctx,direction in claims)
        if len({i for i,_ in values})!=len(values) or any(s not in ('POSITIVE','NEGATIVE','ZERO') for _,s in values): raise ValueError('invalid frozen direction claims')
        return tuple(sorted(values))
    flip={'POSITIVE':'NEGATIVE','NEGATIVE':'POSITIVE','ZERO':'ZERO'}
    try:
        base=law('parent',parent.context,tuple((c.context,c.direction) for c in parent.claims))
        if base:
            bundles.append(('parent:local',base,'FROZEN_AGGREGATE_LAW'))
            bundles.append(('parent:reversed',tuple((i,flip[s]) for i,s in base),'EXPLICIT_REVERSAL_RIVAL'))
        p={c.context:c.direction for c in parent.claims}
        for k,v in enumerate(refinements):
            name=f'refinement{k}'; frozen=law(name,v.scope,tuple((c,s) for c,s,_ in v.claims))
            if not frozen: continue
            bundles.append((name+':local',frozen,'FROZEN_REFINED_LAW'))
            bundles.append((name+':reversed',tuple((i,flip[s]) for i,s in frozen),'EXPLICIT_REVERSAL_RIVAL'))
            if all(c[:len(parent.context)] in p for c,s,_ in v.claims):
                u=tuple(sorted((get(v.scope,c),p[c[:len(parent.context)]]) for c,s,_ in v.claims))
                bundles.append((name+':uniform_parent',u,'NEW_UNIFORM_EXTENSION_RIVAL'))
            else: held.append((name+':uniform_parent','PARENT_LOCAL_CLAIM_UNAVAILABLE'))
    except TooManyScopes:
        return dict(status='HELD',reason='SCOPE_CAP',visited_scopes=len(scopes),grammar=None)
    def locals_():
        for i in range(len(scopes)):
            for s in SIGNS: yield (f'local{i}:{s.lower()}',((i,s),),'LOCAL_DIRECTION_RIVAL')
    # Keep whole-law proposals first, then local alternatives; this cannot
    # turn a truncated set of claims into a purported entire law.
    seen={}; visited=0
    from itertools import chain
    for name,requirements,kind in chain(bundles,locals_()):
        if visited==rival_budget: break
        visited+=1
        if requirements not in seen: seen[requirements]=[Rival(name,requirements),[]]
        seen[requirements][1].append((name,kind))
    total=len(bundles)+len(scopes)*len(SIGNS)
    if not seen: return dict(status='HELD',reason='NO_FROZEN_CLAIMS',grammar=None,held=tuple(held))
    g=Grammar(parent,refinements,contexts,tuple(domains.items()),tuple(scopes),tuple(x[0] for x in seen.values()),
        tuple((x[0].name,tuple(x[1])) for x in seen.values()),tuple(held),visited,total-visited,scope_cap,rival_budget)
    return dict(status='COMPILED',grammar=g,grade='FROZEN_LOCAL_RIVALS_NOT_CAUSAL_EXPLANATION')


def assess(grammar,frames,left,right,axes,*,left_n,right_n,**limits):
    if type(grammar) is not Grammar or compile(grammar.parent,grammar.refinements,scope_cap=grammar.scope_cap,rival_budget=grammar.rival_budget).get('grammar')!=grammar:
        raise ValueError('exact compiled grammar required')
    frames=_frames(frames); used=set(grammar.parent.frames)
    for v in grammar.refinements: used.update(v.revision_frames)
    if set(frames)&used: raise ValueError('separate validation pair required')
    p=grammar.parent
    if set(limits)&{'scope_cap','rival_cap'}: raise ValueError('compiled grammar owns scope/rival caps')
    result=joint(left,right,axes,grammar.contexts,p.exposure,p.outcome,dict(grammar.domains),p.exposed,p.positive,grammar.scopes,grammar.rivals,
        left_n=left_n,right_n=right_n,scope_cap=grammar.scope_cap,rival_cap=grammar.rival_budget,**limits)
    return dict(grammar=grammar,frames=frames,assessment=result,grade='DECLARED_FROZEN_RIVAL_VALIDATION_NOT_INDEPENDENT_SOURCE_AUTHORITY')
