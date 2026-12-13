"""Bounded particular-address anticipation, actor-local only.

Existing practical expectation writer and semantic chooser remain authoritative.
No recipient compliance, causal response, current presence, or feeling inferred.
This first slice covers known-source, personally received directed native speech.
"""
from .types import stable_id, copy, digest


KEY = 'particular_address_context'
PATH_KEY = 'particular_address_selection_analytic_only'
SIGN_KEY = 'particular_address_receipts_analytic_only'
INDIRECT_KEY = 'particular_indirect_receipts_analytic_only'


def _one(rows):
    return rows[0] if len(rows)==1 else None


def _text(x):
    return type(x) is str and bool(x)


def selected_context(actor, selection, experience, event):
    """Retain a selected address, not proof of successful speech or reception."""
    if not isinstance(selection,dict) or not isinstance(experience,dict):return None
    actual=experience.get('own_practical_selection')
    if not isinstance(actual,dict):return None
    aid=actor.get('id');pid=selection.get('project_id');option=selection.get('option_id')
    req=selection.get('world_request') or {};other=req.get('addressed_party_ref')
    if (not all(_text(x) for x in (aid,pid,option,other,event,experience.get('ref')))
            or aid==other or experience.get('actor')!=aid or experience.get('participated') is not True
            or experience.get('own_action')!='SPEAK'
            or experience.get('status') not in ('PERFORMED','PARTIAL','BLOCKED')
            or selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or selection.get('actor')!=aid or selection.get('selected_project_refs')!=[pid]
            or selection.get('possible_end_trial') is not None
            or req!={'operation':'SPEAK','addressed_party_ref':other,'material_object_ref':None}
            or any(actual.get(k)!=selection.get(k) for k in
                ('actor','status','project_id','option_id','selected_project_refs','world_request','anticipated_difference'))):
        return None
    return {'actor':aid,'project_ref':pid,'option_ref':option,'recipient_ref':other,
            'operation':'SPEAK','origin_event':event,'origin_experience_ref':experience['ref'],
            'not_assent_or_success':True}


def received_signs(experience):
    """Only source-identified words actually received as addressed to self."""
    aid=experience.get('actor');out=[]
    for q in experience.get('perceived_cues',[]):
        if not isinstance(q,dict):continue
        source=q.get('source_actor');ref=q.get('id');tags=q.get('tags',[])
        words=q.get('spoken_text')
        if (not _text(words) or q.get('utterance_text_hash')!=digest(words)
                or not _text(source) or source==aid or not _text(ref)
                or q.get('kind')!='performed_speak'
                or q.get('lexical_acquisition_route')!='VOLUNTARILY_ADDRESSED_TO_SELF'
                or q.get('utterance_grade')!='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
                or not isinstance(tags,list) or not all(_text(t) for t in tags)):
            continue
        out.append({'ref':ref,'source_actor':source,'kind':q['kind'],
                    'tags':sorted(set(t.casefold() for t in tags)),
                    'lexical_acquisition_route':q['lexical_acquisition_route'],
                    'utterance_grade':q['utterance_grade'],
                    'utterance_text_hash':q['utterance_text_hash'],
                    'receipt_not_proof_of_reply_or_cause':True})
    # Ambiguous repeated references are not a source.
    return [q for q in out if sum(v['ref']==q['ref'] for v in out)==1]


