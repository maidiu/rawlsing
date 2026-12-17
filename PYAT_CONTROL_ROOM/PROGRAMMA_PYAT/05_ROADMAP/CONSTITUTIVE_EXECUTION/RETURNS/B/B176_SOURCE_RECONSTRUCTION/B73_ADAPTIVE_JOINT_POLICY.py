"""B73: adaptive multi-rival inquiry over exact partial count frames.

Reoriginate proposals after each modeled answer. Counts are exchangeable
within an eligible response cell, not respondent identities or authority.
"""
from fractions import Fraction as F
from math import comb
from B69_CONCLUSION_FEASIBILITY import prepare
from B71_JOINT_INQUIRY import Budget,_rivals,_counts,_options,apply,classify
from B72_MEASUREMENT_ORIGINATION import originate
from B58_ROBUST_INQUIRY import _compositions


def policy(frozen,frame,rows,axes,mapping,rivals,*,eligible_n,field_costs,sizes,max_order,
           depth=2,goal='DECISION',cost_cap=None,offer_budget=16,node_cap=256,
           answer_cap=2000,query_cap=10000,signature_cap=65536,outcome_cap=256,
           solver_options=None):
    """Finite worst-case policy; never choose a realized answer or dispatch.

    All answer branches must prove the goal before a policy is guaranteed.
    Global resource exhaustion is retained and may prevent optimality claims.
    """
    if (type(depth) is not int or not 0<=depth<=4 or goal not in ('DECISION','UNIQUE')
        or any(type(x) is not int or x<1 for x in (node_cap,answer_cap,query_cap,signature_cap,outcome_cap,offer_budget))
        or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<0))):
        raise ValueError('explicit bounded policy grammar required')
    axes=tuple(axes); rows=tuple(rows); sizes=tuple(sizes); mapping={a:(b,tuple(pairs)) for a,(b,pairs) in mapping.items()}
    rivals=_rivals(rivals,len(frozen.hypotheses)); budget=Budget(query_cap,dict(solver_options or {})); nodes=answers=0
    def held(reason): return dict(status='HELD',reason=reason,guaranteed=False,exhaustive=False)
    def visit(counts,left,cash):
        nonlocal nodes,answers
        if nodes>=node_cap: return held('NODE_CAP')
        nodes+=1
        p,meta=prepare(frozen,frame,counts.items(),axes,mapping,eligible_n=eligible_n,signature_cap=signature_cap)
        if p is None: return held(meta['hold'])
        c=classify(p,rivals,budget); labels=tuple((r,s) for r,s,_,_ in c)
        decided=all(s in ('IMPOSSIBLE','NECESSARY') for _,s in labels); necessary=tuple(r for r,s in labels if s=='NECESSARY')
        base=dict(classification=labels,proofs=c,necessary=necessary)
        if decided:
            ok=goal=='DECISION' or len(necessary)==1
            return dict(base,status='STOP' if ok else 'SETTLED_NONUNIQUE',guaranteed=ok,exhaustive=True,best_cost=F() if ok else None,worst_cost=F() if ok else None)
        if not budget.remaining: return dict(base,**held('QUERY_CAP'))
        classification_held=any(s=='HELD' for _,s in labels)
        if not left or cash==0:
            if classification_held: return dict(base,**held('CLASSIFICATION_UNRESOLVED'))
            return dict(base,status='HORIZON' if not left else 'COST_CAP',guaranteed=False,exhaustive=True)
        g=originate(frozen,frame,counts.items(),axes,mapping,eligible_n=eligible_n,field_costs=field_costs,sizes=sizes,
                    max_order=max_order,offer_budget=offer_budget,cost_cap=cash,signature_cap=signature_cap)
        if g['status']=='HELD': return dict(base,**held(g['reason']))
        trials=[]; blocked=[]; proven=[]; exhaustive=not classification_held and not any(n for k,n in g['remaining'] if k<=max_order)
        for o in g['offers']:
            opts=_options(o,axes,counts,mapping,outcome_cap)
            if opts is None:
                exhaustive=False; blocked.append((o.name,'OUTCOME_CAP')); continue
            count=comb(o.n+len(opts)-1,len(opts)-1)
            if count>answer_cap-answers:
                exhaustive=False; blocked.append((o.name,'ANSWER_CAP')); continue
            answers+=count; branches=[]
            for ans in _compositions(o.n,len(opts)):
                d=_counts(apply(counts,o,opts,ans),axes)
                child=visit(d,left-1,None if cash is None else cash-o.cost)
                branches.append((ans,child)); exhaustive &= child['exhaustive']
            ok=all(v['guaranteed'] for _,v in branches)
            t=dict(offer=o,answer_states=opts,branches=tuple(branches),guaranteed=ok)
            if ok:
                t.update(best_cost=o.cost+min(v['best_cost'] for _,v in branches),worst_cost=o.cost+max(v['worst_cost'] for _,v in branches)); proven.append(t)
            trials.append(t)
        chosen=min(proven,key=lambda t:(t['worst_cost'],t['best_cost'],t['offer'].name),default=None)
        return dict(base,status='PROVED_POLICY' if chosen else ('NO_POLICY_IN_GRAMMAR' if exhaustive else 'HELD_SEARCH'),
                    guaranteed=chosen is not None,exhaustive=exhaustive,selected=chosen,trials=tuple(trials),blocked=tuple(blocked),origination=g,
                    best_cost=None if chosen is None else chosen['best_cost'],worst_cost=None if chosen is None else chosen['worst_cost'])
    root=visit(_counts(rows,axes),depth,cost_cap)
    return dict(root=root,goal=goal,depth=depth,queries=budget.used,nodes=nodes,answer_trials=answers,
                grade='MODELED_ADAPTIVE_MULTI_RIVAL_POLICY_NOT_ISSUANCE')
