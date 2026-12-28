"""Exact receiver-pinned replay of a bounded Study itinerary and admitted reading revisions.

Not a new archive or issuer. All authority, cold products and interpretation
bindings must be provided independently by the receiving caller. Only the
actual owner learns, calculates and reopens evidence. Historical solver
extremizers need not be identical when the identified bounds agree.
"""
from dataclasses import asdict, dataclass
from fractions import Fraction as F
import json
from mastra.inquiry import Study, Panel, Question, Finding, Reading
from mastra.families import Range, Held
from rawlsing_next.pre553_empirical_objects import canonical_json, semantic_hash, exact_ref
from rawlsing_next.pre553_saved_durable_delivery import (
    ColdSavedProduct, _OriginalCountryDeliveryScope,
)


def _material(value):
    return json.loads(canonical_json(value))


def _admitted_scope(owner):
    if type(owner) is not ColdSavedProduct or not owner.complete:
        return False
    scope = owner._record.scope
    if scope == 'TEST_ONLY_SOURCEFREE':
        return True
    return (
        scope == 'ORIGINAL_SOURCE_GRANTED'
        and type(owner._country_scope) is _OriginalCountryDeliveryScope
        and owner._country_scope.action == 'LOCAL_RESULT_SERVE'
    )


def _root(owner):
    if not _admitted_scope(owner):
        raise Held('complete admitted retained product required')
    owner._live()
    return owner._question_root()


def _interpretation(meanings):
    return semantic_hash({k:asdict(m) for k,m in meanings.items()})


def _header(s):
    return _material(dict(root=_root(s.cold), basis=s.basis_ref, positions=s.positions,
        refs=s.refs, interpretation=_interpretation(s.meanings)))


def start(s):
    if s.panels or s.findings or s.acquired or s.calls or _interpretation_history(s) or _context_history(s):
        raise Held('record itinerary at actual initial Study boundary')
    return _header(s)


def _pattern(p):
    return (p.predictors,p.loss,tuple((k,tuple(sorted(v.items()))) for k,v in sorted(p.counts.items())))


def _forecast(f):
    return (f.target,f.receipt,_pattern(f.baseline),_pattern(f.best),f.visited,
            tuple(sorted(f.remaining_by_order.items())),f.gain)


def _panel(p):
    if type(p) is not Panel:raise Held('actual learned panel required')
    return _material(dict(axes=p.axes,root=p.product_root,receipt=p.receipt.ref,
        components=semantic_hash(p.components),
        forecasts=semantic_hash(tuple((k,_forecast(v)) for k,v in p.scores.items()))))


def _question(q):
    if type(q) is not Question:raise Held('actual inquiry question required')
    return _material(dict(axes=q.axes,grounds=q.grounds,rival=q.rival,
        criterion=(q.criterion.numerator,q.criterion.denominator),
        meanings=semantic_hash(tuple(asdict(m) for m in q.meanings))))


def _finding(s,f):
    return _material(dict(question=_question(f.question),receipt=f.receipt.ref,
        rate=f.rate,branches=semantic_hash(tuple(sorted(f.branches.items()))),
        disposition=f.disposition,next_pair=f.next_pair,diagnostics=f.diagnostics.ref,
        panel=_panel(s.panels[f.question.axes])))


def learn_step(panel, *, budget=32):
    if type(budget) is not int or budget<0:raise ValueError('exact forecast budget required')
    return dict(op='learn',budget=budget,panel=_panel(panel))


def attach_step(owner):
    return dict(op='attach',root=_root(owner))


def inquiry_step(s,q,outcome,*,require_observed=False):
    if type(require_observed) is not bool:raise ValueError('explicit observation request required')
    if type(outcome) is Finding:
        if outcome.question!=q:raise Held('changed observed question')
        result=dict(kind='observed',finding=_finding(s,outcome))
    elif type(outcome) is Range:
        # Solver-selected extremizers are not historical measured facts.
        result=dict(kind='bounds',lower=outcome.lower,upper=outcome.upper,
                    undefined=outcome.may_be_undefined,cells=outcome.cells,sources=outcome.sources)
    else:raise Held('unsupported inquiry return')
    return _material(dict(op='inquire',question=_question(q),require_observed=require_observed,result=result))


