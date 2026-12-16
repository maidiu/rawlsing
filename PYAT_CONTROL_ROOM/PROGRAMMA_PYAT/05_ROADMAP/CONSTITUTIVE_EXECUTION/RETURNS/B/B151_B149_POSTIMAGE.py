"""Scientific conjectures over exact historical paths, without a survey Study.

C90 owns historical support; C91 owns target and offer validation; C92 owns
receipt revision. This module projects complete paths and tests conjectures.
No path weighting, causal identification, source admission or history election.
"""
from dataclasses import dataclass
from itertools import combinations
import json


class ScienceHold(ValueError):
    pass


@dataclass(frozen=True)
class Support:
    targets: tuple
    offers: tuple
    rows: tuple  # (target vector, atomic offer vectors, one path witness)
    state: str
    visits: int


def project(graphs, targets, offers, read, *, budget=100000, row_cap=4096):
    """Exact distinct vectors by endpoint/prefix quotient, not path counts.

    `read(graph_index, cut, destination, predecessor)` returns the fixed
    ordered vector for that cut. Columns are (cut, identity) in wire order.
    A cap returns no purported complete support. No independent marginals.
    """
    if any(type(x) is not int or x < 1 for x in (budget, row_cap)):
        raise ScienceHold('positive finite projection budgets required')
    targets, offers = tuple(targets), tuple(offers)
    cols = targets + offers
    if (not targets or len(cols)>64 or len({k for _,k in targets})!=len(targets)
            or len({k for _,k in offers})!=len(offers)
            or any(type(k) is not int or k<0 or type(name) is not str or not name for k,name in cols)):
        raise ScienceHold('invalid bounded dated columns')
    all_rows={}; visits=0
    def held():
        return Support(targets,offers,(), 'UNSEARCHED_PROJECTION',visits)
    for gi,g in enumerate(graphs):
        if not g.path_count: continue
        n=len(g.layers)
        if not n or len(g.edges)!=n-1 or any(k>=n for k,_ in cols):
            raise ScienceHold('invalid live graph or dated projection')
        positions=tuple(tuple(i for i,(c,_) in enumerate(cols) if c==k) for k in range(n))
        def extend(prefix,k,dest,src):
            values=tuple(read(gi,k,dest,src))
            if len(values)!=len(positions[k]): raise ScienceHold('projection width changed')
            out=list(prefix)
            for i,v in zip(positions[k],values):
                if i<len(targets):
                    if type(v) is not int: raise ScienceHold('noninteger target reading')
                elif type(v) is not tuple or not v or any(type(x) is not int for x in v):
                    raise ScienceHold('invalid atomic offer reading')
                out[i]=v
            return tuple(out)
        table={}
        for node in g.layers[0]:
            if visits>=budget: return held()
            visits+=1; row=extend((None,)*len(cols),0,node,None)
            table.setdefault((node,row),(node,))
            if len(table)>row_cap: return held()
        for k,edges in enumerate(g.edges,1):
            outgoing={}
            for a,b in edges: outgoing.setdefault(a,[]).append(b)
            nxt={}
            for (a,row),path in table.items():
                for b in outgoing.get(a,()):
                    if visits>=budget: return held()
                    visits+=1; v=extend(row,k,b,a)
                    nxt.setdefault((b,v),(*path,b))
                    if len(nxt)>row_cap: return held()
            table=nxt
        if not table: raise ScienceHold('nonempty owner graph lost all paths')
        for (_,v),path in table.items():
            if None in v: raise ScienceHold('incomplete projection')
            all_rows.setdefault(v,(gi,path))
            if len(all_rows)>row_cap: return held()
    rows=tuple((v[:len(targets)],v[len(targets):],w) for v,w in sorted(all_rows.items()))
    return Support(targets,offers,rows,'COMPLETE_BOUNDED_SUPPORT' if rows else 'ALL_MODELED_HISTORIES_DEFEATED',visits)


