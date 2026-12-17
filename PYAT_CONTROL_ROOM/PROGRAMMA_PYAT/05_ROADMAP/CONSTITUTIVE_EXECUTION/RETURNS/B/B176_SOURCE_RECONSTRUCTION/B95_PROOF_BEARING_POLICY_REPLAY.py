"""Replay selected refinement policies with fixed-denominator proof receipts.

B91 independently checks measurement transitions and answer coverage, but
recomputes the terminal scientific court. B95 checks B92's already-produced
integer witnesses and exclusion tapes directly at fixed-denominator leaves.
AUTO may retain explicitly identified exhaustive fallback leaves. No sampling,
issuer, actual measurement or optimality authority follows from a proof.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from B84_ATTEMPT_POLICY_REPLAY import Certificate,Hold
from B91_REFINEMENT_POLICY_REPLAY import JointChecker
from B92_FIXED_DENOMINATOR_FEASIBILITY import prepare,verify as verify_query
from B88_JOINT_CONTEXT_CONCLUSIONS import SIGNS


@dataclass(frozen=True)
class QueryProof:
    requirements: tuple
    status: str
    witness: tuple=()
    directions: tuple=()
    tape: tuple=()


@dataclass(frozen=True)
class RivalProof:
    name: str
    label: str
    positive: QueryProof
    negatives: tuple


def _proof(q):
    return QueryProof(q['requirements'],q['status'],q.get('witness',()),q.get('directions',()),q.get('certificate',()))


def extract_settled(assessment):
    if assessment['status']!='ASSESSED' or assessment.get('backend')!='FIXED': raise ValueError('settled fixed assessment required')
    return tuple(RivalProof(r.name,s,_proof(y),tuple(_proof(n) for n in ns)) for r,s,y,ns in assessment['classification'])


def verify_settled(p,proofs,*,query_cap=4096,step_cap=10000,work_cap=1000000):
    """Every necessary conjunction needs a witness and all exclusions of its negation."""
    try:
        if type(proofs) is not tuple or len(proofs)!=len(p.rivals) or any(type(v) is not int or v<1 for v in (query_cap,step_cap,work_cap)): return None
        checked={}; labels=[]
        def check(q,requirements,status):
            requirements=tuple(sorted(requirements))
            if type(q) is not QueryProof or q.requirements!=requirements or q.status!=status: return False
            if requirements in checked: return checked[requirements]==q
            if len(checked)>=query_cap: raise Hold('QUERY_CAP')
            if status=='FEASIBLE':
                if q.tape!=(): return False
                receipt=dict(requirements=q.requirements,status=status,witness=q.witness,directions=q.directions)
            else:
                if q.witness!=() or q.directions!=() or type(q.tape) is not tuple: return False
                receipt=dict(requirements=q.requirements,status=status,certificate=q.tape)
            if not verify_query(p,receipt,step_cap=step_cap,work_cap=work_cap): return False
            checked[requirements]=q; return True
        for r,record in zip(p.rivals,proofs):
            if type(record) is not RivalProof or record.name!=r.name or type(record.negatives) is not tuple: return None
            if record.label=='IMPOSSIBLE':
                if record.negatives or not check(record.positive,r.requirements,'INFEASIBLE'): return None
            elif record.label=='NECESSARY':
                if not check(record.positive,r.requirements,'FEASIBLE'): return None
                alternatives=tuple(((i,other),) for i,s in r.requirements for other in SIGNS if other!=s)
                if len(record.negatives)!=len(alternatives) or not all(check(q,k,'INFEASIBLE') for q,k in zip(record.negatives,alternatives)): return None
            else: return None
            labels.append((r.name,record.label))
        return tuple(labels)
    except (KeyError,TypeError,IndexError,AttributeError,ValueError,OverflowError): return None


class ProofChecker(JointChecker):
    def __init__(self,*args,method='FIXED',**options):
        if method not in ('FIXED','AUTO'): raise ValueError('proof-bearing replay requires FIXED or AUTO')
        super().__init__(*args,method=method,**options)
        self.digest=sha256(('B95:'+self.digest).encode()).hexdigest()
        self.fixed_leaves=0; self.exhaustive_leaves=0

    def walk(self,frames,proof,left,cash):
        if type(proof) is tuple and proof and proof[0]=='FIXED_LEAF':
            self.nodes+=1
            if self.nodes>self.node_cap: raise Hold('NODE_CAP')
            if len(proof)!=3: raise ValueError('invalid fixed proof leaf')
            ds=[]
            for f in frames:
                d={}
                for (r,_),n in f.items(): d[r]=d.get(r,0)+n
                ds.append(d)
            g=self.grammar
            p,meta=prepare(ds[0].items(),ds[1].items(),self.roles,g.contexts,self.exposure,self.outcome,self.d,self.exposed,self.positive,g.scopes,g.rivals,
                left_n=self.n[0],right_n=self.n[1],scope_cap=g.scope_cap,rival_cap=g.rival_budget,
                **{k:v for k,v in self.proof_options.items() if k in ('variable_cap','compile_cap')})
            if p is None: raise Hold(meta['reason'])
            labels=verify_settled(p,proof[2],**{k:v for k,v in self.proof_options.items() if k in ('query_cap','step_cap','work_cap')})
            if labels is None or labels!=proof[1]: raise ValueError('fixed leaf proof not verified')
            if self.joint_goal=='UNIQUE' and sum(s=='NECESSARY' for _,s in labels)!=1: raise ValueError('joint leaf not unique')
            self.fixed_leaves+=1; return F(),F()
        if type(proof) is tuple and proof and proof[0]=='LEAF':
            # No downgrading a fixed proof into search-based reclassification.
            yi=self.roles.index(self.outcome)
            if self.method!='AUTO' or not any(any(v is None for i,v in enumerate(r) if i!=yi) for f in frames for r,_ in f):
                raise ValueError('unqualified exhaustive fallback leaf')
            self.exhaustive_leaves+=1
        return super().walk(frames,proof,left,cash)


def _extract(node,left):
    if not node['guaranteed']: raise ValueError('no selected guarantee')
    if node['status']=='STOP':
        q=node['assessment']
        if q.get('backend')=='FIXED': return ('FIXED_LEAF',node['classification'],extract_settled(q))
        if q.get('backend')=='EXHAUSTIVE' and q.get('fallback')=='NONOUTCOME_UNKNOWN': return ('LEAF',node['classification'])
        raise ValueError('unqualified scientific leaf')
    if left<=0 or node['status']!='PROVED_POLICY': raise ValueError('invalid selected policy')
    t=node['selected']; return ('OFFER',t['scoped'],tuple((a,_extract(c,left-1)) for a,c in t['branches']))


def certify(policy_result,*args,**options):
    c=ProofChecker(*args,**options)
    try:
        proof=_extract(policy_result['root'],c.depth); a,b=c.walk(c.frames,proof,c.depth,c.cash)
        if (a,b)!=(policy_result['root']['best_cost'],policy_result['root']['worst_cost']): raise ValueError('claimed costs do not replay')
    except Hold as e: return dict(status='HELD',reason=str(e))
    return dict(status='CERTIFIED',certificate=Certificate(c.digest,proof,a,b,c.nodes,c.answers),fixed_leaves=c.fixed_leaves,exhaustive_leaves=c.exhaustive_leaves,
        grade='SELECTED_POLICY_FIXED_PROOFS_REPLAYED_EXHAUSTIVE_FALLBACK_RECOMPUTED_NOT_SOURCE_AUTHORITY')


def verify(certificate,*args,**options):
    try:
        c=ProofChecker(*args,**options)
        if (type(certificate) is not Certificate or certificate.digest!=c.digest or type(certificate.best_cost) is not F or type(certificate.worst_cost) is not F
            or type(certificate.nodes) is not int or type(certificate.answers) is not int): return False
        a,b=c.walk(c.frames,certificate.proof,c.depth,c.cash)
        return (a,b,c.nodes,c.answers)==(certificate.best_cost,certificate.worst_cost,certificate.nodes,certificate.answers)
    except (Hold,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError): return False
