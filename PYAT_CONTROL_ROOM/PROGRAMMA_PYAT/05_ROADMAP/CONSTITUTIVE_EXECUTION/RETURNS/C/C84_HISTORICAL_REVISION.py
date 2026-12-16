"""Receive independent historical observations into the C72 trajectory graph.

Original evidence and its authority remain immutable. A measured phase
adds a joint constraint on the original window, not an independent second
measurement of its nuisance flows. A filing is a separately admitted
actual Decision, never a proposed lookup or a material action's success.
"""
from dataclasses import dataclass, replace
from C67_MATERIAL_DISCOVERY import DiscoveryHold, digest, _nat
from C69_CONTROL_CONSTITUTION import Decision
from C71_CONSTITUTIVE_REVISION import PhaseAnswer, JointAnswerIdentity
from C72_HISTORICAL_FORMATION import discover_history
from C83_HISTORICAL_INQUIRY import Plan, FilingAccess, plan, _sign, _value, _before_shift


@dataclass(frozen=True)
class FilingAnswer:
    access: FilingAccess
    decision: Decision | None
    receipt: str
    warrant: str


@dataclass(frozen=True)
class AnswerBatch:
    original: Plan
    phases: tuple[PhaseAnswer, ...]
    filings: tuple[FilingAnswer, ...]
    warrant: str


@dataclass(frozen=True)
class Prepared:
    batch: AnswerBatch
    intent: object
    rows: tuple  # (original ledger key, derived joint row)
    derived: tuple  # changed GateEvidence, Epoch, HistoryIntent; separate admission
    grade: str = 'DERIVED_DATED_CONSTRAINTS__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Revision:
    prepared: Prepared
    before: object
    after: object
    directions: tuple
    complete_packages: tuple | None
    unavailable: tuple
    contraction: str
    grade: str = 'INDEPENDENT_ANSWERS_CONSTRAIN_MODELED_HISTORIES__NO_SELECTION'


def _filing_key(a):return (a.tick,'filing',a.gate,tuple(sorted(a.available)))


def _phase_key(a,access):return (access[a.ledger_key].ledger.tick,'phase',a.ledger_key,a.phase)


def prepare(batch, *, admitted, history_limits=None, inquiry_limits=None):
    if type(batch) is not AnswerBatch or batch not in admitted or not batch.warrant:
        raise DiscoveryHold('unadmitted historical answer batch')
    p=batch.original
    if type(p) is not Plan or p not in admitted or plan(p.inquiry,admitted=admitted,
            history_limits=history_limits,**(inquiry_limits or {}))!=p:
        raise DiscoveryHold('unadmitted or changed original historical inquiry')
    f=p.inquiry.formation; h=f.intent; dates={e.tick:i for i,e in enumerate(h.epochs)}
    access={a.ledger.key:a for a in p.inquiry.phases}; by={}; seen=set()
    for a in batch.phases:
        if (type(a) is not PhaseAnswer or a not in admitted or not a.receipt or not a.warrant
                or a.ledger_key not in access or a.phase not in access[a.ledger_key].phases
                or (a.value is not None and not _nat(a.value))):
            raise DiscoveryHold('unadmitted or outside-access historical phase answer')
        k=_phase_key(a,access)
        if k in seen or k not in p.offers:raise DiscoveryHold('duplicate or unoffered historical phase answer')
        seen.add(k);by.setdefault(a.ledger_key,[]).append(a)
    filed={}; decision_keys={d.key for e in h.epochs for g in e.gates for d in g.decisions}
    for a in batch.filings:
        if (type(a) is not FilingAnswer or a not in admitted or not a.receipt or not a.warrant
                or a.access not in p.inquiry.filings or a.access not in admitted):
            raise DiscoveryHold('unadmitted or outside-access historical filing answer')
        k=_filing_key(a.access)
        if k in seen or k not in p.offers:raise DiscoveryHold('duplicate or unoffered historical filing answer')
        seen.add(k)
        if a.decision is None:continue
        e=h.epochs[dates[a.access.tick]];g=next(g for g in e.gates if g.premise.gate==a.access.gate);d=a.decision
        if (type(d) is not Decision or d not in admitted or not d.key or d.key in decision_keys
                or d.premise!=g.premise or type(d.tick) is not int or d.tick!=a.access.tick
                or len(set(d.available))!=len(d.available) or set(d.available)!=set(a.access.available)
                or type(d.authorized) is not bool or not d.receipt or not d.coverage):
            raise DiscoveryHold('unadmitted, reused or mismatched independent authorization ruling')
        decision_keys.add(d.key);filed.setdefault((e.tick,g.premise.gate),[]).append(d)
    rows=[]; by_date={}
    for k,answers in sorted(by.items()):
        observed={a.phase:a.value for a in answers if a.value is not None}
        if not observed:continue
        old=access[k].ledger
        token=digest(JointAnswerIdentity(digest(f.discoveries[dates[old.tick]][0]),old,
                         tuple(sorted(answers,key=lambda a:a.phase)),batch.warrant))
        row=replace(old,key=old.key+':historical-answer:'+token,
                    receipt=old.receipt+':historical-joint-answer:'+token,**observed)
        rows.append((k,row));by_date.setdefault(old.tick,[]).append(row)
    epochs=[];derived=[]
    for e in h.epochs:
        gates=[]
        for g in e.gates:
            new=tuple(filed.get((e.tick,g.premise.gate),()))
            v=replace(g,decisions=(*g.decisions,*new)) if new else g
            if v!=g:derived.append(v)
            gates.append(v)
        new=tuple(by_date.get(e.tick,()))
        v=replace(e,ledgers=(*e.ledgers,*new),gates=tuple(gates)) if new or tuple(gates)!=e.gates else e
        if v!=e:derived.append(v)
        epochs.append(v)
    revised=replace(h,epochs=tuple(epochs))
    if revised!=h:derived.append(revised)
    return Prepared(batch,revised,tuple(rows),tuple(derived))