def compile_packet(packet, targets, *, node_cap=256):
    """Compile open named concepts and relational predictions to typed ASTs.

    New vocabulary is conjectural. No supplied claims can create evidence or
    change a target's definition. Exact integer arithmetic, no eval or code.
    """
    if type(node_cap) is not int or node_cap<1: raise ScienceHold('invalid expression budget')
    if type(packet) is not dict or set(packet)!={'reason','concepts','rivals'}:
        raise ScienceHold('invalid scientific packet')
    def txt(v):
        if type(v) is not str or not v.strip() or len(v)>4096: raise ScienceHold('invalid semantic text')
        return v.strip()
    reason=txt(packet['reason']); raw=packet['concepts']; rivals=packet['rivals']
    if type(raw) is not list or len(raw)>16 or type(rivals) is not list or not 2<=len(rivals)<=8:
        raise ScienceHold('bounded concepts and plural rival accounts required')
    defs={}; names=set(targets); used=set(); count=0
    for c in raw:
        if type(c) is not dict or set(c)!={'name','meaning','expr'}: raise ScienceHold('invalid concept')
        name=txt(c['name'])
        if name in names or name in defs: raise ScienceHold('duplicate or incumbent concept name')
        defs[name]=(txt(c['meaning']),c['expr'])
    compiled={}; active=set()
    def concept(name):
        if name not in defs or name in active: raise ScienceHold('unknown or cyclic concept')
        used.add(name)
        if name not in compiled:
            active.add(name); t,e=expr(defs[name][1],0); active.remove(name)
            if t!='bool': raise ScienceHold('concept must be a predicate')
            compiled[name]=e
        return compiled[name]
    def expr(v, depth):
        nonlocal count
        count+=1
        if count>node_cap or depth>32: raise ScienceHold('expression budget exceeded')
        if type(v) is not list or not v or type(v[0]) is not str: raise ScienceHold('invalid expression')
        op,*args=v
        if op=='target' and len(args)==1 and type(args[0]) is str and args[0] in names: return 'int',(op,args[0])
        if op=='int' and len(args)==1 and type(args[0]) is int and abs(args[0])<=10**12: return 'int',(op,args[0])
        if op=='concept' and len(args)==1 and type(args[0]) is str: return 'bool',('concept',args[0],concept(args[0]))
        if op not in ('add','sub','eq','lt','le','gt','ge','and','or','not'):
            raise ScienceHold('unknown or unbound expression')
        if len(args)!=(1 if op=='not' else 2): raise ScienceHold('invalid expression arity')
        parts=tuple(expr(a,depth+1) for a in args); types=tuple(t for t,_ in parts)
        want='bool' if op in ('and','or','not') else 'int'
        if any(t!=want for t in types): raise ScienceHold('expression type mismatch')
        return ('int' if op in ('add','sub') else 'bool'),(op,*(e for _,e in parts))
    out=[]; seen=set()
    for r in rivals:
        if type(r) is not dict or set(r)!={'name','account','claims'}: raise ScienceHold('invalid rival')
        name=txt(r['name']); account=txt(r['account'])
        if name in seen or type(r['claims']) is not list or not 1<=len(r['claims'])<=16: raise ScienceHold('invalid rival claims')
        seen.add(name); claims=tuple(expr(v,0) for v in r['claims'])
        if any(t!='bool' for t,_ in claims): raise ScienceHold('prediction must be a predicate')
        out.append((name,account,tuple(v for _,v in claims)))
    if used!=set(defs): raise ScienceHold('unused named concept')
    return dict(reason=reason,concepts=tuple((n,defs[n][0],compiled[n]) for n in sorted(defs)),rivals=tuple(out))


def evaluate(expr, values, memo=None):
    if memo is None: memo={}
    op,*a=expr
    if op=='target': return values[a[0]]
    if op=='int': return a[0]
    if op=='concept':
        if a[0] not in memo: memo[a[0]]=evaluate(a[1],values,memo)
        return memo[a[0]]
    x=evaluate(a[0],values,memo)
    if op=='not': return not x
    y=evaluate(a[1],values,memo)
    if op=='add': return x+y
    if op=='sub': return x-y
    if op=='eq': return x==y
    if op=='lt': return x<y
    if op=='le': return x<=y
    if op=='gt': return x>y
    if op=='ge': return x>=y
    if op=='and': return x and y
    if op=='or': return x or y
    raise ScienceHold('invalid compiled expression')


def assess(support, packet, *, pair_budget=100000, package_cap=4096):
    """Exact possible/necessary rival claims and minimal sufficient offer sets.

    Offer answers are atomic and jointly projected on the same path. No
    assumption that different archives or dates are independent. A difference
    in rival truth vector is the criterion, not full identification of history.
    """
    if any(type(x) is not int or x<1 for x in (pair_budget,package_cap)):
        raise ScienceHold('invalid discrimination budgets')
    if support.state!='COMPLETE_BOUNDED_SUPPORT':
        return dict(state=support.state,rivals=(),packages=None,pairs=0)
    if not support.rows: raise ScienceHold('empty purported complete support')
    names=tuple(k for _,k in support.targets); compiled=compile_packet(packet,names)
    rows=[]; truth=set(); claim_truth=set()
    for target,answers,witness in support.rows:
        values=dict(zip(names,target)); memo={}
        claims=tuple(tuple(evaluate(c,values,memo) for c in cs) for _,_,cs in compiled['rivals'])
        vector=tuple(all(c) for c in claims)
        rows.append((vector,answers,witness));truth.add(vector);claim_truth.add(claims)
    def status(flags):
        return ('NECESSARY_WITHIN_MODEL' if all(flags) else
                'POSSIBLE_NOT_NECESSARY' if any(flags) else 'CONTRADICTED_WITHIN_MODEL')
    rivals=tuple((r[0],status([v[i] for v in truth])) for i,r in enumerate(compiled['rivals']))
    per_claim=tuple((r[0],tuple(status([v[i][j] for v in claim_truth]) for j in range(len(r[2])))) for i,r in enumerate(compiled['rivals']))
    base=dict(rivals=rivals,claim_status=per_claim,truth_vectors=tuple(sorted(truth)),compiled=compiled)
    packages={frozenset()}; pairs=0
    # Quotient repeated target vectors by the *joint* truth/answer tuple.
    rows=tuple({(v,a):(v,a,w) for v,a,w in rows}.values())
    for (v,a,w),(u,b,z) in combinations(rows,2):
        if pairs>=pair_budget: return dict(base,state='UNSEARCHED_PAIR_BUDGET',packages=None,pairs=pairs)
        pairs+=1
        if v==u: continue
        separating={i for i,(x,y) in enumerate(zip(a,b)) if x!=y}
        if not separating:
            return dict(base,state='UNSEPARATED_BY_OFFERS',packages=(),counterhistory=(w,z),pairs=pairs)
        nxt=set()
        for p in packages:
            for i in separating:
                q=p|{i}
                if any(s<=q for s in nxt): continue
                nxt={s for s in nxt if not q<s};nxt.add(q)
                if len(nxt)>package_cap: return dict(base,state='UNSEARCHED_PACKAGE_BUDGET',packages=None,pairs=pairs)
        packages=nxt
    return dict(base,state='SUFFICIENT_RIVAL_DISCRIMINANTS',pairs=pairs,
        packages=tuple(tuple(support.offers[i][1] for i in sorted(p)) for p in sorted(packages,key=lambda p:(len(p),sorted(p)))))


