"""B70: exact finite exclusion certificates for B69 integer conclusion laws.

A verifier checks a cover of the original integer box, sound inequality
contractions and contradiction leaves; no trust in a search heuristic.
"""


def _setup(p,claims,cap):
    from B69_CONCLUSION_FEASIBILITY import Problem,_compile
    if type(p) is not Problem: raise ValueError('prepared problem required')
    k=sum(len(ss) for ss,_ in p.groups)
    if k*(2*len(p.groups)+5*len(claims))>cap: return None
    return _compile(p,claims)


def _maximum(c,lo,hi):
    return sum(a*(u if a>0 else l) for a,l,u in zip(c,lo,hi))


def prove(p,claims,*,step_cap=10000,work_cap=1000000):
    if any(type(v) is not int or v<1 for v in (step_cap,work_cap)): raise ValueError('positive certificate caps required')
    claims=tuple(claims); setup=_setup(p,claims,work_cap)
    if setup is None: return dict(status='HELD',reason='COMPILE_CAP')
    return prove_box(*setup,step_cap=step_cap,work_cap=work_cap)


def _validate_box(bounds,cs,groups,step_cap,work_cap):
    if any(type(v) is not int or v<1 for v in (step_cap,work_cap)): raise ValueError('positive certificate caps required')
    if type(bounds) is not tuple or any(type(n) is not int or n<0 for n in bounds): raise ValueError('nonnegative integer box required')
    k=len(bounds)
    if type(cs) is not tuple or any(type(c) is not tuple or len(c)!=k or any(type(v) is not int for v in c) or type(b) is not int for c,b in cs): raise ValueError('exact integer inequalities required')
    if type(groups) is not tuple or any(type(idx) is not tuple or len(set(idx))!=len(idx) or any(type(i) is not int or not 0<=i<k for i in idx) or type(n) is not int or n<0 for idx,n in groups): raise ValueError('invalid candidate grouping')
    return max(1,k)*len(cs)<=work_cap


