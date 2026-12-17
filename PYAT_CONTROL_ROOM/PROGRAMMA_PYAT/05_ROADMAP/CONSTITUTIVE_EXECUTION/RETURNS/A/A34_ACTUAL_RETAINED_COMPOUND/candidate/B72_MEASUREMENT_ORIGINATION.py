"""B72: originate bounded measurement offers from unresolved eligible cells.

Costs are supplied per measured field, not inferred. No actual acquisition
permission, respondent identity, response probability or dispatch.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb
from B71_JOINT_INQUIRY import Offer,_counts,plan
from B69_CONCLUSION_FEASIBILITY import prepare


def originate(frozen,frame,rows,axes,mapping,*,eligible_n,field_costs,sizes,
              max_order,offer_budget,signature_cap=65536,cost_cap=None):
    axes=tuple(axes); mapping={a:(b,tuple(pairs)) for a,(b,pairs) in mapping.items()}; counts=_counts(rows,axes)
    p,meta=prepare(frozen,frame,counts.items(),axes,mapping,eligible_n=eligible_n,signature_cap=signature_cap)
    if p is None: return dict(status='HELD',reason=meta['hold'],offers=())
    relevant={b for b,_ in mapping.values()}
    if (set(field_costs)!=relevant or any(type(c) is not F or c<=0 for c in field_costs.values())
        or type(max_order) is not int or max_order<1 or type(offer_budget) is not int or offer_budget<0
        or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<=0))):
        raise ValueError('explicit positive measurement costs and bounded grammar required')
    sizes=tuple(sizes)
    if not sizes or len(set(sizes))!=len(sizes) or any(s!='ALL' and (type(s) is not int or s<1) for s in sizes):
        raise ValueError('explicit positive subset sizes or ALL required')
    # Each source cell retains its identity. Identical requested sizes at a
    # small cell are quotiented before counting opportunities.
    cells=[]
    for i,(row,n) in enumerate(counts.items()):
        unknown=tuple(a for a,v in zip(axes,row) if a in relevant and v is None)
        if not unknown: continue
        ns=tuple(dict.fromkeys(n if s=='ALL' else s for s in sizes if s=='ALL' or s<=n))
        if ns: cells.append((i,row,n,unknown,ns))
    total={k:sum(comb(len(u),k)*len(ns) for _,_,_,u,ns in cells if len(u)>=k) for k in range(1,max((len(u) for _,_,_,u,_ in cells),default=0)+1)}
    # Interleave scope cardinalities and subset-size index; within a stream,
    # cycle over eligible partial cells instead of exhausting one large cell.
    def stream(k,j):
        active={i:iter(combinations(u,k)) for i,_,_,u,ns in cells if len(u)>=k and j<len(ns)}
        by={i:(row,ns[j]) for i,row,_,u,ns in cells if len(u)>=k and j<len(ns)}
        while active:
            for i in tuple(active):
                fields=next(active[i],None)
                if fields is None: del active[i]; continue
                row,n=by[i]; yield i,row,n,fields
    streams={(k,j):iter(stream(k,j)) for k in range(1,min(max_order,max(total,default=0))+1) for j in range(len(sizes))}
    visited=dict.fromkeys(total,0); held=[]; offers=[]; inspected=0
    while streams and inspected<offer_budget:
        for key in tuple(streams):
            item=next(streams[key],None)
            if item is None: del streams[key]; continue
            i,row,n,fields=item; inspected+=1; visited[key[0]]+=1
            cost=n*sum((field_costs[a] for a in fields),F()); name=f'cell{i}:n{n}:'+','.join(str(axes.index(a)) for a in fields)
            if cost_cap is not None and cost>cost_cap: held.append((name,'COST_CAP',cost))
            else: offers.append(Offer(name,row,fields,n,cost))
            if inspected==offer_budget: break
    return dict(status='GENERATED',offers=tuple(offers),held=tuple(held),visited=tuple(visited.items()),
        remaining=tuple((k,total[k]-visited[k]) for k in total),eligible_n=eligible_n,
        partial_cells=tuple((i,row,n,u,ns) for i,row,n,u,ns in cells),grade='MODELED_OFFER_ORIGINATION_NOT_ISSUANCE')


def discover(frozen,frame,rows,axes,mapping,rivals,*,eligible_n,field_costs,sizes,max_order,offer_budget,cost_cap=None,signature_cap=65536,**options):
    rows=tuple(rows); axes=tuple(axes); mapping={a:(b,tuple(pairs)) for a,(b,pairs) in mapping.items()}
    g=originate(frozen,frame,rows,axes,mapping,eligible_n=eligible_n,field_costs=field_costs,sizes=sizes,
                max_order=max_order,offer_budget=offer_budget,cost_cap=cost_cap,signature_cap=signature_cap)
    if g['status']=='HELD': return dict(origination=g,assessment=None)
    a=plan(frozen,frame,rows,axes,mapping,rivals,g['offers'],eligible_n=eligible_n,signature_cap=signature_cap,**options)
    return dict(origination=g,assessment=a)
