"""Conserve scientific solicitation, including reversibly held opportunities."""
from collections import defaultdict, deque
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import digest, encode

CAP=512
BYTE_CAP=2000000
TERMINAL={'SUPERSEDED_FULL_JOINT_RETAINED','ALREADY_PRESENTED_OR_DISPOSED'}


def kind(s):
    return 'RETESTED' if s.get('kind')=='RETESTED_RIVAL_FAMILY' else 'DISCOVERY'


def key(s,cut):
    body={k:v for k,v in s.items() if k!='id'}
    return digest(encode([cut if kind(s)=='RETESTED' else None,body]))


def item(s,cut):
    return dict(signal=s,cut=cut,key=key(s,cut))


def recover(history):
    """Only presentations and explicitly terminal dispositions consume work.

    R3 holds can be reconstructed from the preceding queue, if present; never
    invent a lost historical signal. Older ambiguous declines remain ambiguous.
    """
    seen=set();pending=[];turn='DISCOVERY';legacy=0;legacy_held={}
    for record in history:
        p=record.get('solicitation')
        if p is None:
            legacy+=1
            seen.update(key(s,record['cut']) for s in record['active_signals'])
            pending.extend(item(s,record['cut']) for s in record['origin']['signals'])
            continue
        available={x['key']:x for x in pending}
        if p.get('version')!=2:
            available.update((x['key'],x) for x in (item(s,record['cut']) for s in record['origin']['signals']))
        seen.update(x['key'] for x in p['presented'])
        seen.update(x['prior_key'] for x in p['presented'])
        pending=list(p['pending']);turn=p['next_kind']
        if p.get('version')==2:legacy_held.clear()
        for d in p['dispositions']:
            if d['reason'] in TERMINAL:
                seen.add(d['key'])
            elif p.get('version')!=2:
                if d['key'] not in available:
                    raise Held('legacy held solicitation requires exact original item')
                legacy_held[d['key']]=available[d['key']]
        pending.extend(x for k,x in legacy_held.items() if k not in seen)
    queue=[];queued=set()
    for x in pending:
        if x['key'] not in seen and x['key'] not in queued:
            queue.append(x);queued.add(x['key'])
    return seen,queue,turn,legacy


def grounds(cut,max_cells,retest_context):
    return dict(cut=cut['cut'],max_cells=max_cells,retest_context=retest_context)


def ready(x,g,current):
    blocked=x.get('blocked')
    if kind(x['signal'])=='RETESTED':
        if x['signal']['family'] in current:
            return True
        return blocked is None
    return blocked is None or any(blocked['grounds'][k]!=g[k] for k in ('cut','max_cells'))


def ready_discovery(history,cut,max_cells):
    g=grounds(cut,max_cells,None)
    return any(kind(x['signal'])=='DISCOVERY' and ready(x,g,{}) for x in recover(history)[1])


def preferred_families(history,cut,max_cells,retest_context):
    """Ask the incumbent bounded portfolio for deferred archived families.

    A mere scheduling omission is not an adjudication failure. An actual
    failed reopening is retried only when its relevant context changes.
    """
    g=grounds(cut,max_cells,retest_context);out=[]
    for x in recover(history)[1]:
        if kind(x['signal'])!='RETESTED':continue
        b=x.get('blocked')
        if b and b['reason']=='HELD_RETESTED_REOPEN_FAILED' and b['grounds']==g:continue
        f=x['signal']['family']
        if f not in out:out.append(f)
    return tuple(out)


def blocked_families(history,cut,max_cells,retest_context):
    g=grounds(cut,max_cells,retest_context)
    return tuple(dict.fromkeys(x['signal']['family'] for x in recover(history)[1]
        if kind(x['signal'])=='RETESTED' and x.get('blocked',{}).get('reason')=='HELD_RETESTED_REOPEN_FAILED'
        and x['blocked']['grounds']==g))


def _projection(study,cut,panel,axes):
    panel=tuple(panel);axes=tuple(axes)
    if panel not in tuple(p[0] for p in cut['pins']):
        raise Held('deferred scientific panel no longer retained')
    pin,rows=study._scientific_panel(panel)
    ix=tuple(panel.index(a) for a in axes);counts=defaultdict(int)
    for row,n in rows:counts[tuple(row[i] for i in ix)]+=n
    if sum(counts.values())!=cut['basis'].frame[1]:
        raise Held('deferred scientific denominator changed')
    return digest(pin),counts


