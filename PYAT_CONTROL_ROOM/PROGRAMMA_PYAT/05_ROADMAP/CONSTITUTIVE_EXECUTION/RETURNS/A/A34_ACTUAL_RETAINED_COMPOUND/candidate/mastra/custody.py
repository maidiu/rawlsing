"""Detached repair candidate for the incumbent Study acquisition boundary.

Guard the ordinary mutable local scientific graph during an authorized issuer
callback; reject changes before adopting its returned product. On a failed
learn or adapter transaction, restore local containers in place, conserving
returned-call accounting. This is NOT an in-process security sandbox or a
rollback of external issuance or mutation of opaque owner objects.
"""
from collections import Counter,defaultdict
from dataclasses import fields,is_dataclass
from fractions import Fraction
from contextlib import contextmanager

# Explicitly owned local Study fields. Owner carrier and admitted products are
# reference-pinned, not recursively copied or restored as external resources.
_ROOTS=('cold','basis_ref','refs','meanings','positions','acquired','panels','findings','numerical','calls')
_GRAPH=('refs','meanings','positions','panels','findings','numerical')
_LOCAL_RECORDS={'Panel','Forecast','Pattern','Finding','Question','Reading'}


class CustodyChanged(Exception): pass


def _same(a,b):
    # Value identity for immutable primitives; reference identity otherwise.
    if type(a) is not type(b): return False
    return a==b if type(a) in (str,int,bool,bytes,Fraction,type(None)) else a is b


class LocalState:
    """Preserve exact local references, order, nested containers and aliases.

    Local record receipt fields are opaque owner references. Product internals
    are deliberately outside this guard; existing live owner admission must
    still run. Arbitrary callback access to Python globals is out of scope.
    """
    def __init__(self,study,*,node_cap=100000):
        if type(node_cap) is not int or node_cap<1: raise ValueError('positive local custody cap required')
        self.study=study; self.root=tuple((k,getattr(study,k)) for k in _ROOTS)
        self.extra=tuple((k,v) for k,v in vars(study).items() if k not in _ROOTS)
        self.nodes=[]; self.seen=set(); self.cap=node_cap
        for k,v in self.root:
            if k in _GRAPH:self._visit(v)
            elif k=='acquired':self._visit(v,descend=False)

    @property
    def calls(self): return dict(self.root)['calls']

    def _visit(self,v,descend=True):
        if id(v) in self.seen:return
        t=type(v)
        # Only owned builtin containers and known scientific records are
        # traversed. Never call deepcopy on an owner, lock or external carrier.
        if t in (dict,Counter,defaultdict): kind='dict'; data=tuple(v.items()); kids=tuple(x for _,x in data)
        elif t is list:kind='list';data=tuple(v);kids=data
        elif t is set:kind='set';data=frozenset(v);kids=tuple(data)
        elif t in (tuple,frozenset):kind='immutable';data=();kids=tuple(v)
        elif is_dataclass(v) and not isinstance(v,type) and t.__name__ in _LOCAL_RECORDS:
            kind='record';data=tuple((f.name,getattr(v,f.name)) for f in fields(v));kids=tuple(x for k,x in data if k not in ('receipt',))
        else:return
        self.seen.add(id(v))
        if len(self.seen)>self.cap:raise CustodyChanged('local scientific custody snapshot cap')
        if kind!='immutable':self.nodes.append((v,kind,data))
        if descend:
            for x in kids:self._visit(x)

    def unchanged(self):
        s=self.study
        if any(not hasattr(s,k) or not _same(v,getattr(s,k)) for k,v in self.root):return False
        extras=tuple((k,v) for k,v in vars(s).items() if k not in _ROOTS)
        if len(extras)!=len(self.extra) or any(k!=j or not _same(v,w) for (k,v),(j,w) in zip(extras,self.extra)):return False
        for v,kind,data in self.nodes:
            if kind=='dict':
                now=tuple(v.items())
                if len(now)!=len(data) or any(not _same(a,c) or not _same(b,d) for (a,b),(c,d) in zip(data,now)):return False
            elif kind=='list':
                if len(v)!=len(data) or any(not _same(a,b) for a,b in zip(data,v)):return False
            elif kind=='set':
                if v!=data:return False
            elif any(not _same(x,getattr(v,k)) for k,x in data):return False
        return True

    def restore(self,*,returned=0):
        if type(returned) is not int or returned<0:raise ValueError('exact returned-call delta required')
        # Restore same containers, including prior external references to a
        # panel's local scores/forecast counts. Never mutate product objects.
        for v,kind,data in reversed(self.nodes):
            if kind=='dict':v.clear();dict.update(v,data)
            elif kind=='list':v[:]=data
            elif kind=='set':v.clear();v.update(data)
            else:
                for k,x in data:
                    if not _same(x,getattr(v,k)):object.__setattr__(v,k,x)
        s=self.study; allowed={k for k,_ in self.root+self.extra}
        for k in tuple(vars(s)):
            if k not in allowed:delattr(s,k)
        for k,v in self.root+self.extra:setattr(s,k,v)
        s.calls=self.calls+returned


def guarded_receive(study,request,issuer,*,held=CustodyChanged,custody_hold=None,node_cap=100000):
    """Proposed replacement body of mastra.rivals._receive.

    Same retained-first acquisition semantics. A returned issuer invocation
    counts once even if the local product is refused or learn fails. An issuer
    exception leaves external spend unknown; retain existing counter semantics.
    """
    custody_hold = held if custody_hold is None else custody_hold
    read=study.project(request)
    if read['answer'] is None and not read['route'].startswith('NO_SINGLE_RETAINED_JOINT'):raise held(read['route'])
    if read['answer'] is None and issuer is None:return False,0
    state=LocalState(study,node_cap=node_cap); returned=0
    try:
        if read['answer'] is None:
            fresh=issuer(request);returned=1
            if not state.unchanged():raise custody_hold('changed Study custody: issuer mutated local scientific state before adoption')
            study.calls=state.calls+1;study.acquired.append(fresh)
        study.learn(request)
    except Exception:
        state.restore(returned=returned)
        raise
    return True,returned


@contextmanager
def local_transaction(study,*,node_cap=100000):
    """Wrap an owner adapter's adoption plus post-checks, not external calls.

    Use only with guarded_receive so that calls represents verified returned
    invocations. On adapter refusal, restore local state and preserve their
    nonnegative count. Opaque owner effects remain separate.
    """
    state=LocalState(study,node_cap=node_cap)
    try:yield
    except Exception:
        now=study.calls
        delta=now-state.calls if type(now) is int and now>=state.calls else 0
        state.restore(returned=delta)
        raise


def guarded_issuer(study, request, issuer, *, held=CustodyChanged):
    """Return one external product without adopting it into a changed Study."""
    state = LocalState(study)
    returned = 0
    try:
        fresh = issuer(request)
        returned = 1
        if not state.unchanged():
            raise held('changed Study custody: issuer mutated local scientific state before adoption')
    except Exception:
        state.restore(returned=returned)
        raise
    study.calls = state.calls + 1
    return fresh
