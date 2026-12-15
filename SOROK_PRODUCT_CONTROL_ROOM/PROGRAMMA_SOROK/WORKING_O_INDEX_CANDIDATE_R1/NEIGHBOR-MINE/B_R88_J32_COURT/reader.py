def _prior_feeding_form_basis(actor, motif, target, before_event):
    """Earlier personal attempt and acquired form, not inferred need or ability.
    A blocked attempt can occasion a concern; it does not demonstrate mastery.
    """
    from .historical_formation import historical_form_standing
    if type(target) is not str:return None
    f=actor.get('forms',{}).get(target,{})
    if (target in motif['source_forms'] or f.get('actor')!=actor.get('id')
            or f.get('kind') not in ('PRACTICE','RELATIONAL_INVESTMENT')
            or 'FEED' not in f.get('enables',[]) or not historical_form_standing(actor,f)):
        return None
    paths=actor.get('evidence_paths',[])
    later=[i for i,p in enumerate(paths) if p.get('event')==before_event]
    prior=[(i,p) for i,p in enumerate(paths) if p.get('event') in f.get('origin',[])
           and p.get('experience_ref')==f.get('evidence',{}).get('experience_ref')
           and p.get('own_action')=='FEED' and p.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
           and 'attempt_not_completed' in p.get('received_cue_tags',[])]
    if len(later)!=1 or len(prior)!=1 or prior[0][0]>=later[0]:return None
    # Only bind constitution fields, not later legitimate changes of strength.
    form_basis={k:copy(f.get(k)) for k in ('id','actor','kind','origin','evidence','enables','content','scope')}
    return {'form_ref':target,'form_digest':digest(form_basis),'attempt_event':prior[0][1]['event'],
            'attempt_path_digest':digest(prior[0][1])}


def retained_formation_meaning(form):
    """Particular acquired semantic organization, not today's scope or access.

    Reuse the retained-method-meaning principle for the ordinary form owner.
    The existing ADD_FORM/DIFFERENTIATE writer creates new identities;
    changes of recruitment scope/lifecycle are not replacement of meaning.
    Legacy unbound forms and receipts are not silently upgraded.
    """
    if (not isinstance(form,dict) or not isinstance(form.get('historical_formation'),dict)
            or not isinstance(form.get('content'),str)):return None
    return digest({'kind':form.get('kind'),'content':form['content'],
                   'historical_formation':form['historical_formation']})


def coactivation_form_matches_receipt(form,ref,receipt):
    if not isinstance(form,dict) or form.get('id')!=ref:return False
    if digest(form.get('origin'))!=receipt.get('form_origin_digests',{}).get(ref):return False
    meanings=receipt.get('form_meaning_digests',{})
    if not isinstance(meanings,dict):return False
    if ref in meanings:
        return isinstance(meanings[ref],str) and retained_formation_meaning(form)==meanings[ref]
    return True  # earlier receipt has no claim of exact semantic identity
