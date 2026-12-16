"""Continue B129's separately evaluated revision on the actual target Study.

Foreign grounds remain historical conjecture provenance, not local evidence.
The only live empirical grade comes from the incumbent target owner.
"""
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import compile_rivals,digest,encode,freeze,_event


def translate(proposal,source_roles,source_domains,local_domains,correspondence,ground,validation,*,source_concept_domains=None):
    """Invert the already explicit B85 correspondence; never infer equivalence.

    Recompile the exact transported events in the local grammar, and preserve
    validation counts by claim identity rather than incidental sort position.
    With no validation, return no measured expectation: compatible-law inquiry
    must establish its own local status.
    """
    from B85_RETAINED_CONTEXT_TRANSFER import Correspondence
    roles=tuple(source_roles)
    if (type(correspondence) is not Correspondence or tuple(a for a,_,_ in correspondence.roles)!=roles
            or set(source_domains)!=set(roles) or len(set(roles))!=len(roles)):
        raise Held('exact ordered transport correspondence required')
    axes={};states={}
    for a,b,pairs in correspondence.roles:
        if b in axes.values() or b not in local_domains:
            raise Held('aliased or absent local transport role')
        inverse={s:t for t,s in pairs}
        if (len(inverse)!=len(pairs) or len(set(inverse.values()))!=len(pairs)
                or set(inverse)!=set(source_domains[a]) or set(inverse.values())!=set(local_domains[b])):
            raise Held('complete bijective local state correspondence required')
        axes[a]=b;states[a]=inverse
    if set(ground['scope'])!=set(axes.values()):
        raise Held('local transport ground does not cover mapped roles')
    def event(e,empty=False):
        try:
            raw=dict(axes=[axes[a] for a in e['axes']],
                cells=[[states[a][s] for a,s in zip(e['axes'],r)] for r in e['cells']])
        except KeyError as exc:
            raise Held('unmapped frozen transport claim') from exc
        return _event(raw,local_domains,empty=empty)
    rivals=proposal['rivals']
    measured=validation['rivals'] if validation is not None else [None]*len(rivals)
    if validation is not None and [r['id'] for r in rivals]!=[r['id'] for r in measured]:
        raise Held('changed separate validation rival identities')
    raw=[];expected=[]
    for r,m in zip(rivals,measured):
        claims=[dict(c,event=event(c['event']),given=event(c['given'],empty=True)) for c in r['claims']]
        if m is not None and len(claims)!=len(m['claims']):raise Held('changed separate validation claim coverage')
        raw.append(dict(name=r['name'],account=r['account'],grounds=[ground['id']],
                        claims=claims,unmeasured=r['unmeasured']))
        if m is not None:
            expected.append(dict(status=m['status'],claims={encode(c):{k:v[k] for k in
                ('status','denominator','numerator')} for c,v in zip(claims,m['claims'])}))
    compiled=compile_rivals(dict(reason=proposal['reason'],rivals=raw),local_domains,[ground])
    if proposal.get('concepts') or proposal.get('concept_uses'):
        from B145_CONCEPTUAL_TRANSPORT import rebind
        compiled=rebind(proposal,raw,compiled,
            source_domains if source_concept_domains is None else source_concept_domains,
            local_domains,axes,states,ground)
    return compiled,expected if validation is not None else None


def check_assessment(compiled,expected,actual,observed_n):
    if (actual.get('grade')!='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY'
            or actual.get('observed_n')!=observed_n
            or [r['id'] for r in actual['rivals']]!=[r['id'] for r in compiled['rivals']]
            or len(expected)!=len(compiled['rivals'])):
        raise Held('target-local observed validation warrant changed')
    for r,e,a in zip(compiled['rivals'],expected,actual['rivals']):
        if a['status']!=e['status'] or len(a['claims'])!=len(r['claims']):
            raise Held('target-local rival validation changed')
        for claim,count in zip(r['claims'],a['claims']):
            if count!=e['claims'].get(encode(claim)):
                raise Held('target-local claim validation counts changed')


def _seed_local(validation,roles,domains,comparison,validated_read):
    """Private same-operation consumer of an actual B129 comparison.

    Called only after the revision has been frozen and the validation read.
    Does not accept a caller-supplied archived comparison as live authority.
    """
    from B125_SEMANTIC_ORIGINATION import read_cut,originate
    from B126_SEMANTIC_CONTINUATION import adjudicate,_bank_record
    from B132_RESEARCH_PORTFOLIO import planning,selection
    from B138_SEMANTIC_SOLICITATION import choose
    target=validation.study;cut=read_cut(target);calls=target.calls
    response=comparison['revision']
    if (response['proposal_digest']!=digest(response['proposal'])
            or comparison['id']!=digest({k:v for k,v in comparison.items() if k!='id'})
            or response['validation_pin']!=freeze(validated_read[0])
            or response['validation_correspondence']!=freeze(validation.correspondence)
            or target._scientific_panel(validation.panel)!=validated_read):
        raise Held('changed frozen revision or actual validation grounds')
    if not response['proposal']['rivals']:
        return []
    x=validation.correspondence
    ground=dict(kind='QUALIFIED_TRANSPORTED_CONJECTURE',scope=[b for _,b,_ in x.roles],
        comparison=comparison['id'],source_history=comparison['parent'],
        source_cut=comparison['source_cut'],target_cut=cut['cut'],
        target_pin=digest(validated_read[0]),correspondence_digest=digest(x),
        grade='HISTORICAL_FOREIGN_CONJECTURE_PROVENANCE_NOT_LOCAL_OBSERVATION')
    ground['id']=digest((cut['cut'],ground))
    compiled,expected=translate(response['proposal'],roles,domains,cut['domains'],x,ground,response['validation'])
    if compiled.get('concepts'):
        from B144_CONCEPTUAL_ABSTRACTION import diagnose
        compiled['conceptual_diagnostics']=diagnose(target,cut,compiled['concepts'])
    active=compiled['rivals'];assessment=adjudicate(target,active)
    check_assessment(compiled,expected,assessment,response['validation']['observed_n'])
    # Use the same bank builder and empty scanner cursors, not a second runtime.
    origins=originate(target,budget=0,bridge_budget=0,higher_budget=0)
    _,solicitation=choose(target,cut,(),[],[],limit=1,max_cells=4096)
    options=digest((8192,2000,8))
    current=dict(panels=[dict(id=digest(p),axes=list(p[0])) for p in cut['pins']],offers=(),evaluation_options=options)
    research=planning((),current)
    transfer=dict(comparison=comparison['id'],source_history=comparison['parent'],
        source_cut=comparison['source_cut'],target_cut=cut['cut'],correspondence=freeze(x),
        source_proposal_digest=response['proposal_digest'],source_model_receipt=response['model_receipt'],
        rivals=[dict(source=r['id'],local=l['id'],foreign_grounds=r['grounds'])
                for r,l in zip(response['proposal']['rivals'],active)],
        grade='REVISED_CONJECTURES_REBOUND_AND_LOCALLY_RETESTED_NOT_FOREIGN_AUTHORITY')
    if (read_cut(target)!=cut or target.calls!=calls
            or target._scientific_panel(validation.panel)!=validated_read):
        raise Held('target changed during contextual continuation bank')
    root=_bank_record(cut,parent=None,authorized_offers=(),evaluation_options=options,
        research=research,reopened=[],held_reopenings=[],chosen=selection(assessment,[]),
        origins=origins,solicitation_record=solicitation,compiled=compiled,model_receipt=None,
        active=active,active_signals=[ground],reassessment=None,assessment=assessment,
        operational_revision=True,contextual_transfer=transfer)
    return [root]