def indirect_signs(experience):
    """Actual personally accessible signs of the particular person's own life.

    A heard but unaddressed utterance or a received visible act may matter
    without being a response to oneself. Do not infer the other addressee,
    the source's motive, or a third party's report about an absent person.
    """
    aid=experience.get('actor');out=[]
    for q in experience.get('perceived_cues',[]):
        if not isinstance(q,dict):continue
        source=q.get('source_actor');ref=q.get('id');tags=q.get('tags',[])
        if (not _text(aid) or not _text(source) or source==aid or not _text(ref)
                or not isinstance(tags,list) or not all(_text(t) for t in tags)):continue
        if q.get('kind')=='performed_speak':
            words=q.get('spoken_text');route=q.get('lexical_acquisition_route')
            if (route not in (None,'AUDIBLE_NOT_ADDRESSED_TO_SELF')
                    or q.get('utterance_grade')!='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
                    or not _text(words) or q.get('utterance_text_hash')!=digest(words)):continue
            kind='IDENTIFIED_NONADDRESSED_LEXICAL_OCCURRENCE'
            extra={'lexical_acquisition_route':route,'utterance_grade':q['utterance_grade'],
                   'utterance_text_hash':q['utterance_text_hash']}
        elif (q.get('modality')=='visual' and q.get('kind') in (
                'performed_work','performed_rest','performed_care','performed_feed',
                'performed_repair','performed_make','performed_inspect','performed_eat',
                'performed_turn_object','performed_mark_object','performed_erase_object_mark')):
            kind='PERSONALLY_RECEIVED_VISIBLE_ACTIVITY_SIGN'
            extra={'modality':'visual'}
        else:continue
        out.append({'ref':ref,'source_actor':source,'kind':q['kind'],
                    'tags':sorted(set(t.casefold() for t in tags)),
                    'evidence_kind':kind,**extra,
                    'not_direct_reply_or_proof_of_other_intention':True})
    # Ambiguous identities in the full personally accessible cue set refuse.
    return [q for q in out if sum(isinstance(v,dict) and v.get('id')==q['ref']
                                 for v in experience.get('perceived_cues',[]))==1]


def retained_indirect_signs(owner,experience):
    """Retain only indirect signs pertinent to an existing scoped course.

    The generic sensory history stays intact. This typed extension need not
    duplicate every bystander's ordinary activity forever. No age cutoff:
    actual earlier expectation identity and semantic sign feature are the
    indexing criterion, not a claim of current activation or understanding.
    """
    if experience.get('actor')!=owner.get('id'):return []
    rows=indirect_signs(experience)
    if not rows:return []
    sources={q['source_actor'] for q in rows};terms={}
    for exp in owner.get('expectations',[]):
        ctx=exp.get(KEY)
        if (not isinstance(ctx,dict) or exp.get('actor')!=owner.get('id')
                or ctx.get('actor')!=owner.get('id') or ctx.get('recipient_ref') not in sources):continue
        terms.setdefault(ctx['recipient_ref'],set()).update(
            t.casefold() for t in exp.get('anticipated_difference',{}).get('sign_tags',[]) if type(t) is str)
    return [q for q in rows if terms.get(q['source_actor'],set()).intersection(q['tags'])]


def evidence_signs(experience):
    return received_signs(experience)+indirect_signs(experience)


def _indirect_standing(row,raw,sign):
    if (not isinstance(row,dict) or not raw or row.get('ref')!=sign
            or row.get('source_actor')!=raw.get('source_actor')
            or row.get('kind')!=raw.get('kind')
            or row.get('tags')!=sorted(set(t.casefold() for t in raw.get('tags',[]) if type(t) is str))
            or row.get('not_direct_reply_or_proof_of_other_intention') is not True):return False
    base={'ref','source_actor','kind','tags','evidence_kind','not_direct_reply_or_proof_of_other_intention'}
    if row.get('evidence_kind')=='IDENTIFIED_NONADDRESSED_LEXICAL_OCCURRENCE':
        return (set(row)==base|{'lexical_acquisition_route','utterance_grade','utterance_text_hash'}
                and row['kind']=='performed_speak'
                and row['lexical_acquisition_route'] in (None,'AUDIBLE_NOT_ADDRESSED_TO_SELF')
                and row['utterance_grade']=='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
                and _text(row['utterance_text_hash']))
    return (set(row)==base|{'modality'} and row.get('evidence_kind')=='PERSONALLY_RECEIVED_VISIBLE_ACTIVITY_SIGN'
            and row.get('modality')=='visual' and row['kind'] in (
                'performed_work','performed_rest','performed_care','performed_feed',
                'performed_repair','performed_make','performed_inspect','performed_eat',
                'performed_turn_object','performed_mark_object','performed_erase_object_mark'))