@dataclass(frozen=True)
class InterpretationRevision:
    before: str
    after: str
    changes: tuple  # (role, old edition, new edition), exact stable role IDs
    warrant: str    # separately supplied and admitted by the receiver


def propose_revision(s, meanings, *, warrant):
    """Describe a proposed edition change, not issue its authority.

    Reuse the retained raw roles and active ancestry. Changed ancestry, refs,
    positions or source frame require a separately constructed Study, not an
    inverse reinterpretation of previously learned panels.
    """
    meanings=dict(meanings)
    if (type(warrant) is not str or not warrant.strip() or set(meanings)!=set(s.meanings)
            or any(type(m) is not Reading or not m.meaning or not m.edition
                   or m.ancestry!=s.meanings[k].ancestry for k,m in meanings.items())):
        raise Held('unbound stable-role interpretation revision')
    changed=tuple((k,s.meanings[k].edition,meanings[k].edition)
                  for k in sorted(meanings) if meanings[k]!=s.meanings[k])
    if not changed or any(a==b for _,a,b in changed):
        raise Held('changed meaning requires a new edition')
    return InterpretationRevision(_interpretation(s.meanings),_interpretation(meanings),changed,warrant)


def _interpretation_history(s):
    """Live Study-local revision ledger, including editions without findings.

    The frozen revisions are reconstructed by resume; they are not an issuer
    or a separate persistent archive. Arbitrary direct Study mutation is not
    a supported revision operation.
    """
    return getattr(s, '_reentry_interpretation_history', ())


def _revision_steps(history):
    return tuple(_material(dict(op='interpret',revision=asdict(r))) for r in history)


def revise_step(s, revision, meanings, *, admitted, prior_steps=()):
    """Execute a receiver-admitted edition transition through the owner Study.

    No authority or semantic values are decoded from the stored itinerary.
    Raw evidence and numerical work are unchanged; old inquiries may cease to
    be current. No assertion of distributed atomicity or science validation.
    """
    if type(revision) is not InterpretationRevision or revision not in admitted:
        raise Held('independent interpretation revision admission required')
    new=dict(meanings)
    if propose_revision(s,new,warrant=revision.warrant)!=revision:
        raise Held('changed interpretation revision binding')
    step=_material(dict(op='interpret',revision=asdict(revision)))
    history=_interpretation_history(s)
    prior=_revision_steps(history)
    supplied=tuple(x for x in prior_steps if x.get('op')=='interpret')
    if supplied and supplied!=prior:
        raise Held('changed live interpretation chronology')
    _edition_chain(history[0].before if history else revision.before,(*prior,step),revision.after)
    # Even a caller omitting the earlier itinerary cannot silently revive an
    # edition that already has an actual historical finding in this Study.
    for name,_,edition in revision.changes:
        if any(name in f.question.axes and
               f.question.meanings[f.question.axes.index(name)].edition==edition for f in s.findings):
            raise Held('historical interpretation edition reused')
    before=s.evidence(); old=s.meanings; calls=s.calls
    s.meanings=new
    try:
        if s.evidence()!=before or s.calls!=calls:
            raise Held('raw evidence changed during interpretation revision')
    except BaseException:
        s.meanings=old
        raise
    s._reentry_interpretation_history=(*history,revision)
    return step


def _edition_chain(initial,steps,expected):
    """Check actual chronology; an earlier edition cannot silently reappear."""
    digest=initial; seen={}; latest={}; hashes={initial}
    for x in steps:
        if x.get('op')!='interpret':continue
        r=x['revision']
        if (type(r) is not dict or set(r)!={'before','after','changes','warrant'}
                or r['before']!=digest or type(r['after']) is not str
                or not r['warrant'] or not r['changes']):
            raise Held('broken interpretation chronology')
        if r['after'] in hashes:raise Held('historical interpretation edition reused')
        names=set()
        for k,a,b in r['changes']:
            if k in names or not a or not b or a==b:
                raise Held('invalid interpretation edition change')
            names.add(k)
            if k not in latest:
                latest[k]=a;seen[k]={a}
            if latest[k]!=a or b in seen[k]:
                raise Held('historical interpretation edition reused')
            latest[k]=b;seen[k].add(b)
        digest=r['after'];hashes.add(digest)
    if digest!=expected:raise Held('incomplete interpretation chronology')


