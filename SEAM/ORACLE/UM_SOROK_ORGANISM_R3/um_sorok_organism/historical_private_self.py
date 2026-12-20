"""A historically acquired self may become an object of own private activity.

This is a reader and issuer of the existing self owner, not another psyche.
An actor remembers lived circumstances; the analytic object is not assumed
to be explicitly known. Only an actually produced, selected private-language
comparison can occasion a qualified change in a particular operative self.
"""
from .types import copy,digest,stable_id
from .organism import ACTIONS

OTHER_OBJECTS=('relation_object','lived_affect_object','affective_motif_object',
               'material_investment_object','operative_self_object')
SPECIAL_MEMORY=('received_event_memory','private_motif_memory','private_product_memory',
                'ordinary_affect_memory')


def _owner(history):
    return history if isinstance(history,dict) else {**vars(history),'id':history.actor}


def _one(rows):
    return rows[0] if len(rows)==1 else None


def _origin(actor,row):
    from .historical_self_organization import (_cross_context_self_standing,
        _historical_pressure_source,_constituted_record_digest,MODES)
    from .historical_formation import _receiving_exercise
    from .expectation_afterlife import _lived_receipt
    aid=actor['id'];op=row.get('operation');ev=row.get('origin_event');ex=row.get('origin_experience_ref')
    loc=row.get('location')
    if (row.get('actor')!=aid or type(op) is not str or op not in ACTIONS
            or type(loc) is not str or type(ev) is not str or type(ex) is not str
            or type(row.get('orientation_mode')) is not str or row['orientation_mode'] not in MODES
            or type(row.get('claim')) is not str or not row['claim'].strip()
            or row.get('not_an_objectively_true_personality') is not True
            or row.get('not_an_omnipotent_executive') is not True):return None
    ep=_receiving_exercise(actor,ev,ex);receipt=_lived_receipt(actor,ev,ex)
    if not ep or not receipt or ep.get('actor_felt_attempt')!=op or ep.get('location')!=loc:return None
    if 'cross_context_self_basis' in row:
        if not _cross_context_self_standing(actor,row):return None
        ancestry={'kind':'CROSS_CONTEXT_SELF','basis_digest':digest(row['cross_context_self_basis'])}
    else:
        source=_one([o for o in actor.get('historical_orientations',[])
            if o.get('id')==row.get('source_orientation_ref') and o.get('actor')==aid])
        if (not source or source.get('origin_event')!=row.get('source_event')
                or source.get('operation')!=op or source.get('location')!=loc
                or type(source.get('origin_clock')) is not int or source['origin_clock']>=ep['clock']
                or source.get('recurrent_livelihood_ground')
                or row.get('id')!=stable_id('operative_self',{'actor':aid,'source':source['id'],
                    'later_event':ev,'operation':op})):return None
        # This bounded generic entrance is deliberately limited to ordinary
        # local source practice. Specialized work/dependency owners are not
        # collapsed into a generic memory of self.
        prior=_historical_pressure_source(actor,source,loc,op,source['origin_clock'])
        if not prior:return None
        ancestry={'kind':'LOCAL_PRACTICED_SELF','orientation_origin':prior}
    return {'self_ref':row['id'],'self_constitution_digest':_constituted_record_digest(row),
        'origin_event_ref':ev,'origin_experience_ref':ex,'origin_clock':ep['clock'],
        'origin_location':loc,'operation':op,'origin_episode_ref':ep['id'],
        'origin_episode_digest':digest(ep),'origin_path_digest':digest(receipt[0]),
        'ancestry':ancestry,'not_current_activation_or_verified_self_explanation':True}


def historical_self_object(history,memory,self_ref):
    """An exact founding memory, not browsing hidden self records."""
    a=_owner(history);rows=a.get('self_model',{}).get('operative',[])
    row=_one([q for q in rows if q.get('id')==self_ref])
    if (not row or type(memory.get('id')) is not str or any(k in memory for k in SPECIAL_MEMORY)
            or memory.get('origin')!=[row.get('origin_event')]
            or memory.get('experience')!=row.get('origin_experience_ref')):return None
    origin=_origin(a,row)
    if not origin:return None
    from .expectation_afterlife import _lived_receipt
    path,ep=_lived_receipt(a,origin['origin_event_ref'],origin['origin_experience_ref'])
    terms=memory.get('cue_terms')
    if type(terms) is not list or any(type(t) is not str for t in terms):return None
    signs=[q for q in path.get('lived_affect_signs_analytic_only',[])
        if q.get('source_actor')==a['id'] and q.get('kind')=='performed_'+origin['operation'].lower()
        and q.get('ref') in path.get('received_cue_refs',[]) and q.get('ref') in ep.get('received_sign_refs',[])
        and set(terms)&set(q.get('tags',[]))]
    sign=_one(signs)
    if not sign:return None
    return {**origin,'founding_memory_ref':memory['id'],'founding_sign_ref':sign['ref']}


def _record(actor,event,experience):
    return _one([q for m in actor.get('memories',[]) for q in m.get('private_rehearsals',[])
        if q.get('actor')==actor['id'] and q.get('event_ref')==event and q.get('experience_ref')==experience
        and q.get('realization_mode')=='ACTOR_LIMITED_SELF_LANGUAGE'])