def origin_stands(owner, exp):
    ctx=exp.get(KEY)
    if not isinstance(ctx,dict):return False
    aid=owner.get('id')
    origin=_one([p for p in owner.get('evidence_paths',[]) if p.get('event')==exp.get('origin_event')])
    if not origin or not all(_text(ctx.get(k)) for k in ('actor','project_ref','option_ref','recipient_ref','origin_event','origin_experience_ref')):
        return False
    expected={'actor':aid,'project_ref':exp.get('project_id'),'option_ref':exp.get('practical_option_id'),
              'recipient_ref':ctx['recipient_ref'],'operation':'SPEAK','origin_event':exp.get('origin_event'),
              'origin_experience_ref':exp.get('origin_experience_ref'),'not_assent_or_success':True}
    return bool(ctx==expected and ctx['actor']==exp.get('actor') and ctx['recipient_ref']!=aid
                and exp.get('id')==stable_id('expectation',{'actor':aid,'event':ctx['origin_event'],'option':ctx['option_ref']})
                and origin.get(PATH_KEY)==ctx and origin.get('experience_ref')==ctx['origin_experience_ref']
                and origin.get('own_action')=='SPEAK'
                and origin.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                and origin.get('selected_project_refs')==[ctx['project_ref']]
                and origin.get('practical_option_ref')==ctx['option_ref']
                and origin.get('anticipated_difference_analytic_only')==exp.get('anticipated_difference'))


def received_basis(owner, exp, event, experience_ref, sign):
    """Reconstruct the particular sign and chronological source from owner history."""
    if not origin_stands(owner,exp) or not _text(sign):return None
    paths=owner.get('evidence_paths',[])
    origin=_one([i for i,p in enumerate(paths) if p.get('event')==exp['origin_event']])
    later=_one([(i,p) for i,p in enumerate(paths) if p.get('event')==event])
    if origin is None or later is None or later[0]<=origin:return None
    path=later[1]
    if path.get('experience_ref')!=experience_ref or sign not in path.get('received_cue_refs',[]):return None
    row=_one([q for q in path.get(SIGN_KEY,[])+path.get(INDIRECT_KEY,[]) if q.get('ref')==sign])
    raw=_one([q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign])
    if not row or not raw or row.get('source_actor')!=exp[KEY]['recipient_ref']:return None
    tags=sorted(set(t.casefold() for t in raw.get('tags',[]) if type(t) is str))
    wished={t.casefold() for t in exp.get('anticipated_difference',{}).get('sign_tags',[]) if type(t) is str}
    if not wished.intersection(tags):return None
    if 'evidence_kind' in row:
        if row not in path.get(INDIRECT_KEY,[]) or not _indirect_standing(row,raw,sign):return None
        return {'context':copy(exp[KEY]),'event':event,'experience_ref':experience_ref,'sign':copy(row),
                'not_actual_response_cause_or_other_intention':True,
                'indirect_evidence_not_a_direct_reply':True}
    if row not in path.get(SIGN_KEY,[]):return None
    expected={'ref':sign,'source_actor':raw.get('source_actor'),'kind':'performed_speak','tags':tags,
              'lexical_acquisition_route':'VOLUNTARILY_ADDRESSED_TO_SELF',
              'utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE',
              'utterance_text_hash':row.get('utterance_text_hash'),
              'receipt_not_proof_of_reply_or_cause':True}
    if not _text(expected['utterance_text_hash']):return None
    wished={t.casefold() for t in exp.get('anticipated_difference',{}).get('sign_tags',[]) if type(t) is str}
    if row!=expected or raw.get('kind')!='performed_speak' or not wished.intersection(tags):return None
    return {'context':copy(exp[KEY]),'event':event,'experience_ref':experience_ref,'sign':copy(row),
            'not_actual_response_cause_or_other_intention':True}


def current_basis(owner, exp, experience, event, sign):
    if experience.get('actor')!=owner.get('id'):return None
    b=received_basis(owner,exp,event,experience.get('ref'),sign)
    if b is None:return None
    row=_one([q for q in evidence_signs(experience) if q['ref']==sign])
    return b if row==b['sign'] else None


def latest_appraisal(owner, exp):
    rows=exp.get('appraisal_history',[])
    if not rows or not origin_stands(owner,exp):return None
    # A missing latest source must not silently rewind the acquired meaning.
    row=rows[-1]
    b=received_basis(owner,exp,row.get('event'),row.get('experience_ref'),row.get('perceived_cue_ref'))
    if (b is None or row.get('particular_address_appraisal_basis')!=b
            or row.get('appraisal') not in ('ACTOR_INTERPRETS_SUPPORTED','ACTOR_INTERPRETS_DISAPPOINTED',
                'MATERIAL_OBSTACLE_SUSPECTED','MEANING_UNRESOLVED','STILL_PENDING')
            or row.get('appraisal')!=exp.get('state')
            or row.get('perceived_cue_ref') not in row.get('actual_received_sign_refs',[])):
        return None
    return row


