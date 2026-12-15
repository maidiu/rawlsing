def qualified_relational_motifs(actor):
    """Withhold only an expressly source-bound motif's projection; retain raw history."""
    result=[]
    for motif in actor.get('relational_motifs',[]):
        if 'care_authority_mediation_basis' not in motif:
            result.append(copy(motif));continue
        if 'affective_motif_origin' in motif:continue
        basis=motif['care_authority_mediation_basis']
        if (type(basis) is dict and _care_authority_mediation_basis(
                actor,motif,basis.get('relation_ref'),basis.get('revision_event_ref'))==basis):
            effective=_care_authority_lifecycle_projection(actor,motif)
            if effective is not None:result.append(effective)
    return result


def _care_authority_lifecycle_projection(actor,motif):
    """Replay one existing motif history. Source loss withholds the whole
    dependent projection, never silently rewinds to an earlier meaning.
    Raw initial constitution and revisions remain separately inspectable.
    """
    origin=motif.get('origin',[]); paths=actor.get('evidence_paths',[])
    if len(origin)!=1:return None
    ranks={}
    for i,p in enumerate(paths):ranks.setdefault(p.get('event'),[]).append(i)
    if len(ranks.get(origin[0],[]))!=1:return None
    effective=copy(motif); effective['status']='ACTIVE'
    last=origin[0]; prior_digest=digest(motif['care_authority_mediation_basis'])
    history=motif.get('motif_history',[])
    if type(history) is not list:return None
    for r in history:
        if type(r) is not dict:return None
        ev=r.get('event'); ex=r.get('experience_ref')
        if len(ranks.get(ev,[]))!=1 or ranks[ev][0]<=ranks[last][0]:return None
        if 'care_authority_refunction_basis' in r:
            b=r['care_authority_refunction_basis']
            if type(b) is not dict:return None
            n=b.get('new_effect')
            if type(n) is not dict:return None
            expected=_refunction_offer_basis(actor,motif,effective,ev,ex,last,prior_digest,n.get('target'))
            if expected is None or b!=expected:return None
            h=r.get('interpretive_hypothesis_not_causal_truth')
            if type(h) is not str or not 1<=len(h.strip())<=512:return None
            effective['effects']=[copy(n)];effective['source_forms']=copy(b['new_source_forms'])
            effective['interpretive_hypothesis']=h
            if 'new_locations' in b:
                effective['locations']=copy(b['new_locations'])
                effective['witnessed_source_actor_ref']=b['new_witnessed_source_actor_ref']
        else:
            b=r.get('care_authority_lifecycle_basis');previous=effective['status']
            if type(b) is not dict:return None
            source=(_care_lifecycle_source(actor,motif,ev,ex,previous) if effective['locations']==motif['locations']
                    else _relocated_care_lifecycle_source(actor,effective,ev,ex,previous))
            target='DORMANT' if previous=='ACTIVE' else 'ACTIVE'
            expected={'source':source,'prior_event':last,'prior_digest':prior_digest,
                      'previous_status':previous,'new_status':target}
            if (source is None or b!=expected or r.get('previous')!={k:copy(effective.get(k))
                        for k in ('cue_terms','locations','effects','status','witnessed_source_actor_ref')}
                    or r.get('new_status')!=target):return None
            effective['status']=target
        last=ev;prior_digest=digest(r)
    return effective if motif.get('status')==effective['status'] else None
