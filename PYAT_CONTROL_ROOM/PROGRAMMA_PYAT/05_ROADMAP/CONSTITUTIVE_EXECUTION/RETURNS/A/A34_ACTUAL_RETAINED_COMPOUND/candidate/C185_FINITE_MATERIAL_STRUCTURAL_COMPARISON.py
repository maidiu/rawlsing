"""Joint finite structural predictions against explicitly aligned C182 profiles.

U04 owns finite structural evaluation; B155 owns exact observation reading;
C182 owns material possibilities. This is a model-to-model court, not an
empirical intervention, a causal identification or a selected material future.
"""
from dataclasses import dataclass
import json
from C115_BECOMING_FORMATIONS import require
from C182_COMPARATIVE_REPRODUCTION import Comparison,compare
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount,Equation,abduce,_evaluate,_clean_assignment


@dataclass(frozen=True)
class Baseline:
    variable: str
    operand: str
    warrant: str  # exact value/meaning/unit correspondence, not inferred by names


@dataclass(frozen=True)
class Outcome:
    axis: str
    variable: str
    meanings: tuple  # ((C182 rational numerator, denominator), canonical U04 value)
    warrant: str


@dataclass(frozen=True)
class Rival:
    account: StructuralAccount
    baseline: tuple
    intervention: tuple  # (variable, canonical raw value); hypothetical only
    outcomes: tuple
    warrant: str


@dataclass(frozen=True)
class Inquiry:
    material: Comparison
    observations: object  # B155 Inquiry
    rivals: tuple
    warrant: str
    max_worlds: int=4096
    pair_budget: int=1000000
    row_cap: int=100000


def _text(s):return type(s) is str and 0<len(s.strip())<=4096


def _token(s):
    require(type(s) is str and len(s.encode())<=16384,'invalid canonical finite value')
    try:valid=canonical(json.loads(s))==s
    except (ValueError,TypeError,RecursionError) as exc:raise ValueError('invalid canonical finite value') from exc
    require(valid,'noncanonical finite value')
    return s


def _fresh(a):
    require(type(a) is StructuralAccount,'exact finite account required')
    # Rebuild from immutable canonical payload, never trust mutable internal maps.
    e=tuple(Equation(x.target,x.parents,tuple((tuple(json.loads(v) for v in i),json.loads(o)) for i,o in x.table)) for x in a.equations)
    f=StructuralAccount(a.name,tuple((k,tuple(json.loads(v) for v in vals)) for k,vals in a.domains),e,a.description)
    require(f==a and f.id==a.id,'changed finite account identity')
    return f


def _grades(values,rows):
    """B155's functional-equality atom rule over exact already-read rows."""
    result=[]
    for value in values:
        pos=tuple(r for r in rows if r[2]=='ASSERTED' and r[3]==value)
        neg=tuple(r for r in rows if (r[2]=='DENIED' and r[3]==value) or (r[2]=='ASSERTED' and r[3]!=value))
        label={(True,False):'SUPPORTED_ONLY',(False,True):'COUNTERSUPPORTED_ONLY',(True,True):'CONFLICTED',(False,False):'UNRESOLVED'}[bool(pos),bool(neg)]
        result.append((value,label,pos,neg))
    return tuple(result)


def _plan(r,axes,operands,source,admitted):
    require(type(r) is Rival and r in admitted and r.account in admitted and _text(r.warrant)
            and type(r.baseline) is tuple and len(r.baseline)<=64 and type(r.intervention) is tuple and len(r.intervention)<=64
            and type(r.outcomes) is tuple and len(r.outcomes)==len(axes),'unadmitted finite rival correspondence')
    a=_fresh(r.account);domains=dict(a.domains);graded=[];used=set();positive={};negative={}
    for b in r.baseline:
        require(type(b) is Baseline and b in admitted and _text(b.warrant) and b.variable in domains
                and b.variable not in used and b.operand in operands and operands[b.operand].functional,'unbound functional baseline')
        used.add(b.variable)
        g=_grades(domains[b.variable],source['operands'][b.operand]);graded.append((b,g))
        yes=tuple(v for v,label,_,_ in g if label=='SUPPORTED_ONLY')
        require(len(yes)<=1,'inconsistent exclusive baseline grades')
        if yes:positive[b.variable]=json.loads(yes[0])
        negative[b.variable]={v for v,label,_,_ in g if label=='COUNTERSUPPORTED_ONLY'}
    acts={}
    for row in r.intervention:
        require(type(row) is tuple and len(row)==2 and type(row[0]) is str and row[0] in domains and row[0] not in acts,'invalid intervention mapping')
        token=_token(row[1]);require(token in domains[row[0]],'intervention outside model domain');acts[row[0]]=token
    outcome={}
    for b in r.outcomes:
        require(type(b) is Outcome and b in admitted and _text(b.warrant) and b.axis in axes and b.axis not in outcome
                and b.variable in domains and type(b.meanings) is tuple and 1<=len(b.meanings)<=256,'unbound material outcome correspondence')
        table={}
        for row in b.meanings:
            require(type(row) is tuple and len(row)==2 and type(row[0]) is tuple and len(row[0])==2
                    and all(type(i) is int for i in row[0]) and row[0][1]>0 and row[0] not in table,'invalid material value mapping')
            from math import gcd
            require(gcd(*row[0])==1,'noncanonical rational material value')
            table[row[0]]=_token(row[1])  # outside-domain observed meaning is explicit resistance
        outcome[b.axis]=(b.variable,table)
    require(set(outcome)==set(axes),'incomplete joint material axis mapping')
    return a,tuple(graded),positive,negative,acts,tuple(outcome[k] for k in axes)