def _project_owner(q, t, *, offers=None, budget=100000, row_cap=4096):
    """Private projection of a trajectory just replayed by C91 or C92."""
    from C90_JOINT_TRAJECTORIES import _formation,_state_value
    offers=q.offers if offers is None else tuple(offers)
    if len(set(offers))!=len(offers) or any(o not in q.offers for o in offers):
        raise ScienceHold('unbound projection offers')
    targets=tuple((x.cut,x.key) for x in q.targets)
    columns=tuple((o.cut,o.key) for o in offers)
    if t.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES':
        return Support(targets,columns,(),'UNSEARCHED_OWNER_TRAJECTORIES',0)
    cs=t.search.terminal.search.components
    ix={c.identities.component:i for i,c in enumerate(cs)}
    fs=tuple(tuple(_formation(c,o) for c,o in zip(cs,g.origin.choices)) if g.path_count else () for g in t.graphs)
    def read(gi,k,dest,src):
        def val(f):
            i=ix[f.component];node=dest[i]
            if f.kind=='transition-change': return node[1]-src[i][1]
            return _state_value(f,fs[gi][i],k,node)
        return (*(val(x.feature) for x in q.targets if x.cut==k),
                *(tuple(val(f) for f in o.features) for o in offers if o.cut==k))
    return project(t.graphs,targets,columns,read,budget=budget,row_cap=row_cap)


def read_owner(inquiry, *, admitted, history_limits=None, constitution_limits=None,
               lineage_limits=None, plan_limits=None, budget=100000,row_cap=4096):
    """Revalidate actual C91/C90 graph and read exact incumbent feature values."""
    from C91_JOINT_HISTORY_INQUIRY import plan
    p=plan(inquiry,admitted=admitted,history_limits=history_limits,
           constitution_limits=constitution_limits,lineage_limits=lineage_limits,**(plan_limits or {}))
    return p,_project_owner(inquiry,inquiry.trajectories,budget=budget,row_cap=row_cap)

def originate(support, proposer, *, target_context, signal_cap=32):
    """Model callback receives exact modeled support, never the issuer or graph."""
    if support.state!='COMPLETE_BOUNDED_SUPPORT': raise ScienceHold('complete live support required')
    if type(signal_cap) is not int or not 1<=signal_cap<=256: raise ScienceHold('invalid context budget')
    if type(target_context) is not dict or set(target_context)!={k for _,k in support.targets}:
        raise ScienceHold('exact target semantic context required')
    rows=tuple(dict.fromkeys(r[0] for r in support.rows))
    prompt=json.dumps(dict(task='Originate rival explanations and named predicates; these are compatible modeled histories, not observations. Propose exact relational discriminants, not claims of causal authority.',targets=support.targets,target_context=target_context,
        examples=rows[:signal_cap],remaining_examples=max(0,len(rows)-signal_cap),
        grammar=['target','int','concept','add','sub','eq','lt','le','gt','ge','and','or','not'],
        output=dict(reason='text',concepts=[dict(name='new term',meaning='provisional definition',expr=['eq',['target','key'],['int',0]])],rivals=[dict(name='rival',account='conjecture',claims=[['eq',['target','key'],['int',0]]])])),sort_keys=True,separators=(',',':'))
    raw=proposer(prompt)
    from B125_SEMANTIC_ORIGINATION import decode_proposal
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    packet=decode_proposal(raw);compile_packet(packet,tuple(k for _,k in support.targets))
    return packet,receipt_for(proposer,prompt,raw)