def _offered_particular_course(alt):
    req=alt.get('world_request') or {};recipient=req.get('addressed_party_ref')
    pid=alt.get('project_id')
    if (not _text(pid) or not _text(recipient)
            or req!={'operation':'SPEAK','addressed_party_ref':recipient,'material_object_ref':None}
            or alt.get('binding_status')=='UNBOUND_PARTY_NOT_PRESENT'):return None
    return pid,recipient


def _retained_particular_course(exp):
    ctx=exp.get(KEY)
    if not isinstance(ctx,dict):return None
    pid,other=ctx.get('project_ref'),ctx.get('recipient_ref')
    return (pid,other) if _text(pid) and _text(other) else None


def annotate_options(owner, alternatives):
    """Bound projection AFTER actual recipient/course and source qualification.

    A global tail cutoff must not let unrelated pending expectations erase
    older standing particular history. Only the existing per-course budget
    is projected, and source checks run only for actually offered courses.
    """
    by_course={}
    for alt in alternatives:
        alt.pop('particular_address_appraisals',None)
        key=_offered_particular_course(alt)
        if key is not None:by_course.setdefault(key,[])
    remaining=set(by_course)
    for exp in reversed(owner.get('expectations',[])):
        if not remaining:break
        key=_retained_particular_course(exp)
        if key not in remaining or exp.get('state') in (None,'STILL_PENDING'):continue
        row=latest_appraisal(owner,exp)
        if row is None:continue
        ctx=exp[KEY]
        by_course[key].append({
            'expectation_ref':exp['id'],'state':exp['state'],'context':copy(ctx),
            'appraisal_event_ref':row['event'],'received_sign_ref':row['perceived_cue_ref'],
            **({'indirect_evidence_not_a_direct_reply':True,
                'evidence_kind':row['particular_address_appraisal_basis']['sign']['evidence_kind']}
               if row['particular_address_appraisal_basis'].get('indirect_evidence_not_a_direct_reply') else {}),
            'not_prediction_of_current_other_or_conscious_report':True})
        if len(by_course[key])==12:remaining.remove(key)
    for alt in alternatives:
        rows=by_course.get(_offered_particular_course(alt),[])
        if rows:alt['particular_address_appraisals']=copy(list(reversed(rows)))


def receipt_relevant_expectations(owner,experience):
    """Cheap exact source/feature preselection, not historical standing.

    Retained old particular expectations may acquire new meaning from an
    actual addressed or indirect sign. Unrelated history cannot consume the
    qualification budget. The incumbent current_basis still decides standing.
    """
    if experience.get('actor')!=owner.get('id'):return []
    by_other={}
    for sign in evidence_signs(experience):
        by_other.setdefault(sign['source_actor'],set()).update(sign['tags'])
    if not by_other:return []
    out=[]
    for exp in reversed(owner.get('expectations',[])):
        if not isinstance(exp,dict):continue
        ctx=exp.get(KEY)
        if (not isinstance(ctx,dict) or exp.get('actor')!=owner.get('id')
                or ctx.get('actor')!=owner.get('id') or ctx.get('project_ref')!=exp.get('project_id')):continue
        terms=by_other.get(ctx.get('recipient_ref'))
        if terms and terms.intersection(t.casefold() for t in exp.get('anticipated_difference',{}).get('sign_tags',[]) if isinstance(t,str)):
            out.append(exp)
    return out


