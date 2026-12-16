"""Replay quantitative assessments and selected policies with no feasibility search.

Receipts certify modeled finite count completions, not empirical source authority.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from json import dumps
from B91_REFINEMENT_POLICY_REPLAY import _material
from B98_QUANTITATIVE_RIVALS import Rival, alternatives, verify as verify_query, _admit
from B99_FROZEN_QUANTITATIVE_BANDS import _problem
from B100_QUANTITATIVE_INQUIRY import QuantitativeChecker
from B84_ATTEMPT_POLICY_REPLAY import Certificate, Hold


@dataclass(frozen=True)
class QueryProof:
    claims: tuple
    status: str
    witness: tuple=()
    values: tuple=()
    tape: tuple=()


@dataclass(frozen=True)
class RivalProof:
    name: str
    label: str
    positive: QueryProof
    negatives: tuple


@dataclass(frozen=True)
class AssessmentReceipt:
    digest: str
    proofs: tuple


def identity(p,rivals):
    if type(rivals) is not tuple or not rivals or any(type(r) is not Rival or type(r.name) is not str or not r.name or not r.claims for r in rivals) or len({r.name for r in rivals})!=len(rivals):
        raise ValueError('exact quantitative rival family required')
    for r in rivals: _admit(p,r.claims)
    return sha256(dumps(_material(('B101',p,rivals)),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def _proof(q):
    return QueryProof(q['claims'],q['status'],q.get('witness',()),q.get('values',()),q.get('certificate',()))


def extract(rivals,assessment):
    if assessment.get('status')!='ASSESSED' or tuple(r for r,*_ in assessment['classification'])!=rivals: raise ValueError('complete quantitative assessment required')
    result=[]
    for r,s,y,ns in assessment['classification']:
        if s=='CONTINGENT': ns=tuple(n for n in ns if n['status']=='FEASIBLE')[:1]
        result.append(RivalProof(r.name,s,_proof(y),tuple(map(_proof,ns))))
    return tuple(result)


def receipt(p,rivals,assessment):
    return AssessmentReceipt(identity(p,rivals),extract(rivals,assessment))


def verify_proofs(p,rivals,proofs,*,query_cap=4096,step_cap=10000,work_cap=1000000):
    try:
        identity(p,rivals)
        if type(proofs) is not tuple or len(proofs)!=len(rivals) or any(type(v) is not int or v<1 for v in (query_cap,step_cap,work_cap)): return None
        seen={}; labels=[]
        def check(q,claims,status):
            if type(q) is not QueryProof or q.claims!=claims or q.status!=status: return False
            if claims in seen: return seen[claims]==q
            if len(seen)>=query_cap: return False
            if status=='FEASIBLE':
                if q.tape!=() or type(q.values) is not tuple or any(v is not None and type(v) is not F for v in q.values): return False
                raw=dict(claims=claims,status=status,witness=q.witness,values=q.values)
            else:
                if q.witness!=() or q.values!=() or type(q.tape) is not tuple: return False
                raw=dict(claims=claims,status=status,certificate=q.tape)
            if not verify_query(p,raw,step_cap=step_cap,work_cap=work_cap): return False
            seen[claims]=q; return True
        for r,z in zip(rivals,proofs):
            if type(z) is not RivalProof or z.name!=r.name or type(z.negatives) is not tuple: return None
            alt=tuple((a,) for c in r.claims for a in alternatives(c))
            if z.label=='IMPOSSIBLE':
                if z.negatives or not check(z.positive,r.claims,'INFEASIBLE'): return None
            elif z.label=='NECESSARY':
                if not check(z.positive,r.claims,'FEASIBLE') or len(z.negatives)!=len(alt) or not all(check(q,a,'INFEASIBLE') for q,a in zip(z.negatives,alt)): return None
            elif z.label=='CONTINGENT':
                if not check(z.positive,r.claims,'FEASIBLE') or len(z.negatives)!=1: return None
                q=z.negatives[0]
                if type(q) is not QueryProof or q.claims not in alt or not check(q,q.claims,'FEASIBLE'): return None
            else: return None
            labels.append((r.name,z.label))
        return tuple(labels)
    except (KeyError,TypeError,IndexError,AttributeError,ValueError,OverflowError): return None


def verify_receipt(p,rivals,r,**caps):
    try:
        if type(r) is not AssessmentReceipt or r.digest!=identity(p,rivals): return None
        return verify_proofs(p,rivals,r.proofs,**caps)
    except (KeyError,TypeError,IndexError,AttributeError,ValueError,OverflowError): return None


class ProofChecker(QuantitativeChecker):
    def __init__(self,*args,**opts):
        super().__init__(*args,**opts)
        self.digest=sha256(('B101:'+self.digest).encode()).hexdigest()

    def walk(self,frames,proof,left,cash):
        if type(proof) is tuple and proof and proof[0]=='QUANTITATIVE_LEAF':
            self.nodes+=1
            if self.nodes>self.node_cap: raise Hold('NODE_CAP')
            if len(proof)!=3: raise ValueError('invalid quantitative leaf')
            ds=[]
            for f in frames:
                d={}
                for (r,_),n in f.items(): d[r]=d.get(r,0)+n
                ds.append(d)
            p,m=_problem(self.g,ds[0].items(),ds[1].items(),self.roles,self.n,self.prep)
            if p is None: raise Hold(m['reason'])
            labels=verify_proofs(p,self.rivals,proof[2],**self.proof_options)
            if labels is None or labels!=proof[1] or any(s not in ('NECESSARY','IMPOSSIBLE') for _,s in labels): raise ValueError('quantitative leaf proof not verified')
            return F(),F()
        if type(proof) is tuple and proof and proof[0]=='LEAF': raise ValueError('unproved quantitative leaf')
        return super().walk(frames,proof,left,cash)


def _extract(node,left,rivals):
    if not node['guaranteed']: raise ValueError('no selected guarantee')
    if node['status']=='STOP': return ('QUANTITATIVE_LEAF',node['classification'],extract(rivals,node['assessment']))
    if left<=0 or node['status']!='PROVED_POLICY': raise ValueError('invalid selected policy')
    t=node['selected']; return ('OFFER',t['scoped'],tuple((a,_extract(c,left-1,rivals)) for a,c in t['branches']))


def certify(policy_result,*args,**options):
    c=ProofChecker(*args,**options)
    try:
        proof=_extract(policy_result['root'],c.depth,c.rivals); a,b=c.walk(c.frames,proof,c.depth,c.cash)
        if (a,b)!=(policy_result['root']['best_cost'],policy_result['root']['worst_cost']): raise ValueError('claimed costs do not replay')
    except Hold as e: return dict(status='HELD',reason=str(e))
    return dict(status='CERTIFIED',certificate=Certificate(c.digest,proof,a,b,c.nodes,c.answers),grade='QUANTITATIVE_POLICY_PROOFS_REPLAYED_NOT_SOURCE_AUTHORITY')


def verify(certificate,*args,**options):
    try:
        c=ProofChecker(*args,**options)
        if (type(certificate) is not Certificate or certificate.digest!=c.digest or type(certificate.best_cost) is not F or type(certificate.worst_cost) is not F or type(certificate.nodes) is not int or type(certificate.answers) is not int): return False
        a,b=c.walk(c.frames,certificate.proof,c.depth,c.cash)
        return (a,b,c.nodes,c.answers)==(certificate.best_cost,certificate.worst_cost,certificate.nodes,certificate.answers)
    except (Hold,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError): return False
