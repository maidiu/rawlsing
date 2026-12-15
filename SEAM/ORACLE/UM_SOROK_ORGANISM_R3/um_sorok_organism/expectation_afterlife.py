"""SORACLE R13 — world consequences and psychic expectations run on two clocks.

An objective allocation can close now; an actor's anticipation may remain
uninterpreted through other events, be revised years later, and reshape a
situated future attempt. We compare only signs the actor could receive, never
counterfactual non-encounters. A sign produced by their own previous choice
is not independent confirmation of their theory.

First writer: existing development.admit(APPRAISE_EXPECTED_DIFFERENCE).
First reader: existing constitution practical alternatives and semantic choice.
This is a sourcefree fictional policy, not a universal preference for truth,
a measured updating law, or an imported theory of conscious reflection.
"""
from .types import GRADE, copy, stable_id, digest

from contextvars import ContextVar
from functools import wraps

# Only these synchronous, actor-local historical reads participate. No
# admissions, callbacks, ledger operations, or cross-call cache lifetime.
# Arguments and owner are held strongly for the lifetime of the read; identity
# is not a durable source locator and never replaces any standing predicate.
_course_read_scope = ContextVar('course_revision_read_scope', default=None)


def _course_read(memo=False):
    def decorate(fn):
        @wraps(fn)
        def read(*args, **kw):
            scope = _course_read_scope.get()
            token = None
            if scope is None:
                scope = {}
                token = _course_read_scope.set(scope)
            try:
                if not memo:
                    return fn(*args, **kw)
                def key(v):
                    if type(v) in (str, int, bool, type(None)):
                        return (type(v), v)
                    # The only list-valued argument of these memoized readers
                    # is the finite episode-ref selector. Its value matters.
                    if type(v) is list and all(type(x) is str for x in v):
                        return (list, tuple(v))
                    return ('identity', id(v))
                k = (fn, tuple(key(v) for v in args),
                     tuple((n, key(v)) for n, v in sorted(kw.items())))
                if k in scope:
                    return scope[k][2]
                value = fn(*args, **kw)
                scope[k] = (args, kw, value)
                return value
            finally:
                if token is not None:
                    _course_read_scope.reset(token)
        return read
    return decorate


def received_singing_context(actor,experience,project_ref):
    """The same selected undertaking can have distinct material courses.

    Require own performed sensory reception, not merely prospective terms.
    The paid option is already independently source-checked and settled by
    the world owner; this read neither asserts payment nor creates a motive.
    """
    sel=experience.get('own_practical_selection') or {};ctx=sel.get('singing_course_context')
    if (experience.get('actor')!=actor.get('id') or experience.get('own_action')!='SING'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or sel.get('selected_project_refs')!=[project_ref] or sel.get('project_id')!=project_ref
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial') is not None
            or not isinstance(ctx,dict)):return None
    projects=[p for p in actor.get('projects',[]) if p.get('id')==project_ref and (p.get('takeup_evidence') or {}).get('ordinary_course_takeup_basis') is not None]
    if len(projects)!=1:return None
    paid=sel.get('selected_remunerated_contribution')
    if ctx=={'kind':'UNPAID_SINGING'} and paid is None:kind='performed_sing'
    elif (isinstance(paid,dict) and ctx=={'kind':'REMUNERATED_SINGING','regime_ref':paid.get('regime_ref')}
          and type(ctx['regime_ref']) is str and paid.get('project_ref')==project_ref):kind='own_contribution_payment'
    else:return None
    signs=[q for q in experience.get('perceived_cues',[]) if q.get('kind')==kind and q.get('source_actor')==actor['id'] and type(q.get('id')) is str]
    if len(signs)!=1:return None
    if kind=='own_contribution_payment' and signs[0].get('private_to')!=actor['id']:return None
    return copy(ctx)