def comparison_relevant_parents(owner,rec):
    """Only the selected personally received source, not generic memory tags."""
    keys=set()
    for source in rec.get('comparison_sources',[]):
        q=source.get('option',{});w=q.get('received_event_memory')
        if not isinstance(w,dict):continue
        key=(q.get('memory_event_ref'),q.get('memory_experience_ref'),w.get('source_actor'),w.get('sign_ref'))
        if all(_text(x) for x in key) and w.get('event_ref')==key[0]:keys.add(key)
    if not keys:return
    active={p['id'] for p in owner.get('projects',[]) if p.get('status','active')=='active'}
    for exp in reversed(owner.get('expectations',[])):
        if not isinstance(exp,dict):continue
        ctx=exp.get(KEY)
        if (not isinstance(ctx,dict) or exp.get('actor')!=owner.get('id')
                or ctx.get('actor')!=owner.get('id') or ctx.get('project_ref')!=exp.get('project_id')
                or exp.get('project_id') not in active):continue
        for parent in reversed(exp.get('affective_organizations',[])):
            b=parent.get('basis',{})
            key=(parent.get('origin_event_ref'),b.get('current_experience_ref'),ctx.get('recipient_ref'),b.get('current_cue_ref'))
            if parent.get('depth')==1 and key in keys:yield exp,parent


def particular_affect_bases(owner, exp, experience, event):
    """Optional first-order significance of a distinct subsequent encounter.

    The original disappointment/support is not the new feeling. Reuse the
    actual appraisal and a separately received particular sign as ingredients.
    No affect is produced until the existing semantic writer elects one.
    """
    if (not isinstance(experience.get('location'),str) or not origin_stands(owner,exp)
            or not any(p.get('id')==exp.get('project_id') and p.get('status','active')=='active'
                       for p in owner.get('projects',[]))):return []
    prior=latest_appraisal(owner,exp)
    if prior is None or prior.get('appraisal') not in (
            'ACTOR_INTERPRETS_SUPPORTED','ACTOR_INTERPRETS_DISAPPOINTED','MEANING_UNRESOLVED'):return []
    paths=owner.get('evidence_paths',[])
    earlier=_one([i for i,p in enumerate(paths) if p.get('event')==prior['event']])
    current=_one([i for i,p in enumerate(paths) if p.get('event')==event])
    if (earlier is None or current is None or earlier>=current
            or paths[current].get('particular_address_receipt_location_analytic_only')!=experience['location']):return []
    if any(a.get('basis',{}).get('appraisal_event_ref')==prior['event']
           and a.get('basis',{}).get(KEY)==exp[KEY] for a in exp.get('affective_organizations',[])):return []
    out=[]
    for sign in evidence_signs(experience):
        b=current_basis(owner,exp,experience,event,sign['ref'])
        if b is None or sign['ref']==prior['perceived_cue_ref']:continue
        matching=sorted(set(sign['tags']) & {t.casefold() for t in exp['anticipated_difference'].get('sign_tags',[])})
        out.append({'expectation_ref':exp['id'],'project_ref':exp['project_id'],
            'origin_event_ref':exp['origin_event'],'appraisal_event_ref':prior['event'],
            'appraisal_cue_ref':prior['perceived_cue_ref'],'actor_appraisal':prior['appraisal'],
            'current_event_ref':event,'current_experience_ref':experience['ref'],
            'current_cue_ref':sign['ref'],'cue_terms':matching,'location':experience['location'],
            'object_affect_ref':None,KEY:copy(exp[KEY]),
            'particular_address_appraisal_basis':copy(prior['particular_address_appraisal_basis']),
            'particular_address_current_basis':b})
    return out[:2]


