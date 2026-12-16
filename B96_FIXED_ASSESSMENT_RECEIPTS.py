"""Proof-bearing scientific assessments including contingent rival laws.

A contingent conclusion needs both a satisfying and a falsifying completion.
Use exact B92 variables and proof checker; B95's receipt types are shared.
No probabilities, independent sampling, source grants or selected completions.
"""
from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from B91_REFINEMENT_POLICY_REPLAY import _material
from B95_PROOF_BEARING_POLICY_REPLAY import QueryProof,RivalProof,_proof
from B92_FIXED_DENOMINATOR_FEASIBILITY import FixedProblem,verify as verify_query
from B88_JOINT_CONTEXT_CONCLUSIONS import SIGNS


@dataclass(frozen=True)
class AssessmentReceipt:
    problem_digest: str
    proofs: tuple


def identity(p):
    if type(p) is not FixedProblem: raise ValueError('fixed problem required')
    return sha256(dumps(('B96',_material(p)),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def extract(p,assessment):
    if assessment.get('status')!='ASSESSED' or tuple(r for r,_,_,_ in assessment['classification'])!=p.rivals:
        raise ValueError('complete fixed assessment required')
    proofs=[]
    for r,s,y,ns in assessment['classification']:
        if s=='CONTINGENT':
            # A single feasible negation proves contingency; do not present
            # a held or unvisited alternative as a scientific exclusion.
            ns=tuple(n for n in ns if n['status']=='FEASIBLE')[:1]
        proofs.append(RivalProof(r.name,s,_proof(y),tuple(_proof(n) for n in ns)))
    return AssessmentReceipt(identity(p),tuple(proofs))


def verify(p,receipt,*,query_cap=4096,step_cap=10000,work_cap=1000000):
    """Check every rival, without invoking query or classification search."""
    try:
        if (type(receipt) is not AssessmentReceipt or receipt.problem_digest!=identity(p)
            or type(receipt.proofs) is not tuple or len(receipt.proofs)!=len(p.rivals)
            or any(type(v) is not int or v<1 for v in (query_cap,step_cap,work_cap))): return None
        checked={}; labels=[]
        def check(q,requirements,status):
            k=tuple(sorted(requirements))
            if type(q) is not QueryProof or q.requirements!=k or q.status!=status: return False
            if k in checked: return checked[k]==q
            if len(checked)>=query_cap: return False
            if status=='FEASIBLE':
                if q.tape!=(): return False
                raw=dict(requirements=k,status=status,witness=q.witness,directions=q.directions)
            else:
                if q.witness!=() or q.directions!=() or type(q.tape) is not tuple: return False
                raw=dict(requirements=k,status=status,certificate=q.tape)
            if not verify_query(p,raw,step_cap=step_cap,work_cap=work_cap): return False
            checked[k]=q; return True
        for r,z in zip(p.rivals,receipt.proofs):
            if type(z) is not RivalProof or z.name!=r.name or type(z.negatives) is not tuple: return None
            alt=tuple(((i,s),) for i,v in r.requirements for s in SIGNS if s!=v)
            if z.label=='IMPOSSIBLE':
                if z.negatives or not check(z.positive,r.requirements,'INFEASIBLE'): return None
            elif z.label=='NECESSARY':
                if not check(z.positive,r.requirements,'FEASIBLE') or len(z.negatives)!=len(alt): return None
                if not all(check(q,k,'INFEASIBLE') for q,k in zip(z.negatives,alt)): return None
            elif z.label=='CONTINGENT':
                if not check(z.positive,r.requirements,'FEASIBLE') or len(z.negatives)!=1: return None
                q=z.negatives[0]
                if type(q) is not QueryProof or q.requirements not in alt or not check(q,q.requirements,'FEASIBLE'): return None
            else: return None
            labels.append((r.name,z.label))
        return tuple(labels)
    except (KeyError,TypeError,IndexError,AttributeError,ValueError,OverflowError): return None
