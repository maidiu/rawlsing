"""B131: bounded nominal missing-joint origination from retained faces.

A complete cover of proper faces is not a full joint or proof of uncertainty.
Only incumbent compatible-law adjudication may establish the latter.
"""
from collections import defaultdict
from itertools import combinations
from math import comb, prod


def unrank(axes, order, rank):
    """Lexical combination unranking, without traversing the skipped prefix."""
    n=len(axes)
    if (type(order) is not int or not 0<=order<=n or type(rank) is not int
            or not 0<=rank<comb(n,order)):
        raise ValueError('combination rank outside declared scope')
    start=0; result=[]
    for remaining in range(order-1,-1,-1):
        for i in range(start,n-remaining):
            block=comb(n-i-1,remaining)
            if rank<block:
                result.append(axes[i]);start=i+1;break
            rank-=block
    return tuple(result)


def plan(axes, panels, domains, offsets, *, budget, max_order, face_cap):
    """Count every inspected scope, including absent faces and held budgets.

    The caller selects the maximum order; actual axes, scope budget and
    face-cell cap bound the work, not a fixed scientific arity ceiling.
    """
    axes=tuple(axes);panels=tuple(map(tuple,panels))
    if (len(set(axes))!=len(axes) or set(axes)!=set(domains)
            or any(len(set(p))!=len(p) or not set(p)<=set(axes) for p in panels)
            or type(budget) is not int or not 0<=budget<=256
            or type(max_order) is not int or max_order<3
            or type(face_cap) is not int or not 1<=face_cap<=4096
            or any(not d or len(set(d))!=len(d) for d in domains.values())):
        raise ValueError('bounded exact higher-order discovery grammar required')
    orders=tuple(range(3,min(max_order,len(axes))+1))
    if not set(offsets)<=set(orders):
        raise ValueError('unknown higher-order cursor')
    sizes={k:comb(len(axes),k) for k in orders}
    cursor={k:offsets.get(k,0) for k in orders}
    if any(type(v) is not int or not 0<=v<=sizes[k] for k,v in cursor.items()):
        raise ValueError('higher-order cursor exceeds search space')
    counts={k:dict(attempted=0,observed=0,missing_face=0,held_face_cap=0,nominated=0)
            for k in orders}
    # Deterministic smallest-panel owner preference, stable ties by input order.
    ps=tuple(sorted(panels,key=len));sets=tuple(map(frozenset,ps))
    nominated=[];left=budget;face_owners={}
    active=[k for k in orders if cursor[k]<sizes[k]]
    while active and left:
        for k in tuple(active):
            focus=unrank(axes,k,cursor[k]);cursor[k]+=1;left-=1
            c=counts[k];c['attempted']+=1
            scope=frozenset(focus)
            if any(scope<=p for p in sets):
                c['observed']+=1
            else:
                faces=tuple(combinations(focus,k-1));owners=[]
                for face in faces:
                    if face not in face_owners:
                        f=frozenset(face)
                        face_owners[face]=next((p for p,s in zip(ps,sets) if f<=s),None)
                    owner=face_owners[face]
                    if owner is None:break
                    owners.append((face,owner))
                if len(owners)!=len(faces):
                    c['missing_face']+=1
                elif any(prod(len(domains[a]) for a in f)>face_cap for f in faces):
                    c['held_face_cap']+=1
                else:
                    c['nominated']+=1;nominated.append((focus,tuple(owners)))
            if cursor[k]==sizes[k]:active.remove(k)
            if not left:break
    coverage=[dict(order=k,offset=cursor[k],remaining=sizes[k]-cursor[k],**counts[k])
              for k in orders]
    return tuple(nominated),coverage


def scan(study,cut,prior,*,budget,max_order,face_cap):
    """Materialize each qualified face separately, never multiply margins."""
    from B125_SEMANTIC_ORIGINATION import digest
    from mastra.families import Held
    axes=tuple(a for a in study.refs if a in cut['domains'])
    panels=tuple(p[0] for p in cut['pins'])
    orders=tuple(range(3,min(max_order,len(axes))+1))
    ids={k:digest(('nominal-higher-v1',cut['pins'],cut['meanings'],k,face_cap)) for k in orders}
    offsets={k:prior.get(v,0) for k,v in ids.items()}
    candidates,coverage=plan(axes,panels,cut['domains'],offsets,
                              budget=budget,max_order=max_order,face_cap=face_cap)
    cache={};projections={};signals=[]
    for focus,owners in candidates:
        faces=[]
        for face,panel in owners:
            if panel not in cache:cache[panel]=study._scientific_panel(panel)
            identity=(panel,face)
            # The incumbent panel read returns immutable exact rows and a pin.
            # Share only projections within this scan, not across evidence cuts.
            if identity not in projections:
                pin,rows=cache[panel];ix=tuple(panel.index(a) for a in face)
                counts=defaultdict(int)
                for row,n in rows:counts[tuple(row[i] for i in ix)]+=n
                if sum(counts.values())!=cut['basis'].frame[1]:
                    raise Held('higher-order face denominator mismatch')
                projections[identity]=(digest(pin),tuple(sorted(counts.items())))
            receipt,cells=projections[identity]
            # Construct independent mutable payloads for every nomination.
            faces.append(dict(axes=list(face),panel=list(panel),receipt=receipt,
                              cells=[[list(r),n] for r,n in cells]))
        signal=dict(kind='UNOBSERVED_HIGHER_ORDER_JOINT',panel=[],scope=list(focus),
            concept=focus[0],targets=list(focus[1:]),contexts=[],
            cases=cut['basis'].frame[1],examples=[],rare=[],observed_faces=faces,
            grade='ALL_PROPER_FACES_RETAINED_FULL_JOINT_NOT_OBSERVED_OR_IDENTIFIED')
        signal['id']=digest((cut['cut'],signal));signals.append(signal)
    return signals,coverage,{ids[v['order']]:v['offset'] for v in coverage}