def _private_affect_basis(owner,exp,parent,rec):
    """Actual comparison of a retained received situation, not invented recollection.

    The earlier affect is a possible object of a newly constituted valuation.
    The original private language need not have described the analytic affect.
    Keep the parent's operative recipient/site; no context transfer by thought.
    """
    from .reflective_regulation import private_comparison_standing
    aid=owner.get('id')
    if (parent.get('depth')!=1 or 'particular_private_comparison_basis' in parent.get('basis',{})
            or not particular_affect_stands(owner,exp,parent)
            or rec.get('actor')!=aid or rec.get('realization_mode')!='ACTOR_LIMITED_SELF_LANGUAGE'
            or not isinstance(rec.get('imagined_content'),str) or not rec['imagined_content'].strip()
            or not private_comparison_standing(owner,aid,rec)):return None
    event=rec.get('event_ref');ex=rec.get('experience_ref')
    paths=owner.get('evidence_paths',[])
    old=_one([i for i,p in enumerate(paths) if p.get('event')==parent.get('origin_event_ref')])
    now=_one([i for i,p in enumerate(paths) if p.get('event')==event])
    ep=_one([e for e in owner.get('lived_genesis_episodes',[]) if e.get('event_ref')==event])
    if (old is None or now is None or old>=now or not ep
            or ep.get('actor')!=aid or ep.get('experience_ref')!=ex
            or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':ex})
            or ep.get('actor_felt_attempt')!='WAIT' or ep.get('unfinished_own_activity') is not False
            or ep.get('clock')!=rec.get('clock') or ep.get('location')!=rec.get('location')
            or ep.get('selected_project_refs')!=[]):return None
    options=[q.get('option',{}) for q in rec['comparison_sources']]
    if rec.get('id')!=stable_id('private_rehearsal',{'actor':aid,'event':event,
                                                    'option':options[0].get('rehearsal_id')}):return None
    basis=parent['basis'];matches=[]
    for q in options:
        w=q.get('received_event_memory')
        if (not isinstance(w,dict) or q.get('memory_event_ref')!=parent['origin_event_ref']
                or q.get('memory_experience_ref')!=basis['current_experience_ref']
                or w.get('event_ref')!=parent['origin_event_ref']
                or w.get('sign_ref')!=basis['current_cue_ref']
                or w.get('source_actor')!=exp[KEY]['recipient_ref']
                or q.get('historical_received_cue_refs')!=[basis['current_cue_ref']]
                or q.get('affect_ref') is not None
                or any(k in q for k in ('relation_object','lived_affect_object','affective_motif_object',
                                        'material_investment_object','operative_self_object'))):continue
        matches.append(q)
    q=_one(matches)
    if not q:return None
    return {'expectation_ref':exp['id'],'project_ref':exp['project_id'],
            'origin_event_ref':exp['origin_event'],'current_event_ref':event,
            'current_experience_ref':ex,'current_cue_ref':None,'location':basis['location'],
            'cue_terms':copy(basis['cue_terms']),'object_affect_ref':parent['id'],KEY:copy(exp[KEY]),
            'particular_private_comparison_basis':{
                'comparison_ref':rec['id'],'comparison_digest':digest(rec),
                'selected_memory_ref':q['memory_ref'],'selected_memory_option_ref':q['rehearsal_id'],
                'historical_sign_ref':basis['current_cue_ref'],'parent_digest':digest(parent),
                'private_location':rec['location'],
                'not_new_perception_or_context_transfer':True}}