def prove_box(bounds,cs,groups=(),*,step_cap=10000,work_cap=1000000):
    """Exact bounded integer box, inequalities c*x >= b; groups are search hints only."""
    if not _validate_box(bounds,cs,groups,step_cap,work_cap): return dict(status='HELD',reason='COMPILE_CAP')
    k=len(bounds); stack=[((0,)*k,bounds)]; tape=[]; work=0
    def emit(x):
        tape.append(x)
        return len(tape)<=step_cap
    while stack:
        lo,hi=map(list,stack.pop()); closed=False
        for _ in range(8):
            changed=False
            for j,(c,b) in enumerate(cs):
                work+=max(1,k)
                if work>work_cap: return dict(status='HELD',reason='WORK_CAP')
                M=_maximum(c,lo,hi)
                if M<b:
                    if not emit(('CLOSE',j)): return dict(status='HELD',reason='STEP_CAP')
                    closed=True; break
                for i,a in enumerate(c):
                    if a>0:
                        v=min(hi[i]+1,-((M-a*hi[i]-b)//a))
                        if v>lo[i]:
                            if not emit(('LOW',j,i,v)): return dict(status='HELD',reason='STEP_CAP')
                            lo[i]=v; changed=True
                    elif a<0:
                        v=max(lo[i]-1,(M-a*lo[i]-b)//(-a))
                        if v<hi[i]:
                            if not emit(('HIGH',j,i,v)): return dict(status='HELD',reason='STEP_CAP')
                            hi[i]=v; changed=True
                    if lo[i]>hi[i]:
                        if not emit(('EMPTY',i)): return dict(status='HELD',reason='STEP_CAP')
                        closed=True; break
                if closed: break
            if closed or not changed: break
        if closed: continue
        x=lo.copy()
        for idx,n in groups:
            left=n-sum(x[i] for i in idx)
            for i in idx:
                take=max(0,min(left,hi[i]-x[i])); x[i]+=take; left-=take
        work+=max(1,k)*len(cs)
        if work>work_cap: return dict(status='HELD',reason='WORK_CAP')
        if all(l<=v<=u for l,v,u in zip(lo,x,hi)) and all(sum(a*v for a,v in zip(c,x))>=b for c,b in cs):
            return dict(status='FEASIBLE',witness=tuple(x),work=work)
        widths=[u-l for l,u in zip(lo,hi)]
        if not any(widths):
            j=next(j for j,(c,b) in enumerate(cs) if _maximum(c,lo,hi)<b)
            if not emit(('CLOSE',j)): return dict(status='HELD',reason='STEP_CAP')
            continue
        i=max(range(k),key=lambda i:widths[i]); mid=(lo[i]+hi[i])//2
        if not emit(('SPLIT',i,mid)): return dict(status='HELD',reason='STEP_CAP')
        a=hi.copy(); a[i]=mid; z=lo.copy(); z[i]=mid+1
        stack.append((tuple(z),tuple(hi))); stack.append((tuple(lo),tuple(a)))
    return dict(status='INFEASIBLE',certificate=tuple(tape),work=work)


def verify(p,claims,certificate,*,step_cap=10000,work_cap=1000000):
    """Replay only the proof rules; never run prove() or B69's query()."""
    if any(type(v) is not int or v<1 for v in (step_cap,work_cap)): raise ValueError('positive verification caps required')
    claims=tuple(claims); setup=_setup(p,claims,work_cap)
    if setup is None: return False
    return verify_box(setup[0],setup[1],certificate,step_cap=step_cap,work_cap=work_cap)


def verify_box(bounds,cs,certificate,*,step_cap=10000,work_cap=1000000):
    """Check only finite box-cover proof rules, independent of the compiler/search."""
    if not _validate_box(bounds,cs,(),step_cap,work_cap): return False
    k=len(bounds); pending=[((0,)*k,bounds)]; active=None; work=0
    for step,op in enumerate(certificate):
        if step>=step_cap or not op or not isinstance(op,tuple): return False
        if active is None:
            if not pending: return False
            active=tuple(map(list,pending.pop()))
        lo,hi=active; tag,*v=op
        if any(type(x) is not int for x in v): return False
        empty=any(l>u for l,u in zip(lo,hi))
        if tag=='EMPTY' and len(v)==1:
            i=v[0]
            if not 0<=i<k or lo[i]<=hi[i]: return False
            active=None; continue
        if empty: return False
        if tag=='CLOSE' and len(v)==1:
            j=v[0]
            if not 0<=j<len(cs): return False
            c,b=cs[j]; work+=max(1,k)
            if work>work_cap or _maximum(c,lo,hi)>=b: return False
            active=None
        elif tag in ('LOW','HIGH') and len(v)==3:
            j,i,z=v
            if not 0<=j<len(cs) or not 0<=i<k: return False
            c,b=cs[j]; a=c[i]; work+=max(1,k)
            if work>work_cap: return False
            # Directly rule out all removed points by the maximum over the removed slab.
            if tag=='LOW':
                if a<=0 or not lo[i]<z<=hi[i]+1: return False
                slab=hi.copy(); slab[i]=z-1
                if _maximum(c,lo,slab)>=b: return False
                lo[i]=z
            else:
                if a>=0 or not lo[i]-1<=z<hi[i]: return False
                slab=lo.copy(); slab[i]=z+1
                if _maximum(c,slab,hi)>=b: return False
                hi[i]=z
        elif tag=='SPLIT' and len(v)==2:
            i,m=v
            if not 0<=i<k or not lo[i]<=m<hi[i]: return False
            a=hi.copy(); a[i]=m; z=lo.copy(); z[i]=m+1
            pending.append((tuple(z),tuple(hi))); pending.append((tuple(lo),tuple(a))); active=None
        else: return False
    return active is None and not pending