def _basis(actor,row,event,experience):
    from .reflective_regulation import private_comparison_standing,received_event_memory_standing
    from .historical_formation import _receiving_exercise
    from .expectation_afterlife import _lived_receipt
    rec=_record(actor,event,experience)
    if not rec or not private_comparison_standing(actor,actor['id'],rec):return None
    ep=_receiving_exercise(actor,event,experience);receipt=_lived_receipt(actor,event,experience)
    if (not ep or not receipt or ep.get('actor_felt_attempt')!='WAIT'
            or ep.get('clock')!=rec.get('clock') or ep.get('location')!=rec.get('location')
            or ep.get('selected_project_refs')!=[]):return None
    opts=[q['option'] for q in rec['comparison_sources']]
    objects=[o for o in opts if 'operative_self_object' in o]
    if len(objects)!=1:return None
    target=objects[0];other=next(o for o in opts if o is not target)
    if (target.get('affect_ref') is not None or other.get('affect_ref') is not None
            or any(k in target for k in OTHER_OBJECTS if k!='operative_self_object')
            or any(k in other for k in OTHER_OBJECTS)
            or other.get('private_motif_memory') or other.get('ordinary_affect_memory')
            or other.get('private_product_memory')):return None
    obj=target['operative_self_object']
    if type(obj) is not dict or obj.get('self_ref')!=row.get('id'):return None
    m=_one([q for q in actor.get('memories',[]) if q.get('id')==target.get('memory_ref')])
    if not m or historical_self_object(actor,m,row['id'])!=obj or obj['origin_clock']>=ep['clock']:return None
    other_m=_one([q for q in actor.get('memories',[]) if q.get('id')==other.get('memory_ref')])
    if not other_m:return None
    if 'received_event_memory' in other:
        if not received_event_memory_standing(actor,actor['id'],other_m):return None
        witness={'kind':'ACTUALLY_RECEIVED_EVENT','receipt':copy(other_m['received_event_memory'])}
        if witness['receipt']['clock']>=ep['clock']:return None
    else:
        other_ep=_receiving_exercise(actor,other.get('memory_event_ref'),other.get('memory_experience_ref'))
        if not other_ep or other_ep['clock']>=ep['clock']:return None
        witness={'kind':'OWN_ELECTED_PERFORMED_ACTIVITY','episode_ref':other_ep['id'],
                 'episode_digest':digest(other_ep),'clock':other_ep['clock']}
    return {'actor':actor['id'],'self_ref':row['id'],'operative_self_object':copy(obj),
        'comparison_ref':rec['id'],'comparison_digest':digest(rec),'event_ref':event,
        'experience_ref':experience,'clock':ep['clock'],'reflection_location':ep['location'],
        'interval_episode_digest':digest(ep),'interval_path_digest':digest(receipt[0]),
        'companion_memory_ref':other_m['id'],'companion_witness':witness,
        'not_public_speech_causal_self_knowledge_or_imported_permission':True}


def private_self_revision_standing(actor,row,revision):
    b=revision.get('private_self_revision_basis');source=revision.get('source')
    return (type(b) is dict and type(source) is dict
        and source.get('kind')=='ACTOR_FELT_OPERATION' and source.get('operation')=='WAIT'
        and type(revision.get('mode')) is str and revision['mode'] in ('INHIBIT','OPPOSE','REINSTATE')
        and _basis(actor,row,revision.get('event'),revision.get('experience_ref'))==b)


def possible_private_self_reconstitutions(actor,experience,event_ref):
    from .historical_self_organization import project_qualified_self_model,_polarities
    selection=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=actor['id'] or experience.get('participated') is not True
            or experience.get('own_action')!='WAIT' or experience.get('status')!='PERFORMED'
            or selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or selection.get('actor')!=actor['id'] or selection.get('selected_project_refs')!=[]):return []
    rec=_record(actor,event_ref,experience.get('ref'))
    if not rec:return []
    # Read the selected actual object; do not search every latent self.
    ids=[q['option']['operative_self_object']['self_ref'] for q in rec.get('comparison_sources',[])
        if isinstance(q.get('option',{}).get('operative_self_object'),dict)
        and type(q['option']['operative_self_object'].get('self_ref')) is str]
    if len(ids)!=1:return []
    row=_one([q for q in project_qualified_self_model(actor).get('operative',[]) if q.get('id')==ids[0]])
    if not row:return []
    b=_basis(actor,row,event_ref,experience['ref'])
    if not b:return []
    revs=row.get('revisions',[])
    return [{'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION','self_organization_ref':row['id'],
        'revision_mode':mode,'private_self_revision_basis':copy(b)} for mode in ('INHIBIT','OPPOSE','REINSTATE')
        if _polarities(row)!=_polarities({**row,'revisions':revs+[{'mode':mode}]})]


def private_self_affect_source(owner,event,experience,comparison_ref):
    """Optional independent valuation of a historically constituted self.

    The same qualified private activity may occasion a revision, a valuation,
    both, or neither. The valuation retains its exact historical object even
    if that object's current pressure has subsequently been inhibited.
    """
    a=_owner(owner);rec=_record(a,event,experience)
    if not rec or rec.get('id')!=comparison_ref:return None
    opts=[q.get('option',{}) for q in rec.get('comparison_sources',[])]
    targets=[q.get('operative_self_object') for q in opts if type(q.get('operative_self_object')) is dict]
    if len(targets)!=1:return None
    obj=targets[0]
    row=_one([q for q in a.get('self_model',{}).get('operative',[]) if q.get('id')==obj.get('self_ref')])
    if not row:return None
    b=_basis(a,row,event,experience)
    if not b:return None
    from .expectation_afterlife import _lived_receipt
    receipt=_lived_receipt(a,obj['origin_event_ref'],obj['origin_experience_ref'])
    if not receipt:return None
    path,ep=receipt
    s=_one([q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==obj['founding_sign_ref']
        and q.get('source_actor')==a['id'] and q.get('kind')=='performed_'+obj['operation'].lower()])
    if not s:return None
    terms=sorted({t.lower() for t in s.get('tags',[]) if type(t) is str and t})
    if not terms:return None
    scope={'self_ref':row['id'],'location':obj['origin_location'],'operation':obj['operation'],
           'founding_sign_kind':s['kind'],'founding_sign_terms':terms,
           'not_automatic_change_of_the_self_or_transfer_of_means':True}
    return {'private_self_comparison_basis':b,'operative_self_object':copy(obj),
            'self_affect_scope':scope,'cue_terms':sorted(set([s['kind'].lower(),*terms])),
            'not_automatic_self_revision_or_conscious_knowledge':True}


