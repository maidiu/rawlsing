def symbolic_recognition_solicited(form,access):
    """Exact renewed lexical solicitation, not generic speech or word overlap.

    Other qualified associative links may also recruit this form. Neither
    source identity nor truth is inferred from an audible articulation.
    """
    b=(form.get('historical_formation') or {}).get('symbolic_recognition_basis')
    if not isinstance(b,dict):return False
    return any(q.get('kind')=='performed_speak'
               and q.get('utterance_grade')=='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
               and q.get('lexical_comprehension')=='SOURCEFREE_CAPACITY_ELIGIBLE'
               and q.get('utterance_text_hash')==b['words_digest']
               and digest(q.get('spoken_text'))==b['words_digest']
               for q in access.cues)


_POSITIVE_SYMBOLIC_EDGES=frozenset(('RECRUITS','SUPPORTS','ACTIVATES','REINFORCES'))


def _symbolic_edge_identity(link):
    return {k:copy(link.get(k)) for k in
            ('id','source','target','relation','contexts','origin','historically_reconstitutive_edge','evidence')}


def freeze_symbolic_course_edges(constitution,situated,location):
    """Compact pre-world witness using the existing qualified graph.

    The first construction admits original positive edges only, not revised
    or quarantined routes. Co-recruitment is not necessary-cause proof.
    """
    from .relational_metabolism import situated_relation_links,quarantine_pairs
    active={q['id'] for q in situated['recruited']}
    forms=constitution.forms
    if not any((forms[ref].get('historical_formation') or {}).get('symbolic_recognition_basis')
               for ref in active):return []
    links=situated_relation_links(constitution.links,location)
    partitions=quarantine_pairs(links,location)
    out=[]
    for link in links:
        source,target=link.get('source'),link.get('target')
        if (source not in active or target not in active or (source,target) in partitions
                or link.get('relation') not in _POSITIVE_SYMBOLIC_EDGES
                or link.get('contexts')!=[location]
                or link.get('historically_reconstitutive_edge') is not True
                or link.get('relational_history') or link.get('contextual_revaluations')):continue
        f=forms[source];formation=f.get('historical_formation') or {}
        if not formation.get('symbolic_recognition_basis') or target not in formation.get('source_form_refs',[]):continue
        row={'actor':constitution.actor,'choice_clock':constitution.clock,'location':location,
             'mediator_ref':source,'target_ref':target,'edge_ref':link['id'],
             'edge_digest':digest(_symbolic_edge_identity(link)),
             'mediator_meaning_digest':digest(f['content']),
             'not_sole_cause_or_actor_self_account':True}
        out.append({'id':stable_id('symbolic_course_edge',row),**row})
    return sorted(out,key=lambda q:q['id'])[:16]


def _historical_symbolic_edge(actor,row,path_index):
    """Read only the claimed edge's original version, never future effects.

    A later valid revision need not erase a power constituted earlier.
    Revised-at-choice routes are outside this initial construction.
    """
    from .historical_formation import reconstitutive_link_standing
    links=[q for q in actor.get('links',[]) if q.get('id')==row.get('edge_ref')]
    if len(links)!=1:return False
    link=links[0]
    paths=actor.get('evidence_paths',[])
    order={}
    for n,p in enumerate(paths):
        ev=p.get('event')
        if ev in order:return False
        order[ev]=n
    if (link.get('source')!=row.get('mediator_ref') or link.get('target')!=row.get('target_ref')
            or len(link.get('origin',[]))!=1 or order.get(link['origin'][0],path_index)>=path_index):return False
    hist=link.get('relational_history',[])
    local=link.get('contextual_revaluations',[])
    if any(order.get(q.get('event'),-1)<path_index for q in hist):return False
    if any(order.get(q.get('event_ref'),-1)<path_index for q in local):return False
    initial=copy(link)
    if hist:
        initial['relation']=hist[0].get('relation')
        initial['contexts']=hist[0].get('contexts')
    initial.pop('relational_history',None);initial.pop('contextual_revaluations',None)
    return (initial.get('relation') in _POSITIVE_SYMBOLIC_EDGES
            and initial.get('contexts')==[row.get('location')]
            and digest(_symbolic_edge_identity(initial))==row.get('edge_digest')
            and reconstitutive_link_standing(actor,initial))