@_course_read(memo=True)
def _singing_path(owner,path,project_ref,ctx,sign_ref=None):
    """Actual same-mode own performed occurrence, not a matching operation name."""
    if (not path or path.get('singing_course_context')!=ctx or path.get('own_action')!='SING'
            or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or path.get('selected_project_refs')!=[project_ref]):return False
    kind='own_contribution_payment' if ctx.get('kind')=='REMUNERATED_SINGING' else 'performed_sing'
    if ctx.get('kind') not in ('REMUNERATED_SINGING','UNPAID_SINGING'):return False
    aid=owner.get('id') if isinstance(owner,dict) else owner.actor
    signs=[c for c in _history(owner,'evidence_paths') if c.get('event')==path.get('event')]
    if len(signs)!=1:return False
    sign=[c for c in path.get('lived_affect_signs_analytic_only',[]) if c.get('kind')==kind and c.get('source_actor')==aid and c.get('ref') in path.get('received_cue_refs',[])]
    if len(sign)!=1 or (sign_ref is not None and sign[0]['ref']!=sign_ref):return False
    project=_one([p for p in _history(owner,'projects') if p.get('id')==project_ref])
    if not project or not (project.get('takeup_evidence') or {}).get('ordinary_course_takeup_basis'):return False
    ep=_one([e for e in _history(owner,'lived_genesis_episodes') if e.get('event_ref')==path.get('event') and e.get('experience_ref')==path.get('experience_ref') and e.get('actor')==aid])
    if (not ep or ep.get('actor_felt_attempt')!='SING' or ep.get('unfinished_own_activity')
            or ep.get('selected_project_refs')!=[project_ref] or ep.get('selected_addressed_party_ref') is not None or ep.get('selected_possible_end_trial_ref') is not None or ep.get('selected_practical_option_ref')!=path.get('practical_option_ref')
            or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':path['event'],'experience':path['experience_ref']})):return False
    from .historical_symbolic_means import performed_episode
    parts=[p for p in _history(owner,'participation_history') if p.get('event_ref')==path['event'] and p.get('experience_ref')==path['experience_ref'] and p.get('actor')==aid]
    return len(parts)==1 and parts[0].get('joint_participation_perceived') is False and performed_episode({'id':aid,'participation_history':_history(owner,'participation_history'),'evidence_paths':_history(owner,'evidence_paths')},ep)


def received_contribution_amounts(owner,path,sign_ref=None):
    """Derive from the existing received sign and sensory witness.

    No second autobiographical ledger or hidden actual earnings. Even a
    zero-paid statement can be personally received and psychologically
    consequential. The world-side qualification precedes personal receipt.
    """
    from decimal import Decimal,InvalidOperation
    from .modality_history import qualified_modalities,FIELD
    aid=owner.get('id') if isinstance(owner,dict) else owner.actor
    signs=[s for s in path.get('lived_affect_signs_analytic_only',[])
        if s.get('kind')=='own_contribution_payment' and s.get('source_actor')==aid
        and s.get('ref') in path.get('received_cue_refs',[])
        and (sign_ref is None or s['ref']==sign_ref)]
    if len(signs)!=1:return None
    sign=signs[0];tags=sign.get('tags',[])
    if ('visual' not in qualified_modalities(aid,path)
            or [sign['ref'],'visual'] not in path[FIELD]['received_sign_modalities']):return None
    try:
        values={}
        for key in ('paid','due','unpaid'):
            terms=[s[len(key)+1:] for s in tags if type(s) is str and s.startswith(key+':')]
            if len(terms)!=1:return None
            v=Decimal(terms[0])
            if not v.is_finite() or not 0<=v<Decimal('1e12') or Decimal(str(float(v)))!=v:return None
            values[key]=v
        if values['paid']+values['unpaid']!=values['due']:return None
        return {'received_sign_ref':sign['ref'],**{k:float(v) for k,v in values.items()}}
    except (InvalidOperation,ValueError,TypeError,ArithmeticError):return None


def _contribution_affect_course(owner,origin,prior,current,prior_ref,current_ref):
    """Only the three personally received occasions already owned by affect genesis."""
    paths=(origin,prior,current)
    marked=any('historically_bound_contribution_payment' in s.get('tags',[])
        for p in paths for s in p.get('lived_affect_signs_analytic_only',[])
        if s.get('kind')=='own_contribution_payment')
    if not marked:return None
    receipts=[received_contribution_amounts(owner,p,ref)
        for p,ref in zip(paths,(None,prior_ref,current_ref))]
    if any(r is None for r in receipts):return False
    if len({r['received_sign_ref'] for r in receipts})!=3:return False
    return {'origin':receipts[0],'appraisal':receipts[1],'current':receipts[2],
            'not_inferred_motive_or_current_causal_knowledge':True}


def remove_singing_context(alt):
    """An addressed or group refinement cannot inherit the solo scope."""
    alt.pop('singing_course_context',None)
    rows=[a for a in alt.get('course_affective_organizations',[]) if a.get('basis',{}).get('singing_course_context') is None]
    if rows:
        alt['course_affective_organizations']=rows
        alt['affective_course_status']='OPPOSED_AFFECTIVE_ORIENTATIONS' if {'APPROACH','WITHHOLD'}<={a['course_orientation'] for a in rows} else 'DIFFERENTIATED_AFFECTIVE_SIGNIFICANCE'
    else:
        alt.pop('course_affective_organizations',None);alt.pop('affective_course_status',None)
    rows=[a for a in alt.get('prior_actor_appraisals',[]) if a.get('singing_course_context') is None]
    if rows:alt['prior_actor_appraisals']=rows
    else:alt.pop('prior_actor_appraisals',None)


@_course_read(memo=False)
def annotate_singing_context(owner,alt,location):
    """Project only actual standing affects of this particular available course."""
    ctx=alt.get('singing_course_context');pid=alt.get('project_id')
    if not ctx:return []
    records=[e for e in _history(owner,'expectations')[-256:] if e.get('project_id')==pid and e.get('singing_course_context')==ctx]
    # A paid alternative may be derived from an ordinary option. Do not copy
    # that option's differentiated meaning into the remunerated alternative.
    old=[a for a in alt.get('course_affective_organizations',[]) if a.get('basis',{}).get('singing_course_context') is None]
    rows=[project_course_affect(owner,e,a) for e in records for a in e.get('affective_organizations',[]) if a.get('basis',{}).get('location')==location and a.get('basis',{}).get('singing_course_context')==ctx and _affect_history(owner,e,a)]
    if old or rows:
        alt['course_affective_organizations']=old+copy(rows)
        alt['affective_course_status']='OPPOSED_AFFECTIVE_ORIENTATIONS' if {'APPROACH','WITHHOLD'}<={a['course_orientation'] for a in old+rows} else 'DIFFERENTIATED_AFFECTIVE_SIGNIFICANCE'
    else:
        alt.pop('course_affective_organizations',None);alt.pop('affective_course_status',None)
    generic=[e for e in alt.get('prior_actor_appraisals',[]) if e.get('singing_course_context') is None]
    qualified=[]
    for e in records:
        if e.get('state') in (None,'STILL_PENDING') or not e.get('appraisal_history'):continue
        ap=e['appraisal_history'][-1]
        p=_one([p for p in _history(owner,'evidence_paths') if p.get('event')==ap.get('event')])
        if not _singing_path(owner,p,pid,ctx,ap.get('perceived_cue_ref')):continue
        qualified.append({'expectation_ref':e['id'],'state':e['state'],'appraisal_event_refs':[ap['event']],
            'objective_success':'NOT_INFERRED','not_actor_conscious_report':True,'singing_course_context':copy(ctx)})
    if generic or qualified:alt['prior_actor_appraisals']=generic+qualified
    else:alt.pop('prior_actor_appraisals',None)
    return rows

# Bounded reconstitution of an existing course valuation relative to another
# already constituted valuation of the same undertaking. The occasion here
# is a personally inspected public statement, not knowledge that the worker
# was targeted, or that the institution's statement is true. No new right,
# undertaking or affect taxonomy. Original affects remain immutable.
_COURSE_PRESSURE_WORDS=['inspect','public_notice','employment_suspension','income_access']
_COURSE_ORIENTATIONS=('APPROACH','WITHHOLD','NO_DIRECT_TENDENCY')
# A public articulation concerning the two already lived modes of singing.
# The marker identifies its subject, not its truth, the actor's beliefs,
# or a causal prescription. Preserve the actual finite wording.
def _course_articulation(words):
    if (type(words) is not list or len(words)!=6
            or words[:5]!=['inspect','public_notice','cultural_course_articulation','singing','livelihood']
            or type(words[5]) is not str or not words[5].startswith('articulation:')
            or not 0<len(words[5][len('articulation:'):].strip())<=240):return None
    return words[5][len('articulation:'):]


def _course_notice_words(words):
    return words==_COURSE_PRESSURE_WORDS or _course_articulation(words) is not None


@_course_read(memo=True)
def _course_pressure_receipt(owner,event,exposure_ref):
    from .historical_symbolic_means import performed_episode
    a=_lived_owner(owner)
    n=_one([q for q in a.get('notice_exposures',[]) if q.get('id')==exposure_ref and q.get('event_ref')==event])
    if (not n or not _course_notice_words(n.get('public_words_available'))
            or n.get('actor_comprehension')!='NOT_ESTABLISHED'
            or n.get('actual_hidden_rule_caused_prior_block')!='NOT_ESTABLISHED'):return None
    ref=n.get('public_notice_ref');cue=n.get('received_cue_ref');ex=n.get('experience_ref')
    if (not isinstance(ref,str) or not isinstance(cue,str) or not isinstance(ex,str)
            or n['id']!=stable_id('encountered_public_notice',{'actor':a['id'],'event':event,'notice':ref,'received_cue':cue})):return None
    receipt=_lived_receipt(a,event,ex)
    if not receipt:return None
    p,e=receipt
    if (e.get('actor_felt_attempt')!='INSPECT' or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or e.get('selected_possible_end_trial_ref') or e.get('selected_project_refs')!=[]
            or e.get('clock')!=n.get('inspected_at_clock') or e.get('selected_practical_option_ref')!=p.get('practical_option_ref')
            or not performed_episode(a,e) or cue not in p.get('received_cue_refs',[]) or cue not in e.get('received_sign_refs',[])):return None
    words=n['public_words_available']
    if _course_articulation(words) is not None:
        from .modality_history import qualified_modalities,FIELD
        if 'visual' not in qualified_modalities(a['id'],p) or [cue,'visual'] not in p[FIELD]['received_sign_modalities']:return None
    expected={'ref':cue,'kind':'performed_inspect','source_actor':a['id'],'tags':words}
    if expected not in p.get('lived_affect_signs_analytic_only',[]) or {'cue_ref':cue,'kind':'performed_inspect','source_actor':a['id']} not in e.get('personally_perceived_sign_sources',[]):return None
    return n,p,e


def _course_symbolic_receipt(owner,event,exposure_ref):
    notice=_course_pressure_receipt(owner,event,exposure_ref)
    if notice:return notice
    from .modality_history import LEXICAL_FIELD,qualified_received_lexical_articulation
    a=_lived_owner(owner)
    rows=[(p,q) for p in a.get('evidence_paths',[]) if p.get('event')==event
          for q in p.get(LEXICAL_FIELD,[]) if q.get('id')==exposure_ref]
    if len(rows)!=1:return None
    p,n=rows[0]
    if not qualified_received_lexical_articulation(a,p,n):return None
    # OBSERVED speech is not an actor-performed genesis episode. Re-use
    # the actual native received-event witness rather than invent one.
    reception=p['received_event_source_analytic_only']
    if reception.get('no_own_attempt_or_other_mind_inferred') is not True:return None
    return n,p,reception


def _symbolic_articulation(row):
    return row.get('words') if 'words' in row else _course_articulation(row['public_words_available'])


def _revision_exposure(b):
    return b.get('notice_exposure_ref') or b.get('lexical_exposure_ref')


def _origin_exposure(b):
    return ({'origin_notice_exposure_ref':b['notice_exposure_ref']} if 'notice_exposure_ref' in b
            else {'origin_lexical_exposure_ref':b['lexical_exposure_ref']})


@_course_read(memo=True)
def _course_affect_pair(owner,target_ref,related_ref):
    if target_ref==related_ref:return None
    pairs=[(x,f) for x in _history(owner,'expectations') for f in x.get('affective_organizations',[]) if f.get('id') in (target_ref,related_ref)]
    target=_one([(x,f) for x,f in pairs if f['id']==target_ref]);other=_one([(x,f) for x,f in pairs if f['id']==related_ref])
    if not target or not other:return None
    t,rel=target[1],other[1];tb,rb=t.get('basis',{}),rel.get('basis',{})
    tc,rc=tb.get('singing_course_context'),rb.get('singing_course_context')
    if (not isinstance(tc,dict) or not isinstance(rc,dict) or {tc.get('kind'),rc.get('kind')}!={'UNPAID_SINGING','REMUNERATED_SINGING'}
            or t.get('depth')!=1 or rel.get('depth')!=1 or t.get('project_ref')!=rel.get('project_ref')
            or tb.get('location')!=rb.get('location') or not _affect_history(owner,*target) or not _affect_history(owner,*other)):return None
    return target,other


@_course_read()
def _course_reconstitution_basis(owner,target_ref,related_ref,event,exposure_ref,prior,related_use=None,before_clock=None):
    if before_clock is not None:
        receipt = _course_symbolic_receipt(owner,event,exposure_ref)
        if not receipt or receipt[2]['clock'] >= before_clock:return None
    return _course_reconstitution_basis_checked(owner,target_ref,related_ref,event,exposure_ref,prior,related_use)


@_course_read(memo=True)
def _course_reconstitution_basis_checked(owner,target_ref,related_ref,event,exposure_ref,prior,related_use):
    pair=_course_affect_pair(owner,target_ref,related_ref);receipt=_course_symbolic_receipt(owner,event,exposure_ref)
    if not pair or not receipt:return None
    (te,t),(re,r)=pair;n,p,e=receipt;site=e['location']
    origin=t['basis']['location'];cross=site!=origin
    # A distinct setting is not a universal transfer of affect. A previously
    # appropriated symbolic relation must have become an actually exercised
    # ingredient of life at its origin before it can mediate this encounter.
    if cross and (related_use is None or _symbolic_articulation(n) is None):return None
    portable=None
    if related_use is not None:
        # Require the counterpart's actually exercised revision, not its
        # present projected orientation, mere revision or shared occasion.
        if (not isinstance(related_use,dict) or related_use.get('affect_ref')!=r['id']
                or related_use.get('operation')!='SING' or related_use.get('project_ref')!=r['project_ref']
                or not isinstance(related_use.get('episode_ref'),str)
                or not related_use.get('exercised_course_revision_receipt')):return None
        rows=exercised_affect_source_rows(owner,origin,e['clock'],[related_use['episode_ref']])
        if _one([q for q in rows if q==related_use]) is None:return None
        if cross:
            receipt=related_use['exercised_course_revision_receipt']
            earlier=_course_revision_prefix(owner,re,r,before_clock=receipt['as_of_exercise_clock'])
            if not earlier:return None
            old=earlier[-1];ob=old['basis']
            if (old['id']!=receipt['revision_ref'] or ob.get('location')!=origin
                    or not ob.get('personally_received_course_articulation')
                    or ob.get('received_cue_ref')==n['received_cue_ref']
                    or ob.get('personally_received_course_articulation')==_symbolic_articulation(n)):return None
            portable={'origin_location':origin,'new_encounter_location':site,
                'exercised_revision_ref':old['id'],'origin_articulation':ob['personally_received_course_articulation'],
                **_origin_exposure(ob),
                'not_automatic_transfer_of_ability_or_belief':True}
    for f in (t,r):
        previous=_lived_receipt(owner,f['origin_event_ref'],f['basis']['current_experience_ref'])
        if not previous or previous[1]['clock']>=e['clock']:return None
    if prior and prior['basis']['clock']>=e['clock']:return None
    return {'actor':_lived_owner(owner)['id'],'project_ref':t['project_ref'],'location':site,
            'target_affect_ref':t['id'],'target_expectation_ref':te['id'],'target_constitution_digest':_affect_constitution_digest(t),
            'related_affect_ref':r['id'],'related_expectation_ref':re['id'],'related_constitution_digest':_affect_constitution_digest(r),
            'target_singing_course_context':copy(t['basis']['singing_course_context']),
            'related_singing_course_context':copy(r['basis']['singing_course_context']),
            'prior_revision_ref':prior['id'] if prior else None,
            'previous_orientation':prior['course_orientation'] if prior else t['course_orientation'],
            'event_ref':event,'experience_ref':e['experience_ref'],'clock':e['clock'],
            'received_cue_ref':n['received_cue_ref'],
            **({'lexical_exposure_ref':n['id'],'lexical_exposure_digest':digest(n),
                'reception_path_digest':digest(p),'received_event_source_digest':digest(e),
                'received_lexical_source_actor':n['source_actor'],'received_lexical_route':n['route']}
               if 'words' in n else {'notice_exposure_ref':n['id'],'notice_exposure_digest':digest(n),
                'inspection_path_digest':digest(p),'inspection_episode_digest':digest(e)}),
            **({'personally_received_course_articulation':_symbolic_articulation(n)}
                if _symbolic_articulation(n) is not None else {}),
            **({'related_exercised_affect_use':copy(related_use)} if related_use is not None else {}),
            **({'cross_setting_symbolic_reconstitution':portable} if portable is not None else {}),
            'not_subject_identity_or_hidden_cause_or_actor_comprehension':True}


def _revision_semantics(row):
    return (row.get('course_orientation') in _COURSE_ORIENTATIONS and
            all(type(row.get(k)) is str and bool(row[k].strip()) and len(row[k])<=limit
                for k,limit in (('affect_name',80),('personal_sense',400))))


@_course_read(memo=True)
def _course_revision_row_standing(owner,aff,rev,prior):
    # The caller has qualified the actual cutoff independently. The same
    # immutable row and predecessor need the exact basis and ID checks only
    # once in the surrounding read. No row or authority persists in this cache.
    b=rev['basis']
    fresh=_course_reconstitution_basis_checked(owner,aff['id'],b.get('related_affect_ref'),b.get('event_ref'),_revision_exposure(b),prior,b.get('related_exercised_affect_use'))
    if fresh is None or fresh!=b or rev['course_orientation']==fresh['previous_orientation']:return False
    return rev['id']==stable_id('course_affect_reconstitution',{k:v for k,v in rev.items() if k!='id'})


@_course_read(memo=True)
def _course_revision_prefix(owner,exp,aff,before_clock=None):
    out=[]
    if aff.get('depth')!=1 or not aff.get('basis',{}).get('singing_course_context'):return out
    for rev in exp.get('course_value_revisions',[]):
        if not isinstance(rev,dict):break
        b=rev.get('basis')
        if not isinstance(b,dict):break
        if b.get('target_affect_ref')!=aff.get('id'):continue
        if set(rev)!={'id','basis','affect_name','personal_sense','course_orientation'} or not _revision_semantics(rev):break
        if before_clock is not None and (type(b.get('clock')) is not int or b['clock']>=before_clock):break
        # The receiving occurrence and every nested exercise must be strictly
        # earlier than the caller's actual clock. Same-event candidates remain
        # independent; they cannot constitute each other's historical source.
        if before_clock is not None:
            receipt=_course_symbolic_receipt(owner,b.get('event_ref'),_revision_exposure(b))
            if not receipt or receipt[2]['clock']>=before_clock:break
        if not _course_revision_row_standing(owner,aff,rev,out[-1] if out else None):break
        out.append(rev)
    return out


def project_course_affect(owner,exp,aff):
    prefix=_course_revision_prefix(owner,exp,aff)
    if not prefix:return aff
    return _project_course_revision(aff,prefix[-1])


def _project_course_revision(aff,rev):
    return {**aff,'course_orientation':rev['course_orientation'],'personal_sense':rev['personal_sense'],
            'affect_name':rev['affect_name'],'origin_course_orientation':aff['course_orientation'],
            'course_reconstitution_ref':rev['id'],'not_rewriting_historical_affect':True}


@_course_read(memo=False)
def possible_course_affect_revisions(actor,experience,event_ref):
    if experience.get('actor')!=actor['id']:return []
    if experience.get('own_action')=='INSPECT' and experience.get('status')=='PERFORMED' and experience.get('participated') is True:
        notices=[n for n in actor.get('notice_exposures',[]) if n.get('event_ref')==event_ref and n.get('experience_ref')==experience.get('ref') and _course_notice_words(n.get('public_words_available'))]
        if len(notices)!=1:return []
        if not any(c.get('id')==notices[0].get('received_cue_ref') and c.get('kind')=='performed_inspect' and c.get('tags')==notices[0]['public_words_available'] and c.get('source_actor')==actor['id'] and c.get('private_to')==actor['id'] for c in experience.get('perceived_cues',[])):return []
        source=notices[0]
    elif experience.get('status')=='OBSERVED' and experience.get('participated') is False and experience.get('own_action') is None:
        from .modality_history import LEXICAL_FIELD
        rows=[q for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref and p.get('experience_ref')==experience.get('ref') for q in p.get(LEXICAL_FIELD,[])]
        if len(rows)!=1:return []
        source=rows[0]
        if not any(c.get('id')==source['received_cue_ref'] and c.get('spoken_text')==source['words']
                and c.get('source_actor')==source['source_actor'] for c in experience.get('perceived_cues',[])):return []
    else:return []
    if not _course_symbolic_receipt(actor,event_ref,source['id']):return []
    active={p['id'] for p in actor.get('projects',[]) if p.get('status','active')=='active'}
    candidates=[(x,f) for x in actor.get('expectations',[])[-128:] if x.get('project_id') in active for f in x.get('affective_organizations',[]) if f.get('depth')==1 and f.get('basis',{}).get('singing_course_context') and f['basis'].get('location')==experience.get('location')]
    out=[]
    for exp,t in candidates:
        prefix=_course_revision_prefix(actor,exp,t)
        if len(prefix)!=sum(isinstance(q,dict) and isinstance(q.get('basis'),dict) and q['basis'].get('target_affect_ref')==t['id'] for q in exp.get('course_value_revisions',[])):continue
        for _,r in candidates:
            b=_course_reconstitution_basis(actor,t['id'],r['id'],event_ref,source['id'],prefix[-1] if prefix else None)
            if b:out.append(b)
            if len(out)>=8:return out
    # Conserve existing original-pair offers first. A bounded extra option
    # explicitly binds the most recent independently performed revision-use
    # of the *other* carrier. No automatic dependency on latest valuation.
    base=tuple(out)
    if base:
        rows=exercised_affect_source_rows(actor,experience['location'],experience['clock'])
        for b in base:
            use=next((q for q in rows if q.get('affect_ref')==b['related_affect_ref']
                      and q.get('exercised_course_revision_receipt')),None)
            if use is None:continue
            pair=_course_affect_pair(actor,b['target_affect_ref'],b['related_affect_ref'])
            if pair is None:continue
            prefix=_course_revision_prefix(actor,*pair[0])
            dep=_course_reconstitution_basis(actor,b['target_affect_ref'],b['related_affect_ref'],event_ref,
                    notices[0]['id'],prefix[-1] if prefix else None,use)
            if dep is not None:out.append(dep)
            if len(out)>=8:break
    # Across settings, no unexercised pair is offered. Bind the exact
    # earlier exercised revision of the counterpart, then re-use the same
    # admission and immutable revision chain as local reconstitution.
    if _symbolic_articulation(source) is not None and len(out)<8:
        remote=[(x,f) for x in actor.get('expectations',[])[-128:]
                if x.get('project_id') in active for f in x.get('affective_organizations',[])
                if f.get('depth')==1 and f.get('basis',{}).get('singing_course_context')
                and f['basis'].get('location')!=experience.get('location')]
        for exp,t in remote:
            prefix=_course_revision_prefix(actor,exp,t)
            if len(prefix)!=sum(isinstance(q,dict) and isinstance(q.get('basis'),dict) and q['basis'].get('target_affect_ref')==t['id'] for q in exp.get('course_value_revisions',[])):continue
            for _,r in remote:
                pair=_course_affect_pair(actor,t['id'],r['id'])
                if not pair:continue
                uses=exercised_affect_source_rows(actor,t['basis']['location'],experience['clock'])
                for use in uses:
                    if use.get('affect_ref')!=r['id'] or not use.get('exercised_course_revision_receipt'):continue
                    b=_course_reconstitution_basis(actor,t['id'],r['id'],event_ref,source['id'],prefix[-1] if prefix else None,use)
                    if b:out.append(b);break
                if len(out)>=8:return out
    return out


def admit_course_affect_revision(actor,experience,event_ref,candidate,issued):
    if (set(candidate)!={'kind','basis','affect_name','personal_sense','course_orientation'} or not _revision_semantics(candidate)
            or candidate.get('basis') not in issued or candidate['basis'] not in possible_course_affect_revisions(actor,experience,event_ref)):
        raise ValueError('COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY')
    b=candidate['basis']
    if candidate['course_orientation']==b['previous_orientation']:raise ValueError('COURSE_AFFECT_REVISION_NO_CHANGE')
    exp=next(x for x in actor['expectations'] if x['id']==b['target_expectation_ref'])
    rev={k:copy(candidate[k]) for k in ('basis','affect_name','personal_sense','course_orientation')}
    rev['id']=stable_id('course_affect_reconstitution',rev)
    exp.setdefault('course_value_revisions',[]).append(rev)
    return {'kind':'REVISE_ACTIVITY_AFFECT','affect_ref':b['target_affect_ref'],'revision_ref':rev['id'],'grade':GRADE}


def source_qualified_appraisal_candidates(actor, experience, event_ref):
    if actor.get('id')!=experience.get('actor') or not event_ref:
        raise ValueError('APPRAISAL_FOREIGN_ACTOR_OR_EVENT')
    cues=[c for c in experience.get('perceived_cues',[])
          if type(c) is dict and type(c.get('id')) is str]
    if not cues:return []
    from .particular_expectation import KEY,receipt_relevant_expectations
    particular=_appraisal_rows(actor,experience,event_ref,cues,receipt_relevant_expectations(actor,experience))
    generic=_appraisal_rows(actor,experience,event_ref,cues,[e for e in actor.get('expectations',[])[-128:] if type(e) is dict and KEY not in e])
    # Preserve a bounded ordinary prefix, with two reserved typed slots
    # when qualified. Unused capacity returns to either existing family.
    return (generic[:6]+particular[:2]+generic[6:]+particular[2:])[:8]


def _appraisal_rows(actor,experience,event_ref,cues,expectations):
    from .particular_expectation import KEY,current_basis
    candidates=[]
    for exp in expectations:
        if (type(exp) is not dict or exp.get('origin_event')==event_ref
                or not exp.get('id')):
            continue
        if exp.get('state') not in (
            'STILL_PENDING','MEANING_UNRESOLVED',
            'MATERIAL_OBSTACLE_SUSPECTED',
            'ACTOR_INTERPRETS_DISAPPOINTED',
            'ACTOR_INTERPRETS_SUPPORTED'):
            continue
        ctx=exp.get('singing_course_context')
        if ctx is not None and (received_singing_context(actor,experience,exp['project_id'])!=ctx
                or not _singing_path(actor,_one([p for p in actor.get('evidence_paths',[]) if p.get('event')==exp.get('origin_event')]),exp['project_id'],ctx)):continue
        signs=exp.get('anticipated_difference',{}).get('sign_tags',[])
        if type(signs) is not list or not signs:
            continue
        wished={s.casefold() for s in signs if type(s) is str}
        matching=[c for c in cues
                  if wished & {str(t).casefold() for t in c.get('tags',[])
                               if type(t) is str}]
        for cue in matching:
            if ctx is not None and cue.get('source_actor')!=actor['id']:continue
            if ctx is not None and cue.get('kind')!=('own_contribution_payment' if ctx['kind']=='REMUNERATED_SINGING' else 'performed_sing'):continue
            if any(x.get('perceived_cue_ref')==cue['id']
                   for x in exp.get('appraisal_history',[])):
                continue
            particular=None
            if KEY in exp:
                particular=current_basis(actor,exp,experience,event_ref,cue['id'])
                if particular is None:continue
            source_actor=cue.get('source_actor')
            # Sources of signals are not necessarily their causes; the
            # actual world and actor's inquiry must qualify every inference.
            origin=('SELF_POSITIONED_SOURCED_SIGN'
                    if source_actor==actor['id'] else
                    'OTHER_OR_WORLD_SOURCED_SIGN'
                    if type(source_actor) is str else
                    'SIGN_SOURCE_NOT_ACTOR_IDENTIFIED')
            candidates.append({
                'expectation_ref':exp['id'],
                'prior_event_ref':exp['origin_event'],
                'later_event_ref':event_ref,
                'source_perceived_cue_ref':cue['id'],
                'cue_origin_class_analyst_only':origin,
                'recognized_signal_feature_set':sorted(
                    wished & set(x.casefold() for x in cue.get('tags',[])
                                 if type(x) is str)),
                'current_interpretation':exp.get('state'),
                **({'particular_address_appraisal_basis':particular} if particular is not None else {}),
                'possible_actor_appraisals':[
                    'MEANING_UNRESOLVED','STILL_PENDING',
                    'ACTOR_INTERPRETS_SUPPORTED',
                    'ACTOR_INTERPRETS_DISAPPOINTED',
                    'MATERIAL_OBSTACLE_SUSPECTED'],
                'self_selected_evidence_not_external_proof':True,
                'sign_is_not_causal_warrant_for_outcome':True,
                'other_unselected_paths':'UNKNOWN_NOT_OBSERVED',
                'source_grade':GRADE,
            })
            if len(candidates)>=8:return candidates
    return candidates


def conservative_appraisal_proposal(candidates):
    """Fallback refuses a causal verdict while allowing actual reappraisal.

    A live semantic constructor can instead propose a fallible interpretation
    from actor-specific history, with the existing typed owner verifying that
    the claimed sign was actually received.
    """
    if len(candidates)!=1:
        return []
    row=candidates[0]
    if row['current_interpretation'] not in (
        'STILL_PENDING','MATERIAL_OBSTACLE_SUSPECTED'):
        return []
    return [{
        'kind':'APPRAISE_EXPECTED_DIFFERENCE',
        'expectation_ref':row['expectation_ref'],
        'perceived_cue_ref':row['source_perceived_cue_ref'],
        'appraisal':'MEANING_UNRESOLVED',
        'no_retroactive_objective_cause':True,
        'not_a_final_interpretation':True,
        'grade':GRADE,
    }]


def annotate_practical_expectations(constitution,options):
    """A personally revised expectation modifies the *particular* course.

    No disappointment changes another project's score just because the
    projects happen to share an action name. The LLM can use this actor's
    prior appraisal to propose different attempts; fallback may choose
    another existing means but cannot assert certainty or project defeat.
    """
    known={}
    for exp in constitution.expectations[-256:]:
        if (type(exp) is dict and exp.get('project_id') and exp.get('singing_course_context') is None
                and 'particular_address_context' not in exp
                and exp.get('state') not in (None,'STILL_PENDING')):
            known.setdefault(exp['project_id'],[]).append(exp)
    annotations=0
    for opt in options:
        for alt in opt.get('practical_alternatives',[]):
            pid=alt.get('project_id')
            records=known.get(pid,[])
            if not records:continue
            # Keep competing appraisals and evidence grades; later appraisals
            # do not rewrite older attempts into intentional prophecy.
            alt['prior_actor_appraisals']=[{
                'expectation_ref':x['id'],
                'state':x['state'],
                'appraisal_event_refs':[e.get('event') for e in
                                        x.get('appraisal_history',[])],
                'objective_success':'NOT_INFERRED',
                'not_actor_conscious_report':True,
            } for x in records[-12:]]
            alt['sourcefree_revised_future_approach']=[
                'REPEAT_OR_SUSTAIN','VARY_MEANS','WITHHOLD','SEEK_OTHER_EVIDENCE']
            alt['no_global_preference_for_novelty_or_confirmation']=True
            annotations+=1
    return {'annotated_alternative_count':annotations,
            'readset':sorted(set(
                x['id'] for group in known.values() for x in group)),
            'actor_interpretation_not_objective_event':True,'grade':GRADE}


# This is an extension of the existing expectation/activity afterlife, not
# a universal emotion ontology. The semantic constructor supplies the
# particular meaning and may abstain, including in materially identical lives.
def possible_ordinary_project_affects(actor,experience,event_ref):
    """A personally enacted acquired concern can become felt significance.
    This route does not require that the child already reflectively judges
    a propositional expectation. The existing expectation owner supplies
    durable prospective identity; the model may abstain or differentiate
    meanings of the SAME performed act.
    """
    from .activity import (_ordinary_project_own_sing, ordinary_vocal_project_site)
    if (experience.get('actor')!=actor.get('id')
            or experience.get('own_action')!='SING'
            or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True):return []
    clock=experience.get('clock');loc=experience.get('location')
    if type(clock) is not int or type(loc) is not str:return []
    sel=experience.get('own_practical_selection') or {}
    refs=sel.get('selected_project_refs',[])
    if (len(refs)!=1 or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or sel.get('possible_end_trial') is not None):return []
    ps=[p for p in actor.get('projects',[]) if p.get('id')==refs[0]
        and p.get('status')=='active' and p.get('ordinary_vocal_genesis_basis')]
    if len(ps)!=1:return []
    p=ps[0]
    if not ordinary_vocal_project_site(actor,p,loc,clock):return []
    current=[(x,z) for x,z in _ordinary_project_own_sing(actor,p,loc,clock)
             if x['event_ref']==event_ref and x['experience_ref']==experience.get('ref')
             and x['clock']==clock and z in {q.get('id') for q in experience.get('perceived_cues',[])}]
    if len(current)!=1:return []
    ep,sign=current[0]
    origin_site=p['ordinary_vocal_genesis_basis']['location']
    prior=_ordinary_project_own_sing(actor,p,origin_site,clock-1)
    if not prior:return []
    # One earlier actually enacted expectation is the continuing owner.
    # Do not multiply affect offers by every repeat of an identical project.
    anchors=[]
    for older,oldsign in prior:
        for exp in actor.get('expectations',[]):
            if (exp.get('actor')==actor['id'] and exp.get('project_id')==p['id']
                    and exp.get('origin_event')==older['event_ref']
                    and exp.get('origin_experience_ref')==older['experience_ref']
                    and exp.get('practical_option_id')==older['selected_practical_option_ref']
                    and 'sing' in exp.get('anticipated_difference',{}).get('sign_tags',[])):
                anchors.append((older,oldsign,exp))
    if not anchors:return []
    older,oldsign,exp=anchors[0]
    local=None
    if loc!=origin_site:
        rows=[r for r in p.get('ordinary_vocal_context_transfers',[])
              if r.get('location')==loc and r.get('local_other_ref') in {
                  c.get('source_actor') for c in experience.get('perceived_cues',[])
                  if c.get('kind')=='coactor_present'}]
        if len(rows)!=1:return []
        local=rows[0]
    # One actual current episode may occasion one first-order formulation
    # and one higher-order relation to an earlier affect. The earlier
    # organization is not overwritten by the later one.
    existing=exp.get('affective_organizations',[])
    if any(a.get('origin_event_ref')==event_ref for a in existing):return []
    target=[a for a in existing if a.get('depth')==1
            and a.get('basis',{}).get('formation_source')=='OWN_ORDINARY_PROJECT_EXERCISE'
            and a.get('basis',{}).get('location')!=loc]
    # Bounded first-draft scope: at most two first-order organizations per
    # site; an additional one may concern a particular earlier affect.
    local_count=sum(a.get('depth')==1 and a.get('basis',{}).get('location')==loc
                    and a.get('basis',{}).get('formation_source')=='OWN_ORDINARY_PROJECT_EXERCISE'
                    for a in existing)
    objects=([None] if local_count<2 else [])
    if target and not any(a.get('basis',{}).get('object_affect_ref')==target[0]['id']
                          and a.get('basis',{}).get('location')==loc for a in existing):
        objects.append(target[0]['id'])
    return [{'formation_source':'OWN_ORDINARY_PROJECT_EXERCISE',
             'expectation_ref':exp['id'],'project_ref':p['id'],
             'origin_event_ref':older['event_ref'],'origin_exercise_sign_ref':oldsign,
             'current_event_ref':event_ref,'current_experience_ref':ep['experience_ref'],
             'current_cue_ref':sign,'cue_terms':['sing'],'location':loc,
             'expressive_operation':'SING','object_affect_ref':obj,
             'source_context_other_ref':local['local_other_ref'] if local else None,
             'context_transfer_probe_event_ref':local['probe_event_ref'] if local else None,
             'not_technical_success_as_pleasure_or_conscious_self_account':True}
            for obj in objects]


def possible_activity_affects(actor, experience, event_ref):
    """Offer personally grounded affective organization and higher-order objects.

    Prior actor-selected activity, actual later received appraisal sign, and
    a DISTINCT current matching encounter are necessary for this bounded
    family. Neither success nor a semantic appraisal dictates a feeling.
    Older affect is a possible object only within the same undertaking or
    the same genuinely multiply selected historical activity.
    """
    aid=actor.get('id')
    if experience.get('actor')!=aid or not event_ref:return []
    paths=actor.get('evidence_paths',[])
    by_event={}
    for index,path in enumerate(paths):
        ref=path.get('event')
        if ref in by_event:by_event[ref]=None
        else:by_event[ref]=(index,path)
    current=by_event.get(event_ref)
    if (current is None or current[1].get('experience_ref')!=experience.get('ref')
            or type(experience.get('location')) is not str):return []
    received={c['id']:c for c in experience.get('perceived_cues',[])
              if type(c) is dict and type(c.get('id')) is str
              and c['id'] in current[1].get('received_cue_refs',[])}
    from .particular_expectation import particular_private_affect_offers
    # Actual private language can be a new affective occasion without a
    # fabricated current sensory sign from the Other.
    private_offers=particular_private_affect_offers(actor,experience,event_ref)
    if not received:return private_offers
    projects={p['id']:p for p in actor.get('projects',[]) if p.get('status','active')=='active'}
    from .particular_expectation import KEY,receipt_relevant_expectations,particular_affect_bases
    expectations=[e for e in actor.get('expectations',[])[-128:]
                  if KEY not in e and e.get('actor')==aid and e.get('project_id') in projects]
    prior_affects=[];lineage_digests={}
    for exp in expectations:
        for aff in exp.get('affective_organizations',[])[-16:]:
            anchor=by_event.get(aff.get('origin_event_ref'))
            if (aff.get('actor')==aid and aff.get('expectation_ref')==exp['id']
                    and anchor is not None and anchor[0]<current[0]):
                depth=aff.get('depth')
                if type(depth) is not int or depth<1:continue
                if depth>1:
                    lineage=_affect_history_digest(actor,exp,aff)
                    if lineage is None:continue
                    lineage_digests[aff['id']]=lineage
                prior_affects.append((exp,aff))
    offers=(private_offers+possible_ordinary_project_affects(actor,experience,event_ref))[:12]
    if len(offers)>=12:return offers
    # Typed first-order offers are source-preselected across retained
    # history, separately from generic ancestry. Two bounded slots after
    # existing private/ordinary offers; no automatic new valuation.
    particular=(b for exp in receipt_relevant_expectations(actor,experience)
                if exp.get('project_id') in projects
                for b in particular_affect_bases(actor,exp,experience,event_ref))
    for _ in range(min(2,12-len(offers))):
        b=next(particular,None)
        if b is None:break
        offers.append(b)
    if len(offers)>=12:return offers
    for exp in expectations:
        origin=by_event.get(exp.get('origin_event'))
        pid=exp['project_id']
        ctx=exp.get('singing_course_context')
        if ctx is not None and (received_singing_context(actor,experience,pid)!=ctx or not origin or not _singing_path(actor,origin[1],pid,ctx) or not _singing_path(actor,current[1],pid,ctx)):continue
        if (origin is None or origin[0]>=current[0]
                or origin[1].get('experience_ref')!=exp.get('origin_experience_ref')
                or pid not in origin[1].get('selected_project_refs',[])
                or origin[1].get('purpose_status') not in
                   ('ACTOR_POLICY_SELECTED_PROJECT_COURSE','ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES')):
            continue
        if exp.get('shared_selected_operation_ref') is not None:
            if (exp['shared_selected_operation_ref']!=origin[1].get('practical_option_ref')
                    or exp.get('shared_selected_project_refs')!=origin[1].get('selected_project_refs')):continue
        elif exp.get('practical_option_id')!=origin[1].get('practical_option_ref'):continue
        tags={str(t).casefold() for t in exp.get('anticipated_difference',{}).get('sign_tags',[])}
        if not tags:continue
        appraisals=exp.get('appraisal_history',[])
        # Latest interpretation, not arbitrary cherry-picking of older
        # appraisals after a contradictory subsequent interpretation.
        if not appraisals:continue
        appraisal=appraisals[-1]
        previous=by_event.get(appraisal.get('event'))
        sign=appraisal.get('perceived_cue_ref')
        if (previous is None or not origin[0]<previous[0]<current[0]
                or previous[1].get('experience_ref')!=appraisal.get('experience_ref')
                or sign not in previous[1].get('received_cue_refs',[])
                or sign not in appraisal.get('actual_received_sign_refs',[])
                or appraisal.get('appraisal') not in
                   ('ACTOR_INTERPRETS_SUPPORTED','ACTOR_INTERPRETS_DISAPPOINTED','MEANING_UNRESOLVED')
                or not tags.intersection(appraisal.get('appraised_sign_tags',[]))):continue
        if ctx is not None and not _singing_path(actor,previous[1],pid,ctx,sign):continue
        for cue in received.values():
            if ctx is not None and not _singing_path(actor,current[1],pid,ctx,cue['id']):continue
            matching=sorted(tags.intersection(str(t).casefold() for t in cue.get('tags',[])))
            if not matching or cue['id']==sign or cue['id'] in previous[1].get('received_cue_refs',[]):continue
            objects=[None]
            for other,aff in prior_affects:
                shared=(other.get('shared_selected_operation_ref') is not None
                        and other.get('shared_selected_operation_ref')==exp.get('shared_selected_operation_ref')
                        and other.get('origin_event')==exp.get('origin_event'))
                if other['id']==exp['id'] or shared:
                    objects.append(aff['id'])
            # Higher-order historical organization is itself a possible object.
            # Prioritize the most recently constituted deep objects within the
            # existing finite offer budget, without imposing a depth ceiling.
            parents={a['id']:a for _,a in prior_affects if a['id'] in objects}
            deep=[a['id'] for _,a in reversed(prior_affects) if a['id'] in parents and a.get('depth',1)>1]
            legacy=sorted(set(x for x in objects if x is not None and x not in lineage_digests))+[None]
            targets=list(dict.fromkeys(([None]+deep[:4] if deep else [])+legacy))
            for target in targets:
                # An appraisal/object pair supplies at most one enduring
                # organization here. Another experienced appraisal can
                # develop another, without rewriting this one's ancestry.
                if any(a.get('basis',{}).get('appraisal_event_ref')==appraisal['event']
                       and a.get('basis',{}).get('object_affect_ref')==target
                       for a in exp.get('affective_organizations',[])):continue
                basis={'expectation_ref':exp['id'],'project_ref':pid,
                       'origin_event_ref':exp['origin_event'],
                       'appraisal_event_ref':appraisal['event'],
                       'appraisal_cue_ref':sign,'actor_appraisal':appraisal['appraisal'],
                       'current_event_ref':event_ref,'current_experience_ref':experience['ref'],
                       'current_cue_ref':cue['id'],'cue_terms':matching,
                       'location':experience['location'],'object_affect_ref':target}
                if ctx is not None:basis['singing_course_context']=copy(ctx)
                if ctx and ctx.get('kind')=='REMUNERATED_SINGING':
                    payments=_contribution_affect_course(actor,origin[1],previous[1],current[1],sign,cue['id'])
                    if payments is False:continue
                    if payments is not None:basis['personally_received_payment_course']=payments
                if target in parents and parents[target].get('depth',1)>1:
                    basis['object_affect_constitution_digest']=lineage_digests[target]
                offers.append(basis)
                if len(offers)>=12:return offers
    # Unused generic capacity returns to the typed family rather than
    # silently reducing its historical maximum when no other offer stands.
    for b in particular:
        offers.append(b)
        if len(offers)>=12:break
    return offers


def admit_activity_affect(actor, experience, event_ref, proposal):
    allowed={'kind','basis','affect_name','personal_sense','course_orientation'}
    if (set(proposal)!=allowed or proposal['basis'] not in
            (possible_self_expression_affects(actor,experience,event_ref)
             if isinstance(proposal.get('basis'),dict)
             and proposal['basis'].get('formation_source')=='OWN_PERFORMED_EXPRESSION'
             else possible_activity_affects(actor,experience,event_ref))):
        raise ValueError('ACTIVITY_AFFECT_UNQUALIFIED_HISTORY')
    for k,limit in (('affect_name',80),('personal_sense',400)):
        v=proposal[k]
        if type(v) is not str or not v.strip() or len(v)>limit:
            raise ValueError('ACTIVITY_AFFECT_INVALID_SEMANTIC_CONTENT')
    if proposal['course_orientation'] not in ('APPROACH','WITHHOLD','NO_DIRECT_TENDENCY'):
        raise ValueError('ACTIVITY_AFFECT_INVALID_COURSE_ORIENTATION')
    b=proposal['basis']
    exp=next(e for e in actor['expectations'] if e['id']==b['expectation_ref'])
    ident=stable_id('activity_affect',{'actor':actor['id'],'basis':b})
    depth=2 if b['object_affect_ref'] is not None else 1
    if 'object_affect_constitution_digest' in b:
        parent=_one([(e,a) for e in actor['expectations'] for a in e.get('affective_organizations',[])
                     if a.get('id')==b['object_affect_ref']])
        if (not parent or _affect_history_digest(actor,*parent)!=b['object_affect_constitution_digest']):
            raise ValueError('ACTIVITY_AFFECT_UNQUALIFIED_RECURSIVE_OBJECT')
        depth=parent[1]['depth']+1
    rec={'id':ident,'actor':actor['id'],'expectation_ref':exp['id'],
         'project_ref':b['project_ref'],'origin_event_ref':event_ref,
         'basis':copy(b),'affect_name':proposal['affect_name'],
         'personal_sense':proposal['personal_sense'],
         'course_orientation':proposal['course_orientation'],
         'depth':depth,
         'grade':GRADE,'fictional_semantic_construction_not_diagnosis':True,
         'not_conscious_reason_or_world_truth':True}
    exp.setdefault('affective_organizations',[]).append(rec)
    return {'kind':'ACQUIRE_ACTIVITY_AFFECT','affect_ref':ident,
            'expectation_ref':exp['id'],'grade':GRADE}


def annotate_activity_affects(constitution, access, options):
    """Recruit the actual directed, potentially opposed historical formations.

    Affective significance is scoped to the particular project course and
    currently accessible context. It grants no action, changes no eligibility
    and is never summed into a universal affect score. No disclosure follows.
    """
    tags={str(t).casefold() for cue in access.cues for t in cue.get('tags',[])}
    by_project={}
    for exp in constitution.expectations[-256:]:
        if exp.get('actor')!=constitution.actor or 'particular_address_context' in exp:continue
        for aff in exp.get('affective_organizations',[]):
            b=aff.get('basis',{})
            if (b.get('singing_course_context') is not None or aff.get('actor')!=constitution.actor or aff.get('expectation_ref')!=exp['id']
                    or aff.get('project_ref')!=exp.get('project_id')
                    or b.get('location')!=access.location):continue
            # Newly recursive relations are only operative while their exact
            # historical chain stands; legacy/specialized owners are unchanged.
            if (('object_affect_constitution_digest' in b or
                 (type(aff.get('depth')) is int and aff['depth']>2))
                    and not _affect_history(constitution,exp,aff)):continue
            if b.get('formation_source')=='OWN_ORDINARY_PROJECT_EXERCISE':
                from .activity import ordinary_project_actor_view, ordinary_vocal_project_site
                p=next((q for q in constitution.projects if q.get('id')==exp['project_id']),None)
                other=b.get('source_context_other_ref')
                if (not p or not ordinary_vocal_project_site(ordinary_project_actor_view(constitution),
                        p,access.location,access.world_clock)
                        or (other is not None and not any(c.get('kind')=='coactor_present'
                            and c.get('source_actor')==other for c in access.cues))):continue
            elif not tags.intersection(b.get('cue_terms',[])):continue
            by_project.setdefault(exp['project_id'],[]).append(aff)
    readset=set();currents=[]
    for opt in options:
        for alt in opt.get('practical_alternatives',[]):
            rows=by_project.get(alt.get('project_id'),[])
            if not rows or alt.get('binding_status')=='UNBOUND_PARTY_NOT_PRESENT':continue
            # An affect about one's own expressive practice concerns the
            # particular expressive course, not every means of its undertaking.
            rows=[a for a in rows if a['basis'].get('formation_source') not in (
                  'OWN_PERFORMED_EXPRESSION','OWN_ORDINARY_PROJECT_EXERCISE')
                  or a['basis'].get('expressive_operation')==opt['action']]
            if not rows:continue
            # Each relation is preserved, even if no action tendency follows.
            alt['course_affective_organizations']=[copy(a) for a in rows]
            orientations={a['course_orientation'] for a in rows}
            alt['affective_course_status']=('OPPOSED_AFFECTIVE_ORIENTATIONS'
                    if {'APPROACH','WITHHOLD'}<=orientations else 'DIFFERENTIATED_AFFECTIVE_SIGNIFICANCE')
            for a in rows:
                readset.add(a['id'])
                currents.append({'kind':'ACTIVITY_AFFECT_CURRENT','ref':a['id'],
                                 'project_ref':alt['project_id'],'option_ref':alt['option_id'],
                                 'operation':opt['action'],'orientation':a['course_orientation'],
                                 'object_affect_ref':a['basis']['object_affect_ref'],
                                 'not_public_self_knowledge':True})
    for opt in options:
        for alt in opt.get('practical_alternatives',[]):
            for a in annotate_singing_context(constitution,alt,access.location):
                readset.add(a['id']);currents.append({'kind':'ACTIVITY_AFFECT_CURRENT','ref':a['id'],'project_ref':alt['project_id'],'option_ref':alt['option_id'],'operation':opt['action'],'orientation':a['course_orientation'],'object_affect_ref':a['basis']['object_affect_ref'],'not_public_self_knowledge':True})
    return {'readset':sorted(readset),'currents':currents}


# A historically formed manner of vocal enactment is neither the affect
# itself nor a diagnostic sign. Reuse the actual course/affect owner and
# evidence paths rather than introduce a universal emotion-to-face table.
CADENCES={'HALTING':'Speech with brief pauses.',
          'QUICKENED':'Speech in quick succession.',
          'EVEN':'Speech with an even cadence.'}

def own_vocal_reception(actor,experience):
    if (experience.get('actor')!=actor['id']
            or experience.get('own_action')!='SPEAK'
            or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True):return None
    signs=[c for c in experience.get('perceived_cues',[])
           if c.get('kind')=='performed_speak' and c.get('source_actor')==actor['id']
           and c.get('modality')=='auditory' and type(c.get('id')) is str]
    if len(signs)!=1:return None
    cue=signs[0]
    sel=experience.get('own_practical_selection') or {}
    ids=[a['id'] for row in sel.get('selected_course_affects_analytic_only',[])
         for a in row.get('affects',[]) if type(a.get('id')) is str]
    return {'cue_ref':cue['id'],'location':experience.get('location'),
            'selected_affect_refs_analytic_only':sorted(set(ids)),
            'cadence_as_sensed':cue.get('vocal_cadence','NOT_DIFFERENTIATED'),
            'not_self_explanation':True}

def _expressive_basis(actor,aff,path):
    voice=path.get('own_vocal_reception') or {}
    if (path.get('own_action')!='SPEAK'
            or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or aff['project_ref'] not in path.get('selected_project_refs',[])
            or aff['id'] not in voice.get('selected_affect_refs_analytic_only',[])
            or voice.get('cue_ref') not in path.get('received_cue_refs',[])
            or voice.get('location')!=aff.get('basis',{}).get('location')):return None
    paths=actor.get('evidence_paths',[])
    origin=next((i for i,p in enumerate(paths)
                 if p.get('event')==aff.get('origin_event_ref')),None)
    if origin is None:return None
    current=next((i for i,p in enumerate(paths) if p.get('event')==path['event']),None)
    if current is None or current<=origin:return None
    prior=[p for p in paths[origin+1:current]
           if p.get('own_action')=='SPEAK'
           and p.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
           and aff['project_ref'] in p.get('selected_project_refs',[])
           and aff['id'] in (p.get('own_vocal_reception') or {}).get('selected_affect_refs_analytic_only',[])
           and (p.get('own_vocal_reception') or {}).get('location')==voice['location']
           and (p.get('own_vocal_reception') or {}).get('cue_ref') in p.get('received_cue_refs',[])
           and (p.get('own_vocal_reception') or {}).get('cue_ref')!=voice['cue_ref']]
    if not prior:return None
    earlier=prior[-1]
    return {'actor':actor['id'],'affect_ref':aff['id'],'project_ref':aff['project_ref'],
            'location':voice['location'],'earlier_event_ref':earlier['event'],
            'later_event_ref':path['event'],'later_experience_ref':path['experience_ref'],
            'earlier_cue_ref':earlier['own_vocal_reception']['cue_ref'],
            'later_cue_ref':voice['cue_ref'],'grade':GRADE}

def possible_expressive_practices(actor,experience,event_ref):
    if experience.get('actor')!=actor['id']:return []
    paths=[p for p in actor.get('evidence_paths',[])
           if p.get('event')==event_ref and p.get('experience_ref')==experience.get('ref')]
    if len(paths)!=1 or own_vocal_reception(actor,experience)!=paths[0].get('own_vocal_reception'):return []
    out=[]
    for exp in actor.get('expectations',[])[-128:]:
        for aff in exp.get('affective_organizations',[])[-16:]:
            if aff.get('actor')!=actor['id'] or aff.get('expectation_ref')!=exp.get('id') or aff.get('expressive_practice'):continue
            b=_expressive_basis(actor,aff,paths[0])
            if b:out.append({'basis':b,'allowed_cadences':list(CADENCES)})
            if len(out)>=8:return out
    return out

def admit_expressive_practice(actor,experience,event_ref,proposal):
    if (set(proposal)!={'kind','basis','cadence'}
            or proposal['cadence'] not in CADENCES
            or not any(x['basis']==proposal['basis'] for x in possible_expressive_practices(actor,experience,event_ref))):
        raise ValueError('EXPRESSIVE_PRACTICE_UNQUALIFIED_HISTORY')
    b=proposal['basis']
    aff=next(a for e in actor['expectations'] for a in e.get('affective_organizations',[])
             if a['id']==b['affect_ref'])
    ident=stable_id('expressive_practice',{'basis':b,'cadence':proposal['cadence']})
    aff['expressive_practice']={'id':ident,'basis':copy(b),'cadence':proposal['cadence'],
        'not_a_universal_emotion_display_or_conscious_intention':True,'grade':GRADE}
    return {'kind':proposal['kind'],'practice_ref':ident,'grade':GRADE}

def realized_vocal_cadence(actor,attempt,location):
    """Actual world writer reads acquired history, emits only physical manner.

    No private cause, project, affect name or receipt ID enters the public cue.
    A single unambiguous acquired manner can operate without a chosen display.
    Contradictory manners are unresolved, not averaged into a diagnosis.
    """
    if (attempt.action!='SPEAK' or attempt.actor!=actor['id']
            or actor['body'].get('language',0)<.35
            or actor['body'].get('rest',0)<.12):return None
    sel=attempt.practical_selection
    if sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or len(sel.get('selected_project_refs',[]))!=1:return None
    recruited={a['id'] for row in sel.get('selected_course_affects_analytic_only',[])
               if row.get('project_id') in sel['selected_project_refs']
               for a in row.get('affects',[]) if type(a.get('id')) is str}
    manners=set()
    for exp in actor.get('expectations',[])[-128:]:
        for aff in exp.get('affective_organizations',[])[-16:]:
            rec=aff.get('expressive_practice')
            if (aff.get('id') not in recruited or not rec or aff.get('actor')!=actor['id']
                    or aff.get('project_ref') not in sel['selected_project_refs']
                    or rec.get('basis',{}).get('location')!=location):continue
            path=next((p for p in actor.get('evidence_paths',[])
                       if p.get('event')==rec['basis'].get('later_event_ref')),None)
            if not path or _expressive_basis(actor,aff,path)!=rec['basis']:continue
            if rec.get('cadence') in CADENCES and rec.get('id')==stable_id('expressive_practice',{'basis':rec['basis'],'cadence':rec['cadence']}):
                manners.add(rec['cadence'])
    return next(iter(manners)) if len(manners)==1 else None


def possible_self_expression_affects(actor, experience, event_ref):
    """A person's actual received expression can become a new affective object.

    The earlier acquired affect and expressive practice are distinct from
    actual later bodily performance and its personal reception. A semantic
    proposal can form a higher-order orientation, including indifference or
    opposed significance, without claiming conscious causal understanding.
    This bounded first draft preserves parent affect, expressive practice,
    and project; it does not compel insight, shame, pride, or repression.
    """
    aid=actor.get('id')
    voice=own_vocal_reception(actor,experience)
    if not voice or voice['cadence_as_sensed'] not in CADENCES:return []
    paths=actor.get('evidence_paths',[])
    current=[(i,p) for i,p in enumerate(paths)
             if p.get('event')==event_ref and p.get('experience_ref')==experience.get('ref')]
    if len(current)!=1:return []
    i,path=current[0]
    if (path.get('own_vocal_reception')!=voice
            or path.get('own_action')!='SPEAK'
            or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or len(path.get('selected_project_refs',[]))!=1
            or voice['cue_ref'] not in path.get('received_cue_refs',[])):
        return []
    pid=path['selected_project_refs'][0]
    if not any(p.get('id')==pid and p.get('status','active')=='active'
               for p in actor.get('projects',[])):return []
    # If distinct recruited practices could explain the same audible sign,
    # do not attribute it to a particular parent organization here.
    qualified=[]
    for exp in actor.get('expectations',[])[-128:]:
        if exp.get('actor')!=aid or exp.get('project_id')!=pid:continue
        for aff in exp.get('affective_organizations',[])[-16:]:
            rec=aff.get('expressive_practice')
            if (not rec or aff.get('depth')!=1 or aff.get('actor')!=aid
                    or aff.get('expectation_ref')!=exp['id']
                    or aff.get('project_ref')!=pid
                    or aff.get('id') not in voice['selected_affect_refs_analytic_only']
                    or rec.get('cadence')!=voice['cadence_as_sensed']
                    or aff.get('basis',{}).get('location')!=voice['location']
                    or rec.get('basis',{}).get('location')!=voice['location']):
                continue
            prior=[p for p in paths[:i] if p.get('event')==rec['basis'].get('later_event_ref')]
            if (len(prior)!=1 or _expressive_basis(actor,aff,prior[0])!=rec['basis']
                    or rec.get('id')!=stable_id('expressive_practice',
                         {'basis':rec['basis'],'cadence':rec['cadence']})
                    or voice['cue_ref'] in (rec['basis'].get('earlier_cue_ref'),
                                             rec['basis'].get('later_cue_ref'))):
                continue
            qualified.append((exp,aff,rec))
    if len(qualified)!=1:return []
    exp,aff,rec=qualified[0]
    if any(a.get('basis',{}).get('source_expressive_practice_ref')==rec['id']
           for e in actor.get('expectations',[]) for a in e.get('affective_organizations',[])):
        return []
    return [{'formation_source':'OWN_PERFORMED_EXPRESSION',
             'expectation_ref':exp['id'],'project_ref':pid,
             'origin_event_ref':exp['origin_event'],
             'parent_affect_event_ref':aff['origin_event_ref'],
             'object_affect_ref':aff['id'],
             'source_expressive_practice_ref':rec['id'],
             'practice_acquisition_event_ref':rec['basis']['later_event_ref'],
             'current_event_ref':event_ref,'current_experience_ref':experience['ref'],
             'current_cue_ref':voice['cue_ref'],
             'cadence_as_sensed':voice['cadence_as_sensed'],
             'location':voice['location'],
             'cue_terms':copy(aff['basis']['cue_terms']),
             'expressive_operation':'SPEAK',
             'not_conscious_self_explanation_or_observer_interpretation':True}]


# H25: a historically exercised affect can become an ingredient of a different
# undertaking. This bounded reader covers the ordinary appraised activity
# family (including shared origins), not every expressive/embodied affect.
def _history(owner, key):
    return owner.get(key, []) if isinstance(owner, dict) else getattr(owner,key,[])


def _one(rows):
    return rows[0] if len(rows)==1 else None


def _affect_constitution_digest(aff):
    # An acquired expressive practice may be attached later; it is not a
    # rewriting of the original affective constitution.
    return digest({k:aff.get(k) for k in ('id','actor','expectation_ref','project_ref',
                   'origin_event_ref','basis','affect_name','personal_sense','course_orientation','depth')})


def _affect_history_step(owner, expectation, aff):
    """Qualify the original appraisal and received sign, not current assent.

    Later appraisal, project dormancy or absence of the old situation does
    not erase a genuinely lived source. This is not proof of its truth.
    """
    aid=owner.get('id') if isinstance(owner,dict) else owner.actor
    b=aff.get('basis',{}); ident=aff.get('id')
    if 'particular_address_context' in expectation or 'particular_address_context' in b:return False
    if (not ident or type(aff.get('depth')) is not int or aff['depth']<1 or b.get('formation_source') is not None
            or aff.get('actor')!=aid or expectation.get('actor')!=aid
            or aff.get('expectation_ref')!=expectation.get('id')
            or b.get('expectation_ref')!=expectation.get('id')
            or aff.get('project_ref')!=expectation.get('project_id')
            or b.get('project_ref')!=expectation.get('project_id')
            or b.get('origin_event_ref')!=expectation.get('origin_event')
            or b.get('current_event_ref')!=aff.get('origin_event_ref')
            or ident!=stable_id('activity_affect',{'actor':aid,'basis':b})):
        return False
    paths=_history(owner,'evidence_paths')
    def path(event):
        return _one([(i,p) for i,p in enumerate(paths) if p.get('event')==event])
    origin=path(expectation.get('origin_event')); prior=path(b.get('appraisal_event_ref')); current=path(b.get('current_event_ref'))
    appraisal=_one([a for a in expectation.get('appraisal_history',[])
                    if a.get('event')==b.get('appraisal_event_ref') and a.get('perceived_cue_ref')==b.get('appraisal_cue_ref')])
    if (not origin or not prior or not current or not appraisal or not origin[0]<prior[0]<current[0]
            or origin[1].get('experience_ref')!=expectation.get('origin_experience_ref')
            or origin[1].get('purpose_status') not in ('ACTOR_POLICY_SELECTED_PROJECT_COURSE','ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES')
            or expectation.get('project_id') not in origin[1].get('selected_project_refs',[])
            or (expectation.get('shared_selected_operation_ref') or expectation.get('practical_option_id'))!=origin[1].get('practical_option_ref')
            or prior[1].get('experience_ref')!=appraisal.get('experience_ref')
            or b.get('actor_appraisal')!=appraisal.get('appraisal')
            or appraisal.get('appraisal') not in ('ACTOR_INTERPRETS_SUPPORTED','ACTOR_INTERPRETS_DISAPPOINTED','MEANING_UNRESOLVED')
            or not set(b.get('cue_terms',[]))
            or not set(b['cue_terms'])<=set(t.casefold() for t in expectation.get('anticipated_difference',{}).get('sign_tags',[]))
            or not set(t.casefold() for t in expectation.get('anticipated_difference',{}).get('sign_tags',[])) & set(appraisal.get('appraised_sign_tags',[]))
            or b.get('appraisal_cue_ref') not in prior[1].get('received_cue_refs',[])
            or b.get('appraisal_cue_ref') not in appraisal.get('actual_received_sign_refs',[])
            or current[1].get('experience_ref')!=b.get('current_experience_ref')
            or b.get('current_cue_ref') not in current[1].get('received_cue_refs',[])
            or b.get('current_cue_ref') in prior[1].get('received_cue_refs',[])):
        return False
    if expectation.get('shared_selected_operation_ref') is not None and (
            expectation['shared_selected_operation_ref']!=origin[1].get('practical_option_ref')
            or expectation.get('shared_selected_project_refs')!=origin[1].get('selected_project_refs')):return False
    ctx=expectation.get('singing_course_context')
    if b.get('singing_course_context')!=ctx:return False
    if ctx is not None and (not _singing_path(owner,origin[1],expectation['project_id'],ctx) or not _singing_path(owner,prior[1],expectation['project_id'],ctx,b['appraisal_cue_ref']) or not _singing_path(owner,current[1],expectation['project_id'],ctx,b['current_cue_ref'])):return False
    if ctx and ctx.get('kind')=='REMUNERATED_SINGING':
        payments=_contribution_affect_course(owner,origin[1],prior[1],current[1],b['appraisal_cue_ref'],b['current_cue_ref'])
        if payments is False or b.get('personally_received_payment_course')!=payments:return False
    elif 'personally_received_payment_course' in b:return False
    target=b.get('object_affect_ref')
    if target is None:return aff.get('depth')==1 and 'object_affect_constitution_digest' not in b
    pair=_one([(e,a) for e in _history(owner,'expectations') for a in e.get('affective_organizations',[])
               if a.get('id')==target])
    if (not pair or type(pair[1].get('depth')) is not int
            or aff['depth']!=pair[1]['depth']+1):return False
    if aff['depth']>2:
        if not isinstance(b.get('object_affect_constitution_digest'),str):return False
    elif 'object_affect_constitution_digest' in b:return False
    other,parent=pair;parent_path=path(parent.get('origin_event_ref'))
    shared=(expectation.get('shared_selected_operation_ref') is not None
            and expectation['shared_selected_operation_ref']==other.get('shared_selected_operation_ref')
            and expectation.get('origin_event')==other.get('origin_event'))
    return (other,parent) if parent_path and parent_path[0]<current[0] and (other['id']==expectation['id'] or shared) else False


@_course_read(memo=True)
def _affect_history_digest(owner, expectation, aff):
    # Verify an arbitrarily deep finite chronological chain iteratively, then
    # bind the exact immutable constitution of every ancestor from root to tip.
    # Missing ancestry withholds this source claim, not the existence of affect.
    seen=set();chain=[]
    while True:
        ident=aff.get('id')
        if ident in seen:return None
        seen.add(ident);chain.append(aff)
        step=_affect_history_step(owner,expectation,aff)
        if step is False:return None
        if step is True:break
        expectation,aff=step
    lineage=None
    for node in reversed(chain):
        if node['depth']>2 and node['basis'].get('object_affect_constitution_digest')!=lineage:return None
        lineage=digest({'ancestor_lineage':lineage,'constitution':_affect_constitution_digest(node)})
    return lineage


def _affect_history(owner, expectation, aff):
    return _affect_history_digest(owner,expectation,aff) is not None


def _joint_care_affect_selection(selection):
    """Reuse native exact addressed selection, not merely available projects."""
    ids=selection.get('selected_project_refs');actor=selection.get('actor')
    clock=selection.get('as_of_clock');request=selection.get('world_request') or {}
    recipient=request.get('addressed_party_ref');courses=selection.get('selected_addressed_courses')
    if (selection.get('project_id') is not None or type(ids) is not list or not 2<=len(ids)<=8
            or any(type(x) is not str or not x for x in ids) or len(set(ids))!=len(ids)
            or type(actor) is not str or type(clock) is not int or type(recipient) is not str or not recipient
            or recipient==actor or request!={'operation':'CARE','addressed_party_ref':recipient,'material_object_ref':None}
            or selection.get('option_id')!=stable_id('joint_practical_option',{'actor':actor,'clock':clock,'action':'CARE','projects':sorted(ids)})
            or type(courses) is not list or len(courses)!=len(ids)
            or any(type(c) is not dict or set(c)!={'project_id','option_id','addressed_party_ref'}
                   or type(c['option_id']) is not str or not c['option_id'] or c['addressed_party_ref']!=recipient for c in courses)
            or [c['project_id'] for c in courses]!=ids or len({c['option_id'] for c in courses})!=len(ids)):
        return None
    return {'selected_project_refs':copy(ids),'joint_option_ref':selection['option_id'],
            'selected_addressed_courses':copy(courses),'recipient_ref':recipient,'at_choice_clock':clock}


def freeze_exercised_affect_candidates(selection):
    """Only explicitly selected alternatives, not all offered courses.

    Keep H25 singular semantics; add only actual same-recipient CARE whose
    native selection already binds each individual course and the joint act.
    """
    if (selection.get('status')=='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            and not selection.get('possible_end_trial') and selection.get('project_id') is None):
        joint=_joint_care_affect_selection(selection)
        if not joint:return []
        result=[]
        for course in joint['selected_addressed_courses']:
            rows=[r for r in selection.get('selected_course_affects_analytic_only',[])
                  if r.get('project_id')==course['project_id'] and r.get('option_id')==course['option_id']]
            if len(rows)>1:return []
            if not rows:continue
            for a in rows[0]['affects']:
                if (type(a.get('depth')) is int and a['depth']>=2
                        and a.get('basis',{}).get('formation_source') is None
                        and a.get('basis',{}).get('singing_course_context') is None
                        and a.get('actor')==selection['actor'] and a.get('project_ref')==course['project_id']):
                    result.append({'affect_ref':a['id'],'affect_digest':digest(a),'project_ref':course['project_id'],
                                   'option_ref':course['option_id'],**copy(joint)})
        return result
    if (selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or selection.get('possible_end_trial') or not selection.get('option_id')
            or not isinstance(selection.get('project_id'),str)):return []
    rows=[r for r in selection.get('selected_course_affects_analytic_only',[])
          if r.get('option_id')==selection['option_id'] and r.get('project_id')==selection.get('project_id')]
    if len(rows)!=1:return []
    frozen=[{'affect_ref':a['id'],'affect_digest':digest(a),'project_ref':rows[0]['project_id'],
             'option_ref':rows[0]['option_id']} for a in rows[0]['affects']
            if type(a.get('depth')) is int and a['depth']>=2 and a.get('basis',{}).get('formation_source') is None]
    # The bounded HB182 branch: an already revised first-order singing
    # valuation may be exercised in an exact, independently settled solo
    # course. Neither an unrevised first-order affect nor a merely offered
    # alternative is such an ingredient. The reader reconstructs the exact
    # historical projection rather than substituting today's orientation.
    ctx=selection.get('singing_course_context');pid=selection['project_id'];clock=selection.get('as_of_clock')
    if (not isinstance(ctx,dict) or ctx.get('kind') not in ('REMUNERATED_SINGING','UNPAID_SINGING')
            or selection.get('selected_project_refs')!=[pid] or type(clock) is not int
            or selection.get('world_request')!={'operation':'SING','addressed_party_ref':None,'material_object_ref':None}):return frozen
    for a in rows[0]['affects']:
        if (type(a.get('depth')) is int and a['depth']==1 and a.get('actor')==selection.get('actor')
                and a.get('project_ref')==pid and a.get('basis',{}).get('formation_source') is None
                and a.get('basis',{}).get('singing_course_context')==ctx
                and isinstance(a.get('course_reconstitution_ref'),str)
                and a.get('not_rewriting_historical_affect') is True):
            frozen.append({'affect_ref':a['id'],'affect_digest':digest(a),'project_ref':pid,'option_ref':selection['option_id'],
                'course_revision_ref':a['course_reconstitution_ref'],'singing_course_context':copy(ctx),'at_choice_clock':clock})
    return frozen


@_course_read(memo=True)
def _exercised_course_revision(owner,exp,aff,ep,path,frozen):
    ctx=frozen.get('singing_course_context');clock=ep.get('clock');pid=frozen.get('project_ref')
    if (not isinstance(ctx,dict) or aff.get('depth')!=1 or ctx!=aff.get('basis',{}).get('singing_course_context')
            or aff.get('basis',{}).get('formation_source') is not None
            or ep.get('actor_felt_attempt')!='SING' or ep.get('selected_material_object_ref') is not None
            or ep.get('selected_addressed_party_ref') is not None or ep.get('selected_project_refs')!=[pid]
            or type(clock) is not int or frozen.get('at_choice_clock')!=clock-1
            or not _singing_path(owner,path,pid,ctx)):return None
    prefix=_course_revision_prefix(owner,exp,aff,before_clock=clock)
    if not prefix:return None
    rev=prefix[-1]
    if (rev['id']!=frozen.get('course_revision_ref')
            or digest(_project_course_revision(aff,rev))!=frozen.get('affect_digest')):return None
    kind='own_contribution_payment' if ctx['kind']=='REMUNERATED_SINGING' else 'performed_sing'
    sign=_one([q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('kind')==kind
              and q.get('source_actor')==aff.get('actor') and q.get('ref') in path.get('received_cue_refs',[])
              and q.get('ref') in ep.get('received_sign_refs',[])])
    if not sign:return None
    return {'revision_ref':rev['id'],'revision_prefix_digest':digest(prefix),'singing_course_context':copy(ctx),
            'received_course_sign_ref':sign['ref'],'as_of_exercise_clock':clock,
            'not_current_orientation_or_payment_amount':True}



def _joint_care_affect_receipts(owner,view,ep,path):
    """Conserve all selected courses of ONE settled, personally received act."""
    aid=view['id'];ev=ep['event_ref'];ex=ep['experience_ref'];clock=ep['clock']
    ids=ep.get('selected_project_refs',[]);recipient=ep.get('selected_addressed_party_ref')
    if (ep.get('actor_felt_attempt')!='CARE' or type(ids) is not list or not 2<=len(ids)<=8
            or any(type(x) is not str or not x for x in ids) or len(set(ids))!=len(ids)
            or type(recipient) is not str or not recipient or recipient==aid
            or ep.get('selected_material_object_ref') is not None
            or path.get('own_action')!='CARE' or path.get('provisional_end_trial_ref_analytic_only') is not None
            or path.get('practical_option_ref')!=stable_id('joint_practical_option',{'actor':aid,'clock':clock-1,'action':'CARE','projects':sorted(ids)})):
        return None
    part=_one([q for q in view['participation_history'] if q.get('actor')==aid and q.get('event_ref')==ev
               and q.get('experience_ref')==ex and q.get('own_attempted_operation')=='CARE'])
    signs=[q['cue_ref'] for q in ep.get('personally_perceived_sign_sources',[]) if q.get('kind')=='performed_care'
           and q.get('source_actor')==aid and q.get('cue_ref') in ep.get('received_sign_refs',[])
           and q.get('cue_ref') in path.get('received_cue_refs',[])]
    if (not part or part.get('own_status')!='PERFORMED' or part.get('own_selected_addressed_party_ref')!=recipient
            or part.get('experienced_clock')!=clock or len(signs)!=1 or signs[0] not in part.get('received_cue_refs',[])
            or part.get('id')!=stable_id('participation',{'actor':aid,'event':ev,'experience':ex,'operation':'CARE'})):
        return None
    receipts={}
    for pid in ids:
        p=_one([p for p in _history(owner,'projects') if p.get('id')==pid])
        if not p:return None
        own=_one([q for q in p.get('operational_history',[]) if q.get('event')==ev and q.get('operation')=='CARE'
                  and q.get('project')==pid and q.get('performed_status')=='PERFORMED'
                  and q.get('selected_at_actor_attempt') is True and q.get('intent_attribution')=='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'])
        lived=_one([q for q in p.get('lived_attempt_history',[]) if q.get('event')==ev and q.get('project')==pid
                    and q.get('attempted_operation')=='CARE' and q.get('felt')=='SOMATIC_ATTEMPT_ONLY'])
        if (not own or not lived or signs[0] not in lived.get('accessible_cue_refs',[])
                or own.get('object_transformation',{}).get('participant_settlement')!={'actor':aid,'operation':'CARE',
                    'recipient':recipient,'status':'PERFORMED','world_audit_not_actor_knowledge':True}):return None
        receipts[pid]=(own,lived)
    return receipts,part


@_course_read(memo=True)
def exercised_affect_source_rows(owner, location, before_clock, episode_refs=None):
    from .historical_symbolic_means import performed_episode
    aid=owner.get('id') if isinstance(owner,dict) else owner.actor
    paths=_history(owner,'evidence_paths');rows=[]
    if type(before_clock) is not int or type(location) is not str:return []
    bearing={p.get('event') for p in paths if p.get('selected_exercised_affect_candidates_analytic_only')}
    if not bearing:return []
    # Only examine episodes with compact settled selection receipts. An old
    # source is not discarded merely because newer activities occurred.
    by_event={}
    for p in paths:
        ev=p.get('event')
        if ev in bearing:by_event[ev]=None if ev in by_event else p
    view={'id':aid,'evidence_paths':paths,'participation_history':_history(owner,'participation_history')}
    for ep in _history(owner,'lived_genesis_episodes'):
        if (ep.get('event_ref') not in bearing or ep.get('actor')!=aid or ep.get('location')!=location or type(ep.get('clock')) is not int
                or ep['clock']>=before_clock or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or ep.get('selected_possible_end_trial_ref') or not ep.get('selected_project_refs')
                or (episode_refs is not None and ep.get('id') not in episode_refs)):continue
        ev=ep['event_ref'];ex=ep['experience_ref'];ids=ep['selected_project_refs'];op=ep.get('actor_felt_attempt')
        path=by_event.get(ev)
        purpose=path.get('purpose_status') if path else None
        plural=purpose=='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'
        if (not path or path.get('experience_ref')!=ex
                or (not plural and (purpose!='ACTOR_POLICY_SELECTED_PROJECT_COURSE' or len(ids)!=1))
                or path.get('selected_project_refs')!=ids or path.get('practical_option_ref')!=ep.get('selected_practical_option_ref')
                or not path.get('selected_exercised_affect_candidates_analytic_only') or not performed_episode(view,ep)):
            continue
        if ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex}):continue
        joint=_joint_care_affect_receipts(owner,view,ep,path) if plural else None
        if plural and not joint:continue
        for w in path['selected_exercised_affect_candidates_analytic_only']:
            pid=w.get('project_ref') if plural else ids[0]
            if plural:
                receipts,part=joint
                roster=w.get('selected_addressed_courses')
                if (pid not in receipts or w.get('selected_project_refs')!=ids
                        or w.get('joint_option_ref')!=path['practical_option_ref']
                        or w.get('at_choice_clock')!=ep['clock']-1 or w.get('recipient_ref')!=ep.get('selected_addressed_party_ref')
                        or _joint_care_affect_selection({'actor':aid,'as_of_clock':ep['clock']-1,
                            'project_id':None,'selected_project_refs':ids,'option_id':path['practical_option_ref'],
                            'world_request':{'operation':'CARE','addressed_party_ref':w['recipient_ref'],'material_object_ref':None},
                            'selected_addressed_courses':roster}) is None
                        or _one([q for q in roster if q['project_id']==pid and q['option_id']==w.get('option_ref')]) is None):continue
                own=receipts[pid][0]
            else:
                project=_one([p for p in _history(owner,'projects') if p.get('id')==pid])
                if not project:continue
                own=_one([h for h in project.get('operational_history',[]) if h.get('event')==ev and h.get('operation')==op
                          and h.get('project')==pid and h.get('performed_status')=='PERFORMED'
                          and h.get('selected_at_actor_attempt') is True and h.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'])
                if not own:continue
            pair=_one([(e,a) for e in _history(owner,'expectations') for a in e.get('affective_organizations',[])
                       if a.get('id')==w.get('affect_ref')])
            if (not pair or w.get('project_ref')!=pid or (not plural and w.get('option_ref')!=path.get('practical_option_ref'))
                    or (plural and pair[1].get('basis',{}).get('singing_course_context') is not None)
                    or pair[1].get('project_ref')!=pid or type(pair[1].get('depth')) is not int
                    or pair[1]['basis'].get('location')!=location or not _affect_history(owner,*pair)):
                continue
            revised=None
            if 'course_revision_ref' in w:
                if plural:continue
                revised=_exercised_course_revision(owner,*pair,ep,path,w)
                if revised is None:continue
            elif pair[1]['depth']<2 or digest(pair[1])!=w.get('affect_digest'):continue
            origin=_one([i for i,p in enumerate(paths) if p.get('event')==pair[1]['origin_event_ref']])
            index=next(i for i,p in enumerate(paths) if p is path)
            if origin is None or origin>=index:continue
            received=sorted(set(ep.get('received_sign_refs',[])) & set(path.get('received_cue_refs',[])))
            if not received:continue
            b={'actor':aid,'affect_ref':pair[1]['id'],'affect_digest':w['affect_digest'],'project_ref':pid,
               'episode_ref':ep['id'],'event_ref':ev,'experience_ref':ex,'operation':op,'location':location,
               'as_of_clock':before_clock,'episode_digest':digest(ep),'selection_digest':digest(w),
               'operational_receipt_digest':digest(own),'received_sign_refs':received,
               **({'exercised_course_revision_receipt':revised} if revised is not None else {}),
               **({'joint_care_receipt':{'selected_project_refs':copy(ids),'joint_option_ref':w['joint_option_ref'],
                    'selected_addressed_courses':copy(roster),'recipient_ref':w['recipient_ref'],
                    'participation_digest':digest(part),'all_selected_course_receipts':[{
                        'project_ref':p,'operational_digest':digest(receipts[p][0]),'lived_digest':digest(receipts[p][1])} for p in ids]}} if plural else {}),
               'not_causal_choice_or_new_means_grant':True,'grade':GRADE}
            rows.append((ep['clock'],{'id':stable_id('exercised_activity_affect_source',b),**b}))
    return [r for _,r in sorted(rows,key=lambda v:(v[0],v[1]['id']),reverse=True)]


def _affect_receiving_episode(owner,event,experience_ref):
    from .historical_symbolic_means import performed_episode
    aid=owner.get('id') if isinstance(owner,dict) else owner.actor
    paths=_history(owner,'evidence_paths')
    ep=_one([e for e in _history(owner,'lived_genesis_episodes')
             if e.get('actor')==aid and e.get('event_ref')==event and e.get('experience_ref')==experience_ref])
    if (not ep or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':experience_ref})
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or ep.get('selected_possible_end_trial_ref') or not ep.get('selected_practical_option_ref')
            or not performed_episode({'id':aid,'evidence_paths':paths,'participation_history':_history(owner,'participation_history')},ep)):
        return None
    return ep


def portable_exercised_symbolic_affect_sources(owner,ep):
    """A revised symbolic valuation actually exercised elsewhere can be an
    ingredient of a distinct personally enacted restorative activity.

    Reuse the affect source reader, immutable revision prefix and existing
    receiving episode. No transfer of the source operation's practical power.
    """
    operation=ep.get('actor_felt_attempt')
    if operation not in ('REST','FEED'):return []
    aid=owner.get('id') if isinstance(owner,dict) else owner.actor
    current=_lived_receipt(owner,ep['event_ref'],ep['experience_ref'])
    if not current:return []
    p,_=current
    sign=_one([q for q in p.get('lived_affect_signs_analytic_only',[])
        if q.get('kind')=='performed_'+operation.lower() and q.get('source_actor')==aid
        and q.get('ref') in p.get('received_cue_refs',[])
        and q.get('ref') in ep.get('received_sign_refs',[])])
    if not sign:return []
    target=ep.get('selected_addressed_party_ref');feed=None
    if operation=='FEED':
        feed=_one([q for q in _history(owner,'performed_feeding_events')
            if q.get('event_ref')==ep['event_ref'] and q.get('giver')==aid and q.get('recipient')==target
            and q.get('clock')==ep['clock'] and q.get('site')==ep['location']
            and q.get('received_action_sign_ref')==sign['ref']
            and q.get('original_action_was_actor_selected') is True
            and q.get('actual_action_selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            and q.get('own_somatic_enactment_qualified') is True
            and q.get('id')==stable_id('experienced_material_feeding',{'actor':aid,'event':ep['event_ref'],'receipt':q.get('world_feeding_ref')})])
        if (not feed or not isinstance(target,str) or target==aid
                or not any(q.get('source_actor')==target and q.get('kind')=='coactor_present'
                           for q in p.get('lived_affect_signs_analytic_only',[]))):return []
    elif target is not None:return []
    out=[]
    locations=sorted({f['basis']['location'] for x in _history(owner,'expectations')
        for f in x.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')
        and type(f['basis'].get('location')) is str and f['basis']['location']!=ep['location']})
    for site in locations:
        for row in exercised_affect_source_rows(owner,site,ep['clock']):
            receipt=row.get('exercised_course_revision_receipt')
            if not receipt:continue
            pair=_one([(x,f) for x in _history(owner,'expectations') for f in x.get('affective_organizations',[])
                       if f['id']==row['affect_ref']])
            if not pair:continue
            prefix=_course_revision_prefix(owner,*pair,before_clock=receipt['as_of_exercise_clock'])
            if not prefix or prefix[-1]['id']!=receipt['revision_ref']:continue
            rev=prefix[-1];b=rev['basis']
            if not b.get('personally_received_course_articulation'):continue
            value={**{k:copy(v) for k,v in row.items() if k!='id'},
                'cross_setting_exercised_symbolic_affect':{
                    'source_id':row['id'],'origin_articulation':b['personally_received_course_articulation'],
                    **_origin_exposure(b),'revision_ref':rev['id'],
                    'receiving_location':ep['location'],'receiving_operation':operation,
                    **({'receiving_counterpart':target,'actual_feeding_receipt_ref':feed['id'],
                        'actual_feeding_receipt_digest':digest(feed)} if feed else {}),
                    'receiving_episode_ref':ep['id'],'receiving_event_ref':ep['event_ref'],
                    'receiving_sign_ref':sign['ref'],'receiving_path_digest':digest(p),
                    'not_transferred_skill_or_current_belief':True}}
            out.append({'id':stable_id('portable_exercised_symbolic_affect_source',value),**value})
            if len(out)>=8:return out
    return out


def possible_exercised_affect_sources(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or not experience.get('participated') or (experience.get('own_practical_selection') or {}).get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or (experience.get('own_practical_selection') or {}).get('possible_end_trial')):return []
    rows=exercised_affect_source_rows(actor,experience['location'],experience['clock'])
    ep=_affect_receiving_episode(actor,event_ref,experience['ref'])
    if not ep:return []
    rows=rows+portable_exercised_symbolic_affect_sources(actor,ep)
    if not rows:return []
    # A distinct actual activity is the receiving occasion; no self-confirming
    # re-description of the same performed operation as a new purpose.
    result=[];seen=set()
    for r in rows:
        if r['operation']==experience.get('own_action') or r['affect_ref'] in seen:continue
        seen.add(r['affect_ref']);result.append(r)
        if len(result)==8:break
    return result


def exercised_affect_uses_standing(owner, formation):
    claim=formation.get('exercised_affect_source_ref');use=formation.get('exercised_affect_use')
    if claim is None and use is None:return True
    if (not isinstance(claim,str) or not isinstance(use,dict) or claim!=use.get('id')
            or use.get('episode_ref') not in {e['ref'] for e in formation.get('prior_episodes',[])}):return False
    ep=_affect_receiving_episode(owner,formation.get('event'),formation.get('experience_ref'))
    portable=use.get('cross_setting_exercised_symbolic_affect')
    if (not ep or (ep.get('location')!=use.get('location') and portable is None) or ep.get('clock')!=use.get('as_of_clock')
            or ep.get('actor_felt_attempt')==use.get('operation') or not formation.get('received_signs')
            or not {r.get('ref') for r in formation['received_signs']}<=set(ep.get('received_sign_refs',[]))):return False
    if portable is not None:
        return (formation.get('qualified_operations')==[portable.get('receiving_operation')]
                and portable.get('receiving_sign_ref') in {q.get('ref') for q in formation['received_signs']}
                and use in portable_exercised_symbolic_affect_sources(owner,ep))
    return use in exercised_affect_source_rows(owner,use.get('location'),use.get('as_of_clock'),[use.get('episode_ref')])


# A-G20: typed affective organization of ordinary lived and private life.
# Form-backed affect is the project-independent branch of the existing affect
# owner. The old expectation-backed branch remains intact; both retain
# their own historical receipts. This is provisional fictional construction.
def _lived_owner(owner):
    return owner if isinstance(owner,dict) else {**vars(owner),'id':owner.actor}


@_course_read(memo=True)
def _lived_receipt(owner,event,experience):
    a=_lived_owner(owner)
    p=_one([q for q in a.get('evidence_paths',[]) if q.get('event')==event and q.get('experience_ref')==experience])
    e=_one([q for q in a.get('lived_genesis_episodes',[]) if q.get('event_ref')==event and q.get('experience_ref')==experience and q.get('actor')==a['id']])
    if not p or not e or type(e.get('clock')) is not int or e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':a['id'],'event':event,'experience':experience}):return None
    return p,e


def _lived_affect_object(owner,form):
    return {'form_ref':form['id'],'affect_constitution_digest':digest(form['lived_affect']),
            'origin_event_ref':form['origin'][0],'depth':form['lived_affect']['depth']}


def _comparison_record(owner,ref):
    a=_lived_owner(owner)
    from .reflective_regulation import private_comparison_standing
    r=_one([q for m in a.get('memories',[]) for q in m.get('private_rehearsals',[]) if q.get('id')==ref])
    return r if r and private_comparison_standing(a,a['id'],r) else None


def _nondeclarative_record(owner,ref):
    a=_lived_owner(owner)
    from .reflective_regulation import nondeclarative_representation_standing
    r=_one([q for t in a.get('traces',[]) for q in t.get('private_representations',[]) if q.get('id')==ref])
    return r if r and nondeclarative_representation_standing(a,r) else None


def _material_comparison_terms(a,e,option):
    """Exact historical sign terms; caller already qualified the comparison."""
    obj=option.get('material_investment_object')
    if not isinstance(obj,dict):return None
    origins=[k for k in ('origin_inspection','origin_own_material_play','origin_received_material_play') if k in obj]
    if len(origins)!=1:return None
    origin=obj[origins[0]]
    if (not isinstance(origin,dict) or type(origin.get('clock')) is not int
            or origin['clock']>=e['clock']
            or origin.get('event_ref')!=option.get('memory_event_ref')
            or origin.get('experience_ref')!=option.get('memory_experience_ref')):return None
    if origins[0]=='origin_received_material_play':
        from .reflective_regulation import received_play_reflection_sign
        sign_record=received_play_reflection_sign(a,a['id'],option,origin)
        if not sign_record:return None
        signs=[sign_record]
    else:
        if 'received_event_memory' in option:return None
        if origins[0]=='origin_own_material_play':
            from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
            op=origin.get('operation')
            if not isinstance(op,str) or op not in MATERIAL_PLAY_ACTIVITIES:return None
            kind_of_origin='performed_'+op.lower()
        else:kind_of_origin='performed_inspect'
        old=_lived_receipt(a,origin['event_ref'],origin['experience_ref'])
        if not old:return None
        signs=[s for s in old[0].get('lived_affect_signs_analytic_only',[])
               if s.get('ref')==origin['sign_ref'] and s.get('kind')==kind_of_origin and s.get('source_actor')==a['id']]
        if len(signs)!=1:return None
    return {t.lower() for t in signs[0].get('tags',[]) if isinstance(t,str) and t}


def _material_comparison_affect_basis(a,e,r,opts,b):
    """The pair itself may be valued, without revising either investment."""
    if len(opts)!=2:return None
    selected=[q for q in opts if 'material_investment_object' in q]
    if not selected:return None
    material=[q['material_investment_object'] for q in selected]
    if any(not isinstance(o,dict) for o in material):return None
    terms=[_material_comparison_terms(a,e,q) for q in selected]
    if not all(terms):return None
    if len(material)==1:
        b.update(comparison_digest=digest(r),relation_object=None,private_affect_object=None,
                 material_investment_object=copy(material[0]),cue_terms=sorted(terms[0])[:16],
                 not_automatic_material_revision_or_end=True)
        return b
    # Two separately constituted concerns about the same particular thing.
    # No inference that their orientations agree, disagree or are resolved.
    ids=[o.get('investment_ref') for o in material]
    obj=material[0].get('material_object_ref')
    if (any(not isinstance(ref,str) or not ref for ref in ids) or len(set(ids))!=2
            or not isinstance(obj,str) or not obj
            or selected[0].get('memory_event_ref')==selected[1].get('memory_event_ref')):return None
    if material[1].get('material_object_ref')!=obj:
        # A pair on different things is eligible only through the actual
        # qualified parent-child history, never an inferred similarity.
        matches=[]
        for i,j in ((0,1),(1,0)):
            child,prior=material[i],material[j]
            ancestry=child.get('cross_object_play_source')
            if (isinstance(ancestry,dict) and ancestry.get('prior_investment_ref')==prior.get('investment_ref')
                    and ancestry.get('prior_investment_digest')==prior.get('investment_digest')
                    and ancestry.get('source_material_object_ref')==prior.get('material_object_ref')):
                matches.append((i,ancestry))
        if len(matches)!=1:return None
        i,ancestry=matches[0]
        b.update(comparison_digest=digest(r),relation_object=None,private_affect_object=None,
                 material_investment_objects=copy(material),
                 material_affect_scope={'material_object_ref':material[i]['material_object_ref'],
                     'paired_investment_refs':copy(ids),'cross_object_ancestry':copy(ancestry)},
                 cue_terms=sorted(terms[i])[:16],not_automatic_material_revision_or_end=True,
                 not_resolution_of_material_orientations=True,not_equivalence_or_transferred_value=True)
        return b
    shared=sorted(terms[0]&terms[1])[:16]
    if not shared:return None
    b.update(comparison_digest=digest(r),relation_object=None,private_affect_object=None,
             material_investment_objects=copy(material),
             material_affect_scope={'material_object_ref':obj,'paired_investment_refs':copy(ids)},
             cue_terms=shared,not_automatic_material_revision_or_end=True,
             not_resolution_of_material_orientations=True)
    return b


_PORTABLE_COMPARISON_MODE='INDEPENDENTLY_RECEIVED_SHARED_FEATURES'
_GENERIC_RECEIVED_TERMS=frozenset(('speech','speak','performed_speak','other','observed',
    'received','direct','indirect','addressed','ordinary','coactor','public','private'))


def _comparison_received_terms(owner,w):
    """Read the actual selected received source, not the memory's prose."""
    p=_one([q for q in owner.get('evidence_paths',[]) if q.get('event')==w['event_ref']])
    if not p or p.get('experience_ref')!=w['experience_ref'] or digest(p)!=w.get('path_digest'):return None
    r=p.get('received_event_source_analytic_only')
    if not isinstance(r,dict) or digest(r)!=w.get('received_source_digest'):return None
    if (r.get('actor')!=w['actor'] or r.get('event_ref')!=w['event_ref']
            or r.get('experience_ref')!=w['experience_ref'] or r.get('clock')!=w['clock']
            or r.get('location')!=w['location']):return None
    s=_one([q for q in r.get('signs',[]) if q.get('ref')==w['sign_ref']])
    native=_one([q for q in p.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==w['sign_ref']])
    if (not s or native!=s or w['sign_ref'] not in p.get('received_cue_refs',[])
            or s.get('source_actor')!=w['source_actor'] or s.get('kind')!=w['sign_kind']):return None
    return {t.strip().casefold() for t in s.get('tags',[]) if type(t) is str and t.strip()}


def _portable_received_comparison_scope(owner,memories):
    """A bounded shared-feature entrance after actual comparison of two Others.

    The semantic writer may value the feature, not transfer the relationship.
    No generic sign kind, named source or mere co-presence is enough.
    """
    if len(memories)!=2 or len({w['source_actor'] for w in memories})!=2:return None
    terms=[_comparison_received_terms(owner,w) for w in memories]
    if any(t is None for t in terms):return None
    excluded=_GENERIC_RECEIVED_TERMS|{owner['id'].casefold()}|{w['source_actor'].casefold() for w in memories}|{w['sign_kind'].casefold() for w in memories}
    common=sorted((terms[0]&terms[1])-excluded)[:16]
    if not common:return None
    contexts=sorted({(w['location'],w['sign_kind']) for w in memories})
    return {'mode':_PORTABLE_COMPARISON_MODE,'actor_ref':owner['id'],
            'source_other_refs':sorted(w['source_actor'] for w in memories),
            'contexts':[{'location':loc,'sign_kind':kind} for loc,kind in contexts],
            'origin_event_refs':[w['event_ref'] for w in memories],
            'shared_received_features':common}


def _received_comparison_descendant_scope(scope,location,sign,event):
    """A distinct later particular valuation, not a mutation of its parent."""
    if not particular_received_affect_solicited(scope,location,[sign]):return None
    if scope.get('mode')!=_PORTABLE_COMPARISON_MODE:return copy(scope)
    other=sign.get('source_actor')
    if other in scope['source_other_refs']:return copy(scope)
    return {'other_ref':other,'contexts':[{'location':location,'sign_kind':sign['kind']}],
            'origin_event_refs':[event]}


def _particular_received_comparison_basis(a,e,r,opts,b):
    """Two actual selected received occasions and own private appropriation.

    Same-Other comparisons retain their original particular scope. Different
    Others require shared actually received features, own performed private
    comparison, and bounded witnessed context; no person-identity transfer.
    """
    if (r.get('realization_mode')!='ACTOR_LIMITED_SELF_LANGUAGE'
            or r.get('actor')!=a['id'] or len(opts)!=2
            or any(q.get('affect_ref') is not None or any(k in q for k in
                ('relation_object','lived_affect_object','affective_motif_object',
                 'material_investment_object','operative_self_object','private_product_memory',
                 'private_motif_memory','ordinary_affect_memory')) for q in opts)):return None
    memories=[q.get('received_event_memory') for q in opts]
    if not all(isinstance(w,dict) for w in memories):return None
    other=memories[0].get('source_actor')
    if (not isinstance(other,str) or other in ('',a['id'])
            or any(not isinstance(w.get('source_actor'),str) or w['source_actor'] in ('',a['id']) or w.get('actor')!=a['id']
                   or type(w.get('clock')) is not int or w['clock']>=e['clock']
                   or not isinstance(w.get('location'),str) or not w['location']
                   or not isinstance(w.get('sign_kind'),str) or not w['sign_kind']
                   or w['sign_kind'] in ('coactor_present','material_object_present',
                                        'public_notice_visible','visitor_vocal_partner')
                   for w in memories)
            or len({w.get('event_ref') for w in memories})!=2):return None
    if any(q.get('as_of_clock')!=e['clock']-1 or q.get('memory_event_ref')!=w['event_ref']
           or q.get('memory_experience_ref')!=w.get('experience_ref')
           or q.get('memory_ref')!=w.get('memory_ref')
           or q.get('historical_received_cue_refs')!=[w.get('sign_ref')]
           for q,w in zip(opts,memories)):return None
    if memories[1]['source_actor']!=other:
        from .historical_symbolic_means import performed_episode
        if not performed_episode(a,e):return None
        scope=_portable_received_comparison_scope(a,memories)
        if scope is None:return None
        return {**b,'comparison_digest':digest(r),'particular_received_comparison_scope':scope,
                'cue_terms':copy(scope['shared_received_features']),
                'not_other_intention_or_automatic_relationship':True}
    contexts=sorted({(w['location'],w['sign_kind']) for w in memories})
    return {**b,'comparison_digest':digest(r),
            'particular_received_comparison_scope':{'other_ref':other,
                'contexts':[{'location':loc,'sign_kind':kind} for loc,kind in contexts],
                'origin_event_refs':[w['event_ref'] for w in memories]},
            'cue_terms':sorted({w['sign_kind'].lower() for w in memories}),
            'not_other_intention_or_automatic_relationship':True}


def particular_received_scope(basis):
    """Common recruitment scope, conserving the two historical source kinds."""
    return basis.get('particular_received_sign_scope') or basis.get('particular_received_comparison_scope')


def _direct_received_sign_scope(a,p,e,sign):
    """The actor's exact received Other-sign, not an inference about the Other."""
    if sign not in p.get('received_cue_refs',[]) or sign not in e.get('received_sign_refs',[]):return None
    s=_one([q for q in e.get('personally_perceived_sign_sources',[]) if q.get('cue_ref')==sign])
    if not s:return None
    other=s.get('source_actor');kind=s.get('kind');loc=e.get('location')
    if (not isinstance(other,str) or not other or other==a['id']
            or not isinstance(kind,str) or not kind
            or kind in ('coactor_present','material_object_present','public_notice_visible','visitor_vocal_partner')
            or not isinstance(loc,str) or not loc):return None
    exact=_one([q for q in p.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign
                and q.get('kind')==kind and q.get('source_actor')==other])
    if not exact:return None
    return {'other_ref':other,'contexts':[{'location':loc,'sign_kind':kind}],
            'origin_event_refs':[e['event_ref']]}


def particular_received_affect_solicited(scope,location,cues):
    """A fresh received sign, not person substitution or co-presence alone."""
    if scope.get('mode')==_PORTABLE_COMPARISON_MODE:
        features=scope.get('shared_received_features')
        if not isinstance(features,list) or not features:return False
        return any(isinstance(c.get('source_actor'),str)
                   and c['source_actor'] not in ('',scope['actor_ref'])
                   and {'location':location,'sign_kind':c.get('kind')} in scope['contexts']
                   and set(features)<={t.strip().casefold() for t in c.get('tags',[]) if type(t) is str}
                   for c in cues)
    return any(c.get('source_actor')==scope['other_ref']
               and {'location':location,'sign_kind':c.get('kind')} in scope['contexts']
               for c in cues)


def _own_ensemble_affect_source(a,p,e):
    """Actual own selected vocal activity and personally received particular company."""
    from .historical_symbolic_means import performed_episode
    x=p.get('routine_exercise_analytic_only')
    if not isinstance(x,dict):return None
    aid=a['id'];op=x.get('operation');pid=x.get('project_ref');group=x.get('coactivity_group')
    if (op not in ('SING','JOIN','MAKE_SPACE') or type(group) is not list
            or not 3<=len(group)<=5 or any(type(m) is not str or not m for m in group)
            or group!=sorted(set(group)) or aid not in group
            or type(pid) is not str or not pid
            or type(x.get('ensemble_occurrence_ref')) is not str or not x['ensemble_occurrence_ref']
            or (x.get('actor'),x.get('event_ref'),x.get('experience_ref'),x.get('clock'),x.get('location'))
                !=(aid,e.get('event_ref'),e.get('experience_ref'),e.get('clock'),e.get('location'))
            or e.get('actor_felt_attempt')!=op or e.get('actor')!=aid
            or e.get('selected_project_refs')!=[pid]
            or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or not performed_episode(a,e)):return None
    others=set(group)-{aid}
    received=set(p.get('received_cue_refs',[]))&set(e.get('received_sign_refs',[]))
    signs=[s for s in p.get('lived_affect_signs_analytic_only',[])
           if s.get('ref') in received and s.get('source_actor') in others
           and s.get('kind') in ('performed_sing','performed_ensemble_sing',
                                 'performed_ensemble_join','performed_ensemble_make_space')
           and sum(q.get('cue_ref')==s.get('ref') and q.get('kind')==s.get('kind')
                   and q.get('source_actor')==s.get('source_actor')
                   for q in e.get('personally_perceived_sign_sources',[]))==1]
    if {s['source_actor'] for s in signs}!=others or len({s['ref'] for s in signs})!=len(signs):return None
    return {'actor':aid,'project_ref':pid,'location':e['location'],'operation':op,
            'company_refs':sorted(others),'ensemble_occurrence_ref':x['ensemble_occurrence_ref'],
            'exercise_digest':digest(x),'received_member_signs':copy(signs),
            'not_collective_motive_or_other_experience':True}


def ensemble_affect_solicited(scope,location,cues):
    """Particular company accessible now, not consent or shared activity."""
    if not isinstance(scope,dict) or scope.get('location')!=location:return False
    company=scope.get('company_refs')
    if (type(company) is not list or not 2<=len(company)<=4
            or any(type(m) is not str or not m for m in company)
            or company!=sorted(set(company))):return False
    present={c.get('source_actor') for c in cues if c.get('kind')=='coactor_present'}
    return set(company)<=present


def prospective_ensemble_affects(actor,course):
    """Historically standing personal valuations of the proposed exact company.

    No claim of current recruitment, awareness, future support or assent.
    Preserve opposed valuations without averaging them.
    """
    scope={'project_ref':course.get('project_ref'),'location':course.get('location'),
           'company_refs':course.get('known_company_refs')}
    if course.get('actor')!=actor['id'] or course.get('operation')!='SING':return []
    rows=[]
    for f in actor.get('forms',{}).values():
        aff=f.get('lived_affect',{})
        if (f.get('lifecycle')!='ACTIVE' or aff.get('basis',{}).get('ensemble_affect_scope')!=scope
                or not lived_affect_standing(actor,f)):continue
        rows.append({'affect_ref':f['id'],'depth':aff['depth'],'personal_sense_hypothesis':aff['personal_sense'],
                     'orientation':aff['course_orientation'],'not_current_activation_or_future_assent':True})
    return rows[-8:]


def _lived_affect_basis(owner,receipt,kind,sign=None,comparison=None,parent=None,household_course=None,motif_ref=None,address_ref=None,interruption_ref=None,practice_source=None,material_course_ref=None,material_course_scope_mode=None):
    a=_lived_owner(owner);p,e=receipt
    b={'formation_source':'LIVED_FORM_AFFECT','actor':a['id'],'current_event_ref':e['event_ref'],
       'current_experience_ref':e['experience_ref'],'clock':e['clock'],'location':e['location'],
       'path_digest':digest(p),'episode_digest':digest(e),'source_kind':kind,
       'current_cue_ref':sign,'private_comparison_ref':comparison,'object_affect_ref':parent,
       'not_conscious_reason_or_world_fact':True}
    if kind!='EXERCISED_LIVED_AFFECT_MOTIF' and motif_ref is not None:return None
    if kind!='ADDRESSED_SELF_ENCOUNTER' and address_ref is not None:return None
    if kind!='OWN_COLLECTIVE_INTERRUPTION' and interruption_ref is not None:return None
    if kind!='OWN_MATERIAL_COURSE_RESULT' and (material_course_ref is not None or material_course_scope_mode is not None):return None
    if material_course_scope_mode not in (None,'PARTICULAR_ACQUISITION_RELATION'):return None
    from .particular_practice_affect import SOURCE as PARTICULAR_PRACTICE, SCOPE as PRACTICE_SCOPE
    if kind!=PARTICULAR_PRACTICE and practice_source is not None:return None
    if kind in ('RECEIVED_SIGN','RECEIVED_PARTICULAR_OTHER_SIGN','EXERCISED_PREPROJECT_RECOVERY','OWN_SELECTED_HOUSEHOLD_COURSE','EXERCISED_LIVED_AFFECT_MOTIF',PARTICULAR_PRACTICE):
        if kind==PARTICULAR_PRACTICE:
            from .particular_practice_affect import sources,scope
            if comparison is not None or parent is not None or household_course is not None or not isinstance(practice_source,dict):return None
            rows=sources(a,receipt,expected=practice_source)
            if len(rows)!=1 or rows[0]['current_relation_exercise']['own_sign_ref']!=sign:return None
            b['particular_practice_source']=rows[0]
            b[PRACTICE_SCOPE]=scope(rows[0])
        if kind=='EXERCISED_LIVED_AFFECT_MOTIF':
            from .relational_metabolism import exercised_lived_affect_motif_sources
            if not isinstance(motif_ref,str) or comparison is not None or parent is None:return None
            rows=exercised_lived_affect_motif_sources(a,e['event_ref'],e['experience_ref'],motif_ref=motif_ref)
            if len(rows)!=1 or rows[0]['source_forms'][0]!=parent or rows[0]['own_sign_ref']!=sign:return None
            b['exercised_lived_affect_motif_source']=rows[0]
        if kind=='OWN_SELECTED_HOUSEHOLD_COURSE':
            from .household_reproduction import local_selected_cargo_course_standing
            if (comparison is not None or not isinstance(household_course,dict)
                    or not local_selected_cargo_course_standing(a,household_course)
                    or household_course['own_delivery_event_ref']!=e['event_ref']
                    or household_course['own_delivery_experience_ref']!=e['experience_ref']
                    or household_course['own_delivery_receipt']['perceived_cue_ref']!=sign):return None
            # All meanings remain hypotheses of the existing affect owner.
            # World qualification is independently enforced by materialize.
            b['own_household_cargo_course']=copy(household_course)
            if parent is not None:
                from .household_reproduction import household_affect_parent_compatible
                if not household_affect_parent_compatible(a,parent,household_course,e,p):return None
                # The earlier affect was situated when the distinct later
                # course was elected. This is not proof it caused selection.
                b['earlier_household_affect_recruited_not_exclusive_cause']=True
        elif household_course is not None:return None
        if sign not in p.get('received_cue_refs',[]) or sign not in e.get('received_sign_refs',[]):return None
        s=_one([q for q in e.get('personally_perceived_sign_sources',[]) if q.get('cue_ref')==sign])
        if not s or s.get('kind') in ('coactor_present','material_object_present','public_notice_visible','visitor_vocal_partner'):return None
        exact=_one([q for q in p.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign and q.get('kind')==s.get('kind') and q.get('source_actor')==s.get('source_actor')])
        if not exact:return None
        if kind=='RECEIVED_PARTICULAR_OTHER_SIGN':
            if parent is not None or comparison is not None or household_course is not None:return None
            scope=_direct_received_sign_scope(a,p,e,sign)
            if scope is None:return None
            b['particular_received_sign_scope']=scope
            b['not_other_intention_or_automatic_relationship']=True
        b['cue_terms']=sorted({str(t).lower() for t in [s.get('kind'),*exact.get('tags',[])] if t})
        # Some older episode projections retain tags separately. Use only
        # personally received event tags, not a hidden physical property.
        if not b['cue_terms']:return None
        if kind=='EXERCISED_PREPROJECT_RECOVERY':
            from .preproject_agency import exercised_preproject_recovery_source
            if parent is not None or comparison is not None:return None
            source=exercised_preproject_recovery_source(a,e['event_ref'],e['experience_ref'],sign)
            if not source:return None
            b['preproject_recovery_exercise']=source
    elif kind=='OWN_MATERIAL_COURSE_RESULT':
        if sign is None or comparison is not None or household_course is not None or parent is not None:return None
        from .prospective_course_statement import local_material_course_source
        rows=[r for r in p.get('own_material_course_sources',[]) if r.get('id')==material_course_ref
              and r.get('statement',{}).get('statement_cue_ref')==sign]
        if len(rows)!=1 or local_material_course_source(a,p,e,rows[0]['statement'])!=rows[0]:return None
        b['own_material_course_source']=copy(rows[0]);b['own_material_course_scope']=copy(rows[0]['scope'])
        if material_course_scope_mode is not None:
            from .prospective_course_statement import material_course_acquisition_scope
            scope=material_course_acquisition_scope(rows[0]['statement']['course'],e['location'])
            if scope is None:return None
            b['own_material_course_scope']=scope
        b['cue_terms']=['own_course_inquiry']
    elif kind=='OWN_COLLECTIVE_INTERRUPTION':
        if sign is None or comparison is not None or household_course is not None or parent is not None:return None
        from .collective_interruption import local_interruption_source
        # One basis per exact received statement row, not per reason or imagined day.
        rows=[r for r in p.get('own_collective_interruption_sources',[]) if r.get('id')==interruption_ref
              and r.get('statement',{}).get('statement_cue_ref')==sign]
        if len(rows)!=1:return None
        source=rows[0]
        if local_interruption_source(a,p,e,source['statement'])!=source:return None
        b['own_collective_interruption_source']=copy(source)
        b['ensemble_affect_scope']={k:copy(source['scope'][k]) for k in ('project_ref','location','company_refs')}
        b['cue_terms']=['own_course_inquiry']
    elif kind=='OWN_PARTICULAR_ENSEMBLE':
        if sign is not None or comparison is not None or household_course is not None:return None
        source=_own_ensemble_affect_source(a,p,e)
        if source is None:return None
        b['own_ensemble_affect_source']=source
        b['ensemble_affect_scope']={k:copy(source[k]) for k in ('project_ref','location','company_refs')}
        b['cue_terms']=sorted({s['kind'] for s in source['received_member_signs']})
        if parent is not None and parent not in p.get('pre_event_affective_recruitment_analytic_only',[]):return None
    elif kind in ('RECEIVED_PARTICULAR_CARE','RECONSTITUTED_PARTICULAR_CARE'):
        from .historical_received_care_affect import received_care_affect_source
        if comparison is not None or household_course is not None:return None
        if (kind=='RECEIVED_PARTICULAR_CARE')!=(parent is None):return None
        source=received_care_affect_source(a,p,e,sign)
        if not source:return None
        b['received_care_affect_source']=source
        b['received_care_affect_scope']={'giver_ref':source['giver_ref'],'location':source['location']}
        b['cue_terms']=['coactor_present',source['giver_ref']]
        if kind=='RECONSTITUTED_PARTICULAR_CARE':
            # A new bodily encounter, not remote activation or recognition
            # inferred from a move, can make an earlier valuation an object.
            f=a.get('forms',{}).get(parent);old=(f or {}).get('lived_affect',{}).get('basis',{})
            scope=old.get('received_care_affect_scope')
            if (old.get('source_kind') not in ('RECEIVED_PARTICULAR_CARE','RECONSTITUTED_PARTICULAR_CARE')
                    or not scope or scope.get('giver_ref')!=source['giver_ref']
                    or scope.get('location')==source['location'] or old.get('clock',e['clock'])>=e['clock']):return None
            b['cross_setting_care_reconstitution']={'prior_scope':copy(scope),
                'prior_care_source_digest':digest(old['received_care_affect_source']),
                'new_care_source_digest':digest(source),
                'not_remote_recruitment_identity_recognition_or_new_care_right':True}
    elif kind in ('PARTICULAR_CALL_NONRESPONSE_AFFECT','PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT'):
        if parent is None or comparison is not None or household_course is not None:return None
        from .historical_received_care_affect import particular_call_nonresponse_source,particular_call_relief_source
        reader=particular_call_nonresponse_source if kind=='PARTICULAR_CALL_NONRESPONSE_AFFECT' else particular_call_relief_source
        source=reader(a,p,e,sign,parent)
        if not source:return None
        prior=a['forms'][parent]['lived_affect']['basis']['received_care_affect_scope']
        b['particular_call_nonresponse_source' if kind=='PARTICULAR_CALL_NONRESPONSE_AFFECT' else 'particular_call_relief_source']=source
        b['received_care_affect_scope']=copy(prior)
        b['cue_terms']=['coactor_present',prior['giver_ref']]
    elif kind=='OWN_PARTICULAR_CARE_RESPONSE':
        if parent is not None or comparison is not None or household_course is not None:return None
        from .historical_received_care_affect import own_particular_care_response_source
        source=own_particular_care_response_source(a,p,e,sign)
        if not source:return None
        b['own_care_response_source']=source
        b['own_care_response_scope']={'recipient_ref':source['recipient_ref'],'location':source['location']}
        b['cue_terms']=['coactor_present',source['recipient_ref']]
    elif kind=='ADDRESSED_SELF_ENCOUNTER':
        from .historical_private_self import addressed_self_affect_source
        if comparison is not None or parent is not None or household_course is not None:return None
        if sign not in p.get('received_cue_refs',[]) or sign not in e.get('received_sign_refs',[]):return None
        source=addressed_self_affect_source(a,e['event_ref'],e['experience_ref'],sign,address_ref)
        if not source:return None
        b.update(source)
    elif kind=='PRIVATE_SELF_COMPARISON':
        from .historical_private_self import private_self_affect_source
        if sign is not None or parent is not None or household_course is not None:return None
        source=private_self_affect_source(a,e['event_ref'],e['experience_ref'],comparison)
        if not source:return None
        b.update(source)
    elif kind=='PRIVATE_COMPARISON':
        r=_comparison_record(a,comparison)
        if not r or r.get('event_ref')!=e['event_ref'] or r.get('experience_ref')!=e['experience_ref'] or r.get('clock')!=e['clock']:return None
        opts=[q['option'] for q in r['comparison_sources']]
        # The new self-object comparison has a separate native revision owner.
        # Do not misclassify it as a generic companion for an unrelated affect.
        if any('operative_self_object' in q for q in opts):return None
        objects=[q['relation_object'] for q in opts if 'relation_object' in q]
        affect_objects=[q['lived_affect_object'] for q in opts if 'lived_affect_object' in q]
        motif_objects=[q['affective_motif_object'] for q in opts if 'affective_motif_object' in q]
        material_objects=[q['material_investment_object'] for q in opts if 'material_investment_object' in q]
        if material_objects:
            # Actual actor-limited reflection on one particular concern or
            # two separately constituted same-object concerns. No practical
            # revision, other mind or new end follows from this source.
            if (objects or affect_objects or motif_objects or parent is not None
                    or r.get('realization_mode')!='ACTOR_LIMITED_SELF_LANGUAGE'
                    or any(q.get('affect_ref') is not None for q in opts)):return None
            return _material_comparison_affect_basis(a,e,r,opts,b)
        if not objects and not affect_objects and not motif_objects and parent is None:
            return _particular_received_comparison_basis(a,e,r,opts,b)
        pair=(len(motif_objects)==2 and not objects and not affect_objects
              and len({x['motif_ref'] for x in motif_objects})==2)
        if not pair and len(objects)+len(affect_objects)+len(motif_objects)!=1:return None
        if affect_objects and parent!=affect_objects[0]['form_ref']:return None
        if (objects or motif_objects) and parent is not None:return None
        b['comparison_digest']=digest(r);b['relation_object']=objects[0] if objects else None
        b['private_affect_object']=affect_objects[0] if affect_objects else None
        # A historically acquired configuration may itself be valued, not
        # only revised. Keep existing relation/affect basis identities intact.
        if pair:
            # The pair is the object of this new affect, not two independent
            # valuations or a scalar resolution of the underlying contradiction.
            # Only genuinely shared historical cue terms are carried forward;
            # a different-context generalization needs a separate lived basis.
            b['affective_motif_objects']=copy(motif_objects)
            terms=[]
            for obj in opts:
                old=_lived_receipt(a,obj['memory_event_ref'],obj['memory_experience_ref'])
                if not old:return None
                if obj.get('private_motif_memory'):
                    from .relational_metabolism import private_motif_memory_terms
                    terms.append(private_motif_memory_terms(a,obj['private_motif_memory']))
                else:terms.append({str(t).lower() for t in old[1].get('received_sign_tags',[]) if t})
            b['cue_terms']=sorted(terms[0]&terms[1])[:16]
        else:
            if motif_objects:b['affective_motif_object']=copy(motif_objects[0])
            obj=next(q for q in opts if any(k in q for k in ('relation_object','lived_affect_object','affective_motif_object')))
            old=_lived_receipt(a,obj['memory_event_ref'],obj['memory_experience_ref'])
            if not old:return None
            if obj.get('private_motif_memory'):
                from .relational_metabolism import private_motif_memory_terms
                b['cue_terms']=sorted(private_motif_memory_terms(a,obj['private_motif_memory']))[:16]
            else:b['cue_terms']=sorted({str(t).lower() for t in old[1].get('received_sign_tags',[]) if t})[:16]
        if not b['cue_terms']:return None
    elif kind=='NONDECLARATIVE_REPRESENTATION':
        r=_nondeclarative_record(a,comparison)
        if not r or r['event_ref']!=e['event_ref'] or r['experience_ref']!=e['experience_ref'] or r['clock']!=e['clock']:return None
        objs=[q['source'] for q in r['representation_sources'] if q['source']['source_kind']=='TYPED_AFFECT']
        if len(objs)!=1 or parent!=objs[0]['form_ref']:return None
        b['representation_digest']=digest(r);b['cue_terms']=copy(objs[0]['analyst_source_terms_not_actor_words']);b['no_new_world_sign_or_proposition']=True
    else:return None
    if parent is not None:
        f=a.get('forms',{}).get(parent)
        if not f or not f.get('lived_affect'):return None
        if kind=='RECEIVED_SIGN' and parent not in p.get('pre_event_affective_recruitment_analytic_only',[]):return None
        old=f['lived_affect']['basis']
        if old['clock']>=e['clock']:return None
        b['object_affect_constitution']=_lived_affect_object(a,f)
        practice=(b.get('exercised_lived_affect_motif_source') or {}).get('mediated_practice_course')
        if old.get('own_material_course_scope') is not None and practice is None:
            if kind not in ('PRIVATE_COMPARISON','NONDECLARATIVE_REPRESENTATION'):return None
            b['own_material_course_scope']=copy(old['own_material_course_scope'])
        # A separately exercised receiving course may now bear a new
        # meaning. Preserve the report-conditioned parent as ancestry, not
        # as an additional current-report gate on the new practice.
        if practice is not None:
            # New valuation OF the receiving practice, not portable scope or
            # permission of the originating valuation. Parent standing remains
            # necessary, including its original typed world/receipt ancestry.
            b['mediated_practice_scope']=copy(practice['scope'])
            return b
        practice_keys=[k for k in ('mediated_practice_scope','particular_practice_scope') if k in old]
        if practice_keys:
            if len(practice_keys)!=1:return None
            key=practice_keys[0]
            if kind=='RECEIVED_SIGN':
                from .relational_metabolism import scoped_practice_revaluation_source
                revaluation=scoped_practice_revaluation_source(a,p,e,parent,sign)
                if revaluation is None:return None
                b['own_scoped_practice_revaluation']=revaluation
            elif kind not in ('PRIVATE_COMPARISON','NONDECLARATIVE_REPRESENTATION'):return None
            b[key]=copy(old[key])
        ensemble=old.get('ensemble_affect_scope')
        if kind=='OWN_PARTICULAR_ENSEMBLE' and ensemble!=b.get('ensemble_affect_scope'):return None
        if ensemble is not None:
            # Private reflection can retain this particular scope; a fresh
            # generic sign cannot silently turn it into a different group.
            if kind not in ('OWN_PARTICULAR_ENSEMBLE','PRIVATE_COMPARISON','NONDECLARATIVE_REPRESENTATION'):return None
            b['ensemble_affect_scope']=copy(ensemble)
        own_care=old.get('own_care_response_scope')
        if own_care is not None:
            # Further generic valuation cannot silently lose particularity.
            if own_care.get('location')!=e['location'] or not any(q.get('kind')=='coactor_present' and q.get('source_actor')==own_care.get('recipient_ref') for q in p.get('lived_affect_signs_analytic_only',[])):return None
            b['own_care_response_scope']=copy(own_care)
        care=old.get('received_care_affect_scope')
        if care is not None:
            if kind!='RECONSTITUTED_PARTICULAR_CARE':
                if (care.get('location')!=e['location'] or not any(q.get('kind')=='coactor_present' and q.get('source_actor')==care.get('giver_ref') for q in p.get('lived_affect_signs_analytic_only',[]))):return None
                b['received_care_affect_scope']=copy(care)
            elif care.get('giver_ref')!=b['received_care_affect_scope']['giver_ref']:return None
        social=old.get('addressed_self_affect_scope')
        if social is not None:
            # The distinct remembered-address route has actual selected
            # private language and a separately lived companion activity.
            # It is not remote recruitment of the original social affect.
            if kind=='PRIVATE_COMPARISON' and any('received_event_memory' in q and 'lived_affect_object' in q for q in opts):
                from .historical_private_self import remembered_addressed_affect_source
                source=remembered_addressed_affect_source(a,p,e,r,parent)
                if not source:return None
                b.update(source)
            else:
                if (social.get('location')!=e['location'] or not any(
                        q.get('kind')=='coactor_present' and q.get('source_actor')==social.get('other_ref')
                        for q in p.get('lived_affect_signs_analytic_only',[]))):return None
                b['addressed_self_affect_scope']=copy(social)
        remembered=old.get('remembered_addressed_affect_scope')
        if remembered is not None:
            from .historical_self_organization import _received_pressure_social_field
            field=_received_pressure_social_field(a,p,e)
            if (remembered.get('location')!=e['location'] or not field
                    or remembered.get('other_ref') in field['perceived_other_refs']):return None
            b['remembered_addressed_affect_scope']=copy(remembered)
        direct=old.get('particular_received_sign_scope')
        if direct is not None:
            if kind=='RECEIVED_SIGN':
                source=_one([q for q in p.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign])
                if not source or not particular_received_affect_solicited(direct,e['location'],[source]):return None
            elif kind not in ('PRIVATE_COMPARISON','NONDECLARATIVE_REPRESENTATION'):return None
            b['particular_received_sign_scope']=copy(direct)
        particular=old.get('particular_received_comparison_scope')
        if particular is not None:
            # Preserve the prior particularity even if privately revalued
            # elsewhere. A new received-sign formation needs the same source.
            if kind=='RECEIVED_SIGN':
                source=_one([q for q in p.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign])
                if not source:return None
                scope=_received_comparison_descendant_scope(particular,e['location'],source,e['event_ref'])
                if scope is None:return None
                b['particular_received_comparison_scope']=scope
            else:b['particular_received_comparison_scope']=copy(particular)
        practice=old.get(PRACTICE_SCOPE)
        if practice is not None and kind in ('PRIVATE_COMPARISON','NONDECLARATIVE_REPRESENTATION'):
            if (practice.get('location')!=e['location'] or practice.get('practice_form_ref') not in p.get('pre_event_affective_recruitment_analytic_only',[])):return None
        inherited=old.get('material_investment_object') or old.get('material_affect_scope')
        if old.get('self_affect_scope') and old['self_affect_scope']['location']==e['location']:
            # A later affect of this particular valuation at its actual
            # self setting can retain its scope; no remote scope transfer.
            b['self_affect_scope']=copy(old['self_affect_scope'])
        if inherited:
            # Preserve the exact material-local scope through dependent
            # valuation; an unrelated later sign does not grant generalization.
            b['material_affect_scope']=copy(inherited)
    return b


def _lived_affect_scope(b):
    material_course=b.get('own_material_course_scope')
    if isinstance(material_course,dict):return {'locations':[material_course['location']]}
    practice=b.get('mediated_practice_scope') or b.get('particular_practice_scope')
    if isinstance(practice,dict):return {'locations':[practice['location']]}
    ensemble=b.get('ensemble_affect_scope')
    if isinstance(ensemble,dict):return {'locations':[ensemble['location']]}
    particular=particular_received_scope(b)
    if isinstance(particular,dict):
        return {'locations':sorted({q['location'] for q in particular['contexts']}),
                **({} if particular.get('mode')==_PORTABLE_COMPARISON_MODE
                    else {'counterpart':particular['other_ref']})}
    source=b.get('self_affect_scope')
    own=b.get('own_care_response_scope')
    if isinstance(own,dict):return {'locations':[own['location']],'counterpart':own['recipient_ref']}
    care=b.get('received_care_affect_scope')
    if isinstance(care,dict):return {'locations':[care.get('location')],'counterpart':care.get('giver_ref')}
    social=b.get('addressed_self_affect_scope')
    if isinstance(social,dict):return {'locations':[social.get('location')],'counterpart':social.get('other_ref')}
    remembered=b.get('remembered_addressed_affect_scope')
    if isinstance(remembered,dict):return {'locations':[remembered.get('location')]}
    return {'locations':[source.get('location') if isinstance(source,dict) else b.get('location')]}


def lived_affect_standing(owner,form,seen=frozenset()):
    """Read the explicit affect-parent spine without interpreter recursion.

    Other typed source families still use their own exact readers. This is
    only an ephemeral traversal of the historical affect ancestry.
    """
    a=_lived_owner(owner);chain=[];visited=set(seen);current=form
    while True:
        rec=current.get('lived_affect')
        if rec is None:return not chain
        b=rec.get('basis',{});fid=current.get('id')
        if (fid in visited or rec.get('id')!=fid or current.get('actor')!=a['id'] or rec.get('actor')!=a['id']
            or current.get('origin')!=[b.get('current_event_ref')] or current.get('kind')!='MEDIATOR'
            or current.get('enables')!=[] or current.get('tendencies') or current.get('cues')!=b.get('cue_terms')
            or current.get('scope')!=_lived_affect_scope(b) or current.get('content')!=rec.get('personal_sense')
            or rec.get('course_orientation') not in ('APPROACH','WITHHOLD','NO_DIRECT_TENDENCY')
            or fid!=stable_id('lived_form_affect',{'actor':a['id'],'basis':b})):return False
        visited.add(fid)
        receipt=_lived_receipt(a,b.get('current_event_ref'),b.get('current_experience_ref'))
        if not receipt:return False
        parent=b.get('object_affect_ref')
        chain.append((rec,b,receipt,parent))
        if parent is None:break
        f=a.get('forms',{}).get(parent)
        if not f or not f.get('lived_affect') or f['lived_affect']['basis']['clock']>=b.get('clock',-1):return False
        current=f
    # As in the original reader, qualify each actual source from root to tip;
    # neither a raw depth label nor an intact child may substitute for ancestry.
    qualified=a.get('qualified_household_cargo_course_refs')
    for depth,(rec,b,receipt,parent) in enumerate(reversed(chain),1):
        refs=a.get('qualified_own_care_response_refs')
        if b.get('source_kind')=='OWN_PARTICULAR_CARE_RESPONSE' and refs is not None and rec['id'] not in refs:return False
        interruption=b.get('own_collective_interruption_source')
        refs=a.get('qualified_collective_interruption_refs')
        if interruption is not None and refs is not None and interruption.get('id') not in refs:return False
        material_course=b.get('own_material_course_source')
        material_refs=a.get('qualified_material_course_refs')
        if material_course is not None and material_refs is not None and material_course.get('id') not in material_refs:return False
        household=b.get('own_household_cargo_course')
        if household is not None and qualified is not None and household.get('id') not in qualified:return False
        motif=(b.get('exercised_lived_affect_motif_source') or {}).get('motif_ref')
        address=(b.get('addressed_self_encounter') or {}).get('own_address',{}).get('id')
        fresh=_lived_affect_basis(a,receipt,b.get('source_kind'),b.get('current_cue_ref'),b.get('private_comparison_ref'),parent,household,motif,address,(interruption or {}).get('id'),b.get('particular_practice_source'),**({'material_course_ref':material_course['id'],'material_course_scope_mode':('PARTICULAR_ACQUISITION_RELATION' if 'acquisition_relation' in b.get('own_material_course_scope',{}) else None)} if material_course else {}))
        if fresh!=b or rec.get('depth')!=depth:return False
    return True


def seed_mediated_practice_affects(constitution,access,forms,qualified,active):
    """A receiving practice must be independently seeded; no circular bootstrap.

    One pass against the pre-dependent seed. Descendants conserve their
    original target scope, not every context of their ancestor.
    """
    candidates={fid:f for fid,f in forms.items() if fid in qualified
                and (f.get('lived_affect') or {}).get('basis',{}).get('mediated_practice_scope')}
    if not candidates:return
    for fid in candidates:active.pop(fid,None);qualified.discard(fid)
    seed=frozenset(active)
    from .activity import eligible_activities
    projects={p['id']:p for p in eligible_activities(constitution,seed,access)}
    for fid,f in candidates.items():
        scope=f['lived_affect']['basis']['mediated_practice_scope']
        target=scope['target_form_ref'];op=scope['operation'];project=projects.get(scope['project_ref'])
        if (scope['location']==access.location and target in seed
                and op in forms[target].get('enables',[]) and project and op in project.get('means',[])):
            qualified.add(fid);active[fid]=copy(f)


def practice_affect_scope_available(basis,location,courses,support,forms):
    """Same situated dependency for distinct native historical source families.

    Neither source is converted into the other. Recruited support is the
    independently reached field, not an early seed or an offered operation.
    """
    keys=[k for k in ('mediated_practice_scope','particular_practice_scope') if k in basis]
    if len(keys)!=1:return False
    scope=basis[keys[0]]
    if not isinstance(scope,dict):return False
    target_key='target_form_ref' if keys[0]=='mediated_practice_scope' else 'practice_form_ref'
    target=scope.get(target_key);op=scope.get('operation');pid=scope.get('project_ref')
    if (not all(isinstance(x,str) and x for x in (target,op,pid,location))
            or scope.get('location')!=location or target not in support
            or op not in forms.get(target,{}).get('enables',[])):return False
    projects=[p for p in courses if p.get('id')==pid]
    return len(projects)==1 and op in projects[0].get('means',[])


def annotate_mediated_practice_affects(constitution,access,options,active):
    """Join new significance to the exact issued course, never add an option."""
    for option in options:
        for alt in option.get('practical_alternatives',[]):
            op=alt.get('operation');pid=alt.get('project_id')
            if (alt.get('actor')!=constitution.actor or alt.get('as_of_clock')!=constitution.clock
                    or alt.get('binding_status')!='NO_ADDRESSED_PARTY'
                    or alt.get('grounds_status')!='AVAILABLE_SINGLE_PROJECT_COURSE'
                    or alt.get('world_request')!={'operation':op,'addressed_party_ref':None,'material_object_ref':None}):continue
            rows=[]
            for fid,f in active.items():
                aff=f.get('lived_affect',{});scope=aff.get('basis',{}).get('mediated_practice_scope')
                if (scope and scope['project_ref']==pid and scope['operation']==op
                        and scope['location']==access.location and scope['target_form_ref'] in active):
                    rows.append({'affect_ref':fid,'orientation':aff['course_orientation'],
                                 'personal_sense_hypothesis':aff['personal_sense'],'depth':aff['depth'],
                                 'not_a_choice_or_transferred_permission':True})
            if rows:alt['mediated_practice_affective_organizations']=rows[-8:]


def possible_lived_affects(actor,experience,event_ref,selected=None,private_comparison=None,*,household_courses=()):
    if experience.get('actor')!=actor['id']:return []
    receipt=_lived_receipt(actor,event_ref,experience.get('ref'))
    if not receipt:return []
    p,e=receipt;offers=[];particular_material_offers=[]
    # Only pre-existing actually situated typed forms can be objects of a
    # further lived receipt. Dormant typed objects need explicit comparison.
    active={f['id'] for f in (selected or {}).get('recruited',[]) if f.get('lived_affect')}
    parents=[f['id'] for f in actor['forms'].values() if f['id'] in active and f.get('lived_affect')
             and f['lived_affect']['basis']['clock']<e['clock'] and lived_affect_standing(actor,f)]
    def append(b):
        if b and b.get('object_affect_ref'):
            parent=actor['forms'].get(b['object_affect_ref'])
            if parent and any(k in parent.get('lived_affect',{}).get('basis',{}) for k in (
                    'ensemble_affect_scope','mediated_practice_scope','particular_practice_scope')) and not lived_affect_standing(actor,parent):return
        if b and not any(f.get('lived_affect',{}).get('basis')==b for f in actor['forms'].values()):offers.append(b)
    # An independently settled, actually selected purchase/delivery relation
    # may itself become affectively organized. This is not a second owner.
    for course in household_courses:
        if course['own_delivery_event_ref']==event_ref and course['own_delivery_experience_ref']==experience.get('ref'):
            sign=course['own_delivery_receipt']['perceived_cue_ref']
            append(_lived_affect_basis(actor,receipt,'OWN_SELECTED_HOUSEHOLD_COURSE',
                sign=sign,household_course=course))
            # Parallel optional valuation of the newly lived course in
            # relation to an earlier actually recruited valuation. Preserve
            # contrary meanings, and allow no second formation at all.
            for parent in reversed(parents[-8:]):
                append(_lived_affect_basis(actor,receipt,'OWN_SELECTED_HOUSEHOLD_COURSE',
                    sign=sign,parent=parent,household_course=course))
    if experience.get('own_action')=='INSPECT' and experience.get('status')=='PERFORMED':
        for row in p.get('own_material_course_sources',[]):
            if row['id'] in actor.get('qualified_material_course_refs',[]):
                append(_lived_affect_basis(actor,receipt,'OWN_MATERIAL_COURSE_RESULT',
                    sign=row['statement']['statement_cue_ref'],material_course_ref=row['id']))
                particular_material_offers.append(_lived_affect_basis(actor,receipt,'OWN_MATERIAL_COURSE_RESULT',
                    sign=row['statement']['statement_cue_ref'],material_course_ref=row['id'],
                    material_course_scope_mode='PARTICULAR_ACQUISITION_RELATION'))
        refs=actor.get('qualified_collective_interruption_refs',[])
        for row in p.get('own_collective_interruption_sources',[]):
            if row['id'] in refs:
                append(_lived_affect_basis(actor,receipt,'OWN_COLLECTIVE_INTERRUPTION',
                    sign=row['statement']['statement_cue_ref'],interruption_ref=row['id']))
    # Actual collective life can have a personal meaning without requiring
    # a project appraisal or a private verbal explanation.
    if experience.get('own_action') in ('SING','JOIN','MAKE_SPACE') and experience.get('status')=='PERFORMED':
        append(_lived_affect_basis(actor,receipt,'OWN_PARTICULAR_ENSEMBLE'))
        for parent in reversed(parents[-8:]):
            append(_lived_affect_basis(actor,receipt,'OWN_PARTICULAR_ENSEMBLE',parent=parent))
    # The earlier motif was operative during a distinct actual activity.
    # Offer a separate valuation, not a mandatory revision of that motif.
    if experience.get('status')=='PERFORMED':
        from .relational_metabolism import exercised_lived_affect_motif_sources
        for source in exercised_lived_affect_motif_sources(actor,event_ref,experience['ref']):
            if source['source_forms'][0] in parents:
                append(_lived_affect_basis(actor,receipt,'EXERCISED_LIVED_AFFECT_MOTIF',
                    sign=source['own_sign_ref'],parent=source['source_forms'][0],motif_ref=source['motif_ref']))
    if experience.get('own_action') in ('RECEIVED_CARE','RECEIVED_FEEDING') and experience.get('participated') is True:
        for c in experience.get('perceived_cues',[]):
            if c.get('kind') in ('performed_care','performed_feed'):
                append(_lived_affect_basis(actor,receipt,'RECEIVED_PARTICULAR_CARE',sign=c.get('id')))
                # New actual received care is the typed bridge, not prior
                # recruitment at a location where the old form is dormant.
                for old in reversed(list(actor['forms'].values())[-16:]):
                    if (old.get('lived_affect',{}).get('basis',{}).get('source_kind') in ('RECEIVED_PARTICULAR_CARE','RECONSTITUTED_PARTICULAR_CARE')
                            and old['lived_affect']['basis'].get('received_care_affect_scope',{}).get('giver_ref')==c.get('source_actor')
                            and lived_affect_standing(actor,old)):
                        append(_lived_affect_basis(actor,receipt,'RECONSTITUTED_PARTICULAR_CARE',sign=c.get('id'),parent=old['id']))
    if experience.get('own_action')=='CARE' and experience.get('status')=='PERFORMED':
        for c in experience.get('perceived_cues',[]):
            if c.get('kind')=='performed_signal':
                append(_lived_affect_basis(actor,receipt,'OWN_PARTICULAR_CARE_RESPONSE',sign=c.get('id')))
    if experience.get('own_action')=='SIGNAL' and experience.get('status') in ('PARTIAL','PERFORMED'):
        kind='PARTICULAR_CALL_NONRESPONSE_AFFECT' if experience['status']=='PARTIAL' else 'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT'
        for parent in reversed(parents[-8:]):
            for c in experience.get('perceived_cues',[]):
                if c.get('kind')=='performed_signal' and c.get('source_actor')==actor['id']:
                    append(_lived_affect_basis(actor,receipt,kind,sign=c.get('id'),parent=parent))
    # Own private articulation entering actual social life can become a
    # new affective concern without requiring a revision of the self.
    if experience.get('own_action') is None and experience.get('status')=='OBSERVED':
        from .historical_private_self import addressed_self_encounter_bases
        for source in addressed_self_encounter_bases(actor,event_ref,experience['ref'])[:4]:
            append(_lived_affect_basis(actor,receipt,'ADDRESSED_SELF_ENCOUNTER',
                sign=source['received_later_address']['sign_ref'],address_ref=source['own_address']['id']))
    # The comparison is separately received private activity, not a new sign.
    if private_comparison and private_comparison.get('comparison_sources'):
        opts=[q['option'] for q in private_comparison['comparison_sources']]
        objs=[q['lived_affect_object']['form_ref'] for q in opts if 'lived_affect_object' in q]
        if any('operative_self_object' in q for q in opts):
            append(_lived_affect_basis(actor,receipt,'PRIVATE_SELF_COMPARISON',comparison=private_comparison['id']))
        else:
            append(_lived_affect_basis(actor,receipt,'PRIVATE_COMPARISON',comparison=private_comparison['id'],parent=objs[0] if len(objs)==1 else None))
    if private_comparison and private_comparison.get('representation_sources'):
        objs=[q['source']['form_ref'] for q in private_comparison['representation_sources'] if q['source']['source_kind']=='TYPED_AFFECT']
        if len(objs)==1:append(_lived_affect_basis(actor,receipt,'NONDECLARATIVE_REPRESENTATION',comparison=private_comparison['id'],parent=objs[0]))
    # A distinct actual ordinary exercise of a particular-person relation
    # may itself become a new lived valuation, with the separate practice
    # ancestry and existing expectation affect intact. No extra model call.
    from .particular_practice_affect import SOURCE as PARTICULAR_PRACTICE,sources
    if experience.get('status')=='PERFORMED' and experience.get('own_action') in ('REST','SING'):
        for source in sources(actor,receipt)[:1]:
            append(_lived_affect_basis(actor,receipt,PARTICULAR_PRACTICE,
                sign=source['current_relation_exercise']['own_sign_ref'],practice_source=source))
    # One offer per particular sign and one per situated historical affect;
    # finite bounded roster, never a fabricated project or universal feeling.
    cues=[c for c in experience.get('perceived_cues',[]) if c.get('id') in p.get('received_cue_refs',[])]
    for c in cues[:8]:
        if c.get('kind')=='performed_rest':append(_lived_affect_basis(actor,receipt,'EXERCISED_PREPROJECT_RECOVERY',sign=c['id']))
    for c in cues[:8]:
        append(_lived_affect_basis(actor,receipt,'RECEIVED_SIGN',sign=c['id']))
    parent_order=list(reversed(parents[-8:]))
    remaining=[]
    for parent in parent_order:
        for i,c in enumerate(cues):
            b=_lived_affect_basis(actor,receipt,'RECEIVED_SIGN',sign=c['id'],parent=parent)
            if b:
                append(b)
                remaining.append((parent,i+1))
                break
    # Preserve the entire incumbent prefix and its existing ceiling. Only
    # otherwise unused offer slots can expose further distinct receipts.
    # One additional eligible sign per parent per pass avoids filling every
    # spare slot with variants of the first parent. No extra semantic call.
    while len(offers)<17 and remaining:
        next_round=[]
        for parent,start in remaining:
            for i in range(start,len(cues)):
                b=_lived_affect_basis(actor,receipt,'RECEIVED_SIGN',sign=cues[i]['id'],parent=parent)
                if not b or b in offers:continue
                before=len(offers);append(b)
                if len(offers)==before:continue
                next_round.append((parent,i+1))
                break
            if len(offers)>=17:break
        remaining=next_round
    # Retain incumbent breadth; expose a more particular alternative only
    # within the same finite offer budget. Neither is automatically acquired.
    for b in particular_material_offers:
        if len(offers)>=17:break
        append(b)
    # Preserve the established generic and particular material prefix. A
    # personally identified Other may instead become a particular concern;
    # no automatic preference for particularity over lawful generalization.
    for c in cues[:8]:
        if len(offers)>=17:break
        append(_lived_affect_basis(actor,receipt,'RECEIVED_PARTICULAR_OTHER_SIGN',sign=c['id']))
    return offers[:17]


def admit_lived_affect(actor,experience,event_ref,proposal,issued):
    if set(proposal)!={'kind','basis','affect_name','personal_sense','course_orientation'} or proposal['basis'] not in issued:
        raise ValueError('LIVED_AFFECT_UNISSUED_HISTORY')
    b=proposal['basis'];receipt=_lived_receipt(actor,event_ref,experience.get('ref'))
    if not receipt or _lived_affect_basis(actor,receipt,b['source_kind'],b.get('current_cue_ref'),b.get('private_comparison_ref'),b.get('object_affect_ref'),b.get('own_household_cargo_course'),(b.get('exercised_lived_affect_motif_source') or {}).get('motif_ref'),(b.get('addressed_self_encounter') or {}).get('own_address',{}).get('id'),(b.get('own_collective_interruption_source') or {}).get('id'),b.get('particular_practice_source'),**({'material_course_ref':b['own_material_course_source']['id'],'material_course_scope_mode':('PARTICULAR_ACQUISITION_RELATION' if 'acquisition_relation' in b.get('own_material_course_scope',{}) else None)} if b.get('own_material_course_source') else {}))!=b:
        raise ValueError('LIVED_AFFECT_STALE_HISTORY')
    for k,limit in (('affect_name',80),('personal_sense',400)):
        v=proposal[k]
        if type(v) is not str or not v.strip() or len(v)>limit:raise ValueError('LIVED_AFFECT_INVALID_SEMANTICS')
    if proposal['course_orientation'] not in ('APPROACH','WITHHOLD','NO_DIRECT_TENDENCY'):raise ValueError('LIVED_AFFECT_INVALID_ORIENTATION')
    fid=stable_id('lived_form_affect',{'actor':actor['id'],'basis':b});parent=b.get('object_affect_ref')
    if fid in actor['forms']:raise ValueError('LIVED_AFFECT_DUPLICATE')
    depth=1+actor['forms'][parent]['lived_affect']['depth'] if parent else 1
    rec={'id':fid,'actor':actor['id'],'basis':copy(b),'depth':depth,'affect_name':proposal['affect_name'],
         'personal_sense':proposal['personal_sense'],'course_orientation':proposal['course_orientation'],
         'not_conscious_reason_or_world_truth':True,'grade':GRADE}
    actor['forms'][fid]={'id':fid,'actor':actor['id'],'kind':'MEDIATOR','content':rec['personal_sense'],
        'origin':[event_ref],'evidence':{'event':event_ref,'actor':actor['id'],'experience_ref':experience['ref'],'grade':GRADE,'semantic_hypothesis':True},
        'cues':copy(b['cue_terms']),'enables':[],'scope':_lived_affect_scope(b),'access':'tacit','lifecycle':'ACTIVE','strength':.4,'body_min':0,'grade':GRADE,'lived_affect':rec}
    if not lived_affect_standing(actor,actor['forms'][fid]):raise ValueError('LIVED_AFFECT_STANDING_FAILURE')
    return {'kind':'ACQUIRE_ACTIVITY_AFFECT','affect_ref':fid,'form_ref':fid,'grade':GRADE}