def self_affect_solicited(form,access,historical_currents):
    """A particular self or personally received own sign, never generic words.

    The ordinary qualified associative routes remain separate. This direct
    route neither grants a world action nor assumes the self is conscious.
    """
    b=(form.get('lived_affect') or {}).get('basis',{})
    scope=b.get('self_affect_scope')
    if type(scope) is not dict or scope.get('location')!=access.location:return False
    if any(q.get('kind')=='HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE'
            and q.get('source_family')=='ACQUIRED_SELF_ORGANIZATION'
            and q.get('ref')==scope.get('self_ref') and q.get('action')==scope.get('operation')
            for q in historical_currents):return True
    terms=set(scope.get('founding_sign_terms',[]))
    return any(q.get('source_actor')==access.actor and q.get('kind')==scope.get('founding_sign_kind')
            and terms & {t.lower() for t in q.get('tags',[]) if type(t) is str}
            for q in access.cues)


def selected_private_self_object(experience,self_ref):
    """Keep this particular selected object in its actual private owner.

    An unsuccessful, silent or legacy comparison must not silently become a
    generic revision of its selected self. Independently lived revisions of
    other selves or at other occasions remain separate native possibilities.
    """
    selected=(experience.get('own_practical_selection') or {}).get('private_rehearsal')
    if type(selected) is not dict:return False
    return any(type(o) is dict and type(o.get('operative_self_object')) is dict
        and o['operative_self_object'].get('self_ref')==self_ref
        for o in (selected.get('option'),selected.get('companion')))


def _self_affect_carriers(actor,affect_ref,self_ref,location,operation,clock):
    from .expectation_afterlife import lived_affect_standing
    from .historical_self_organization import _constituted_record_digest
    form=actor.get('forms',{}).get(affect_ref)
    row=_one([q for q in actor.get('self_model',{}).get('operative',[]) if q.get('id')==self_ref])
    if not form or not row or not _origin(actor,row):return None
    a=form.get('lived_affect');scope=(a or {}).get('basis',{}).get('self_affect_scope')
    if (not a or type(scope) is not dict or scope.get('self_ref')!=self_ref
            or scope.get('location')!=location or scope.get('operation')!=operation
            or row.get('location')!=location or row.get('operation')!=operation
            or type(a['basis'].get('clock')) is not int or a['basis']['clock']>clock
            or not lived_affect_standing(actor,form)):return None
    return {'affect_ref':affect_ref,'affect_constitution_digest':digest(a),
            'self_ref':self_ref,'self_constitution_digest':_constituted_record_digest(row)}


def _addressed_affect_carriers(actor,affect_ref,location,clock):
    """A social valuation may be operative without its self being active.

    Retain the self as historical object, and the exact Other as context,
    not a claim about that Other's private psychology or participation.
    """
    from .expectation_afterlife import lived_affect_standing
    from .historical_self_organization import _constituted_record_digest
    form=actor.get('forms',{}).get(affect_ref)
    a=form.get('lived_affect') if isinstance(form,dict) else None
    b=a.get('basis') if isinstance(a,dict) else None
    scope=b.get('addressed_self_affect_scope') if isinstance(b,dict) else None
    if (type(scope) is not dict or b.get('source_kind')!='ADDRESSED_SELF_ENCOUNTER'
            or form.get('actor')!=actor['id'] or form.get('id')!=affect_ref
            or scope.get('location')!=location or type(scope.get('other_ref')) is not str
            or scope['other_ref']==actor['id'] or type(b.get('clock')) is not int
            or b['clock']>clock or not lived_affect_standing(actor,form)):return None
    row=_one([q for q in actor.get('self_model',{}).get('operative',[]) if q.get('id')==scope.get('self_ref')])
    if not row or not _origin(actor,row):return None
    return {'affect_ref':affect_ref,'affect_constitution_digest':digest(a),
            'self_ref':row['id'],'self_constitution_digest':_constituted_record_digest(row),
            'addressed_scope':copy(scope)}


