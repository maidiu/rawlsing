"""R8: preproject acquired solicitation in the existing actor expectation owner.

This is an explicitly fictional, sourcefree candidate—not a human learning law.
A body may be solicited by an experience before it can name or choose a project.
No world fact, consciousness, successful outcome, or Other's conduct is inferred.
"""
import hashlib
import json
from copy import deepcopy

GRADE = 'SOURCEFREE_RESEARCH_PROVISIONAL'
MODES = frozenset(('APPROACH', 'WITHHOLD', 'AMBIVALENT'))
# Restricted to existing low-level organismic operations. A semantic model
# cannot install competence in an operation not already available in the body.
ORIENTING_OPERATIONS = frozenset(('ORIENT', 'SIGNAL', 'WAIT', 'REST'))


def _id(tag, value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'),
                     ensure_ascii=False, allow_nan=False)
    return tag + '_' + hashlib.sha256(raw.encode('utf8')).hexdigest()[:16]


def _received(experience):
    return {x['id']: x for x in experience.get('perceived_cues', [])
            if isinstance(x, dict) and isinstance(x.get('id'), str)}


def _tags(cue):
    terms = cue.get('tags', [])
    if not isinstance(terms, list) or any(not isinstance(t, str) for t in terms):
        raise ValueError('INVALID_ACTOR_SENSORY_TERMS')
    # Descriptors are ANALYST markers of a discriminable signal, not infant words.
    return sorted({t.strip().casefold() for t in terms if t.strip()})


def admit_preproject_anticipation(actor, experience, event_ref, candidate):
    """Owner-called after admitted actor experience; returns an actor record.

    Requires a literally received cue, explicit target operation, and a mode.
    An actor has no adult motive, concept or known world outcome as a result.
    The model's conjecture is fallible; sourcefree, actor-local, and event-bound.
    """
    if experience.get('actor') != actor.get('id') or not event_ref:
        raise ValueError('PREPROJECT_IDENTITY_MISMATCH')
    seen = _received(experience)
    cue_id = candidate.get('perceived_cue_ref')
    if cue_id not in seen:
        raise ValueError('PREPROJECT_UNEXPERIENCED_SIGN')
    action = candidate.get('possible_operation')
    if action not in ORIENTING_OPERATIONS:
        raise ValueError('PREPROJECT_UNLICENSED_OPERATION')
    mode = candidate.get('orientation_mode')
    if mode not in MODES:
        raise ValueError('PREPROJECT_INVALID_ORIENTATION')
    if not experience.get('participated') and not seen:
        raise ValueError('PREPROJECT_NO_EXPOSURE')
    cue = seen[cue_id]
    terms = _tags(cue)
    # Analyst-tagged descriptions are not words in an infant's perceptual
    # repertoire. A first-person sensory discrimination is only as fine as
    # the body's supported resolution, and must retain unknown identity.
    body = actor.get('body', {})
    language = body.get('language', 0)
    if not isinstance(language, (int, float)) or isinstance(language, bool):
        raise ValueError('PREPROJECT_INVALID_LANGUAGE_CAPACITY')
    if language < .25:
        modality = cue.get('modality')
        if modality not in ('auditory', 'visual', 'tactile', 'present', 'olfactory'):
            raise ValueError('PREPROJECT_INFANT_SENSORY_MODALITY_UNQUALIFIED')
        tokens = ['sensory:' + modality]
        access_resolution = 'UNDIFFERENTIATED_SENSORY_MODALITY_ONLY'
    else:
        tokens = terms
        access_resolution = 'TAGGED_ANALYST_PROPOSAL_NOT_ACTOR_CONCEPT_PROOF'
    if not tokens:
        raise ValueError('PREPROJECT_UNDIFFERENTIATED_SIGN')
    if len(tokens) > 16:
        raise ValueError('PREPROJECT_UNBOUNDED_SIGN')
    # Historical contradiction is not a forced revision of the old formation.
    # A semantic model cannot cite another actor's invented prior experience;
    # the prior MUST be an actor-owned, same-context, oppositely oriented record.
    prior_ids=candidate.get('prior_contrary_expectation_refs',[])
    if (type(prior_ids) is not list or len(set(prior_ids))!=len(prior_ids)
            or any(type(x) is not str for x in prior_ids)):
        raise ValueError('PREPROJECT_INVALID_CONTRADICTION_REFS')
    expected_prior=[x for x in actor.get('expectations',[])
                    if x.get('acquisition')=='PREPROJECT_ORIENTING_CONTINGENCY'
                    and x.get('possible_operation')==action
                    and set(x.get('discriminant_tags',[])) & set(tokens)
                    and x.get('orientation_mode') in ('APPROACH','WITHHOLD')
                    and x.get('orientation_mode') != mode
                    and preproject_anticipation_standing(actor,x)]
    if set(prior_ids)-{x['id'] for x in expected_prior}:
        raise ValueError('PREPROJECT_UNQUALIFIED_PRIOR_CONTRADICTION')
    # The effect is a proposal for altered orientation, not a statement that the
    # infant consciously expected a benefit, or that a consequence occurred.
    recorded = {'id': _id('preproject', {'actor': actor['id'], 'event': event_ref,
                                       'cue': cue_id, 'operation': action}),
                'actor': actor['id'], 'origin_event': event_ref,
                'origin_experience_ref': experience.get('ref'),
                'origin_received_cue_ref': cue_id,
                'discriminant_tags': tokens, 'modality': cue.get('modality', 'unknown'),
                'sensory_resolution': access_resolution,
                'analyst_source_tags_not_actor_knowledge': terms,
                'possible_operation': action, 'orientation_mode': mode,
                'initial_orientation_mode': mode,
                'historical_ground_ref': event_ref,
                'contrary_prior_expectation_refs': sorted(prior_ids),
                'opposition_is_analytical_not_an_actor_sensed_dialectic':True,
                'project_id': None, 'acquisition': 'PREPROJECT_ORIENTING_CONTINGENCY',
                'conceptual_access': 'NONDECLARATIVE_NOT_ACTOR_PROPOSITION',
                'expectation_grade': 'PROVISIONAL_SENSORY_PRACTICAL_NOT_MOTIVE',
                'world_consequence': 'NOT_INFERRED',
                'causal_cue_interpretation': 'NOT_ESTABLISHED',
                'source_grade': GRADE, 'revisions': []}
    if any(e.get('id') == recorded['id'] for e in actor.get('expectations', [])):
        raise ValueError('PREPROJECT_DUPLICATE_ACQUISITION')
    actor.setdefault('expectations', []).append(recorded)
    return {'kind': 'ACQUIRE_PREPROJECT_ANTICIPATION', 'expectation': recorded['id'],
            'operation': action, 'not_a_motive': True, 'grade': GRADE}


def _private_preproject_revision_source(owner, expectation_ref, event, experience, representation_ref):
    """Actual representation of a prior exercised recovery, not a new sense cue.

    A particular represented affect can revalue either of the historically
    operative solicitations of that movement. No mode is prescribed.
    The source must be strictly earlier than the current private interval.
    """
    from .expectation_afterlife import _lived_owner, _nondeclarative_record
    from .types import digest
    a=_lived_owner(owner)
    matches=[r for t in a.get('traces',[]) for r in t.get('private_representations',[])
             if r.get('id')==representation_ref and r.get('event_ref')==event and r.get('experience_ref')==experience]
    if len(matches)!=1:return None
    r=_nondeclarative_record(a,representation_ref)
    if (not r or r.get('event_ref')!=event or r.get('experience_ref')!=experience
            or r.get('mature_memory_companion') or len(r['representation_sources'])!=1):return None
    source=r['representation_sources'][0]['source'];f=a.get('forms',{}).get(source.get('form_ref'))
    if source.get('source_kind')!='TYPED_AFFECT' or not f:return None
    # The chosen trace may be a new affect formed through earlier private
    # exercise. Follow only the exact solitary represented lineage, never
    # arbitrary graph ancestry, mature companions or plural comparisons.
    current=f;limit_clock=r['clock'];lineage=[];seen=set()
    while current:
        aff=current.get('lived_affect',{});b=aff.get('basis',{});fid=current.get('id');clock=b.get('clock')
        if (not isinstance(fid,str) or fid in seen or type(clock) is not int or clock>=limit_clock
                or b.get('location')!=r.get('location')):return None
        seen.add(fid);lineage.append({'form_ref':fid,'affect_digest':digest(aff)})
        if b.get('source_kind')=='EXERCISED_PREPROJECT_RECOVERY':break
        parent=b.get('object_affect_ref')
        if b.get('source_kind')!='NONDECLARATIVE_REPRESENTATION' or not isinstance(parent,str) or b.get('plural_affective_objects'):return None
        # The selected trace's native standing already requalified each
        # formation. Check the particular intermediate relation as well.
        records=[z for t in a.get('traces',[]) for z in t.get('private_representations',[])
                 if z.get('id')==b.get('private_comparison_ref')]
        if len(records)!=1:return None
        z=records[0]
        if (digest(z)!=b.get('representation_digest') or z.get('clock')!=clock
                or z.get('mature_memory_companion') or len(z.get('representation_sources',[]))!=1
                or z['representation_sources'][0]['source'].get('form_ref')!=parent):return None
        limit_clock=clock;current=a['forms'].get(parent)
    if not current:return None
    q=b.get('preproject_recovery_exercise',{})
    if expectation_ref not in [q.get('restorative_expectation_ref'),*q.get('orienting_expectation_refs',[])]:return None
    return {'representation_ref':r['id'],'representation_digest':digest(r),'represented_affect_ref':f['id'],
            'represented_affect_digest':digest(f['lived_affect']),'recovery_basis_ref':q['selected_basis_ref'],
            **({'represented_affect_lineage':lineage} if len(lineage)>1 else {}),
            'not_a_new_world_sign_or_conscious_reason':True}