def _directions(f,shifts):
    if f.state!='COMPATIBLE_BOUNDED_FORMATIONS':return ()
    dates={e.tick:i for i,e in enumerate(f.intent.epochs)}
    out=[]
    for q in shifts:
        k=dates[q.after]
        prior=_before_shift(f,k,q)
        v={_sign(_value(f.states[k][j],q)-_value(f.states[k-1][i],prior))
           for (i,_),(j,_) in f.edges[k-1]}
        out.append((q.key,tuple(sorted(v))))
    return tuple(out)


def _contraction(old,new):
    """Conserve full path support, not only endpoint counts or local sets."""
    if new.state=='UNSEARCHED':return 'UNSEARCHED_REVISED_SUPPORT'
    if new.state!='COMPATIBLE_BOUNDED_FORMATIONS':return 'ALL_MODELED_HISTORIES_DEFEATED'
    if old.state=='UNSEARCHED':return 'UNSEARCHED_PRIOR_SUPPORT'
    if old.state!='COMPATIBLE_BOUNDED_FORMATIONS':raise DiscoveryHold('defeated history revived without changed hypothesis')
    if new.path_count>old.path_count or len(old.layers)!=len(new.layers):
        raise DiscoveryHold('expanded historical path support')
    maps=[]
    for k,nodes in enumerate(new.layers):
        lookup={s:i for i,s in enumerate(old.states[k])};live=set(old.layers[k]);m={}
        for node in nodes:
            i,c=node;s=new.states[k][i]
            if s not in lookup or (lookup[s],c) not in live:raise DiscoveryHold('new live historical state outside prior support')
            m[node]=(lookup[s],c)
        maps.append(m)
    for k,edges in enumerate(new.edges):
        prior=set(old.edges[k])
        if any((maps[k][a],maps[k+1][b]) not in prior for a,b in edges):
            raise DiscoveryHold('new transition outside prior historical support')
    return 'STRICT_PATH_CONTRACTION' if new.path_count<old.path_count else 'SAME_COMPLETE_PATH_SUPPORT'


def receive(prepared, *, admitted, prior=None, history_limits=None, inquiry_limits=None):
    if (type(prepared) is not Prepared or prepared not in admitted
            or any(x not in admitted for x in (*prepared.derived,*(r for _,r in prepared.rows)))):
        raise DiscoveryHold('independent derived historical constraint admission required')
    if prepare(prepared.batch,admitted=admitted,history_limits=history_limits,inquiry_limits=inquiry_limits)!=prepared:
        raise DiscoveryHold('changed prepared historical constraints')
    b=prepared.batch;p=b.original;access={a.ledger.key:a for a in p.inquiry.phases}
    if prior is not None:
        if (type(prior) is not Revision or prior not in admitted or prior.prepared.batch.original!=p
                or receive(prior.prepared,admitted=admitted,history_limits=history_limits,inquiry_limits=inquiry_limits)!=prior):
            raise DiscoveryHold('unadmitted or changed prior historical revision')
        previous=prior.prepared.batch
        for a in previous.phases:
            if a not in b.phases and (a.value is not None or not any(
                    (x.ledger_key,x.phase)==(a.ledger_key,a.phase) and x.value is not None for x in b.phases)):
                raise DiscoveryHold('omitted previous historical phase answer')
        for a in previous.filings:
            if a not in b.filings and (a.decision is not None or not any(
                    x.access==a.access and x.decision is not None for x in b.filings)):
                raise DiscoveryHold('omitted previous historical filing answer')
    old=p.inquiry.formation
    new=discover_history(prepared.intent,admitted=admitted,**(history_limits or {}))
    status=_contraction(old,new)
    if prior is not None:_contraction(prior.after,new)
    observed={_phase_key(a,access) for a in b.phases if a.value is not None}|{
        _filing_key(a.access) for a in b.filings if a.decision is not None}
    unavailable={_phase_key(a,access) for a in b.phases if a.value is None}|{
        _filing_key(a.access) for a in b.filings if a.decision is None}
    complete=None if p.packages is None else tuple(q for q in p.packages if set(q)<=observed)
    directions=_directions(new,p.inquiry.shifts)
    if complete and new.state=='COMPATIBLE_BOUNDED_FORMATIONS' and any(len(v)!=1 for _,v in directions):
        raise DiscoveryHold('completed sufficient package failed to determine shift vector')
    return Revision(prepared,old,new,directions,complete,tuple(k for k in p.offers if k in unavailable),status)
