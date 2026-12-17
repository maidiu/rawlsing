"""Joint provision/burden contrasts over the actual C124 schedule census.

No additional solver, frequency, choice, welfare function or enacted history.
Dominance is a componentwise descriptive comparison within one material law.
Keep all underlying episodes, including those outside each partial frontier.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from C101R_JOINT_DISTRIBUTION import Outcome
from C124_FORWARD_RECIPIENT import History,replay,formation_contexts
from C115_BECOMING_FORMATIONS import require,episode_id


@dataclass(frozen=True)
class Inquiry:
    history: History
    warrant: str
    withdrawals: tuple=((),)
    reserves: tuple=()  # optional exact resource identities, no cross-resource addition
    pair_budget: int=100000


def _names(v):
    return type(v) is tuple and all(type(k) is str and k.strip() for k in v) and len(v)==len(set(v))


def _dominates(a,b):
    """More of the same needs, no more of each burden, no less of each reserve."""
    x,xb,xr=a;y,yb,yr=b
    return (a!=b and x|y==x and all(i<=j for i,j in zip(xb,yb))
            and all(i>=j for i,j in zip(xr,yr)))


def _matrix(signatures,budget):
    n=len(signatures);charge=n*(n-1)//2
    if charge>budget:
        return None,0,charge
    # One dominance matrix can be projected into all cuts and access subsets.
    dominated_by=[0]*n
    for i,j in combinations(range(n),2):
        if _dominates(signatures[i],signatures[j]):dominated_by[j]|=1<<i
        elif _dominates(signatures[j],signatures[i]):dominated_by[i]|=1<<j
    return tuple(dominated_by),charge,charge


def _front(rows,eligible,matrix):
    if matrix is None:return None
    mask=0
    for i in eligible:mask|=1<<rows[i]['objective_id']
    return tuple(rows[i]['episode_id'] for i in eligible if not matrix[rows[i]['objective_id']]&mask)


def _group(pairs,contexts,reserves,withdrawals,budget):
    first,f=pairs[0]
    # Never merge distinct live owner objects merely because their field scopes coincide.
    def identity(e):return (e.scope,e.origins,e.history[:-1],e.assumption_ids,e.claims,e.roster,e.relations,e.lineage,e.lifecycle,e.access_trace)
    require(all(g is f and identity(e)==identity(first) for e,g in pairs),'mixed material law or historical prefix')
    needs=tuple(k for k,b,p in first.claims);bearers=tuple(first.roster)
    require(_names(needs) and _names(bearers) and all(b in bearers for k,b,p in first.claims), 'invalid provision/bearer census')
    stock_keys=set(dict(first.stock));missing=tuple(k for k in reserves if k not in stock_keys)
    controls={v for k,a in f.rules.items() if k not in f.committed for v in a.veto}
    sigs={};rows=[]
    for e,g in sorted(pairs,key=lambda pair:episode_id(pair[0])):
        eid=episode_id(e);c=contexts[eid]
        require(c['parent']==eid and c['grade']=='INDEPENDENT_CHALLENGES_ON_MODELED_PATH__NOT_OCCURRENCE', 'unbound historical distribution context')
        chosen=set(e.schedule);burden=dict(e.burdens);stock=dict(e.stock)
        require(set(e.attained)<=set(needs) and set(burden)<=set(bearers) and set(stock)==stock_keys
                and chosen<=set(f.rules) and set(e.controllers)<=controls,'invalid material distribution witness')
        uses=Counter();yields=Counter()
        for k in chosen:
            uses.update(f.rules[k].uses);yields.update(f.rules[k].yields)
        gross=tuple((k,uses[k],yields[k]) for k in sorted(uses.keys()|yields.keys()))
        outcome=Outcome(e.attained,gross,e.burdens,e.controllers,e.unresolved,(e.schedule,))
        sig=(sum(1<<i for i,k in enumerate(needs) if k in e.attained),tuple(burden.get(b,0) for b in bearers),
             tuple(stock[k] for k in reserves if k not in missing))
        oid=sigs.setdefault(sig,len(sigs))
        rows.append(dict(episode_id=eid,episode=e,outcome=outcome,objective_id=oid,
                         stock=e.stock,lifetime_burdens=e.lifetime_burdens,
                         material_history=c['material_history'],recipe_history=c['recipe_history'],
                         current_access_resolved=not e.unresolved,
                         access_uncontingent_path=not(e.unresolved or e.prior_unresolved or e.access_contingent)))
    matrix,used,required=(None,0,0) if missing else _matrix(tuple(sigs),budget)
    cuts=[]
    for w in withdrawals:
        eligible=tuple(i for i,r in enumerate(rows) if not set(w)&set(r['outcome'].controllers))
        current=tuple(i for i in eligible if rows[i]['current_access_resolved'])
        path=tuple(i for i in current if rows[i]['access_uncontingent_path'])
        cuts.append(dict(withdrawn=w,withdrawal_absent=tuple(x for x in w if x not in controls),
                         eligible=tuple(rows[i]['episode_id'] for i in eligible),
                         current_access_resolved=tuple(rows[i]['episode_id'] for i in current),
                         access_uncontingent_path=tuple(rows[i]['episode_id'] for i in path),
                         possible_frontier=_front(rows,eligible,matrix),current_frontier=_front(rows,current,matrix),
                         path_frontier=_front(rows,path,matrix)))
    state='RESERVE_NOT_PRESENT_IN_MODEL' if missing else 'UNSEARCHED_DOMINANCE_BUDGET' if matrix is None else 'COMPLETE_BOUNDED_DISTRIBUTIVE_COMPARISON'
    return dict(scope=first.scope,assumptions=first.assumption_ids,claims=first.claims,bearers=bearers,
                reserves=reserves,missing_reserves=missing,rows=tuple(rows),cuts=tuple(cuts),state=state,
                objective_signatures=len(sigs),pair_checks=used,pair_checks_required=required)


def read(inquiry,*,admitted):
    require(type(admitted) is tuple and type(inquiry) is Inquiry and inquiry in admitted
            and type(inquiry.history) is History and inquiry.history in admitted
            and type(inquiry.warrant) is str and inquiry.warrant.strip() and len(inquiry.warrant)<=3000
            and type(inquiry.withdrawals) is tuple and 1<=len(inquiry.withdrawals)<=64 and () in inquiry.withdrawals
            and all(_names(w) for w in inquiry.withdrawals)
            and len({frozenset(w) for w in inquiry.withdrawals})==len(inquiry.withdrawals)
            and _names(inquiry.reserves) and type(inquiry.pair_budget) is int and 1<=inquiry.pair_budget<=2000000,
            'unadmitted or invalid distributive inquiry')
    family,pairs=replay(inquiry.history,admitted=admitted)
    if family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':
        return dict(state=family.state,groups=(),pair_checks=0,selected=None,actual_history=None)
    ids=tuple(episode_id(e) for e,f in pairs);context_rows=tuple(formation_contexts(family));contexts=dict(context_rows)
    require(len(ids)==len(set(ids))==len(context_rows)==len(contexts) and set(ids)==set(contexts)
            and all(e.scope==f.scope for e,f in pairs),'changed exact history census')
    controls={v for e,f in pairs for k,a in f.rules.items() if k not in f.committed for v in a.veto}
    require(all(set(w)<=controls for w in inquiry.withdrawals),'foreign controller withdrawal')
    by_owner={}
    for e,f in pairs:by_owner.setdefault(id(f),[]).append((e,f))
    groups=[];used=0
    for p in by_owner.values():
        g=_group(p,contexts,inquiry.reserves,inquiry.withdrawals,inquiry.pair_budget-used)
        groups.append(g);used+=g['pair_checks']
    require(sum(len(g['rows']) for g in groups)==len(ids),'lost modeled episode')
    return dict(state='COMPLETE_BOUNDED_DISTRIBUTIVE_COMPARISON' if all(g['state']=='COMPLETE_BOUNDED_DISTRIBUTIVE_COMPARISON' for g in groups) else 'PARTIAL_DISTRIBUTIVE_COMPARISON',
                groups=tuple(groups),pair_checks=used,episode_count=len(ids),selected=None,probability=None,actual_history=None,
                grade='MODELED_COMPONENTWISE_CONTRAST_NOT_WELFARE_OR_ACTUAL_DISTRIBUTION')