def revise_preproject_anticipation(actor, experience, event_ref, candidate):
    """A later qualified sign changes orientation; world/counterfactuals remain open."""
    if actor.get('id') != experience.get('actor') or not event_ref:
        raise ValueError('PREPROJECT_IDENTITY_MISMATCH')
    identity = candidate.get('expectation_ref')
    prior = next((x for x in actor.get('expectations', [])
                  if x.get('id') == identity and
                  x.get('acquisition') == 'PREPROJECT_ORIENTING_CONTINGENCY'), None)
    if prior is None:
        raise ValueError('PREPROJECT_UNKNOWN_EXPECTATION')
    if not preproject_anticipation_standing(actor,prior):
        raise ValueError('PREPROJECT_UNQUALIFIED_REVISION_HISTORY')
    if prior['origin_event'] == event_ref:
        raise ValueError('PREPROJECT_RETROACTIVE_REVISION')
    sign = candidate.get('perceived_cue_ref')
    private=None
    if 'nondeclarative_representation_ref' in candidate:
        if (set(candidate)-{'kind','expectation_ref','nondeclarative_representation_ref','orientation_mode'}
                or not isinstance(candidate['nondeclarative_representation_ref'],str)
                or experience.get('own_action')!='WAIT' or experience.get('status')!='PERFORMED'):
            raise ValueError('PREPROJECT_PRIVATE_REVISION_CONFLICTING_SOURCE')
        private=_private_preproject_revision_source(actor,identity,event_ref,experience.get('ref'),candidate['nondeclarative_representation_ref'])
        if not private:raise ValueError('PREPROJECT_PRIVATE_REVISION_UNQUALIFIED_SOURCE')
    elif sign not in _received(experience):
        raise ValueError('PREPROJECT_REVISION_UNSEEN_SIGN')
    mode = candidate.get('orientation_mode')
    if mode not in MODES:
        raise ValueError('PREPROJECT_INVALID_ORIENTATION')
    if any(r.get('event')==event_ref for r in prior['revisions']):raise ValueError('PREPROJECT_DUPLICATE_REVISION')
    prior['revisions'].append({'event': event_ref, 'experience_ref': experience.get('ref'),
                               **({'private_revision_source':private} if private else {'perceived_cue_ref':sign}),
                               'prior_mode': prior['orientation_mode'],
                               'new_mode': mode,
                               'not_world_verdict': True, 'grade': GRADE})
    prior['orientation_mode'] = mode
    return {'kind': 'REVISE_PREPROJECT_ANTICIPATION',
            'expectation': identity, 'new_mode': mode, 'grade': GRADE}


def preproject_anticipation_standing(owner, record):
    """Conserve actual personal reception and every admitted later revision.

    A sensory association need not be an articulate memory or own performed
    act. In particular, received care is a legitimate originating occasion.
    The retained actor evidence path, not an imagined developmental cause,
    is the requisite source. Earlier records without an explicit initial
    mode are read through their first retained revision, if any.
    """
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    paths=owner.get('evidence_paths',[]) if isinstance(owner,dict) else getattr(owner,'evidence_paths',[])
    def receipt(event,experience,sign):
        if not all(isinstance(x,str) and x for x in (event,experience,sign)):return None
        rows=[p for p in paths if p.get('event')==event and p.get('experience_ref')==experience]
        if len(rows)!=1 or sign not in rows[0].get('received_cue_refs',[]):return None
        signs=[c for c in rows[0].get('lived_affect_signs_analytic_only',[]) if c.get('ref')==sign]
        if len(signs)!=1:return None
        return rows[0],signs[0]
    event=record.get('origin_event');experience=record.get('origin_experience_ref');sign=record.get('origin_received_cue_ref')
    op=record.get('possible_operation')
    if (record.get('actor')!=aid or record.get('acquisition')!='PREPROJECT_ORIENTING_CONTINGENCY'
            or record.get('project_id') is not None or op not in ORIENTING_OPERATIONS
            or record.get('historical_ground_ref')!=event or record.get('orientation_mode') not in MODES
            or record.get('id')!=_id('preproject',{'actor':aid,'event':event,'cue':sign,'operation':op})):return False
    source=receipt(event,experience,sign)
    if not source:return False
    tags=sorted({t.strip().casefold() for t in source[1].get('tags',[]) if isinstance(t,str) and t.strip()})
    if tags!=record.get('analyst_source_tags_not_actor_knowledge'):return False
    resolution=record.get('sensory_resolution');modality=record.get('modality')
    if resolution=='UNDIFFERENTIATED_SENSORY_MODALITY_ONLY':
        if modality not in ('auditory','visual','tactile','present','olfactory') or record.get('discriminant_tags')!=['sensory:'+modality]:return False
    elif resolution=='TAGGED_ANALYST_PROPOSAL_NOT_ACTOR_CONCEPT_PROOF':
        if not tags or record.get('discriminant_tags')!=tags:return False
    else:return False
    revisions=record.get('revisions',[])
    if not isinstance(revisions,list) or any(not isinstance(r,dict) for r in revisions):return False
    current=record.get('initial_orientation_mode',revisions[0].get('prior_mode') if revisions else record['orientation_mode'])
    if current not in MODES:return False
    at=next(i for i,p in enumerate(paths) if p is source[0]);seen={event}
    for rev in revisions:
        if (not isinstance(rev,dict) or rev.get('prior_mode')!=current or rev.get('new_mode') not in MODES
                or rev.get('event') in seen):return False
        if 'private_revision_source' in rev:
            private=rev['private_revision_source']
            if (not isinstance(private,dict) or 'perceived_cue_ref' in rev
                    or _private_preproject_revision_source(owner,record['id'],rev.get('event'),rev.get('experience_ref'),private.get('representation_ref'))!=private):return False
            indices=[i for i,p in enumerate(paths) if p.get('event')==rev['event'] and p.get('experience_ref')==rev['experience_ref']]
            if len(indices)!=1:return False
            index=indices[0]
        else:
            source=receipt(rev.get('event'),rev.get('experience_ref'),rev.get('perceived_cue_ref'))
            if not source:return False
            index=next(i for i,p in enumerate(paths) if p is source[0])
        if index<=at:return False
        at=index;seen.add(rev['event']);current=rev['new_mode']
    return current==record['orientation_mode']


def _expectation_history_ref(record):
    from .types import digest
    return {'expectation_ref':record['id'],'origin_event_ref':record['origin_event'],
            'mode':record['orientation_mode'],'revision_count':len(record.get('revisions',[])),
            'record_digest':digest(record)}


def _expectation_at_exercise(owner, source, event):
    """A later revision does not rewrite an earlier actually exercised orientation."""
    paths=owner.get('evidence_paths',[])
    cut=[i for i,p in enumerate(paths) if p.get('event')==event]
    rows=[r for r in owner.get('expectations',[]) if r.get('id')==source.get('expectation_ref')]
    n=source.get('revision_count')
    if len(cut)!=1 or len(rows)!=1 or type(n) is not int or not 0<=n<=len(rows[0].get('revisions',[])):return None
    prior=paths[:cut[0]];r=deepcopy(rows[0]);earlier={p.get('event') for p in prior}
    if any(q.get('event') in earlier for q in r.get('revisions',[])[n:]):return None
    r['revisions']=r.get('revisions',[])[:n];r['orientation_mode']=source.get('mode')
    return r if _expectation_history_ref(r)==source and preproject_anticipation_standing({**owner,'evidence_paths':prior},r) else None


