"""C121 — role-correlated access for forward formations.
Use incumbent C106 projection and MASTRA Field; no native grant, no enacted history.
"""
from dataclasses import dataclass,replace
from itertools import product
from C115_BECOMING_FORMATIONS import (require,integer,key,decode,episode_id,
    compile_field,_episode,Advance)
from C67_MATERIAL_DISCOVERY import DiscoveryHold

@dataclass(frozen=True)
class Binding:
    activity: str
    cells: tuple  # (template, tick, role, bearer), shared across activities
    warrant: str  # independently qualified complete modeled role correspondence

@dataclass(frozen=True)
class Evidence:
    scope: tuple  # exact pre-access compiled field
    answer: object  # incumbent C95 Answer
    correspondence: str

@dataclass(frozen=True)
class Plan:
    parent_id: str
    proposal_id: str
    scope: tuple
    bindings: tuple[Binding,...]
    evidence: tuple[Evidence,...]
    warrant: str

@dataclass(frozen=True)
class Family:
    plan: Plan
    cases: tuple
    visited: int
    state: str
    selected: None=None
    probability: None=None

def prepare(parent,field,proposal,plan,*,admitted,role_budget=4096,case_budget=4096):
    from C106_ROLE_ACCESS_RELATIONS import _project
    from C95_SITUATED_ACCESS_REVISION import Answer
    from B125_SEMANTIC_ORIGINATION import digest
    from mastra.field import Field
    require(type(plan) is Plan and plan in admitted and plan.warrant
            and plan.parent_id==episode_id(parent) and plan.proposal_id==key(proposal.packet)
            and all(integer(n) and n>0 for n in (role_budget,case_budget)),
            'unadmitted or stale access plan')
    base,claims,relations,lineage=compile_field(parent,field,proposal,admitted=admitted)
    if base is None:return Family(plan,(),0,'TRIGGER_NOT_SATISFIED')
    require(base.scope==plan.scope and set(base.unknown)==set(base.rules)
            and not base.committed,'changed or nonprospective formation field')
    requirements={};before={}
    for b in plan.bindings:
        require(type(b) is Binding and b in admitted and b.warrant and b.activity in base.unknown
                and b.activity not in requirements and b.cells and len(set(b.cells))==len(b.cells),
                'unadmitted or duplicate role binding')
        a=base.rules[b.activity];bearers=set(a.parties)|set(a.veto)
        for c in b.cells:
            require(type(c) is tuple and len(c)==4 and type(c[1]) is int and c[1]==a.at
                    and all(type(c[i]) is str and c[i] for i in (0,2,3))
                    and c[3] in bearers,'unbound dated role cell')
            before[c]=None
        require({c[3] for c in b.cells}==bearers,'incomplete role bearer coverage')
        requirements[b.activity]=b.cells
    # Every new practice retains an independently qualified role inventory.
    # Absence of a binding is a hold, not permission or denial.
    require(set(requirements)==set(base.unknown),'incomplete formation role inventory')
    after=dict(before);seen=set()
    for e in plan.evidence:
        require(type(e) is Evidence and e in admitted and e.scope==base.scope and e.correspondence
                and type(e.answer) is Answer and e.answer in admitted,'unadmitted or out-of-scope access receipt')
        a=e.answer;c=(a.template,a.tick,a.role,a.bearer)
        require(c in before and c not in seen and a.receipt and a.warrant
                and (a.available is None or type(a.available) is bool),
                'unbound or duplicate access receipt')
        seen.add(c);after[c]=a.available
    groups,visited=_project(requirements,before,after,role_budget)
    if groups is None:return Family(plan,(),visited,'UNSEARCHED_ROLE_BUDGET')
    count=1
    for keys,rows in groups:
        count*=len(rows)
        if count>case_budget:return Family(plan,(),visited,'UNSEARCHED_ACCESS_CASE_BUDGET')
    known={k:all(after[c] is True for c in req) for k,req in requirements.items()}
    cases=[]
    for vector in product(*(rows for keys,rows in groups)):
        grants={k:v for (keys,_),row in zip(groups,vector) for k,v in zip(keys,row)}
        # Positive hypothetical grants remain UNKNOWN in Field. Only fully
        # evidenced role conjunctions may be known available. A negative
        # vector is a conditional possibility, not an observed denial.
        acts=[]
        law=tuple(sorted(grants.items()))
        receipt=digest((plan,law))
        grades=tuple((k,'RECEIPT_SUPPORTED' if known[k] else
                      'RECEIPT_DENIED' if any(after[c] is False for c in requirements[k]) else
                      'HYPOTHETICAL_GRANTED' if grants[k] else 'HYPOTHETICAL_DENIED')
                     for k in sorted(requirements))
        trace=(base.scope,law,receipt,grades,tuple(sorted(digest(e) for e in plan.evidence)))
        for k,a in base.rules.items():
            v=False if not grants[k] else True if known[k] else None
            acts.append(replace(a,admitted=v,admission_known_at=base.scope[2],
                source=a.source+':modeled-role-law:'+receipt,
                **{n:dict(getattr(a,n)) for n in ('uses','yields','requires','burdens')}))
        f=Field(base.scope[0],base.scope[1]+':roles:'+receipt,base.scope[2],dict(base.initial),tuple(acts))
        cases.append((law,f,claims,relations,lineage,receipt,trace))
    require(plan in admitted and all(b in admitted for b in plan.bindings)
            and all(e in admitted and e.answer in admitted for e in plan.evidence)
            and proposal in admitted and parent in admitted,'access admission revoked')
    return Family(plan,tuple(cases),visited,'COMPLETE_BOUNDED_ROLE_ACCESS_FAMILY')

