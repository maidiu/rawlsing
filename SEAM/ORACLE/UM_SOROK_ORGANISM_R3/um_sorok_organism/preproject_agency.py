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