def _particular_preproject_recovery(constitution, records, access, orienting):
    """A particular acquired restorative possibility meets actual exhaustion.

    Reuse the existing organismic exhaustion band, not an inferred pleasure
    or a comparison of psychological scores. Any competing orienting pressure
    remains present; it is not a prerequisite for restorative movement. This bounded policy requires actual earlier restorative
    activity and its own admission; it does not infer what relief means.
    """
    from .historical_symbolic_means import performed_episode
    from .types import stable_id, digest
    body=constitution.body
    if (not 0<=len(orienting)<=8 or any(r['orientation_mode']!='APPROACH' for r in orienting)):return None
    if (constitution.role!='child' or body['language']>=.25 or body['rest']>=.4
            or body['nutrition']<.42 or body['comfort']<.35):return None
    a={'id':constitution.actor,'participation_history':constitution.participation_history,
       'evidence_paths':constitution.evidence_paths}
    rows=[]
    for record in records:
        if record['orientation_mode']!='APPROACH' or record['possible_operation']!='REST':continue
        # A later admitted revision is conserved by the standing reader;
        # the actual REST occasion must still have been the origin.
        eps=[e for e in constitution.lived_genesis_episodes if e.get('actor')==constitution.actor
             and e.get('event_ref')==record['origin_event'] and e.get('experience_ref')==record['origin_experience_ref']
             and e.get('actor_felt_attempt')=='REST' and e.get('location')==access.location
             and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
             and e.get('selected_project_refs')==[] and not e.get('selected_possible_end_trial_ref')
             and type(e.get('clock')) is int and e['clock']<=constitution.clock
             and record['origin_received_cue_ref'] in e.get('received_sign_refs',[])
             and e.get('received_relief',{}).get('rest',0)>0 and performed_episode(a,e)]
        if len(eps)!=1:continue
        e=eps[0]
        if e['id']!=stable_id('personally_lived_genesis_episode',{'actor':constitution.actor,'event':e['event_ref'],'experience':e['experience_ref']}):continue
        rows.append((record,e))
    if len(rows)!=1:return None
    r,e=rows[0]
    basis={'actor':constitution.actor,'as_of_clock':constitution.clock,'operation':'REST',
           'location':access.location,'expectation_ref':r['id'],'origin_event_ref':r['origin_event'],
           'origin_episode_ref':e['id'],'origin_experience_ref':e['experience_ref'],
           'origin_sign_ref':r['origin_received_cue_ref'],'earlier_rest_relief':e['received_relief']['rest'],
           'current_exhaustion':body['rest'],'not_a_conscious_reason_or_compulsory_priority':True,
           'restorative_history':_expectation_history_ref(r),'origin_episode_digest':digest(e),
           'orienting_history':[_expectation_history_ref(q) for q in sorted(orienting,key=lambda q:q['id'])]}
    from .co_regulation_history import qualified_nonresponse_suspension
    relations=[]
    for o in constitution.co_regulation_orientations:
        if (o.get('interpretation_phase')!='UNRESOLVED_AFTER_NONRESPONSE' or o.get('scope_location')!=access.location
                or not o.get('interpretation_history') or not o['interpretation_history'][-1].get('qualified_nonresponse_sources')
                or not any(c.get('id')=='presence:'+str(o.get('caregiver_ref'))+':'+str(constitution.clock) for c in access.cues)):continue
        q=qualified_nonresponse_suspension(constitution,o,constitution.clock)
        if not q:return None
        relations.append(q)
    if relations:basis['relational_suspensions']=sorted(relations,key=lambda q:q['orientation_ref'])
    basis['id']=stable_id('particular_preproject_recovery',basis)
    return basis


def exercised_preproject_recovery_source(owner,event,experience,sign):
    """Actual native recovery can occasion further affect, without prescribing it.

    The earlier restorative and orienting organizations are read at their
    actual time of exercise. Later revision of either does not by itself
    erase an independently performed historical movement.
    """
    from .types import stable_id, digest
    from .historical_symbolic_means import performed_episode
    aid=owner['id'];paths=owner.get('evidence_paths',[]);episodes=owner.get('lived_genesis_episodes',[])
    p=[p for p in paths if p.get('event')==event and p.get('experience_ref')==experience]
    if len(p)!=1:return None
    w=p[0].get('pre_world_operative_policy_witness_analytic_only') or {};b=w.get('particular_preproject_recovery') or {}
    if (w.get('policy_path')!='OFFLINE_PARTICULAR_PREPROJECT_RECOVERY' or w.get('actor')!=aid
            or w.get('chosen_operation')!='REST' or w.get('selected_project_refs')!=[]
            or b.get('actor')!=aid or b.get('operation')!='REST' or b.get('as_of_clock')!=w.get('as_of_clock')
            or type(b.get('as_of_clock')) is not int or b.get('id')!=stable_id('particular_preproject_recovery',{k:v for k,v in b.items() if k!='id'})):return None
    def own_rest(ev,ex,cue):
        rows=[e for e in episodes if e.get('actor')==aid and e.get('event_ref')==ev and e.get('experience_ref')==ex
              and e.get('actor_felt_attempt')=='REST' and e.get('location')==b.get('location')
              and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
              and e.get('selected_project_refs')==[] and not e.get('selected_possible_end_trial_ref')
              and cue in e.get('received_sign_refs',[]) and e.get('received_relief',{}).get('rest',0)>0
              and e.get('id')==stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
              and performed_episode(owner,e)]
        return rows[0] if len(rows)==1 else None
    actual=own_rest(event,experience,sign);prior=own_rest(b.get('origin_event_ref'),b.get('origin_experience_ref'),b.get('origin_sign_ref'))
    if (not actual or not prior or actual.get('clock')!=b['as_of_clock']+1 or type(prior.get('clock')) is not int
            or prior['clock']>b['as_of_clock'] or prior['id']!=b.get('origin_episode_ref') or digest(prior)!=b.get('origin_episode_digest')
            or prior['received_relief']['rest']!=b.get('earlier_rest_relief')
            or not any(c.get('ref')==sign and c.get('kind')=='performed_rest' and c.get('source_actor')==aid for c in p[0].get('lived_affect_signs_analytic_only',[]))):return None
    restored=_expectation_at_exercise(owner,b.get('restorative_history',{}),event)
    rivals=b.get('orienting_history',[])
    if (not restored or restored['id']!=b.get('expectation_ref') or restored['origin_event']!=prior['event_ref']
            or restored['possible_operation']!='REST' or restored['orientation_mode']!='APPROACH'
            or not 0<=len(rivals)<=8 or len({q.get('expectation_ref') for q in rivals})!=len(rivals)):return None
    for ref in rivals:
        r=_expectation_at_exercise(owner,ref,event)
        if not r or r['possible_operation']!='ORIENT' or r['orientation_mode']!='APPROACH':return None
    from .co_regulation_history import qualified_nonresponse_suspension
    relations=b.get('relational_suspensions',[])
    for q in relations:
        rows=[o for o in owner.get('co_regulation_orientations',[]) if o.get('id')==q.get('orientation_ref')]
        if len(rows)!=1 or qualified_nonresponse_suspension(owner,rows[0],b['as_of_clock'])!=q:return None
    relational_refs=[q['orientation_ref'] for q in relations]+[n['response_ref'] for q in relations for n in q['nonresponse_sources']]
    if (w.get('recruited_ground_refs_at_choice')!=sorted([restored['id'],prior['id'],*{r['origin_event_ref'] for r in rivals},*relational_refs])
            or w.get('affected_option_refs')!=['REST']+(['ORIENT'] if rivals else [])):return None
    return {'selected_basis_ref':b['id'],'witness_digest':digest(w),'actual_rest_episode_ref':actual['id'],
            'actual_rest_episode_digest':digest(actual),'restorative_expectation_ref':restored['id'],
            'orienting_expectation_refs':[r['expectation_ref'] for r in rivals],
            **({'relational_suspensions':relations} if relations else {}),
            'not_a_required_affect_or_conscious_reason':True}