def _joint(a,positive,negative,acts,outputs,max_worlds):
    bg=abduce(a,positive,max_worlds=max_worlds)
    # Public raw input is normalized once by the received U04 owner.
    acts=_clean_assignment(a,{k:json.loads(v) for k,v in acts.items()},'intervention')
    vectors={};fits=0
    for w in bg.compatible_exogenous:
        world=dict(w);before=_evaluate(a,world,{})
        if any(before[k] in v for k,v in negative.items()):continue
        fits+=1;after=_evaluate(a,world,acts);vector=tuple(after[k] for k,_ in outputs)
        vectors.setdefault(vector,[]).append(w)
    return bg,fits,tuple((v,tuple(ws)) for v,ws in sorted(vectors.items()))


def _compare(profiles,outputs,vectors,complete,fits,budget):
    required=len(profiles)*len(vectors)
    rows=[];used=0
    for profile,ids in profiles:
        cells=tuple(table.get(value) for value,(_,table) in zip(profile,outputs))
        known=tuple((i,v) for i,v in enumerate(cells) if v is not None)
        if len(vectors)>budget-used:
            state='UNSEARCHED_JOINT_COMPARISON_BUDGET';matches=None
        else:
            used+=len(vectors);matches=tuple(i for i,(v,_) in enumerate(vectors) if all(v[j]==x for j,x in known))
            state=('BASELINE_INCOMPATIBLE' if complete and not fits else 'NO_MAPPED_MATERIAL_CELLS' if not known else
                   'COMPATIBLE_JOINT_WITNESS' if matches and len(known)==len(cells) else
                   'PARTIALLY_MAPPED_COMPATIBLE_WITNESS' if matches else 'JOINT_MODELED_CONTRADICTION' if complete else 'UNSEARCHED_STRUCTURAL_WORLDS')
        rows.append(dict(profile=profile,episodes=ids,mapped=cells,state=state,matching_vectors=matches))
    return tuple(rows),used,required


def read(inquiry,fabric,*,admitted):
    from B155_OBSERVATION_SCIENCE import validate,read as observe
    require(type(admitted) is tuple and type(inquiry) is Inquiry and inquiry in admitted and _text(inquiry.warrant)
            and type(inquiry.material) is Comparison and inquiry.material in admitted
            and type(inquiry.rivals) is tuple and 2<=len(inquiry.rivals)<=8
            and type(inquiry.max_worlds) is int and 1<=inquiry.max_worlds<=32768
            and type(inquiry.pair_budget) is int and 1<=inquiry.pair_budget<=2000000
            and type(inquiry.row_cap) is int and 1<=inquiry.row_cap<=1000000,'unadmitted finite material comparison')
    material=compare(inquiry.material,admitted=admitted)
    if 'right_profiles' not in material:
        return dict(state=material['state'],material=material,rivals=(),selected=None,actual_history=None)
    axes=tuple(a.name for a in inquiry.material.axes)
    operands=validate(inquiry.observations,admitted)
    source=observe(inquiry.observations,fabric,admitted=admitted,row_cap=inquiry.row_cap)
    plans=tuple(_plan(r,axes,operands,source,admitted) for r in inquiry.rivals)
    require(len({p[0].id for p in plans})==len(plans),'duplicate finite structural account')
    rivals=[];used=0
    for r,(a,graded,positive,negative,acts,outputs) in zip(inquiry.rivals,plans):
        bg,fits,vectors=_joint(a,positive,negative,acts,outputs,inquiry.max_worlds)
        rows,cost,required=_compare(material['right_profiles'],outputs,vectors,bg.complete,fits,inquiry.pair_budget-used);used+=cost
        rivals.append(dict(rival=r,baseline_grades=graded,baseline=bg,compatible_worlds=fits,vectors=vectors,profiles=rows,
                           pair_checks=cost,pair_checks_required=required))
    require(observe(inquiry.observations,fabric,admitted=admitted,row_cap=inquiry.row_cap)==source,'changed baseline evidence')
    return dict(state='COMPLETE_BOUNDED_JOINT_COMPARISON' if all(x['baseline'].complete and x['pair_checks']==x['pair_checks_required'] and all(None not in p['mapped'] for p in x['profiles']) for x in rivals) else 'PARTIAL_JOINT_COMPARISON',
                inquiry=inquiry,source=source,material=material,rivals=tuple(rivals),pair_checks=used,
                grade='SCOPED_FINITE_MODEL_TO_MODEL_COMPARISON_NOT_CAUSAL_IDENTIFICATION',selected=None,actual_history=None,receipt=None)