def _final(s,*,versioned=False):
    b,domains,bounds=s.evidence()
    states=[]
    for f in s.findings:
        q=f.question
        if not versioned or q.meanings==tuple(s.meanings[a] for a in q.axes):
            s._live(q);states.append('CURRENT_INTERPRETATION')
        else:
            # Historical findings were actually replayed under their then-
            # current readings. Still require their retained panel and grounds
            # now, but do not pass a stale question as a current one.
            if (q.axes not in s.panels or s.panels[q.axes].receipt.ref!=f.receipt.ref
                    or not set(q.grounds)<={p.receipt.ref for p in s.panels.values()}):
                raise Held('historical finding lost its raw grounds')
            states.append('HISTORICAL_INTERPRETATION')
    material=dict(roots=tuple(_root(p) for p in s.acquired),
        panels=tuple(_panel(p) for p in s.panels.values()),
        findings=tuple(_finding(s,f) for f in s.findings),
        evidence=semantic_hash((asdict(b),domains,tuple(asdict(x) for x in bounds))))
    if versioned:material.update(interpretation=_interpretation(s.meanings),finding_states=tuple(states))
    return _material(material)


def _context_history(s):
    return getattr(s, '_reentry_context_history', ())


def _context_signature(trail):
    """Conserve measured grounds, exact decisions and all bounded refusals.

    Arbitrary SMT witness tables are not historical observations. Recompute
    separation at replay and compare exact decisions, rejected offers,
    conflict existence and bounds, not a particular satisfying model.
    """
    result=[]
    for row in trail:
        nominations=[]
        for n in row['nominations']:
            if n['state']=='HELD_SCOPE':
                nominations.append(n)
            else:
                nominations.append(dict(focus=n['focus'],state=n['state'],
                    problem=asdict(n['problem']),
                    limits=tuple(None if x is None else tuple(v.value for v in x)
                                 for x in n['limits']),
                    grounds=n['grounds'],meanings=tuple(asdict(m) for m in n['meanings']),
                    basis=asdict(n['basis']),proposal=n['proposal']))
        proofs=[]
        for focus,p in row['proofs']:
            proofs.append((focus,dict(focus=p['focus'],offers=p['offers'],
                unsearched=p['unsearched'],undefined=p['undefined'],grade=p['grade'],
                decisions=tuple(dict(selected=x.selected,conflict=bool(x.conflict),
                    rejected=tuple(v[0] for v in x.rejected),cells=x.cells)
                    for x in p['proof']))))
        result.append(dict(grounds=tuple((axes,ref,root,semantic_hash(components))
                        for axes,(ref,root,components) in row['grounds']),
                    nominations=nominations,coverage=row['coverage'],proofs=proofs,
                    held=row['held'],requests=row['requests'],request=row['request'],
                    state=row['state'],observed=row['observed'],
                    historical_attachments=row['new_issuances']))
    return _material(result)


def _context_step(s, options, *, issuer=None, replay_products=None):
    before=tuple(_root(p) for p in s.acquired); calls=s.calls
    trail=s.pursue_context(**options,issuer=issuer,_replay_products=replay_products)
    after=tuple(_root(p) for p in s.acquired)
    n=sum(row['new_issuances'] for row in trail)
    if (after[:len(before)]!=before or len(after)-len(before)!=n
            or len(set(after))!=len(after)
            or s.calls-calls!=(n if replay_products is None else 0)):
        raise Held('changed context acquisition history')
    step=_material(dict(op='context',options=options,
                        products=after[len(before):],result=_context_signature(trail)))
    s._reentry_context_history=(*_context_history(s),canonical_json(step))
    return trail,step