def freeze_self_affect_exercise(actor,prior,experience,event_ref):
    """Actual local activity under recruited self-affect or addressed valuation."""
    sel=experience.get('own_practical_selection') or {};aid=actor['id']
    op=experience.get('own_action');loc=experience.get('location');clock=experience.get('clock');before=prior.get('clock')
    if (experience.get('actor')!=aid or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True or sel.get('actor')!=aid
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial') is not None
            or type(sel.get('option_id')) is not str or type(clock) is not int or type(before) is not int
            or before>=clock or sel.get('as_of_clock')!=before or prior.get('location')!=loc
            or type(op) is not str or op not in ACTIONS):return []
    signs=[q for q in experience.get('perceived_cues',[]) if q.get('kind')=='performed_'+op.lower()
           and q.get('source_actor')==aid and type(q.get('id')) is str]
    sign=_one(signs)
    if not sign:return []
    currents=prior.get('currents',[]);out=[]
    for ref in prior.get('recruited_form_refs',[]):
        form=actor.get('forms',{}).get(ref,{})
        affect_basis=form.get('lived_affect',{}).get('basis',{})
        scope=affect_basis.get('self_affect_scope')
        social=affect_basis.get('addressed_self_affect_scope')
        if type(social) is dict and scope is None:
            if (sel.get('selected_project_refs')!=[]
                    or not any(q.get('kind')=='LIVED_AFFECT_CURRENT' and q.get('ref')==ref
                        and q.get('directly_recruited') is True for q in currents)):continue
            request=sel.get('world_request')
            if type(request) is not dict or request.get('operation')!=op:continue
            carriers=_addressed_affect_carriers(actor,ref,loc,before)
            if not carriers:continue
            other=carriers['addressed_scope']['other_ref']
            presence=_one([q for q in experience.get('perceived_cues',[])
                if q.get('kind')=='coactor_present' and q.get('source_actor')==other
                and type(q.get('id')) is str and q['id']!=sign['id']])
            if not presence:continue
            row={'actor':aid,'event_ref':event_ref,'experience_ref':experience['ref'],'clock':clock,
                 'as_of_clock':before,'location':loc,'operation':op,'option_ref':sel['option_id'],
                 'own_received_sign_ref':sign['id'],'carriers':carriers,
                 'addressed_company':{'other_ref':other,'presence_sign_ref':presence['id']},
                 'not_proved_causal_use_or_automatic_mediation':True}
            out.append({'id':stable_id('self_affect_exercise',row),**row})
            continue
        if type(scope) is not dict:continue
        target=scope.get('self_ref')
        modes=sorted({q.get('polarity') for q in currents
            if q.get('kind')=='HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE'
            and q.get('source_family')=='ACQUIRED_SELF_ORGANIZATION' and q.get('ref')==target
            and q.get('action')==op and q.get('polarity') in ('APPROACH','WITHHOLD')})
        if not modes or not any(q.get('kind')=='LIVED_AFFECT_CURRENT' and q.get('ref')==ref
                and q.get('directly_recruited') is True for q in currents):continue
        carriers=_self_affect_carriers(actor,ref,target,loc,op,before)
        if not carriers:continue
        row={'actor':aid,'event_ref':event_ref,'experience_ref':experience['ref'],'clock':clock,
             'as_of_clock':before,'location':loc,'operation':op,'option_ref':sel['option_id'],
             'own_received_sign_ref':sign['id'],'carriers':carriers,'self_polarities':modes,
             'not_proved_causal_use_or_automatic_mediation':True}
        out.append({'id':stable_id('self_affect_exercise',row),**row})
    return out[:8]


def _self_affect_exercise_basis(owner,event,experience,receipt_ref):
    from .historical_formation import _receiving_exercise
    from .expectation_afterlife import _lived_receipt
    a=_owner(owner);receipt=_lived_receipt(a,event,experience);ep=_receiving_exercise(a,event,experience)
    if not receipt or not ep:return None
    path,e=receipt
    row=_one([q for q in path.get('self_affect_exercises_analytic_only',[]) if q.get('id')==receipt_ref])
    if not row or row.get('actor')!=a['id'] or row.get('event_ref')!=event or row.get('experience_ref')!=experience:return None
    before=row.get('as_of_clock');clock=row.get('clock');op=row.get('operation');loc=row.get('location')
    if (type(before) is not int or type(clock) is not int or before>=clock
            or ep['clock']!=clock or ep.get('location')!=loc or ep.get('actor_felt_attempt')!=op
            or ep.get('selected_practical_option_ref')!=row.get('option_ref')
            or row.get('not_proved_causal_use_or_automatic_mediation') is not True
            or row.get('id')!=stable_id('self_affect_exercise',{k:v for k,v in row.items() if k!='id'})):return None
    carriers=row.get('carriers');sign=row.get('own_received_sign_ref')
    if (type(op) is not str or op not in ACTIONS or type(carriers) is not dict
            or sign not in path.get('received_cue_refs',[]) or sign not in e.get('received_sign_refs',[])
            or not any(q.get('ref')==sign and q.get('kind')=='performed_'+op.lower()
                and q.get('source_actor')==a['id'] for q in path.get('lived_affect_signs_analytic_only',[]))):return None
    if 'addressed_company' in row:
        company=row['addressed_company']
        if (type(company) is not dict or 'self_polarities' in row
                or ep.get('selected_project_refs')!=[]
                or carriers.get('affect_ref') not in path.get('pre_event_affective_recruitment_analytic_only',[])
                or _addressed_affect_carriers(a,carriers.get('affect_ref'),loc,before)!=carriers):return None
        other=carriers['addressed_scope']['other_ref'];presence=company.get('presence_sign_ref')
        if (company!={'other_ref':other,'presence_sign_ref':presence} or type(presence) is not str
                or presence==sign or presence not in path.get('received_cue_refs',[])
                or presence not in e.get('received_sign_refs',[])
                or not _one([q for q in path.get('lived_affect_signs_analytic_only',[])
                    if q.get('ref')==presence and q.get('kind')=='coactor_present' and q.get('source_actor')==other])
                or not _one([q for q in ep.get('personally_perceived_sign_sources',[])
                    if q.get('cue_ref')==presence and q.get('kind')=='coactor_present' and q.get('source_actor')==other])):return None
    else:
        modes=row.get('self_polarities')
        if (modes not in (['APPROACH'],['WITHHOLD'],['APPROACH','WITHHOLD'])
                or _self_affect_carriers(a,carriers.get('affect_ref'),carriers.get('self_ref'),loc,op,before)!=carriers):return None
    return {'receipt':copy(row),'episode_ref':ep['id'],'episode_digest':digest(ep),'path_digest':digest(path),
            'no_automatic_polarity_or_permission':True}