def recruit_preproject_anticipations(constitution, access, options):
    """Produce currents and practical possibility, not a sovereign action choice.

    Repeated descriptions of ONE historical ground do not add votes; genuinely
    different grounds remain DISTINCT, rather than forcibly added or maxed.
    Incompatible currents are exposed as a contradiction, not resolved here.
    Only presently accessible cues recruit. No invented memory or world event.
    """
    if constitution.actor != access.actor:
        raise ValueError('PREPROJECT_ACTOR_MISMATCH')
    # Admitted prelinguistic signatures re-recruit via perceivable sensory
    # bands, not through word-level analyst cue tags. Broad false positives
    # are possible and explicitly retained as uncertainty.
    presented = {tag for cue in access.cues for tag in _tags(cue)}
    presented.update('sensory:' + str(c.get('modality')) for c in access.cues
                     if c.get('modality') in ('auditory','visual','tactile',
                                             'present','olfactory'))
    currents, readset = [], []
    recognized = {}
    for record in constitution.expectations:
        if record.get('acquisition') != 'PREPROJECT_ORIENTING_CONTINGENCY':
            continue
        if not preproject_anticipation_standing(constitution,record):
            continue
        if not presented.intersection(record.get('discriminant_tags', [])):
            continue
        operation = record.get('possible_operation')
        if operation not in ORIENTING_OPERATIONS:
            continue
        # A historical ground may be multiply described without multiplying
        # the pressure it exerts. Ambiguous copies get one conflicting group.
        ground = (operation, record.get('historical_ground_ref') or record['id'])
        recognized.setdefault(ground, []).append(record)
    qualified = {}
    for (operation, ground), records in sorted(recognized.items()):
        modes = sorted({r['orientation_mode'] for r in records})
        pol = modes[0] if len(modes) == 1 else 'AMBIVALENT'
        refs = sorted(r['id'] for r in records)
        current = {'kind': 'HISTORICALLY_ACQUIRED_PREPROJECT_SOLICITATION',
                   'operation': operation, 'orientation_mode': pol,
                   'historical_ground_ref': ground,
                   'constituent_expectation_refs': refs,
                   'multiple_descriptions_not_multiple_drives': len(records) > 1,
                   'possible_not_necessary_action': True,
                   'not_a_conscious_reason': True,
                   'grade': GRADE}
        currents.append(current)
        readset.extend(refs)
        qualified.setdefault(operation, []).append(current)
    for option in options:
        op = option.get('action')
        if op not in qualified:
            continue
        sets = qualified[op]
        approach = [c for c in sets if c['orientation_mode'] == 'APPROACH']
        withhold = [c for c in sets if c['orientation_mode'] == 'WITHHOLD']
        ambivalent = [c for c in sets if c['orientation_mode'] == 'AMBIVALENT']
        # The actor can remain capable while a current inhibits enactment.
        status = ('UNRESOLVED_PREPROJECT_CONTRADICTION' if
                  (approach and withhold) or ambivalent else
                  'ACQUIRED_NONPROJECT_APPROACH' if approach else
                  'ACQUIRED_NONPROJECT_WITHHOLD')
        option['preproject_recruitment'] = {
            'status': status,
            'ground_refs': [c['historical_ground_ref'] for c in sets],
            'source_count_distinct': len(sets),
            'no_automatic_choice_or_motive': True, 'grade': GRADE}
        option.setdefault('basis', []).extend(
            ['preproject:' + str(c['historical_ground_ref']) for c in sets])
        if op=='REST' and status=='ACQUIRED_NONPROJECT_APPROACH':
            records=[r for c in sets for r in recognized[(op,c['historical_ground_ref'])]]
            orienting=[r for (operation,_),rs in recognized.items() if operation=='ORIENT' for r in rs]
            if not any(o.get('action')=='ORIENT' for o in options) or all(r['orientation_mode']=='WITHHOLD' for r in orienting):orienting=[]
            recovery=_particular_preproject_recovery(constitution,records,access,orienting)
            if recovery:
                option['particular_preproject_recovery']=recovery
                currents.append({'kind':'PARTICULAR_PREPROJECT_RECOVERY',**recovery})
                readset.extend([recovery['origin_episode_ref'],recovery['origin_event_ref']])
                for q in recovery.get('relational_suspensions',[]):readset.extend([q['orientation_ref'],q['origin_event_ref'],*[n['event_ref'] for n in q['nonresponse_sources']]])
    return {'currents': currents, 'readset': sorted(set(readset)),
            'distinct_historical_ground_count': len(recognized),
            'not_an_intent_selection': True, 'grade': GRADE}