def context_step(s, *, budget, max_order, rounds, focus=None, authorized_offers=(),
                 issuer=None, jobs=0, offer_budget=32, cell_budget=65536,
                 timeout_ms=10000):
    """Record actual continuing inquiry in the same owner itinerary."""
    if type(rounds) is not int or type(jobs) is not int or not 0<=jobs<=rounds:
        raise ValueError('finite recorded contextual rounds and jobs required')
    options=_material(dict(budget=budget,max_order=max_order,rounds=rounds,
        focus=None if focus is None else tuple(focus),authorized_offers=tuple(map(tuple,authorized_offers)),jobs=jobs,
        offer_budget=offer_budget,cell_budget=cell_budget,timeout_ms=timeout_ms))
    return _context_step(s,options,issuer=issuer)


def _context_cost(step, *, round_budget, scan_budget, offer_budget, cell_budget, timeout_ms):
    o=step['options']
    if (type(o) is not dict or set(o)!={'budget','max_order','rounds','focus',
            'authorized_offers','jobs','offer_budget','cell_budget','timeout_ms'}
            or any(type(o[k]) is not int for k in ('budget','max_order','rounds',
                    'jobs','offer_budget','cell_budget','timeout_ms'))
            or not 1<=o['rounds']<=round_budget or not 0<=o['budget']<=scan_budget
            or not 1<=o['max_order']<=o['cell_budget'].bit_length()
            or not 0<=o['jobs']<=o['rounds'] or not 1<=o['offer_budget']<=offer_budget
            or not 4<=o['cell_budget']<=cell_budget or not 1<=o['timeout_ms']<=timeout_ms
            or (o['focus'] is not None and (type(o['focus']) is not list or len(o['focus'])<3
                or any(type(v) is not str or not v for v in o['focus'])))
            or type(o['authorized_offers']) is not list
            or any(type(q) is not list or not q or any(type(v) is not str or not v for v in q)
                   for q in o['authorized_offers'])
            or type(step['products']) is not list or len(step['products'])>o['jobs']
            or any(type(v) is not str or not v for v in step['products'])
            or type(step['result']) is not list or not 0<len(step['result'])<=o['rounds']):
        raise Held('context replay budget or operation exceeded')
    return o['rounds'],o['rounds']*o['budget']


def recipe(s,initial,steps):
    """Record exactly the operations observed by the caller, not infer a past."""
    steps=tuple(steps);now=_header(s);versioned=any(x.get('op')=='interpret' for x in steps)
    contextual=any(x.get('op')=='context' for x in steps)
    if tuple(canonical_json(x) for x in steps if x.get('op')=='context')!=_context_history(s):
        raise Held('changed live contextual inquiry chronology')
    # A resumed Study is a continuation, not a new origin. Preserve the
    # receiver-accepted historical itinerary and separate the live owner
    # counter (zero on replay) from cumulative historical issuance calls.
    prior=getattr(s,'_reentry_accepted_receipt',None)
    historical_calls=s.calls
    if prior is not None:
        accepted=json.loads(prior)
        _preserve_predecessor(accepted,initial,steps)
        historical_calls+=accepted['historical_calls']
    if tuple(x for x in steps if x.get('op')=='interpret')!=_revision_steps(_interpretation_history(s)):
        raise Held('changed live interpretation chronology')
    if versioned:
        if {k:v for k,v in now.items() if k!='interpretation'}!={k:v for k,v in initial.items() if k!='interpretation'}:
            raise Held('changed Study origin during interpretation revision')
        _edition_chain(initial['interpretation'],steps,now['interpretation'])
    elif now!=initial:raise Held('stable interpretation edition required')
    return canonical_json(dict(kind='STUDY_REENTRY@3' if contextual else 'STUDY_REENTRY@2' if versioned else 'STUDY_REENTRY@1',initial=initial,steps=steps,
        final=_final(s,versioned=versioned),historical_calls=historical_calls))


def _preserve_predecessor(prior,initial,steps):
    """Keep the externally accepted prefix, including unobserved outcomes."""
    if (initial!=prior['initial'] or
            _material(tuple(steps[:len(prior['steps'])]))!=prior['steps']):
        raise Held('accepted Study itinerary prefix changed')