def possible_self_affect_mediations(actor,experience,event_ref):
    from .expectation_afterlife import _lived_receipt
    selection=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True or selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'):return []
    receipt=_lived_receipt(actor,event_ref,experience.get('ref'))
    if not receipt:return []
    out=[]
    for row in receipt[0].get('self_affect_exercises_analytic_only',[]):
        b=_self_affect_exercise_basis(actor,event_ref,experience['ref'],row['id'])
        if not b:continue
        sign=row['own_received_sign_ref']
        if not any(c.get('id')==sign for c in experience.get('perceived_cues',[])):continue
        for mode in ('APPROACH','WITHHOLD','AMBIVALENT'):
            out.append({'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':row['operation'],
                'orientation_mode':mode,'perceived_cue_ref':sign,'self_affect_mediation_basis':copy(b)})
        if len(out)>=9:break
    return out


def project_self_affect_mediations(constitution,access,active_forms):
    from .historical_self_organization import _polarities,MODES
    from .organism import eligible
    out=[];refs=[];actor=_owner(constitution)
    for row in actor.get('historical_orientations',[]):
        if row.get('acquisition')!='LIVED_SELF_AFFECT_MEDIATION' or row.get('actor')!=access.actor:continue
        b=row.get('self_affect_mediation_basis');receipt=(b or {}).get('receipt',{})
        op=row.get('operation');loc=row.get('location');ev=row.get('origin_event');ex=row.get('origin_experience_ref')
        if (type(b) is not dict or row.get('orientation_mode') not in MODES or type(op) is not str
                or op not in ACTIONS or loc!=access.location or receipt.get('location')!=loc
                or receipt.get('operation')!=op or row.get('origin_clock')!=receipt.get('clock')
                or row.get('id')!=stable_id('historical_orientation',{'actor':access.actor,'event':ev,'operation':op})
                or row.get('source',{}).get('ref')!=receipt.get('own_received_sign_ref')
                or receipt.get('carriers',{}).get('affect_ref') not in active_forms
                or not eligible(constitution.body,op)[0]
                or _self_affect_exercise_basis(actor,ev,ex,receipt.get('id'))!=b):continue
        company=receipt.get('addressed_company')
        if company is not None and not any(c.get('kind')=='coactor_present'
                and c.get('source_actor')==company['other_ref'] for c in access.cues):continue
        refs.append(row['id'])
        for mode in _polarities(row):
            out.append({'kind':'HISTORICALLY_RECRUITED_SELF_AFFECT_MEDIATION','ref':row['id'],
                'source_family':'SELF_AFFECT_MEDIATION','action':op,'polarity':mode,
                'affect_ref':receipt['carriers']['affect_ref'],'self_ref':receipt['carriers']['self_ref'],
                **({'addressed_company_ref':company['other_ref'],'not_joint_activity_or_other_mind':True} if company else {}),
                'origin_event':ev,'not_conscious_intent':True,'not_a_new_project':True,
                'not_automatic_polarity_or_permission':True,'grade':'SOURCEFREE_RESEARCH_PROVISIONAL'})
    return {'currents':out,'readset':refs}


def freeze_addressed_self_expression(actor,experience,event_ref,speech_product_receipt):
    """Conserve only own enacted address or personally received directed words.

    The receiver's receipt is not evidence of a response to an earlier
    utterance. No claim of assent, shared meaning, privacy or comprehension.
    """
    aid=actor['id'];ex=experience.get('ref');clock=experience.get('clock');loc=experience.get('location')
    if (experience.get('actor')!=aid or type(ex) is not str or type(clock) is not int
            or type(loc) is not str or type(event_ref) is not str):return []
    sel=experience.get('own_practical_selection') or {}
    address=sel.get('selected_speech_address') or {}
    out=[]
    for q in experience.get('perceived_cues',[]):
        words=q.get('spoken_text');sign=q.get('id');source=q.get('source_actor')
        if (q.get('kind')!='performed_speak' or q.get('utterance_grade')!='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
                or type(sign) is not str or type(words) is not str or not words.strip()
                or len(words)>500 or q.get('utterance_text_hash')!=digest(words)
                or q.get('location')!=loc or q.get('clock')!=clock):continue
        route=q.get('lexical_acquisition_route')
        if route=='OWN_ADDRESSED_SPEECH':
            other=address.get('recipient')
            if (source!=aid or type(other) is not str or other==aid
                    or experience.get('own_action')!='SPEAK' or experience.get('status')!='PERFORMED'
                    or experience.get('participated') is not True
                    or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
                    or sel.get('selected_project_refs')!=[] or address.get('option_ref')!=sel.get('option_id')
                    or not isinstance(speech_product_receipt,dict)
                    or speech_product_receipt.get('actual_utterance_ref')!=sign
                    or speech_product_receipt.get('actual_words_digest')!=digest(words)):continue
            fields={'other_ref':other,'kind':'OWN_SELECTED_PRIVATE_PRODUCT_ADDRESS',
                    'option_ref':sel['option_id'],'product_speech_digest':digest(speech_product_receipt)}
        elif route=='VOLUNTARILY_ADDRESSED_TO_SELF':
            if (type(source) is not str or source==aid or experience.get('own_action') is not None
                    or experience.get('status')!='OBSERVED'):continue
            fields={'other_ref':source,'kind':'RECEIVED_ADDRESS_FROM_OTHER'}
        else:continue
        b={'actor':aid,'event_ref':event_ref,'experience_ref':ex,'clock':clock,'location':loc,
           'sign_ref':sign,'words_digest':digest(words),**fields,
           'not_response_to_prior_words_or_other_mind':True}
        out.append({'id':stable_id('addressed_self_expression',b),**b})
    return out


