"""Bounded particular-address anticipation, actor-local only.

Existing practical expectation writer and semantic chooser remain authoritative.
No recipient compliance, causal response, current presence, or feeling inferred.
This first slice covers known-source, personally received directed native speech.
"""
from .types import stable_id, copy, digest


KEY = 'particular_address_context'
PATH_KEY = 'particular_address_selection_analytic_only'
SIGN_KEY = 'particular_address_receipts_analytic_only'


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
    row=_one([q for q in path.get(SIGN_KEY,[]) if q.get('ref')==sign])
    raw=_one([q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign])
    if not row or not raw or row.get('source_actor')!=exp[KEY]['recipient_ref']:return None
    tags=sorted(set(t.casefold() for t in raw.get('tags',[]) if type(t) is str))
    expected={'ref':sign,'source_actor':raw.get('source_actor'),'kind':'performed_speak','tags':tags,
              'lexical_acquisition_route':'VOLUNTARILY_ADDRESSED_TO_SELF',
              'utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE',
              'utterance_text_hash':raw.get('utterance_text_hash'),
              'receipt_not_proof_of_reply_or_cause':True}
    if (raw.get('lexical_acquisition_route')!=expected['lexical_acquisition_route']
            or raw.get('utterance_grade')!=expected['utterance_grade']
            or not _text(expected['utterance_text_hash'])):return None
    wished={t.casefold() for t in exp.get('anticipated_difference',{}).get('sign_tags',[]) if type(t) is str}
    if row!=expected or raw.get('kind')!='performed_speak' or not wished.intersection(tags):return None
    return {'context':copy(exp[KEY]),'event':event,'experience_ref':experience_ref,'sign':copy(row),
            'not_actual_response_cause_or_other_intention':True}


def current_basis(owner, exp, experience, event, sign):
    if experience.get('actor')!=owner.get('id'):return None
    b=received_basis(owner,exp,event,experience.get('ref'),sign)
    if b is None:return None
    row=_one([q for q in received_signs(experience) if q['ref']==sign])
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


def annotate_options(owner, alternatives):
    """Attach only to exact currently issued matching alternatives; no score edit."""
    by_course={}
    for exp in owner.get('expectations',[])[-256:]:
        if KEY not in exp or exp.get('state') in (None,'STILL_PENDING'):continue
        row=latest_appraisal(owner,exp)
        if row is None:continue
        ctx=exp[KEY]
        by_course.setdefault((ctx['project_ref'],ctx['recipient_ref']),[]).append({
            'expectation_ref':exp['id'],'state':exp['state'],'context':copy(ctx),
            'appraisal_event_ref':row['event'],'received_sign_ref':row['perceived_cue_ref'],
            'not_prediction_of_current_other_or_conscious_report':True})
    for alt in alternatives:
        alt.pop('particular_address_appraisals',None)
        req=alt.get('world_request') or {};recipient=req.get('addressed_party_ref')
        if (not _text(recipient) or req!={'operation':'SPEAK','addressed_party_ref':recipient,'material_object_ref':None}
                or alt.get('binding_status')=='UNBOUND_PARTY_NOT_PRESENT'):continue
        rows=by_course.get((alt.get('project_id'),recipient),[])
        if rows:alt['particular_address_appraisals']=copy(rows[-12:])