def particular_private_affect_offers(owner,experience,event):
    if (experience.get('actor')!=owner.get('id') or experience.get('own_action')!='WAIT'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    rec=_one([r for m in owner.get('memories',[]) for r in m.get('private_rehearsals',[])
              if r.get('event_ref')==event and r.get('experience_ref')==experience.get('ref')])
    if not rec or rec.get('location')!=experience.get('location') or rec.get('clock')!=experience.get('clock'):return []
    out=[]
    for exp,parent in comparison_relevant_parents(owner,rec):
        if any(a.get('basis',{}).get('object_affect_ref')==parent.get('id')
               and a.get('origin_event_ref')==event for a in exp['affective_organizations']):continue
        b=_private_affect_basis(owner,exp,parent,rec)
        if b:out.append(b)
        if len(out)>=4:return out
    return out


def _private_affect_standing(owner,exp,aff):
    b=aff.get('basis',{});v=b.get('particular_private_comparison_basis')
    if (not isinstance(v,dict) or aff.get('depth')!=2 or aff.get('actor')!=owner.get('id')
            or aff.get('expectation_ref')!=exp.get('id') or aff.get('project_ref')!=exp.get('project_id')
            or aff.get('origin_event_ref')!=b.get('current_event_ref')
            or not all(_text(aff.get(k)) for k in ('affect_name','personal_sense'))
            or aff.get('course_orientation') not in ('APPROACH','WITHHOLD','NO_DIRECT_TENDENCY')
            or aff.get('id')!=stable_id('activity_affect',{'actor':owner['id'],'basis':b})):return False
    parent=_one([a for a in exp.get('affective_organizations',[]) if a.get('id')==b.get('object_affect_ref')])
    rec=_one([r for m in owner.get('memories',[]) for r in m.get('private_rehearsals',[])
              if r.get('id')==v.get('comparison_ref')])
    return bool(parent and rec and _private_affect_basis(owner,exp,parent,rec)==b)


def particular_affect_stands(owner, exp, aff):
    """Historical standing survives later contradictory appraisals.

    Do not require the old location or the Other currently present; those are
    constraints of later recruitment. Neither may be inferred from standing.
    """
    b=aff.get('basis',{})
    if 'particular_private_comparison_basis' in b:return _private_affect_standing(owner,exp,aff)
    if (not origin_stands(owner,exp) or b.get(KEY)!=exp[KEY]
            or aff.get('actor')!=owner.get('id') or aff.get('expectation_ref')!=exp['id']
            or aff.get('project_ref')!=exp['project_id'] or b.get('project_ref')!=exp['project_id']
            or b.get('expectation_ref')!=exp['id'] or b.get('origin_event_ref')!=exp['origin_event']
            or b.get('current_event_ref')!=aff.get('origin_event_ref')
            or aff.get('depth')!=1 or b.get('object_affect_ref') is not None
            or not isinstance(b.get('location'),str)
            or not all(_text(aff.get(k)) for k in ('affect_name','personal_sense'))
            or aff.get('course_orientation') not in ('APPROACH','WITHHOLD','NO_DIRECT_TENDENCY')
            or aff.get('id')!=stable_id('activity_affect',{'actor':owner['id'],'basis':b})):
        return False
    prior=_one([r for r in exp.get('appraisal_history',[]) if r.get('event')==b.get('appraisal_event_ref')
                and r.get('perceived_cue_ref')==b.get('appraisal_cue_ref')])
    if (not prior or prior.get('appraisal')!=b.get('actor_appraisal')
            or prior.get('appraisal') not in ('ACTOR_INTERPRETS_SUPPORTED','ACTOR_INTERPRETS_DISAPPOINTED','MEANING_UNRESOLVED')
            or prior.get('perceived_cue_ref') not in prior.get('actual_received_sign_refs',[])):return False
    p=received_basis(owner,exp,prior['event'],prior['experience_ref'],prior['perceived_cue_ref'])
    c=received_basis(owner,exp,b.get('current_event_ref'),b.get('current_experience_ref'),b.get('current_cue_ref'))
    if (p is None or c is None or p!=prior.get('particular_address_appraisal_basis')
            or p!=b.get('particular_address_appraisal_basis') or c!=b.get('particular_address_current_basis')
            or c['sign']['ref']==p['sign']['ref']):return False
    paths=owner.get('evidence_paths',[])
    earlier=_one([i for i,q in enumerate(paths) if q.get('event')==p['event']])
    current=_one([i for i,q in enumerate(paths) if q.get('event')==c['event']])
    if earlier is None or current is None or earlier>=current:return False
    if paths[current].get('particular_address_receipt_location_analytic_only')!=b['location']:return False
    matching=sorted(set(c['sign']['tags']) & {t.casefold() for t in exp['anticipated_difference'].get('sign_tags',[])})
    return bool(matching and matching==b.get('cue_terms'))


def annotate_affects(owner, alternatives, location):
    """Project only source-qualified affects for actually offered courses/site.

    Preserve the existing per-course ceiling and chronological projection
    order. Unrelated recent history alone cannot exclude an older source.
    No affect is forced into an action or made globally available.
    """
    by_course={}
    for alt in alternatives:
        alt.pop('particular_address_affective_organizations',None)
        key=_offered_particular_course(alt)
        if key is not None:by_course.setdefault(key,[])
    remaining=set(by_course)
    for exp in reversed(owner.get('expectations',[])):
        if not remaining:break
        key=_retained_particular_course(exp)
        if key not in remaining:continue
        for aff in reversed(exp.get('affective_organizations',[])):
            if aff.get('basis',{}).get('location')!=location or not particular_affect_stands(owner,exp,aff):continue
            by_course[key].append(aff)
            if len(by_course[key])==8:
                remaining.remove(key)
                break
    for alt in alternatives:
        rows=by_course.get(_offered_particular_course(alt),[])
        if rows:alt['particular_address_affective_organizations']=copy(list(reversed(rows)))