def _addressed_expression_standing(actor,path,row):
    if type(row) is not dict:return False
    aid=actor['id'];kind=row.get('kind');other=row.get('other_ref');sign=row.get('sign_ref')
    if (row.get('actor')!=aid or row.get('event_ref')!=path.get('event')
            or row.get('experience_ref')!=path.get('experience_ref')
            or type(row.get('clock')) is not int or type(row.get('location')) is not str
            or type(other) is not str or other==aid or type(sign) is not str
            or type(row.get('words_digest')) is not str
            or row.get('not_response_to_prior_words_or_other_mind') is not True
            or row.get('id')!=stable_id('addressed_self_expression',{k:v for k,v in row.items() if k!='id'})
            or sign not in path.get('received_cue_refs',[])):return False
    source=aid if kind=='OWN_SELECTED_PRIVATE_PRODUCT_ADDRESS' else other
    signs=[q for q in path.get('lived_affect_signs_analytic_only',[])
           if q.get('ref')==sign and q.get('kind')=='performed_speak' and q.get('source_actor')==source]
    if len(signs)!=1:return False
    if kind=='RECEIVED_ADDRESS_FROM_OTHER':
        from .reflective_regulation import _received_event_memory_witness
        received=_received_event_memory_witness(actor,aid,{'origin':[row['event_ref']],
            'experience':row['experience_ref']},sign)
        return bool(received and received['clock']==row['clock'] and received['location']==row['location']
                    and received['source_actor']==other)
    if kind!='OWN_SELECTED_PRIVATE_PRODUCT_ADDRESS':return False
    from .historical_formation import _receiving_exercise
    ep=_receiving_exercise(actor,row['event_ref'],row['experience_ref'])
    speech=path.get('own_private_language_speech_analytic_only')
    return bool(ep and ep['clock']==row['clock'] and ep['location']==row['location']
                and ep.get('actor_felt_attempt')=='SPEAK' and ep.get('selected_project_refs')==[]
                and ep.get('selected_practical_option_ref')==row.get('option_ref')
                and sign in ep.get('received_sign_refs',[])
                and isinstance(speech,dict) and speech.get('actual_utterance_ref')==sign
                and speech.get('actual_words_digest')==row['words_digest']
                and digest(speech)==row.get('product_speech_digest'))


def _addressed_private_self_basis(actor,selfrow,prior_path,prior,current_path,current):
    from .reflective_regulation import (_product_local_source,private_product_memory_standing,
        _comparison_source_witness)
    if (prior.get('kind')!='OWN_SELECTED_PRIVATE_PRODUCT_ADDRESS' or current.get('kind')!='RECEIVED_ADDRESS_FROM_OTHER'
            or not _addressed_expression_standing(actor,prior_path,prior)
            or not _addressed_expression_standing(actor,current_path,current)
            or prior['other_ref']!=current['other_ref'] or prior['location']!=current['location']
            or prior['clock']>=current['clock']):return None
    speech=prior_path['own_private_language_speech_analytic_only'];source=speech.get('source')
    if type(source) is not dict or source.get('actor')!=actor['id']:return None
    m=_one([q for q in actor.get('memories',[]) if q.get('id')==source.get('memory_ref')])
    if not m or not private_product_memory_standing(actor,actor['id'],m):return None
    prod=_product_local_source(actor,actor['id'],m,source.get('comparison_ref'))
    if (not prod or prod[1].get('realization_mode')!='ACTOR_LIMITED_SELF_LANGUAGE'
            or digest(prod[1])!=source.get('product_digest') or prod[1]['clock']>=prior['clock']
            or source.get('as_of_clock')!=prior['clock']-1 or source.get('location')!=prior['location']
            or source.get('content_digest')!=digest(m.get('content'))):return None
    source_basis={k:copy(v) for k,v in source.items() if k not in ('option_id','remembered_content','not_public_or_verified_truth')}
    witness=source.get('memory_witness') or {};option=witness.get('option') or {}
    if (source.get('option_id')!=stable_id('private_language_speech_source',source_basis)
            or option.get('memory_ref')!=m['id'] or option.get('as_of_clock')!=source['as_of_clock']
            or option.get('location')!=source['location']
            or _comparison_source_witness(actor,actor['id'],option)!=witness):return None
    private=_basis(actor,selfrow,prod[1]['event_ref'],prod[1]['experience_ref'])
    if not private or private['comparison_ref']!=prod[1]['id']:return None
    return {'actor':actor['id'],'self_ref':selfrow['id'],'private_self_basis':private,
        'own_address':copy(prior),'own_address_path_digest':digest(prior_path),
        'received_later_address':copy(current),'received_address_path_digest':digest(current_path),
        'not_necessarily_a_reply_assent_or_shared_meaning':True}


def addressed_private_self_revision_standing(actor,row,rev):
    b=rev.get('addressed_private_self_revision_basis');source=rev.get('source')
    if (type(b) is not dict or type(source) is not dict or type(rev.get('mode')) is not str
            or rev['mode'] not in ('INHIBIT','OPPOSE','REINSTATE')):return False
    prior=b.get('own_address');current=b.get('received_later_address')
    if type(prior) is not dict or type(current) is not dict:return False
    if (rev.get('event')!=current.get('event_ref') or rev.get('experience_ref')!=current.get('experience_ref')
            or source.get('kind')!='ACTOR_RECEIVED_SIGNAL' or source.get('ref')!=current.get('sign_ref')):return False
    paths=actor.get('evidence_paths',[])
    pp=_one([p for p in paths if p.get('event')==prior.get('event_ref') and p.get('experience_ref')==prior.get('experience_ref')])
    cp=_one([p for p in paths if p.get('event')==current.get('event_ref') and p.get('experience_ref')==current.get('experience_ref')])
    if (not pp or not cp or pp.get('addressed_self_expression_analytic_only',[]).count(prior)!=1
            or cp.get('addressed_self_expression_analytic_only',[]).count(current)!=1):return False
    return _addressed_private_self_basis(actor,row,pp,prior,cp,current)==b