def advance(parent,field,proposals,*,admitted,access_plans,schedule_budget=4096,
            role_budget=4096,case_budget=4096):
    """Conserve plural access laws and every feasible schedule in each law.
    Hypothetical role denial does not erase other admitted alternatives.
    """
    import z3 as z
    from C120_FORMATION_LIFECYCLE import lifecycle
    require(integer(schedule_budget) and schedule_budget>0 and type(proposals) is tuple
            and 2<=len(proposals)<=8 and len({p.packet for p in proposals})==len(proposals)
            and type(access_plans) is tuple and len(access_plans)==len(proposals),
            'plural exact access plans required')
    episodes=[];held=[];visited=0
    for p,plan in zip(proposals,access_plans):
        family=prepare(parent,field,p,plan,admitted=admitted,role_budget=role_budget,case_budget=case_budget)
        if family.state=='TRIGGER_NOT_SATISFIED':
            held.append((key(p.packet),family.state));continue
        if family.state!='COMPLETE_BOUNDED_ROLE_ACCESS_FAMILY':
            return Advance(family.state,(),visited,tuple(held))
        life,roster,_,_,_,_,_=lifecycle(parent,field,decode(p.packet))
        for law,f,claims,relations,lineage,receipt,trace in family.cases:
            solver=z.Solver();solver.set(timeout=10000);solver.add(*f.solver.assertions())
            while True:
                status=solver.check()
                if status==z.unsat:break
                if status!=z.sat:return Advance('UNSEARCHED_OWNER_HOLD',(),visited,tuple(held))
                if visited>=schedule_budget:return Advance('UNSEARCHED_SCHEDULE_BUDGET',(),visited,tuple(held))
                visited+=1;m=solver.model()
                chosen=tuple(sorted(k for k,v in f.choices.items() if z.is_true(m.eval(v,model_completion=True))))
                solver.add(z.Or(*(v!=(k in chosen) for k,v in f.choices.items())))
                e=_episode(f,chosen,parent.origins,parent.history,
                    parent.assumption_ids+(receipt,key(p.packet)),claims,relations,lineage,roster,life,trace)
                episodes.append((e,f))
    require(parent in admitted and all(p in admitted for p in proposals)
            and all(plan in admitted and all(b in admitted for b in plan.bindings)
                    and all(e in admitted and e.answer in admitted for e in plan.evidence)
                    for plan in access_plans),'access admission revoked')
    return Advance('COMPLETE_BOUNDED_MODELED_SUCCESSORS',tuple(episodes),visited,tuple(held))
