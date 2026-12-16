"""Attempt-aware inquiry and proof cover over partial quantitative laws.

Reuse B83 search, B84 transition replay, B105 context completions and B101
quantitative proof receipts. A settled partial leaf needs every compatible
conditioning completion; no adaptive or feasibility search in replay.
"""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from json import dumps
from B82_CONTEXT_INQUIRY import _grammar,_counts
from B83_ATTEMPT_AWARE_POLICY import _search
from B84_ATTEMPT_POLICY_REPLAY import Certificate,Hold
from B91_REFINEMENT_POLICY_REPLAY import _material
from B99_FROZEN_QUANTITATIVE_BANDS import _problem
from B100_QUANTITATIVE_INQUIRY import _premises,QuantitativeChecker
from B101_QUANTITATIVE_PROOF_REPLAY import receipt,verify_receipt,AssessmentReceipt
from B105_PARTIAL_QUANTITATIVE_LAWS import assess_projected,completions,assess_pairs


def _limits(options):
    a=dict(signature_cap=4096,allocation_cap=1000,pair_cap=256); a.update(dict(options or {}))
    if set(a)!={'signature_cap','allocation_cap','pair_cap'} or any(type(v) is not int or v<1 for v in a.values()): raise ValueError('explicit positive allocation limits required')
    return a


def _mode(value):
    if type(value) is not str or value not in ('RAW','QUOTIENT','HYBRID'):raise ValueError('exact conditioning completion mode required')
    return value


def _completion_cover(g,data,roles,n,alloc,mode):
    if mode=='QUOTIENT':
        # Lazy import: B112 uses B110's general receipt checker, which uses
        # this module's allocation limits. No second policy engine.
        from B112_QUANTITATIVE_SCOPE_QUOTIENT import quotient
        return quotient(g,data,roles,n,**alloc)
    return completions(g,data,roles,n,**alloc)


def policy(frozen,names,left,right,axes,*,left_n,right_n,field_costs,sizes,max_order,
           minimum_fraction=F(1),depth=2,cost_cap=None,offer_budget=16,node_cap=256,answer_cap=2000,outcome_cap=256,
           prepare_options=None,proof_options=None,allocation_options=None,completion_mode='RAW'):
    g,names,prep,proof,rs=_premises(frozen,names,prepare_options,proof_options); alloc=_limits(allocation_options); mode=_mode(completion_mode)
    if (type(depth) is not int or not 0<=depth<=4 or any(type(v) is not int or v<1 for v in (offer_budget,node_cap,answer_cap,outcome_cap))
        or cost_cap is not None and (type(cost_cap) is not F or cost_cap<0)): raise ValueError('explicit bounded inquiry limits required')
    p=g.parent; axes=tuple(axes); roles,d,sizes,exposed,positive=_grammar(axes,g.contexts,p.exposure,p.outcome,dict(g.domains),p.exposed,p.positive,field_costs,sizes,max_order,minimum_fraction)
    n=(left_n,right_n); data=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n)); frames=tuple({(r,()):c for r,c in f.items()} for f in data)
    def assess(projected):
        if mode=='HYBRID':
            from B115_HYBRID_QUANTITATIVE_COURT import assess
            return assess(g,rs,projected,roles,n,prep,proof,alloc,frozen,names)
        if mode=='RAW':return assess_projected(g,rs,projected,roles,n,prep,proof,**alloc)
        from B112_QUANTITATIVE_SCOPE_QUOTIENT import GRADE
        pairs,meta=_completion_cover(g,projected,roles,n,alloc,mode)
        if pairs is None:return dict(status='HELD',**meta,grade=GRADE)
        return assess_pairs(rs,pairs,meta,lambda fs:_problem(g,*fs,roles,n,prep),proof,grade=GRADE)
    def decide(q):
        if 'classification' not in q: return tuple((r.name,'HELD') for r in rs),False,False,True,'UNSETTLED'
        labels=tuple((r.name,s) for r,s,_,_ in q['classification']); held=q['status']!='ASSESSED' or any(s=='HELD' for _,s in labels)
        settled=not held and all(s in ('NECESSARY','IMPOSSIBLE') for _,s in labels)
        return labels,settled,settled,held,'UNSETTLED'
    result=_search(frames,roles,d,field_costs,sizes,max_order,minimum_fraction,depth,cost_cap,offer_budget,node_cap,answer_cap,outcome_cap,assess,decide)
    return dict(result,frozen=frozen,frames=names,completion_mode=mode,grade='PARTIAL_QUANTITATIVE_MODELED_INQUIRY_NOT_ACTUAL_MEASUREMENT')