def refresh(study,cut,x,*,max_cells,max_comparisons=4096):
    s=x['signal'];scope=set(s['scope']);k=s.get('kind')
    if k in ('UNOBSERVED_BRIDGE','UNOBSERVED_HIGHER_ORDER_JOINT'):
        if any(scope<=set(p[0]) for p in cut['pins']):
            return None,'SUPERSEDED_FULL_JOINT_RETAINED'
    if x['cut']==cut['cut']:
        return s,None
    if k=='UNOBSERVED_BRIDGE':
        for m in s['observed_margins']:
            pin,counts=_projection(study,cut,m['panel'],[m['axis']])
            expected=sorted((r[0],n) for r,n in counts.items())
            if pin!=m['receipt'] or encode(expected)!=encode(m['states']):
                raise Held('deferred bridge evidence changed')
    elif k=='UNOBSERVED_HIGHER_ORDER_JOINT':
        for f in s['observed_faces']:
            pin,counts=_projection(study,cut,f['panel'],f['axes'])
            expected=[[list(r),n] for r,n in sorted(counts.items())]
            if pin!=f['receipt'] or encode(expected)!=encode(f['cells']):
                raise Held('deferred proper-face evidence changed')
    else:
        panel=tuple(s['panel']);concept=s['concept']
        targets=tuple(s['targets']);ctx=tuple(s['contexts'])
        if panel not in tuple(p[0] for p in cut['pins']):
            raise Held('deferred nominal owner no longer retained')
        domains={a:cut['domains'][a] for a in (concept,*targets,*ctx)}
        result=study.discover_concept_fractures(panel,concept,targets,ctx,domains,
            (domains[concept],),max_cells=max_cells,max_comparisons=max_comparisons)
        from B125_SEMANTIC_ORIGINATION import _nominal_signal
        live=_nominal_signal(result,panel,(concept,targets,ctx),cut)
        if encode({k:v for k,v in live.items() if k!='id'})!=encode(
                {k:v for k,v in s.items() if k!='id'}):
            raise Held('deferred nominal description or warrant changed')
        return live,None
    body={k:v for k,v in s.items() if k!='id'}
    return dict(body,id=digest((cut['cut'],body))),None


def choose(study,cut,history,fresh,retested,*,limit,max_cells,scan_deferred=False,
           retest_context=None,failed_families=()):
    seen,pending,turn,legacy=recover(history)
    g=grounds(cut,max_cells,retest_context)
    current={s['family']:s for s in retested}
    failed=set(failed_families)
    queued={x['key'] for x in pending}
    # If a family's old pending solicitation is rebound to a fresh current
    # assessment, don't enqueue a duplicate current family in the same round.
    pending_families={x['signal']['family'] for x in pending if kind(x['signal'])=='RETESTED'}
    for s in (*fresh,*retested):
        x=item(s,cut['cut'])
        if kind(s)=='RETESTED' and s['family'] in pending_families:continue
        if x['key'] not in seen and x['key'] not in queued:
            pending.append(x);queued.add(x['key'])
    if len(pending)>CAP or len(encode(pending).encode('utf-8'))>BYTE_CAP:
        raise Held('bounded semantic solicitation backlog; reduce discovery budget')
    queues={k:deque(x for x in pending if kind(x['signal'])==k and ready(x,g,current))
            for k in ('DISCOVERY','RETESTED')}
    updates={};signals=[];presented=[];dispositions=[];attempted=0
    # Preserve original FIFO positions of held items; charge every actual try.
    for _ in range(limit):
        other='RETESTED' if turn=='DISCOVERY' else 'DISCOVERY'
        selected=turn if queues[turn] else other
        if not queues[selected]:break
        x=queues[selected].popleft();turn='RETESTED' if selected=='DISCOVERY' else 'DISCOVERY'
        s=x['signal'];reason=None;attempted+=1
        try:
            if selected=='RETESTED':
                family=s['family'];s=current.get(family)
                if s is None:
                    reason=('HELD_RETESTED_REOPEN_FAILED' if family in failed else
                            'HELD_RETESTED_FAMILY_NOT_CURRENTLY_REOPENED')
            else:s,reason=refresh(study,cut,x,max_cells=max_cells)
        except (Held,ValueError) as e:
            s=None;reason='HELD_DEFERRED_REVALIDATION: '+str(e)
        if s is None:
            terminal=reason in TERMINAL
            dispositions.append(dict(key=x['key'],id=x['signal']['id'],reason=reason,terminal=terminal))
            if terminal:seen.add(x['key'])
            else:updates[x['key']]=dict(x,blocked=dict(grounds=g,reason=reason))
            continue
        livekey=key(s,cut['cut'])
        if livekey in seen:
            dispositions.append(dict(key=x['key'],id=x['signal']['id'],reason='ALREADY_PRESENTED_OR_DISPOSED',terminal=True))
            seen.add(x['key']);continue
        signals.append(s);presented.append(dict(key=livekey,id=s['id'],prior_key=x['key'],
            prior_id=x['signal']['id'],kind=selected))
        seen.update((livekey,x['key']))
    # A portfolio reopening can fail even if no prompt slot remains. Bank that
    # failure on the queued item rather than retrying it at identical grounds.
    rest=[]
    for x in pending:
        if x['key'] in seen:continue
        x=updates.get(x['key'],x)
        if kind(x['signal'])=='RETESTED' and x['signal']['family'] in failed:
            x=dict(x,blocked=dict(grounds=g,reason='HELD_RETESTED_REOPEN_FAILED'))
        rest.append(x)
    if len(encode(rest).encode('utf-8'))>BYTE_CAP:
        raise Held('bounded semantic solicitation backlog after holds')
    ready_n=sum(ready(x,g,current) for x in rest)
    return signals,dict(version=2,presented=presented,pending=rest,dispositions=dispositions,
        remaining=len(rest),ready_remaining=ready_n,waiting_remaining=len(rest)-ready_n,
        attempted=attempted,next_kind=turn,legacy_ambiguous_records=legacy,
        scan_deferred=scan_deferred)