def fallback_nonproject_orientation(options):
    """Explicitly weak fictional fallback: cannot supersede other activities.

    This intentionally only decides an otherwise UNSPECIFIED organismic
    orientation when exactly one available action has acquired solicitation.
    Contradiction, no cue, or continuing other projects => no injected choice.
    An external semantic provider may instead propose refusal/inaction.
    """
    if any(o.get('project_courses') for o in options):
        return None
    eligible = [o for o in options
                if o.get('preproject_recruitment', {}).get('status') ==
                'ACQUIRED_NONPROJECT_APPROACH' and
                o.get('action') in ('ORIENT', 'SIGNAL')]
    contested = any(o.get('preproject_recruitment', {}).get('status') ==
                    'UNRESOLVED_PREPROJECT_CONTRADICTION' for o in options)
    if contested:return None
    recovery=[o for o in options if o.get('action')=='REST' and o.get('particular_preproject_recovery')]
    other_approach=[o for o in options if o.get('action') not in ('REST','ORIENT')
                    and o.get('preproject_recruitment',{}).get('status')=='ACQUIRED_NONPROJECT_APPROACH']
    if (len(recovery)==1 and not other_approach and not any(o.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION' for o in options)
            and (not eligible or len(eligible)==1 and eligible[0]['action']=='ORIENT')
            and bool(recovery[0]['particular_preproject_recovery']['orienting_history'])==bool(eligible)):
        b=recovery[0]['particular_preproject_recovery']
        return {'action':'REST','project_id':None,'purpose_selection_grade':'SOURCEFREE_PARTICULAR_PREPROJECT_RECOVERY',
                'basis':[b['id']],'semantic_grade':'SOURCEFREE_FALLBACK_NOT_UNIVERSAL_BEHAVIOR'}
    if len(eligible) != 1:
        return None
    return {'action': eligible[0]['action'], 'project_id': None,
            'purpose_selection_grade':
            'FICTIONAL_PREPROJECT_ORIENTATION_NOT_CONSCIOUS_INTENTION',
            'basis': ['HISTORICALLY_ACQUIRED_SENSORY_ORIENTATION'],
            'semantic_grade': 'SOURCEFREE_FALLBACK_NOT_UNIVERSAL_BEHAVIOR'}


def fallback_nonproject_deferral(options):
    """Conservative *offline* policy for a contradictory/withheld solicitation.

    R8's first implementation exposed learned WITHHOLD in the situated option
    but then the old action-only fallback could choose that option anyway.
    This is a real function gap: a private current that no selector reads.
    Deferral here is explicitly NOT a psychological law or an assertion that
    inhibition always wins. The semantic provider may propose a different
    historically plausible response. No candidate is silently deleted.
    """
    if any(o.get('project_courses') for o in options):
        return None
    if not any(o.get('action') == 'WAIT' for o in options):
        return None
    pressing = [o for o in options if o.get('preproject_recruitment', {}).get('status')
                in ('ACQUIRED_NONPROJECT_WITHHOLD',
                    'UNRESOLVED_PREPROJECT_CONTRADICTION')]
    approaching = [o for o in options if o.get('preproject_recruitment', {}).get('status')
                   == 'ACQUIRED_NONPROJECT_APPROACH']
    if pressing and not approaching:
        return {'action':'WAIT','project_id':None,
                'purpose_selection_grade':
                'HEURISTIC_DEFERRAL_UNDER_NONPROJECT_WITHHOLD_OR_CONTRADICTION',
                'basis':['RECRUITED_NONPROJECT_INHIBITION_NOT_RESOLVED'],
                'semantic_grade':'SOURCEFREE_FALLBACK_NOT_UNIVERSAL_BEHAVIOR'}
    return None
# A bounded relation of actual own action, personally received effect, an
# elected interval, and renewed activity. Same expectation owner, no clock
# controller, rhythm skill, hidden emitter recognition or infant milestone.
RECEIVED_COURSE = 'PREPROJECT_RECEIVED_ACTION_EFFECT_COURSE'
INTERRUPTED_COURSE = 'PREPROJECT_RECEIVED_INTERRUPTION_RESPONSE'
COURSE_CHOICE_FIELD = 'selected_received_course_analytic_only'

def _unique_course_row(rows):
    return rows[0] if len(rows)==1 else None


def _course_episode(world,actor,clock,op,location,addressed=None):
    """Actual performed and independently selected local episode + world join."""
    from .types import stable_id,digest
    from .historical_symbolic_means import performed_episode
    aid=actor['id']
    e=_unique_course_row([e for e in actor.get('lived_genesis_episodes',[]) if e.get('clock')==clock and e.get('actor')==aid and e.get('location')==location and e.get('actor_felt_attempt')==op])
    if (not e or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or e.get('selected_project_refs')!=[] or e.get('selected_addressed_party_ref')!=addressed
            or e.get('selected_possible_end_trial_ref') or not performed_episode(actor,e)):return None
    event,experience=e['event_ref'],e['experience_ref']
    if e['id']!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':experience}):return None
    p=_unique_course_row([p for p in actor.get('evidence_paths',[]) if p.get('event')==event and p.get('experience_ref')==experience])
    part=_unique_course_row([p for p in actor.get('participation_history',[]) if p.get('event_ref')==event and p.get('experience_ref')==experience and p.get('actor')==aid and p.get('own_attempted_operation')==op and p.get('own_status')=='PERFORMED'])
    if not p or not part or p.get('selected_project_refs')!=[] or p.get('practical_option_ref')!=e['selected_practical_option_ref']:return None
    witness=p.get('pre_world_operative_policy_witness_analytic_only') or {}
    if (witness.get('actor'),witness.get('chosen_operation'),witness.get('as_of_clock'),witness.get('selected_project_refs'))!=(aid,op,clock-1,[]):return None
    q=_unique_course_row([q for q in world.get('public_history',[]) if q.get('actor')==aid and q.get('clock')==clock and q.get('action')==op and q.get('status')=='PERFORMED'])
    if not q or q.get('target')!=addressed:return None
    sign=q.get('primary_occurrence_cue_ref')
    if (not isinstance(sign,str) or sign not in p.get('received_cue_refs',[]) or sign not in e.get('received_sign_refs',[]) or sign not in part.get('received_cue_refs',[])
            or not any(x.get('cue_ref')==sign and x.get('source_actor')==aid and x.get('kind')=='performed_'+op.lower() for x in e.get('personally_perceived_sign_sources',[]))):return None
    row={'event_ref':event,'episode_ref':e['id'],'experience_ref':experience,'clock':clock,'location':location,
         'operation':op,'option_ref':e['selected_practical_option_ref'],'sign_ref':sign,
         'episode_digest':digest(e),'participation_digest':digest(part),'occurrence_digest':digest(q)}
    return row,p,q


def _own_action_effect_once(world,actor,clock,location,allow_continuation=True):
    """Actual own selected TURN followed by actual selected ORIENT. The
    material object's identity comes from own selected action, not sound ID.
    """
    from .modality_history import qualified_oriented_material_sound
    from .types import stable_id
    received=_course_episode(world,actor,clock,'ORIENT',location)
    if not received:return None
    ro,p,_=received;s=qualified_oriented_material_sound(world,actor,p)
    if not s or s['source_configuration_analytic_only']!='OWN_ACTUAL_EMISSION' or s['emission_clock']!=clock-1:return None
    emission=_course_episode(world,actor,clock-1,'TURN_OBJECT',location)
    if not emission:return None
    turn,tp,q=emission;obj=q.get('object_ref')
    if (not isinstance(obj,str) or q.get('material_sound_cue_ref')!=s['emission_cue_ref'] or q.get('ordinary_object_act_ref')!=s['emission_act_ref_analytic_only']):return None
    # The incumbent ordinary alternative identity, or the explicitly selected
    # qualified continuation of the same actual native object operation.
    opt=stable_id('ordinary_practical_option',{'actor':actor['id'],'cue':f'ordinary_option:material_object_visible:{obj}:{clock-2}:TURN_OBJECT:None'})
    if turn['option_ref']!=opt:
        if not allow_continuation:return None
        choice=tp.get(COURSE_CHOICE_FIELD)
        if (not isinstance(choice,dict) or choice.get('operation')!='TURN_OBJECT' or choice.get('object_ref')!=obj
                or choice.get('actor')!=actor['id'] or choice.get('as_of_clock')!=clock-2
                or turn['option_ref']!=_course_option_id(choice)):return None
    return {'turn':turn,'orientation':ro,'sound_receipt_ref':s['receipt_ref'],'received_quality':s['ambient_quality'],
            'own_selected_object_ref':obj,'not_known_emitter_or_cause':True}


def _own_action_effect(world,actor,clock,location):
    """Conserve a renewed course's exact selected interval ancestry.

    Each linked use descends three ticks, so no recursive depth limit or
    inferred completion across a gap is needed. Ordinary own exercises are
    the stopping sources. No world event supplies a missing personal receipt.
    """
    current=_own_action_effect_once(world,actor,clock,location)
    if not current:return None
    result=current
    while current:
        turn=current['turn'];path=_unique_course_row([p for p in actor.get('evidence_paths',[]) if p.get('event')==turn['event_ref'] and p.get('experience_ref')==turn['experience_ref']])
        if not path:return None
        choice=path.get(COURSE_CHOICE_FIELD)
        if not choice:
            return result if _own_action_effect_once(world,actor,current['orientation']['clock'],location,False)==current else None
        if choice.get('interrupted_response_basis') is not None:
            return result if _qualified_interrupted_turn(world,actor,choice,current) else None
        if choice.get('reentry_basis') is not None:
            return result if _qualified_reentry_turn(world,actor,choice,current) else None
        before=current['orientation']['clock']-3
        prior=_own_action_effect_once(world,actor,before,location)
        wait=_course_episode(world,actor,before+1,'WAIT',location)
        if not prior or not wait:return None
        record=_unique_course_row([r for r in actor.get('expectations',[]) if r.get('id')==choice.get('expectation_ref') and r.get('acquisition')==RECEIVED_COURSE])
        if not record:return None
        b=record.get('received_course_basis') or {}
        if (record.get('actor')!=actor['id'] or b.get('location')!=location or type(b.get('clock')) is not int or b['clock']>=before
                or _course_origin(world,actor,b['clock'],location)!=b):return None
        expected={'actor':actor['id'],'location':location,'as_of_clock':before,'expectation_ref':record['id'],
                  'operation':'WAIT','object_ref':None,'received_course':prior,'not_a_conscious_reason_or_current_permission':True}
        if wait[1].get(COURSE_CHOICE_FIELD)!=expected or wait[0]['option_ref']!=_course_option_id(expected):return None
        expected={**expected,'as_of_clock':before+1,'operation':'TURN_OBJECT','object_ref':prior['own_selected_object_ref']}
        if choice!=expected or turn['option_ref']!=_course_option_id(expected):return None
        current=prior
    return None


def _other_received_effect(world,actor,clock,location):
    from .modality_history import qualified_oriented_material_sound
    r=_course_episode(world,actor,clock,'ORIENT',location)
    if not r:return None
    row,p,_=r;s=qualified_oriented_material_sound(world,actor,p)
    if not s or s['source_configuration_analytic_only']!='INDEPENDENT_OTHER_EMISSION' or s['emission_clock']!=clock-1:return None
    return {'orientation':row,'sound_receipt_ref':s['receipt_ref'],'received_quality':s['ambient_quality'],'not_known_emitter_or_cause':True}


def _course_origin(world,actor,clock,location):
    """A fixed small source court for the provisional relation, not a claim
    that any repetition, time gap, or Other exposure necessarily teaches it.
    """
    from .types import stable_id
    if type(clock) is not int or clock<7:return None
    first=_own_action_effect_once(world,actor,clock-3,location,False)
    second=_own_action_effect_once(world,actor,clock,location,False)
    interval=_course_episode(world,actor,clock-2,'WAIT',location)
    social=_other_received_effect(world,actor,clock-5,location)
    if not all((first,second,interval,social)):return None
    if first['own_selected_object_ref']!=second['own_selected_object_ref']:return None
    # Actual intervening own wait, never a guessed pause from elapsed days.
    # Restrict the source to the finite normal action path, not one already
    # projected from this acquisition or an arbitrary copied future course.
    wait,p,_=interval
    if p.get(COURSE_CHOICE_FIELD):return None
    basis={'actor':actor['id'],'location':location,'clock':clock,'other_received_occasion':social,
           'earlier_own_course':first,'interval':wait,'later_own_course':second,
           'not_causal_knowledge_or_automatic_transfer':True,'grade':GRADE}
    return {'id':stable_id('received_action_effect_course',basis),**basis}


def possible_received_course_anticipations(world,actor,experience,event):
    if experience.get('own_action')=='SIGNAL':return possible_interrupted_course(world,actor,experience,event)
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='ORIENT'
            or experience.get('status')!='PERFORMED' or actor['body']['language']>=.25
            or any(r.get('acquisition')==RECEIVED_COURSE and r.get('received_course_basis',{}).get('location')==experience.get('location') for r in actor.get('expectations',[]))):return []
    basis=_course_origin(world,actor,experience['clock'],experience['location'])
    if not basis or basis['later_own_course']['orientation']['event_ref']!=event:return []
    return [{'kind':'ACQUIRE_PREPROJECT_ANTICIPATION','received_course_basis':basis,
             'perceived_cue_ref':basis['later_own_course']['orientation']['sign_ref'],
             'possible_operation':'WAIT','orientation_mode':'APPROACH'}]