def addressed_self_encounter_bases(owner,event_ref,experience_ref,*,address_ref=None,sign_ref=None):
    """The encounter can be valued independently of revising the self.

    Use the same exact social source reader; an exact historical lookup
    is not restricted to the newest bounded offers.
    """
    actor=_owner(owner);paths=actor.get('evidence_paths',[])
    cp=_one([p for p in paths if p.get('event')==event_ref and p.get('experience_ref')==experience_ref])
    if not cp:return []
    current=[q for q in cp.get('addressed_self_expression_analytic_only',[])
             if q.get('kind')=='RECEIVED_ADDRESS_FROM_OTHER' and (sign_ref is None or q.get('sign_ref')==sign_ref)
             and _addressed_expression_standing(actor,cp,q)]
    if not current:return []
    if (len({q['id'] for q in current})!=len(current)
            or (sign_ref is not None and len(current)!=1)):return []
    if address_ref is not None:
        if sum(q.get('id')==address_ref for p in paths
               for q in p.get('addressed_self_expression_analytic_only',[]) if type(q) is dict)!=1:return []
    # Join the exact selected product to its self-object, rather than
    # testing every latent self against every historical conversation.
    selves={}
    for row in actor.get('self_model',{}).get('operative',[]):
        ident=row.get('id')
        if type(ident) is str:selves[ident]=row if ident not in selves else None
    products={}
    for m in actor.get('memories',[]):
        for rec in m.get('private_rehearsals',[]):
            ident=rec.get('id')
            if type(ident) is str:products[ident]=rec if ident not in products else None
    out=[];seen=set()
    for c in current:
        for pp in reversed(paths):
            for prior in pp.get('addressed_self_expression_analytic_only',[]):
                if (prior.get('kind')!='OWN_SELECTED_PRIVATE_PRODUCT_ADDRESS'
                        or (address_ref is not None and prior.get('id')!=address_ref)
                        or prior.get('other_ref')!=c['other_ref'] or prior.get('location')!=c['location']):continue
                speech=pp.get('own_private_language_speech_analytic_only')
                if type(speech) is not dict or type(speech.get('source')) is not dict:continue
                ref=speech['source'].get('comparison_ref')
                if type(ref) is not str:continue
                rec=products.get(ref)
                if not rec:continue
                ids=[q['option']['operative_self_object'].get('self_ref') for q in rec.get('comparison_sources',[])
                     if type(q.get('option',{}).get('operative_self_object')) is dict]
                if len(ids)!=1 or type(ids[0]) is not str or ids[0] in seen:continue
                row=selves.get(ids[0])
                if not row:continue
                b=_addressed_private_self_basis(actor,row,pp,prior,cp,c)
                if not b:continue
                seen.add(row['id']);out.append(b)
                if address_ref is None and len(out)>=8:return out
    return out


def possible_addressed_private_self_reconstitutions(actor,experience,event_ref):
    from .historical_self_organization import project_qualified_self_model,_polarities
    if (experience.get('actor')!=actor['id'] or experience.get('own_action') is not None
            or experience.get('status')!='OBSERVED'):return []
    bases=addressed_self_encounter_bases(actor,event_ref,experience.get('ref'))
    if not bases:return []
    rows=project_qualified_self_model(actor).get('operative',[]);out=[]
    for b in bases:
        row=_one([q for q in rows if q.get('id')==b['self_ref']])
        if not row:continue
        revs=row.get('revisions',[])
        for mode in ('INHIBIT','OPPOSE','REINSTATE'):
            if _polarities(row)==_polarities({**row,'revisions':revs+[{'mode':mode}]}):continue
            out.append({'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION','self_organization_ref':row['id'],
                'revision_mode':mode,'perceived_cue_ref':b['received_later_address']['sign_ref'],
                'addressed_private_self_revision_basis':copy(b)})
        if len(out)>=8:return out[:8]
    return out


def addressed_self_affect_source(owner,event,experience,sign,address_ref):
    if type(address_ref) is not str or type(sign) is not str:return None
    a=_owner(owner)
    b=_one(addressed_self_encounter_bases(a,event,experience,address_ref=address_ref,sign_ref=sign))
    if not b:return None
    received=b['received_later_address']
    return {'addressed_self_encounter':b,
            'addressed_self_affect_scope':{'self_ref':b['self_ref'],'other_ref':received['other_ref'],
                'location':received['location'],'not_other_mind_or_necessary_reply':True},
            'cue_terms':['coactor','performed_speak',received['other_ref'].lower()],
            'not_automatic_self_revision_or_relational_permission':True}


def addressed_self_affect_available(form,access):
    b=(form.get('lived_affect') or {}).get('basis',{})
    remembered=b.get('remembered_addressed_affect_scope')
    if remembered is not None:
        return (type(remembered) is dict and remembered.get('location')==access.location
            and not any(c.get('kind')=='coactor_present' and c.get('source_actor')==remembered.get('other_ref')
                        for c in access.cues))
    scope=b.get('addressed_self_affect_scope')
    if scope is None:return True
    return (type(scope) is dict and scope.get('location')==access.location
            and any(c.get('kind')=='coactor_present' and c.get('source_actor')==scope.get('other_ref')
                    for c in access.cues))