def _checked_receipt(raw,pin,*,label):
    try:
        m=json.loads(raw)
    except (TypeError,ValueError) as exc:
        raise Held(label) from exc
    if (type(m) is not dict or set(m)!={'kind','initial','steps','final','historical_calls'}
            or m['kind'] not in ('STUDY_REENTRY@1','STUDY_REENTRY@2','STUDY_REENTRY@3') or canonical_json(m)!=raw
            or semantic_hash(m)!=pin or type(m['historical_calls']) is not int
            or m['historical_calls']<0 or type(m['steps']) is not list or not m['steps']):
        raise Held(label)
    return m


def _verify_predecessor_state(s,prior):
    versioned=any(x.get('op')=='interpret' for x in prior['steps'])
    header=dict(prior['initial'])
    if versioned:header['interpretation']=prior['final']['interpretation']
    if _header(s)!=header or _final(s,versioned=versioned)!=prior['final']:
        raise Held('accepted Study predecessor state changed')


@dataclass(frozen=True)
class Resumed:
    study: Study
    outcomes: tuple
    historical_calls: int
    grade: str='REPLAYED_RETAINED_STUDY__NOT_NEW_ISSUANCE'
    finding_states: tuple=()  # at the replay boundary, not an ongoing authorization


def resume(cold,basis_ref,refs,meanings,positions,*,products,receipt,expected_hash,
           step_budget=128,forecast_budget=128,revisions=None,admitted_revisions=(),
           predecessor_receipt=None,predecessor_hash=None,
           context_round_budget=128,context_scan_budget=65536,context_offer_budget=128,
           context_cell_budget=65536,context_timeout_ms=10000):
    """Use independently opened products and caller-held exact replay pin.

    No resolver, path, authority or source bytes are taken from the recipe.
    Future products are not visible to earlier operations. Refuse partial
    reentry or semantic/receipt drift; do not populate a prior call counter.
    """
    if (type(receipt) is not str or type(step_budget) is not int or step_budget<1
            or type(forecast_budget) is not int or forecast_budget<0):
        raise ValueError('explicit bounded replay required')
    m=_checked_receipt(receipt,expected_hash,label='independent exact Study replay pin required')
    prior=None
    if predecessor_receipt is not None or predecessor_hash is not None:
        prior=_checked_receipt(predecessor_receipt,predecessor_hash,label='independent Study predecessor pin required')
        _preserve_predecessor(prior,m['initial'],m['steps'])
        if m['historical_calls']<prior['historical_calls']:
            raise Held('historical acquisition count decreased')
    steps=m['steps']
    contextual=m['kind']=='STUDY_REENTRY@3'
    versioned=any(type(x) is dict and x.get('op')=='interpret' for x in steps)
    if ((m['kind']=='STUDY_REENTRY@1' and versioned)
            or (m['kind']=='STUDY_REENTRY@2' and not versioned)
            or contextual!=any(type(x) is dict and x.get('op')=='context' for x in steps)):
        raise Held('changed Study itinerary operation version')
    revisions=dict(revisions or {})
    if any(type(v) is not int or v<1 for v in (context_round_budget,context_scan_budget,
            context_offer_budget,context_cell_budget,context_timeout_ms)):
        raise ValueError('explicit positive contextual replay limits required')
    if type(steps) is not list or not 0<len(steps)<=step_budget:
        raise Held('incomplete Study replay budget')
    keys={'learn':{'op','budget','panel'},'attach':{'op','root'},
          'inquire':{'op','question','require_observed','result'}}
    if versioned:keys['interpret']={'op','revision'}
    if contextual:keys['context']={'op','options','products','result'}
    remaining_rounds,remaining_scan=context_round_budget,context_scan_budget
    for x in steps:
        if type(x) is not dict or x.get('op') not in keys or set(x)!=keys[x['op']]:
            raise Held('unsupported replay operation')
        if x['op']=='learn' and (type(x['budget']) is not int or not 0<=x['budget']<=forecast_budget):
            raise Held('forecast replay budget exceeded')
        if x['op']=='inquire' and (type(x['require_observed']) is not bool or forecast_budget<32):
            raise Held('inquiry replay budget exceeded')
        if x['op']=='context':
            rounds,scan=_context_cost(x,round_budget=remaining_rounds,
                scan_budget=remaining_scan,offer_budget=context_offer_budget,
                cell_budget=context_cell_budget,timeout_ms=context_timeout_ms)
            remaining_rounds-=rounds;remaining_scan-=scan
            if remaining_scan<0:raise Held('context replay scan budget exceeded')
    transitions=tuple(x['revision'] for x in steps if x['op']=='interpret')
    if versioned:
        if not transitions or type(m['final']) is not dict or 'interpretation' not in m['final']:
            raise Held('incomplete versioned interpretation itinerary')
        _edition_chain(m['initial']['interpretation'],steps,m['final']['interpretation'])
        if set(revisions)!={r['after'] for r in transitions}:
            raise Held('exact independently supplied interpretation revisions required')
        for r in transitions:
            rev,bindings=revisions[r['after']]
            if (type(rev) is not InterpretationRevision or rev not in admitted_revisions
                    or _material(asdict(rev))!=r):
                raise Held('independent interpretation revision admission required')
    elif revisions:raise Held('stable itinerary cannot supply future interpretations')
    roots=tuple(root for x in steps for root in ((x['root'],) if x['op']=='attach'
                else tuple(x['products']) if x['op']=='context' else ()))
    if sum(len(x['products']) for x in steps if x['op']=='context')>m['historical_calls']:
        raise Held('historical contextual acquisition count decreased')
    if len(set(roots))!=len(roots) or set(products)!=set(roots):
        raise Held('exact externally available product roots required')
    s=Study(cold,basis_ref,refs,meanings,positions)
    if _header(s)!=m['initial'] or _root(cold) in roots:
        raise Held('changed Study origin or interpretation')
    outcomes=[]
    for i,x in enumerate(steps):
        if x['op']=='attach':
            p=products[x['root']]
            if _root(p)!=x['root'] or p._host!=cold._host or p._purpose!=cold._purpose:
                raise Held('changed retained product or use')
            s.acquired.append(p)
        elif x['op']=='interpret':
            rev,bindings=revisions[x['revision']['after']]
            if revise_step(s,rev,bindings,admitted=admitted_revisions,prior_steps=steps[:i])!=x:
                raise Held('interpretation revision replay changed')
        elif x['op']=='learn':
            got=s.learn(tuple(x['panel']['axes']),budget=x['budget'])
            if _panel(got)!=x['panel']:raise Held('learned panel replay changed')
        elif x['op']=='context':
            retained=tuple(products[root] for root in x['products'])
            for root,p in zip(x['products'],retained):
                if _root(p)!=root or p._host!=cold._host or p._purpose!=cold._purpose:
                    raise Held('changed retained context product or use')
            trail,actual=_context_step(s,x['options'],replay_products=retained)
            if actual!=x:raise Held('context inquiry outcome replay changed')
            outcomes.append(trail)
        else:
            old=x['question']; axes=tuple(old['axes']); grounds=tuple(map(exact_ref,old['grounds']))
            q=s._question(axes[-2:],grounds,F(*old['criterion']))
            if _question(q)!=old:raise Held('changed replay question')
            out=s.investigate(q,require_observed=x['require_observed']) # no issuer
            if inquiry_step(s,q,out,require_observed=x['require_observed'])!=x:
                raise Held('inquiry outcome replay changed')
            outcomes.append(out)
        if prior is not None and i+1==len(prior['steps']):
            _verify_predecessor_state(s,prior)
    expected_header=dict(m['initial'])
    if versioned:expected_header['interpretation']=m['final']['interpretation']
    final=_final(s,versioned=versioned)
    if _header(s)!=expected_header or final!=m['final'] or s.calls:
        raise Held('incomplete or changed final Study replay')
    # Immutable original canonical receipt retained only after successful replay.
    s._reentry_accepted_receipt=receipt
    return Resumed(s,tuple(outcomes),m['historical_calls'],finding_states=tuple(final.get('finding_states',())))