def _local_course_rows_standing(actor,rows):
    """Recheck local evidence on scratch admission, not just issuer equality."""
    from .types import digest,stable_id
    from .historical_symbolic_means import performed_episode
    from .modality_history import SOUND_FIELD,qualified_modalities
    try:
        aid=actor['id']
        for row,sound in rows:
            ev,ex=row['event_ref'],row['experience_ref'];op=row['operation'];sign=row['sign_ref']
            ep=_unique_course_row([e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ev and e.get('experience_ref')==ex])
            path=_unique_course_row([p for p in actor.get('evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex])
            part=_unique_course_row([p for p in actor.get('participation_history',[]) if p.get('event_ref')==ev and p.get('experience_ref')==ex and p.get('actor')==aid and p.get('own_attempted_operation')==op and p.get('own_status')=='PERFORMED'])
            if not ep or not path or not part:return False
            if (digest(ep)!=row['episode_digest'] or digest(part)!=row['participation_digest'] or not performed_episode(actor,ep)
                    or (ep.get('actor'),ep.get('clock'),ep.get('location'),ep.get('actor_felt_attempt'),ep.get('selected_practical_option_ref'))!=(aid,row['clock'],row['location'],op,row['option_ref'])
                    or path.get('practical_option_ref')!=row['option_ref'] or path.get('selected_project_refs')!=[]
                    or sign not in path.get('received_cue_refs',[]) or sign not in part.get('received_cue_refs',[])):return False
            w=path.get('pre_world_operative_policy_witness_analytic_only') or {}
            if (w.get('actor'),w.get('chosen_operation'),w.get('as_of_clock'),w.get('selected_project_refs'))!=(aid,op,row['clock']-1,[]):return False
            if sound:
                q=path.get(SOUND_FIELD) or {}
                if (q.get('id')!=sound['sound_receipt_ref'] or q.get('id')!=stable_id('received_oriented_material_sound',{k:v for k,v in q.items() if k!='id'})
                        or q.get('actor')!=aid or q.get('event')!=ev or q.get('experience_ref')!=ex or q.get('received_sign_ref')!=sign
                        or q.get('ambient_quality')!=sound['received_quality'] or 'auditory' not in qualified_modalities(aid,path)):return False
        return True
    except (KeyError,TypeError,ValueError):return False


def _actor_received_course_standing(actor,basis):
    try:
        early=basis['earlier_own_course'];late=basis['later_own_course'];social=basis['other_received_occasion']
        return _local_course_rows_standing(actor,[(early['turn'],None),(early['orientation'],early),(basis['interval'],None),(late['turn'],None),(late['orientation'],late),(social['orientation'],social)])
    except (KeyError,TypeError):return False


def admit_received_course(actor,experience,event,candidate,issued):
    if 'interrupted_response_basis' in candidate:return admit_interrupted_course(actor,experience,event,candidate,issued)
    from .types import stable_id,copy
    if (set(candidate)!={'kind','received_course_basis','perceived_cue_ref','possible_operation','orientation_mode'}
            or candidate not in issued or candidate.get('kind')!='ACQUIRE_PREPROJECT_ANTICIPATION'
            or candidate.get('possible_operation')!='WAIT' or candidate.get('orientation_mode')!='APPROACH'):
        raise ValueError('UNISSUED_RECEIVED_ACTION_EFFECT_COURSE')
    b=candidate['received_course_basis'];last=b['later_own_course']['orientation']
    if ((b['actor'],b['clock'],b['location'],last['event_ref'],last['experience_ref'],last['sign_ref'])!=
            (actor['id'],experience['clock'],experience['location'],event,experience['ref'],candidate['perceived_cue_ref'])
            or candidate['perceived_cue_ref'] not in _received(experience) or actor['body']['language']>=.25
            or not _actor_received_course_standing(actor,b)
            or b['id']!=stable_id('received_action_effect_course',{k:v for k,v in b.items() if k!='id'})):
        raise ValueError('UNQUALIFIED_RECEIVED_ACTION_EFFECT_COURSE')
    if any(r.get('acquisition')==RECEIVED_COURSE and r.get('received_course_basis',{}).get('location')==b['location'] for r in actor.get('expectations',[])):
        raise ValueError('DUPLICATE_RECEIVED_ACTION_EFFECT_COURSE')
    record={'id':stable_id('preproject_received_course',{'actor':actor['id'],'source':b['id']}),'actor':actor['id'],
            'acquisition':RECEIVED_COURSE,'received_course_basis':copy(b),'origin_event':event,
            'possible_operation':'WAIT','orientation_mode':'APPROACH','project_id':None,
            'not_a_conscious_reason_or_current_permission':True,'grade':GRADE}
    actor.setdefault('expectations',[]).append(record)
    return {'kind':'ACQUIRE_PREPROJECT_ANTICIPATION','expectation':record['id'],'operation':'WAIT','not_a_motive':True,'grade':GRADE}


def _course_option_id(basis):
    from .types import stable_id
    return stable_id('received_course_practical_option',basis)


def _received_course_current(world,actor,record):
    """Revalidate the retained source, then a fresh actual own course.
    Clock discontinuity suspends this bounded active course, not its history.
    """
    from .types import stable_id
    b=record.get('received_course_basis') or {};aid=actor['id'];clock=world['clock'];loc=world['positions'].get(aid)
    if (record.get('actor')!=aid or b.get('actor')!=aid or b.get('location')!=loc or type(b.get('clock')) is not int or b['clock']>=clock
            or record.get('id')!=stable_id('preproject_received_course',{'actor':aid,'source':b.get('id')})
            or record.get('origin_event')!=b.get('later_own_course',{}).get('orientation',{}).get('event_ref')
            or record.get('orientation_mode')!='APPROACH' or record.get('project_id') is not None
            or _course_origin(world,actor,b['clock'],loc)!=b):return None
    current=_own_action_effect(world,actor,clock,loc)
    if current:
        stage='WAIT';prior=None
    else:
        current=_own_action_effect(world,actor,clock-1,loc)
        wait=_course_episode(world,actor,clock,'WAIT',loc)
        if not current or not wait:return _reentry_current_at(world,actor,record,clock,loc)
        old,p,_=wait;prior=p.get(COURSE_CHOICE_FIELD)
        expected={'actor':aid,'location':loc,'as_of_clock':clock-1,'expectation_ref':record['id'],
                  'operation':'WAIT','object_ref':None,'received_course':current,
                  'not_a_conscious_reason_or_current_permission':True}
        if prior!=expected or old['option_ref']!=_course_option_id(expected):return None
        stage='TURN_OBJECT'
    if current['orientation']['clock']<=b['clock']:return None
    return {'actor':aid,'location':loc,'as_of_clock':clock,'expectation_ref':record['id'],
            'operation':stage,'object_ref':current['own_selected_object_ref'] if stage=='TURN_OBJECT' else None,
            'received_course':current,'not_a_conscious_reason_or_current_permission':True}


def project_received_course_expectations(world,actor):
    from .types import copy
    rows=copy(actor.get('expectations',[]))
    for r in rows:
        if r.get('acquisition') not in (RECEIVED_COURSE,INTERRUPTED_COURSE):continue
        r.pop('qualified_received_course_current',None) # never trust copied projection
        try:q=(_received_course_current(world,actor,r) if r['acquisition']==RECEIVED_COURSE else _interrupted_current(world,actor,r))
        except (KeyError,TypeError,ValueError):q=None
        if q:r['qualified_received_course_current']=q
    return rows


def annotate_received_course_alternatives(constitution,access,options):
    """Reuse ONLY the currently feasible incumbent practical alternative.
    Keep generic options, contrary currents and non-use available. A chosen
    object is not licensed by past acoustic familiarity.
    """
    from .types import copy
    out=[]
    for r in constitution.expectations:
        q=r.get('qualified_received_course_current')
        if r.get('acquisition') not in (RECEIVED_COURSE,INTERRUPTED_COURSE) or not q or q['actor']!=access.actor or q['location']!=access.location or q['as_of_clock']!=access.world_clock:continue
        if r['acquisition']==INTERRUPTED_COURSE:
            out.extend(_annotate_interrupted_course(r,q,options));continue
        for o in options:
            if o['action']!=q['operation']:continue
            original=[a for a in o.get('practical_alternatives',[]) if a.get('project_id') is None and a.get('world_request')=={'operation':q['operation'],'addressed_party_ref':None,'material_object_ref':q['object_ref']} and a.get('grounds_status') in ('EXPLORATORY_OR_UNRESOLVED_PROJECT_END','ACTOR_ACCESSIBLE_ORDINARY_OBJECT_COURSE')]
            if len(original)!=1:continue
            alt=copy(original[0]);alt.update(option_id=_course_option_id(q),grounds_status='ACQUIRED_RECEIVED_COURSE_CONTINUATION',received_course_continuation=copy(q))
            o['practical_alternatives'].append(alt)
            out.append({'kind':'HISTORICALLY_ACQUIRED_RECEIVED_COURSE_CURRENT','expectation_ref':r['id'],'operation':q['operation'],'option_ref':alt['option_id'],'possible_not_necessary_action':True,'grade':GRADE})
    return out


# A particular interruption may become a new, independently admitted practical
# relation, not a generalized demand for reassurance or a child's causal theory.
def _local_interruption_receipts(actor,b):
    from .types import digest,stable_id
    from .historical_symbolic_means import performed_episode
    from .mediated_efficacy import preproject_vocal_basis
    try:
        aid=actor['id'];wait=b['wait'];call=b['call'];other=b['responder_ref'];sign=call['sign_ref'];clock=call['clock'];loc=b['location'];own=b['own_course']
        if not _local_course_rows_standing(actor,[(own['turn'],None),(own['orientation'],own)]):return False
        for row,address in ((wait,None),(call,other)):
            ev,ex=row['event_ref'],row['experience_ref'];op=row['operation']
            ep=_unique_course_row([e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ev and e.get('experience_ref')==ex])
            path=_unique_course_row([p for p in actor.get('evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex])
            part=_unique_course_row([p for p in actor.get('participation_history',[]) if p.get('event_ref')==ev and p.get('experience_ref')==ex and p.get('actor')==aid and p.get('own_attempted_operation')==op and p.get('own_status')=='PERFORMED'])
            if not ep or not path or not part or not performed_episode(actor,ep):return False
            if (digest(ep)!=row['episode_digest'] or digest(part)!=row['participation_digest'] or ep.get('selected_addressed_party_ref')!=address
                    or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' or ep.get('selected_project_refs')!=[]
                    or (ep.get('actor'),ep.get('clock'),ep.get('location'),ep.get('actor_felt_attempt'),ep.get('selected_practical_option_ref'))!=(aid,row['clock'],loc,op,row['option_ref'])
                    or path.get('practical_option_ref')!=row['option_ref'] or row['sign_ref'] not in path.get('received_cue_refs',[])
                    or row['sign_ref'] not in part.get('received_cue_refs',[])):return False
            if op=='WAIT' and path.get(COURSE_CHOICE_FIELD)!=b['elected_wait']:return False
            if op=='SIGNAL' and (part.get('joint_participation_perceived') is not True or part.get('reciprocated_partner_actor_visible')!=other or b['speech_sign_ref'] not in path.get('received_cue_refs',[]) or b['speech_sign_ref'] not in part.get('received_cue_refs',[]) or b['speech_sign_ref'] not in ep.get('received_sign_refs',[])):return False
        early=preproject_vocal_basis(actor,loc,clock-1)
        v=_unique_course_row([v for v in actor.get('vocal_turn_experiences',[]) if v.get('id')==b['vocal_receipt_ref'] and v.get('actor')==aid and v.get('event_ref')==call['event_ref'] and v.get('experience_ref')==call['experience_ref'] and v.get('independently_responding_other_ref')==other and v.get('personally_received_response_sign_ref')==sign])
        return bool(early and v and digest(v)==b['vocal_receipt_digest'] and early['id']==v.get('ordinary_preproject_vocal_basis_ref') and early['anchor_actual_event_ref']==v.get('originating_own_vocal_event_ref') and call['option_ref']==stable_id('preproject_addressed_vocal_trial',{'actor':aid,'clock':clock-1,'other':other,'ordinary_basis':early['id']}))
    except (KeyError,TypeError,ValueError):return False


def _interruption_basis(world,actor,clock,location):
    """Exact elected own WAIT, independently settled removal, then actually
    answered elected nonverbal call. No material recovery inferred from reply.
    Limit this first source to the ordinary-start own action/effect course.
    """
    from .types import stable_id,digest
    from .material_objects import ordinary_object_state
    try:
        aid=actor['id']
        if type(clock) is not int or clock<10:return None
        own=_own_action_effect_once(world,actor,clock-3,location,False)
        wait=_course_episode(world,actor,clock-2,'WAIT',location)
        if not own or not wait:return None
        elected=wait[1].get(COURSE_CHOICE_FIELD) or {};parent=_unique_course_row([r for r in actor.get('expectations',[]) if r.get('id')==elected.get('expectation_ref') and r.get('acquisition')==RECEIVED_COURSE])
        if not parent:return None
        original=parent.get('received_course_basis') or {}
        if (parent.get('actor')!=aid or type(original.get('clock')) is not int or original['clock']>=clock-3
                or _course_origin(world,actor,original['clock'],location)!=original):return None
        expected={'actor':aid,'location':location,'as_of_clock':clock-3,'expectation_ref':parent['id'],'operation':'WAIT','object_ref':None,'received_course':own,'not_a_conscious_reason_or_current_permission':True}
        if elected!=expected or wait[0]['option_ref']!=_course_option_id(expected):return None
        obj=world.get('material_objects',{}).get(own['own_selected_object_ref']);state=ordinary_object_state(world,obj) if obj else None
        if state is None:return None
        removal=_unique_course_row([q for q in obj.get('ordinary_handling_history',[]) if q.get('clock')==clock-1 and q.get('operation')=='CARRY_OBJECT' and q.get('participant_kind')=='ACTOR' and q.get('participant')!=aid and q.get('before',{}).get('location')==location and q.get('after',{}).get('location')!=location])
        if not removal:return None
        # Actual no restore before the response, not current world knowledge.
        if any(clock-1<q['clock']<=clock for q in obj.get('ordinary_handling_history',[])):return None
        ev=_unique_course_row([q for q in world.get('public_history',[]) if q.get('clock')==clock and q.get('actor')==aid and q.get('action')=='SIGNAL' and q.get('status')=='PERFORMED' and q.get('coactor_action')=='SPEAK' and q.get('outcome')=='JOINT_ACTIVITY_PERFORMED' and q.get('coactor')==q.get('target') and q.get('coactor') not in (None,aid) and not q.get('coactor_material_effect')])
        if not ev:return None
        other=ev['coactor'];call=_course_episode(world,actor,clock,'SIGNAL',location,other)
        if not call:return None
        r,p,_=call;sign=r['sign_ref'];raw=_unique_course_row([q for q in world.get('cues',[]) if q.get('id')==sign and q.get('actual_independent_speech_response') is True and q.get('actor_accessible_speech_responder_ref')==other and q.get('kind')=='performed_signal' and q.get('modality')=='auditory'])
        speech=_unique_course_row([q for q in world.get('cues',[]) if q.get('id') in ev.get('coactor_contribution_cue_refs',[]) and q.get('source_actor')==other and q.get('kind')=='performed_speak' and q.get('clock')==clock and q.get('location')==location])
        v=_unique_course_row([v for v in actor.get('vocal_turn_experiences',[]) if v.get('event_ref')==r['event_ref'] and v.get('experience_ref')==r['experience_ref'] and v.get('source_route')=='ORDINARY_ACTOR_ADDRESSED_RESPONSIVE_LIFE'])
        if not raw or not speech or not v:return None
        from .mediated_efficacy import settled_aggregate_practice_witness
        settled=settled_aggregate_practice_witness(world,actor,v.get('ordinary_preproject_vocal_basis_ref'))
        if not settled:return None
        b={'actor':aid,'location':location,'clock':clock,'prior_expectation_ref':parent['id'],'prior_basis_ref':original['id'],
           'own_course':own,'wait':wait[0],'elected_wait':elected,'removed_object_ref':obj['id'],'removal_act_ref_analytic_only':removal['id'],'removal_digest_analytic_only':digest(removal),
           'call':r,'responder_ref':other,'speech_sign_ref':speech['id'],'vocal_receipt_ref':v['id'],'vocal_receipt_digest':digest(v),'settled_vocal_basis_digest_analytic_only':digest(settled),
           'not_known_cause_relief_or_restored_access':True,'grade':GRADE}
        return {'id':stable_id('received_interruption_response',b),**b} if _local_interruption_receipts(actor,b) else None
    except (KeyError,TypeError,ValueError):return None


def possible_interrupted_course(world,actor,experience,event):
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED' or actor['body']['language']>=.25):return []
    b=_interruption_basis(world,actor,experience['clock'],experience['location'])
    if not b or b['call']['event_ref']!=event or any(r.get('acquisition')==INTERRUPTED_COURSE and r.get('interrupted_response_basis',{}).get('prior_expectation_ref')==b['prior_expectation_ref'] for r in actor.get('expectations',[])):return []
    return [{'kind':'ACQUIRE_PREPROJECT_ANTICIPATION','interrupted_response_basis':b,'perceived_cue_ref':b['call']['sign_ref'],'possible_operation':'TURN_OBJECT','orientation_mode':'APPROACH'}]


def admit_interrupted_course(actor,experience,event,candidate,issued):
    from .types import stable_id,copy
    if (set(candidate)!={'kind','interrupted_response_basis','perceived_cue_ref','possible_operation','orientation_mode'} or candidate not in issued or candidate['kind']!='ACQUIRE_PREPROJECT_ANTICIPATION' or candidate['possible_operation']!='TURN_OBJECT' or candidate['orientation_mode']!='APPROACH'):
        raise ValueError('UNISSUED_INTERRUPTED_RESPONSE_COURSE')
    b=candidate['interrupted_response_basis'];call=b['call'];parent=_unique_course_row([r for r in actor.get('expectations',[]) if r.get('id')==b['prior_expectation_ref'] and r.get('acquisition')==RECEIVED_COURSE]);prior=parent.get('received_course_basis') if parent else None
    if (not prior or prior.get('id')!=b['prior_basis_ref'] or not _actor_received_course_standing(actor,prior) or not _local_interruption_receipts(actor,b)
            or (b['actor'],b['location'],b['clock'],call['event_ref'],call['experience_ref'],call['sign_ref'])!=(actor['id'],experience['location'],experience['clock'],event,experience['ref'],candidate['perceived_cue_ref'])
            or candidate['perceived_cue_ref'] not in _received(experience) or b['speech_sign_ref'] not in _received(experience) or actor['body']['language']>=.25
            or b['id']!=stable_id('received_interruption_response',{k:v for k,v in b.items() if k!='id'})):
        raise ValueError('UNQUALIFIED_INTERRUPTED_RESPONSE_COURSE')
    if any(r.get('acquisition')==INTERRUPTED_COURSE and r.get('interrupted_response_basis',{}).get('prior_expectation_ref')==b['prior_expectation_ref'] for r in actor.get('expectations',[])):raise ValueError('DUPLICATE_INTERRUPTED_RESPONSE_COURSE')
    r={'id':stable_id('preproject_interrupted_response',{'actor':actor['id'],'source':b['id']}),'actor':actor['id'],'acquisition':INTERRUPTED_COURSE,'interrupted_response_basis':copy(b),'origin_event':event,'possible_operation':'TURN_OBJECT','orientation_mode':'APPROACH','project_id':None,'not_a_conscious_reason_or_current_permission':True,'grade':GRADE}
    actor.setdefault('expectations',[]).append(r)
    return {'kind':'ACQUIRE_PREPROJECT_ANTICIPATION','expectation':r['id'],'operation':'TURN_OBJECT','not_a_motive':True,'grade':GRADE}


def _interrupted_current_at(world,actor,record,clock,loc):
    from .types import stable_id
    b=record.get('interrupted_response_basis') or {};aid=actor['id']
    if (record.get('actor')!=aid or b.get('location')!=loc or type(b.get('clock')) is not int or b['clock']>clock or record.get('id')!=stable_id('preproject_interrupted_response',{'actor':aid,'source':b.get('id')}) or record.get('origin_event')!=b.get('call',{}).get('event_ref') or record.get('orientation_mode')!='APPROACH' or record.get('project_id') is not None or _interruption_basis(world,actor,b['clock'],loc)!=b):return None
    current=b if b['clock']==clock else _interruption_basis(world,actor,clock,loc)
    if not current or current['prior_expectation_ref']!=b['prior_expectation_ref']:return None
    return {'actor':aid,'location':loc,'as_of_clock':clock,'expectation_ref':record['id'],'operation':'TURN_OBJECT','object_ref':None,'interrupted_response_basis':current,'not_a_conscious_reason_or_current_permission':True}


def _interrupted_current(world,actor,record):
    return _interrupted_current_at(world,actor,record,world['clock'],world['positions'].get(actor['id']))


def _annotate_interrupted_course(record,q,options):
    from .types import copy
    removed=q['interrupted_response_basis']['removed_object_ref'];out=[]
    for o in options:
        if o['action']!='TURN_OBJECT':continue
        native=[a for a in o.get('practical_alternatives',[]) if a.get('grounds_status')=='ACTOR_ACCESSIBLE_ORDINARY_OBJECT_COURSE' and a.get('project_id') is None and a.get('world_request',{}).get('addressed_party_ref') is None]
        if any(a['world_request']['material_object_ref']==removed for a in native):continue
        for a in native:
            b={**q,'object_ref':a['world_request']['material_object_ref']};alt=copy(a);alt.update(option_id=_course_option_id(b),grounds_status='ACQUIRED_RECEIVED_COURSE_CONTINUATION',received_course_continuation=copy(b));o['practical_alternatives'].append(alt)
            out.append({'kind':'HISTORICALLY_ACQUIRED_INTERRUPTED_COURSE_CURRENT','expectation_ref':record['id'],'operation':'TURN_OBJECT','option_ref':alt['option_id'],'possible_not_necessary_action':True,'grade':GRADE})
    return out


def _qualified_interrupted_turn(world,actor,choice,current):
    record=_unique_course_row([r for r in actor.get('expectations',[]) if r.get('id')==choice.get('expectation_ref') and r.get('acquisition')==INTERRUPTED_COURSE])
    if not record:return False
    q=_interrupted_current_at(world,actor,record,current['turn']['clock']-1,current['turn']['location'])
    obj=current['own_selected_object_ref']
    return bool(q and obj!=q['interrupted_response_basis']['removed_object_ref'] and choice=={**q,'object_ref':obj})


def _reentry_current_at(world,actor,record,clock,loc):
    """Retained elected organization can be re-entered, not automatically revived.

    Bounded same-site ordinary-start course, actually removed and restored
    object, only elected rest/wait intervening, at least one elected interval
    while absent, fresh independently elected visual orientation to that exact
    object. No elapsed-time completion, object recognition or abandoned goal
    deduced; no requirement to elect the optional continuation.
    """
    from .types import stable_id,digest
    from .modality_history import qualified_oriented_material_surface
    from .material_objects import ordinary_object_state
    try:
        aid=actor['id'];b=record.get('received_course_basis') or {}
        if (record.get('acquisition')!=RECEIVED_COURSE or record.get('actor')!=aid or b.get('location')!=loc or type(b.get('clock')) is not int or b['clock']>=clock or _course_origin(world,actor,b['clock'],loc)!=b or record.get('id')!=stable_id('preproject_received_course',{'actor':aid,'source':b['id']}) or record.get('origin_event')!=b['later_own_course']['orientation']['event_ref'] or record.get('orientation_mode')!='APPROACH' or record.get('project_id') is not None):return None
        latest=_course_episode(world,actor,clock,'ORIENT',loc)
        if not latest:return None
        surface=qualified_oriented_material_surface(world,actor,latest[1])
        if not surface:return None
        # Latest own attempted history, not every passive exposure. A later
        # non-rest/wait own act ends this bounded pending route. No silent
        # reconstruction across a skipped or externally requested own action.
        past=sorted([e for e in actor.get('lived_genesis_episodes',[]) if type(e.get('clock')) is int and b['clock']<e['clock']<clock and e.get('actor_felt_attempt') is not None],key=lambda e:e['clock'],reverse=True)
        intervals=[];pending=None;own=None
        for e in past:
            op=e['actor_felt_attempt']
            if op not in ('REST','WAIT'):return None
            r=_course_episode(world,actor,e['clock'],op,loc)
            if not r:return None
            choice=r[1].get(COURSE_CHOICE_FIELD)
            if choice:
                if op!='WAIT' or choice.get('expectation_ref')!=record['id']:return None
                own=_own_action_effect_once(world,actor,e['clock']-1,loc,False)
                if not own:return None
                expected={'actor':aid,'location':loc,'as_of_clock':e['clock']-1,'expectation_ref':record['id'],'operation':'WAIT','object_ref':None,'received_course':own,'not_a_conscious_reason_or_current_permission':True}
                if choice!=expected or r[0]['option_ref']!=_course_option_id(expected):return None
                pending=r[0];break
            intervals.append(r[0])
        if not pending or not intervals or own['own_selected_object_ref']!=surface['object_ref']:return None
        obj=world.get('material_objects',{}).get(surface['object_ref']);state=ordinary_object_state(world,obj) if obj else None
        if state is None:return None
        acts=[x for x in obj.get('ordinary_handling_history',[]) if pending['clock']<x['clock']<=clock]
        if len(acts)!=2:return None
        removed,returned=acts
        if any(x['operation']!='CARRY_OBJECT' or x['participant_kind']!='ACTOR' or x['participant']==aid for x in acts):return None
        if not (removed['before']['location']==loc and removed['after']['location']!=loc and returned['before']['location']==removed['after']['location'] and returned['after']['location']==loc and returned['clock']<clock and any(removed['clock']<x['clock']<returned['clock'] for x in intervals)):return None
        source={'elected_interval':pending,'earlier_own_course':own,'intervening_intervals':list(reversed(intervals)),
                'removed_act_ref_analytic_only':removed['id'],'removed_digest_analytic_only':digest(removed),'returned_act_ref_analytic_only':returned['id'],'returned_digest_analytic_only':digest(returned),'fresh_orientation':latest[0],'fresh_surface_receipt':surface,'not_known_cause_or_automatically_resumed_goal':True}
        return {'actor':aid,'location':loc,'as_of_clock':clock,'expectation_ref':record['id'],'operation':'TURN_OBJECT','object_ref':surface['object_ref'],'reentry_basis':source,'not_a_conscious_reason_or_current_permission':True}
    except (KeyError,TypeError,ValueError):return None


def _qualified_reentry_turn(world,actor,choice,current):
    record=_unique_course_row([r for r in actor.get('expectations',[]) if r.get('id')==choice.get('expectation_ref') and r.get('acquisition')==RECEIVED_COURSE])
    return bool(record and choice==_reentry_current_at(world,actor,record,current['turn']['clock']-1,current['turn']['location']) and choice['object_ref']==current['own_selected_object_ref'])