def addressed_affect_memory_object(owner,memory,form_ref):
    """Only an accessible-source option for the exact addressed encounter.

    A received memory is not an own practical episode. This bounded object
    family neither manufactures one nor treats any recalled speech as affect.
    Current access is checked by the ordinary comparison option issuer.
    """
    from .reflective_regulation import received_event_memory_standing
    from .expectation_afterlife import lived_affect_standing,_lived_affect_object
    a=_owner(owner);received=memory.get('received_event_memory')
    f=a.get('forms',{}).get(form_ref);aff=f.get('lived_affect') if type(f) is dict else None
    b=aff.get('basis') if type(aff) is dict else None
    scope=b.get('addressed_self_affect_scope') if type(b) is dict else None
    if (type(received) is not dict or type(scope) is not dict or b.get('source_kind')!='ADDRESSED_SELF_ENCOUNTER'
            or f.get('id')!=form_ref or f.get('actor')!=a['id']
            or f.get('origin')!=memory.get('origin') or received.get('event_ref')!=b.get('current_event_ref')
            or received.get('experience_ref')!=b.get('current_experience_ref')
            or received.get('sign_ref')!=b.get('current_cue_ref')
            or received.get('source_actor')!=scope.get('other_ref') or received.get('sign_kind')!='performed_speak'
            or received.get('location')!=scope.get('location') or received.get('clock')!=b.get('clock')
            or not received_event_memory_standing(a,a['id'],memory)
            or not lived_affect_standing(a,f)):return None
    return _lived_affect_object(a,f)


def remembered_addressed_affect_source(owner,path,episode,rec,parent):
    """Own private comparison of actual addressed memory and lived activity.

    The new local affect is distinct from the original co-presence-bound
    valuation. It is not a new encounter, proof of objective absence,
    another's intentions, a transferred entitlement or mandatory revision.
    """
    from .historical_formation import _receiving_exercise
    from .expectation_afterlife import _lived_receipt
    from .historical_self_organization import _received_pressure_social_field
    a=_owner(owner);aid=a['id'];event=episode['event_ref'];ex=episode['experience_ref']
    actual=_receiving_exercise(a,event,ex)
    if (not actual or actual!=episode or rec.get('realization_mode')!='ACTOR_LIMITED_SELF_LANGUAGE'
            or rec.get('event_ref')!=event or rec.get('experience_ref')!=ex
            or rec.get('actor')!=aid or rec.get('clock')!=episode['clock']
            or rec.get('location')!=episode['location'] or episode.get('actor_felt_attempt')!='WAIT'
            or episode.get('selected_project_refs')!=[]):return None
    opts=[q.get('option') for q in rec.get('comparison_sources',[])]
    if len(opts)!=2 or any(type(q) is not dict for q in opts):return None
    targets=[o for o in opts if 'lived_affect_object' in o and 'received_event_memory' in o]
    if len(targets)!=1:return None
    target=targets[0];other=next(o for o in opts if o is not target)
    if (target.get('affect_ref') is not None or other.get('affect_ref') is not None
            or any(k in target for k in OTHER_OBJECTS if k!='lived_affect_object')
            or any(k in other for k in (*OTHER_OBJECTS,*SPECIAL_MEMORY))):return None
    obj=target['lived_affect_object']
    if type(obj) is not dict or obj.get('form_ref')!=parent:return None
    m=_one([q for q in a.get('memories',[]) if q.get('id')==target.get('memory_ref')])
    n=_one([q for q in a.get('memories',[]) if q.get('id')==other.get('memory_ref')])
    if (not m or not n or m.get('received_event_memory')!=target.get('received_event_memory')
            or addressed_affect_memory_object(a,m,parent)!=obj):return None
    received=m['received_event_memory'];other_ref=received['source_actor']
    field=_received_pressure_social_field(a,path,episode)
    if (not field or other_ref in field['perceived_other_refs']
            or received['clock']>=episode['clock']):return None
    prior=_receiving_exercise(a,other.get('memory_event_ref'),other.get('memory_experience_ref'))
    pr=_lived_receipt(a,other.get('memory_event_ref'),other.get('memory_experience_ref'))
    if (not prior or not pr or prior.get('location')!=episode['location']
            or prior['clock']>=episode['clock'] or prior.get('selected_project_refs')!=[]
            or prior.get('actor_felt_attempt') not in ACTIONS
            or prior.get('actor_felt_attempt')=='WAIT'
            or n.get('origin')!=[prior['event_ref']] or n.get('experience')!=prior['experience_ref']):return None
    operation=prior['actor_felt_attempt'];sign=_one([q for q in pr[0].get('lived_affect_signs_analytic_only',[])
        if q.get('kind')=='performed_'+operation.lower() and q.get('source_actor')==aid
        and q.get('ref') in pr[0].get('received_cue_refs',[]) and q.get('ref') in prior.get('received_sign_refs',[])])
    if not sign:return None
    terms=sorted({x.lower() for x in sign.get('tags',[]) if type(x) is str and x})
    if not terms:return None
    scope={'other_ref':other_ref,'location':episode['location'],'parent_affect_ref':parent,
        'companion_operation':operation,'companion_sign_kind':sign['kind'],'companion_sign_terms':terms,
        'not_objective_absence_or_a_new_encounter':True}
    return {'remembered_addressed_affect_scope':scope,
        'remembered_addressed_affect_source':{'comparison_ref':rec['id'],'comparison_digest':digest(rec),
            'address_memory_ref':m['id'],'address_memory_witness':copy(received),
            'companion_memory_ref':n['id'],'companion_episode_ref':prior['id'],
            'companion_episode_digest':digest(prior),'companion_path_digest':digest(pr[0]),
            'companion_sign_ref':sign['ref'],'received_social_field':field},
        'cue_terms':sorted(set([sign['kind'].lower(),*terms])),
        'not_generalized_presence_or_relational_permission':True}


def remembered_addressed_affect_solicited(form,access):
    scope=(form.get('lived_affect') or {}).get('basis',{}).get('remembered_addressed_affect_scope')
    if type(scope) is not dict or scope.get('location')!=access.location:return False
    if any(c.get('kind')=='coactor_present' and c.get('source_actor')==scope.get('other_ref') for c in access.cues):return False
    terms=set(scope.get('companion_sign_terms',[]))
    return any(c.get('source_actor')==access.actor and c.get('kind')==scope.get('companion_sign_kind')
        and terms & {x.lower() for x in c.get('tags',[]) if type(x) is str} for c in access.cues)