class CoverChecker(QuantitativeChecker):
    def __init__(self,*args,allocation_options=None,completion_mode='RAW',**opts):
        super().__init__(*args,**opts); self.alloc=_limits(allocation_options);self.mode=_mode(completion_mode)
        self.digest=sha256(dumps(_material(('B106',self.digest,tuple(sorted(self.alloc.items())))),separators=(',',':')).encode()).hexdigest()
        if self.mode!='RAW':self.digest=sha256(('B113:'+self.mode+':'+self.digest).encode()).hexdigest()

    def walk(self,frames,proof,left,cash):
        if self.mode=='HYBRID' and type(proof) is tuple and proof and proof[0]=='HYBRID_QUANT_LEAF':
            from B83_ATTEMPT_AWARE_POLICY import project
            from B115_HYBRID_QUANTITATIVE_COURT import verify_leaf
            self.nodes+=1
            if self.nodes>self.node_cap:raise Hold('NODE_CAP')
            if not verify_leaf(self.g,self.rivals,project(frames),self.roles,self.n,self.prep,self.proof_options,self.alloc,proof):raise ValueError('hybrid leaf not verified')
            return F(),F()
        if self.mode=='HYBRID' and type(proof) is tuple and proof and proof[0]=='PARTIAL_QUANT_LEAF':raise ValueError('wrong hybrid proof mode')
        if type(proof) is tuple and proof and proof[0]=='PARTIAL_QUANT_LEAF':
            self.nodes+=1
            if self.nodes>self.node_cap: raise Hold('NODE_CAP')
            if len(proof)!=3 or type(proof[2]) is not tuple: raise ValueError('invalid partial quantitative leaf')
            labels,cover=proof[1:]; ds=[]
            for f in frames:
                d={}
                for (r,_),n in f.items(): d[r]=d.get(r,0)+n
                ds.append(d)
            pairs,meta=_completion_cover(self.g,ds,self.roles,self.n,self.alloc,self.mode)
            if pairs is None: raise Hold(meta['reason'])
            if len(cover)!=meta['pairs']: raise ValueError('incomplete conditioning completion cover')
            budget=self.proof_options.get('query_cap',4096)
            for fs,c in zip(product(*pairs),cover):
                p,m=_problem(self.g,*fs,self.roles,self.n,self.prep)
                if p is None: raise Hold(m['reason'])
                if budget<1: raise Hold('QUERY_CAP')
                v=verify_receipt(p,self.rivals,c,**{**self.proof_options,'query_cap':budget})
                if v is None or v!=labels or any(s not in ('NECESSARY','IMPOSSIBLE') for _,s in v): raise ValueError('conditioning completion proof not verified')
                # Exact distinct query count of a settled assessment. A local
                # impossible law has only its positive exclusion; necessary
                # laws retain all negated alternatives, including undefined.
                budget-=len({q.claims for z in c.proofs for q in (z.positive,*z.negatives)})
            return F(),F()
        if type(proof) is tuple and proof and proof[0]=='LEAF': raise ValueError('unproved partial quantitative leaf')
        return super().walk(frames,proof,left,cash)


def _extract(node,left,c):
    if not node['guaranteed']: raise ValueError('no selected guarantee')
    if node['status']=='STOP':
        a=node['assessment']; cover=[]
        if c.mode=='HYBRID':
            if a.get('leaf') is None:raise ValueError('hybrid leaf missing')
            return a['leaf']
        if a.get('status')!='ASSESSED' or a['unvisited'] or a['visited']!=a['pairs']: raise ValueError('complete conditioning cover required')
        for v in a['local']:
            p,m=_problem(c.g,*v['frames'],c.roles,c.n,c.prep)
            if p is None: raise Hold(m['reason'])
            cover.append(receipt(p,c.rivals,v['assessment']))
        return ('PARTIAL_QUANT_LEAF',node['classification'],tuple(cover))
    if left<=0 or node['status']!='PROVED_POLICY': raise ValueError('invalid selected policy')
    t=node['selected']; return ('OFFER',t['scoped'],tuple((a,_extract(v,left-1,c)) for a,v in t['branches']))


def certify(policy_result,*args,**opts):
    c=CoverChecker(*args,**opts)
    try:
        proof=_extract(policy_result['root'],c.depth,c); a,b=c.walk(c.frames,proof,c.depth,c.cash)
        if (a,b)!=(policy_result['root']['best_cost'],policy_result['root']['worst_cost']): raise ValueError('claimed costs do not replay')
    except Hold as e: return dict(status='HELD',reason=str(e))
    return dict(status='CERTIFIED',certificate=Certificate(c.digest,proof,a,b,c.nodes,c.answers),grade='PARTIAL_QUANTITATIVE_POLICY_PROOF_COVER_NOT_SOURCE_AUTHORITY')


def verify(certificate,*args,**opts):
    try:
        c=CoverChecker(*args,**opts)
        if (type(certificate) is not Certificate or certificate.digest!=c.digest or type(certificate.best_cost) is not F or type(certificate.worst_cost) is not F or type(certificate.nodes) is not int or type(certificate.answers) is not int): return False
        a,b=c.walk(c.frames,certificate.proof,c.depth,c.cash)
        return (a,b,c.nodes,c.answers)==(certificate.best_cost,certificate.worst_cost,certificate.nodes,certificate.answers)
    except (Hold,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError): return False
