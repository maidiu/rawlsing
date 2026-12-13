"""R8 historically acquired self-regulation, not a sovereign will module.

An actual actor may acquire a *practice* for organizing later initiative. The
practice is an ordinary actor-owned form with tendencies read by the inherited
psychodynamic engine; bodily/world constraints and other currents still govern.
This candidate is fictional sourcefree psychological construction, not native
CAN/ADP theory or proof of introspective accuracy.
"""
import hashlib
import json
import math

GRADE = 'SOURCEFREE_RESEARCH_PROVISIONAL'


def _ref(name, value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False,
                     allow_nan=False, separators=(',', ':'))
    return name + '_' + hashlib.sha256(raw.encode('utf8')).hexdigest()[:16]


def acquire_reflective_regulation(actor, experience, event_ref, proposal,
                                  allowed_actions,*,issued_statement_methods=()):
    """Build a learned form after an actor's real enacted, experienced activity.

    Must depend on an actual earlier actor-owned practice or undertaking. A
    language threshold gates ONLY a reflective self-description, not agency,
    desire, primitive goal-directedness, anticipation, or nonverbal inhibition.
    Future action still requires bodily eligibility and the world's actual
    permissions; opposition is not resolved by creating this practice.
    """
    if experience.get('actor') != actor.get('id') or not event_ref:
        raise ValueError('REFLECTIVE_ACTOR_IDENTITY_MISMATCH')
    body = actor.get('body', {})
    language, regulation = body.get('language'), body.get('regulation')
    if (isinstance(language, bool) or not isinstance(language,(int,float)) or
            not math.isfinite(language) or language < .35 or
            isinstance(regulation, bool) or not isinstance(regulation,(int,float)) or
            not math.isfinite(regulation) or regulation < .20):
        raise ValueError('REFLECTIVE_CAPACITY_NOT_YET_AVAILABLE')
    enactment = experience.get('felt_enactment') or {}
    if (not experience.get('participated') or
            experience.get('status') not in ('PERFORMED','PARTIAL') or
            not experience.get('own_action') or
            enactment.get('attempted_operation') != experience['own_action']):
        raise ValueError('REFLECTIVE_NO_ENACTED_ACTOR_ACTIVITY')
    target = proposal.get('future_operation')
    if type(target) is not str or target not in allowed_actions:
        raise ValueError('REFLECTIVE_NEW_UNLICENSED_OPERATION')
    tendency = proposal.get('recruitment_polarity')
    if tendency not in ('APPROACH','WITHHOLD'):
        raise ValueError('REFLECTIVE_UNSUPPORTED_RECRUITMENT')
    # An analyst cannot fabricate a personal source merely by citing a future
    # project. It must already be owned by this particular actor.
    source = proposal.get('historical_source_ref')
    known = set(actor.get('forms', {})) | {
        p.get('id') for p in actor.get('projects', []) if isinstance(p,dict)}
    if type(source) is not str or source not in known:
        raise ValueError('REFLECTIVE_UNOWNED_HISTORICAL_SOURCE')
    seen = {c['id']: c for c in experience.get('perceived_cues', [])
            if isinstance(c,dict) and isinstance(c.get('id'), str)}
    sign_id = proposal.get('perceived_cue_ref')
    if sign_id not in seen:
        raise ValueError('REFLECTIVE_UNEXPERIENCED_SIGN')
    tags = seen[sign_id].get('tags', [])
    if (not isinstance(tags,list) or not tags or len(tags)>16 or
            any(type(t) is not str or not t.strip() for t in tags)):
        raise ValueError('REFLECTIVE_INVALID_CONTEXT_CUES')
    location = actor.get('location')
    if type(location) is not str or not location:
        raise ValueError('REFLECTIVE_NO_ACTUAL_LOCATION')
    method_basis=None
    if 'routine_reorganization_basis_ref' in proposal:
        from .historical_routine_reorganization import qualify_method
        method_basis=qualify_method(actor,experience,event_ref,proposal,issued_statement_methods=issued_statement_methods)
    disposition=proposal.get('prior_method_disposition','SUPERSEDE')
    if 'prior_method_disposition' in proposal and (method_basis is None or method_basis['prior_method_ref'] is None
            or type(disposition) is not str or disposition not in ('RETAIN','SUPERSEDE')):
        raise ValueError('REGULATORY_METHOD_INVALID_PARENT_DISPOSITION')
    # This is not a direct action entitlement, nor an introspectively certain
    # motive. It is a recruitable, fallible self-organizing operation.
    ident = _ref('regulation',{'actor':actor['id'],'event':event_ref,
                              'source':source,'operation':target,'polarity':tendency})
    if ident in actor.get('forms', {}):
        raise ValueError('REFLECTIVE_DUPLICATE_FORM')
    form = {'id': ident, 'actor':actor['id'], 'kind':'PRACTICE',
            'content':'self-organizing practice with respect to '+target.lower(),
            'cues':sorted(set(t.strip().casefold() for t in tags)),
            'enables':[], 'tendencies':[{'action':target,'polarity':tendency,
                                       'cue_terms':sorted(set(t.strip().casefold() for t in tags))}],
            'scope':{'locations':[location]},
            'strength':.4, 'body_min':0, 'access':'ACQUIRED_REFLECTIVE_PRACTICE',
            'lifecycle':'ACTIVE','origin':[event_ref],
            'historical_source_ref':source,
            'actor_enactment_ref':experience['ref'],
            'actor_received_cue_ref':sign_id,
            'conscious_intention':'PROVISIONAL_PRACTICE_NOT_FULL_CAUSAL_EXPLANATION',
            'does_not_override_other_currents':True,
            'does_not_grant_world_feasibility':True,
            'source_grade':GRADE}
    # Development owner commits atomically on detached actor; this helper
    # makes its only actor-local change to that staged copy.
    if method_basis is not None:
        form['routine_reorganization_basis']=method_basis
        form['content']=proposal['method_meaning']
        parent=method_basis['prior_method_ref']
        if parent is not None:
            # New optional constitution of the method, not deletion of its history.
            if 'prior_method_disposition' in proposal:
                form['prior_method_disposition']=disposition
            if disposition=='SUPERSEDE':
                actor['forms'][parent]['lifecycle']='DORMANT'
                actor['forms'][parent]['superseded_by_regulatory_method']=ident
    actor.setdefault('forms', {})[ident] = form
    return {'kind':'ACQUIRE_REFLECTIVE_REGULATION','form':ident,
            'historical_source_ref':source, 'polarity':tendency,
            'future_operation':target,'not_sovereign_agency':True,'grade':GRADE}

# Private activity extends the acquired self-organization owner. A WAIT is
# only the public carrier of elapsed time, never evidence of thinking.
from .types import stable_id, copy, digest

_PRIVATE_MEANS=('REST','ORIENT','EAT')

def _capacity(body):
    return all(type(body.get(k)) in (int,float) and math.isfinite(body[k])
               and body[k]>=v for k,v in (('language',.35),('regulation',.20),('rest',.12)))

def qualified_ordinary_affect_memory(actor,experience,event_ref,basis):
    """An optional, fallible memory of an actually experienced formation.
    An analyst's label is not itself the child's remembered content.
    This bounded explicit-memory route uses the inherited reflective
    capacity threshold, not a claim that infants cannot remember."""
    if (experience.get('actor')!=actor.get('id') or not _capacity(actor['body'])
            or type(basis) is not dict
            or basis.get('formation_source')!='OWN_ORDINARY_PROJECT_EXERCISE'
            or basis.get('current_event_ref')!=event_ref
            or basis.get('current_experience_ref')!=experience.get('ref')
            or basis.get('location')!=experience.get('location')
            or basis.get('current_cue_ref') not in {
                c.get('id') for c in experience.get('perceived_cues',[])}):
        return None
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref
           and p.get('experience_ref')==experience['ref']
           and p.get('own_action')=='SING'
           and p.get('selected_project_refs')==[basis.get('project_ref')]
           and basis.get('current_cue_ref') in p.get('received_cue_refs',[])]
    rows=[a for e in actor.get('expectations',[]) if e.get('actor')==actor['id']
          and e.get('id')==basis.get('expectation_ref')
          for a in e.get('affective_organizations',[])
          if a.get('actor')==actor['id'] and a.get('origin_event_ref')==event_ref
          and a.get('basis')==basis and a.get('project_ref')==e.get('project_id')]
    if len(paths)!=1 or len(rows)!=1:return None
    a=rows[0]
    if a.get('id')!=stable_id('activity_affect',{'actor':actor['id'],'basis':basis}):return None
    return {'affect_ref':a['id'],'expectation_ref':a['expectation_ref'],
            'project_ref':a['project_ref'],'event_ref':event_ref,
            'experience_ref':experience['ref'],'received_sign_ref':basis['current_cue_ref'],
            'location':experience['location'],'not_verified_recollection_or_self_explanation':True}


def _qualified_ordinary_memory_link(m,a,path,episode):
    b=m.get('ordinary_affect_memory')
    if type(b) is not dict:return False
    basis=a.get('basis',{})
    return (a.get('actor')==episode.get('actor')
            and basis.get('formation_source')=='OWN_ORDINARY_PROJECT_EXERCISE'
            and a.get('id')==b.get('affect_ref')==stable_id('activity_affect',{'actor':a.get('actor'),'basis':basis})
            and a.get('expectation_ref')==b.get('expectation_ref')
            and a.get('project_ref')==b.get('project_ref')
            and a.get('origin_event_ref')==b.get('event_ref')==path.get('event')==episode.get('event_ref')
            and m.get('origin')==[b.get('event_ref')]
            and b.get('experience_ref')==m.get('experience')==path.get('experience_ref')==episode.get('experience_ref')
            and b.get('location')==episode.get('location')==basis.get('location')
            and basis.get('current_event_ref')==b.get('event_ref')
            and basis.get('current_experience_ref')==b.get('experience_ref')
            and path.get('own_action')=='SING'
            and path.get('selected_project_refs')==[b.get('project_ref')]
            and b.get('received_sign_ref')==basis.get('current_cue_ref')
            and b.get('received_sign_ref') in path.get('received_cue_refs',[])
            and b.get('received_sign_ref') in episode.get('received_sign_refs',[]))


def _history_rows(history,name):
    return history.get(name,[]) if isinstance(history,dict) else getattr(history,name,[])


def _unique_origins(rows,key,wanted):
    # Exact origin lookup in the existing owner history. An ambiguous event
    # does not become a witness through dictionary last-write-wins.
    found={}
    for row in rows:
        ref=row.get(key)
        if ref in wanted:
            found[ref]=None if ref in found else row
    return found


def _affects_at_origins(history,aid,wanted):
    found={}
    for exp in _history_rows(history,'expectations'):
        if exp.get('actor')!=aid:continue
        for a in exp.get('affective_organizations',[]):
            ref=a.get('origin_event_ref')
            if (ref in wanted and a.get('actor')==aid
                    and a.get('expectation_ref')==exp.get('id')):
                found.setdefault(ref,[]).append(a)
    return found


def _ordinary_memory_origin_qualified(history,aid,m,clock):
    source=m.get('ordinary_affect_memory')
    if not isinstance(source,dict) or type(source.get('event_ref')) is not str:return False
    ref=source['event_ref'];wanted={ref}
    path=_unique_origins(_history_rows(history,'evidence_paths'),'event',wanted).get(ref)
    episode=_unique_origins(_history_rows(history,'lived_genesis_episodes'),'event_ref',wanted).get(ref)
    if (not path or not episode or episode.get('actor')!=aid
            or type(episode.get('clock')) is not int or episode['clock']>clock):return False
    matches=[a for a in _affects_at_origins(history,aid,wanted).get(ref,[])
             if _qualified_ordinary_memory_link(m,a,path,episode)]
    return len(matches)==1


def private_trial_path_matches(history,trial):
    """Verify the exact issued trial, not just a successful action label."""
    ref=trial.get('event_ref')
    if type(ref) is not str or type(trial.get('original_situated_trial_ref')) is not str:return False
    p=_unique_origins(_history_rows(history,'evidence_paths'),'event',{ref}).get(ref)
    return bool(p and p.get('experience_ref')==trial.get('experience_ref')
                and p.get('own_action')==trial.get('operation')
                and p.get('provisional_end_trial_ref_analytic_only')==trial['original_situated_trial_ref']
                and p.get('selected_project_refs')==[])


def received_event_source(experience,event_ref):
    """Retain actually received outward signs, not an own act or another mind.

    Runtime supplies only the current event's sensory-filtered cues. Mere
    co-presence is not an occurrence. No analytic world state is retained.
    """
    aid=experience.get('actor');clock=experience.get('clock');loc=experience.get('location')
    if (experience.get('own_action') is not None or experience.get('status')!='OBSERVED'
            or experience.get('felt_enactment') is not None or experience.get('felt_effect') is not None
            or not all(isinstance(x,str) and x for x in (aid,event_ref,experience.get('ref'),loc))
            or type(clock) is not int):return None
    signs=[{'ref':c['id'],'kind':c['kind'],'source_actor':c['source_actor'],'tags':copy(c.get('tags',[]))}
           for c in experience.get('perceived_cues',[]) if isinstance(c.get('id'),str)
           and isinstance(c.get('source_actor'),str) and c['source_actor']!=aid
           and c.get('kind') not in ('coactor_present','material_object_present','public_notice_visible','visitor_vocal_partner')
           and isinstance(c.get('kind'),str)]
    if not signs or len({x['ref'] for x in signs})!=len(signs):return None
    return {'actor':aid,'event_ref':event_ref,'experience_ref':experience['ref'],'clock':clock,
            'location':loc,'signs':signs,'no_own_attempt_or_other_mind_inferred':True}


def _received_event_memory_witness(history,aid,memory,sign_ref):
    orig=memory.get('origin');ex=memory.get('experience')
    if not isinstance(orig,list) or len(orig)!=1 or not isinstance(orig[0],str) or not isinstance(ex,str):return None
    event=orig[0];path=_unique_origins(_history_rows(history,'evidence_paths'),'event',{event}).get(event)
    if (not path or path.get('experience_ref')!=ex or path.get('own_action') is not None
            or path.get('purpose_status')!='NO_ACTOR_AUTHORED_ATTEMPT' or path.get('practical_option_ref') is not None):return None
    r=path.get('received_event_source_analytic_only')
    if (not isinstance(r,dict) or r.get('actor')!=aid or r.get('event_ref')!=event or r.get('experience_ref')!=ex
            or type(r.get('clock')) is not int or not isinstance(r.get('location'),str)
            or r.get('no_own_attempt_or_other_mind_inferred') is not True):return None
    signs=[q for q in r.get('signs',[]) if q.get('ref')==sign_ref]
    native=[q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign_ref]
    if (len(signs)!=1 or native!=signs or sign_ref not in path.get('received_cue_refs',[])
            or signs[0].get('source_actor') in (None,aid)
            or signs[0].get('kind') in ('coactor_present','material_object_present','public_notice_visible','visitor_vocal_partner')):return None
    return {'actor':aid,'event_ref':event,'experience_ref':ex,'clock':r['clock'],'location':r['location'],
            'sign_ref':sign_ref,'source_actor':signs[0]['source_actor'],'sign_kind':signs[0]['kind'],
            'path_digest':digest(path),'received_source_digest':digest(r),
            **({'memory_ref':memory['id'],'content_digest':digest(memory['content'])}
               if isinstance(memory.get('id'),str) and isinstance(memory.get('content'),str) else {}),
            'remembered_meaning_not_other_intention_or_world_truth':True}


def received_event_memory_standing(history,aid,memory):
    w=memory.get('received_event_memory')
    return isinstance(w,dict) and _received_event_memory_witness(history,aid,memory,w.get('sign_ref'))==w


def possible_received_event_memories(actor,experience,event_ref):
    if not _capacity(actor['body']):return []
    r=received_event_source(experience,event_ref)
    if not r or r['actor']!=actor['id']:return []
    out=[]
    for sign in r['signs']:
        w=_received_event_memory_witness(actor,actor['id'],{'origin':[event_ref],'experience':experience['ref']},sign['ref'])
        if not w or w['received_source_digest']!=digest(r):continue
        if any(m.get('received_event_memory',{}).get('event_ref')==event_ref and m.get('received_event_memory',{}).get('sign_ref')==sign['ref'] for m in actor.get('memories',[])):continue
        out.append({'kind':'MEMORY','received_event_memory_ref':sign['ref'],'content_requires_actor_local_semantic_proposal':True})
        if len(out)>=8:break
    return out


def qualify_received_event_memory(actor,experience,event_ref,entry,candidate):
    ref=candidate.get('received_event_memory_ref')
    if (candidate.get('kind')!='MEMORY' or set(candidate)-{'kind','received_event_memory_ref','content','cue_terms','manifestation'}
            or not any(q['received_event_memory_ref']==ref for q in possible_received_event_memories(actor,experience,event_ref))
            or not isinstance(entry.get('content'),str) or not entry['content'].strip() or len(entry['content'])>512):
        raise ValueError('RECEIVED_EVENT_MEMORY_UNQUALIFIED')
    entry['received_event_memory']=_received_event_memory_witness(actor,actor['id'],entry,ref)
    if not received_event_memory_standing(actor,actor['id'],entry):raise ValueError('RECEIVED_EVENT_MEMORY_UNQUALIFIED')


def _iter_private_rehearsals(actor,clock,location,available_operations,*,body=None, comparison=False,
                             _ordinary_memory_refs=None):
    """Actor-local, finite recollective opportunities; no matching external cue required.

    Historical memory is fallible acquired content, not a replay of a world
    archive. An affect acquired in the same lived event may be its object.
    Nondeclarative traces do not become explicit remembered propositions.
    """
    if not _capacity(actor['body'] if body is None else body):return
    if 'WAIT' not in available_operations:return
    means=[m for m in _PRIVATE_MEANS if m in available_operations]
    if not means:return
    aid=actor['id']
    # Limit what is offered, not the age of evidence. A memory that remains
    # explicitly accessible is not silently forgotten because unrelated
    # events displaced its origin from an arbitrary tail window.
    from .historical_memory_access import restored_access_qualified
    if _ordinary_memory_refs is not None and not comparison:return
    memories=[m for m in actor.get('memories',[]) if m.get('status')=='ACTOR_ACCESSIBLE'
              and (_ordinary_memory_refs is None or m.get('id') in _ordinary_memory_refs)
              and restored_access_qualified(actor,m,clock)
              and isinstance(m.get('origin'),list) and len(m['origin'])==1
              and type(m['origin'][0]) is str]
    origins={m['origin'][0] for m in memories}
    paths=_unique_origins(actor.get('evidence_paths',[]),'event',origins)
    episodes=_unique_origins(actor.get('lived_genesis_episodes',[]),'event_ref',origins)
    affects=_affects_at_origins(actor,aid,origins)
    for m in reversed(memories):
        origins=m.get('origin',[])
        if (m.get('status')!='ACTOR_ACCESSIBLE' or len(origins)!=1
                or type(m.get('content')) is not str or not m['content'].strip()
                or type(m.get('id')) is not str):continue
        path=paths.get(origins[0]);episode=episodes.get(origins[0]);received=m.get('received_event_memory')
        if received is not None:
            if not comparison or not received_event_memory_standing(actor,aid,m) or received['clock']>clock:continue
            cues=[received['sign_ref']];source_location=received['location']
        else:
            if (not path or not episode or path.get('experience_ref')!=m.get('experience')
                    or episode.get('experience_ref')!=m.get('experience')
                    or episode.get('actor')!=aid
                    or type(episode.get('clock')) is not int or episode['clock']>clock
                    or (not comparison and episode.get('location')!=location)):continue
            cues=sorted(set(path.get('received_cue_refs',[]))&set(episode.get('received_sign_refs',[])))
            source_location=episode['location']
        pm=m.get('private_motif_memory')
        if pm:
            from .relational_metabolism import private_motif_memory_witness
            if not comparison or private_motif_memory_witness(actor,m,pm.get('motif_ref'))!=pm:continue
        elif not cues:continue
        if received is not None and any(k in m for k in ('private_motif_memory','private_product_memory','ordinary_affect_memory')):continue
        if pm or received is not None:
            linked=[]
        elif m.get('ordinary_affect_memory'):
            linked=[a for a in affects.get(origins[0],[])
                    if _qualified_ordinary_memory_link(m,a,path,episode)]
            # A specially formed memory can refer only to its exact affect,
            # never to another formation sharing the same actual event.
            if len(linked)!=1:continue
        else:
            # Generic memory never borrows a coincident ordinary affect.
            linked=[a for a in affects.get(origins[0],[])
                    if a.get('basis',{}).get('formation_source')!='OWN_ORDINARY_PROJECT_EXERCISE']
        # Keep the memory-only course distinct from affect-directed rehearsal.
        for aff in ([None] if _ordinary_memory_refs is not None else [*linked,None]):
            ar=aff['id'] if aff else None
            if not comparison and any(x.get('affect_ref')==ar for x in m.get('private_rehearsals',[])):continue
            basis={'actor':aid,'as_of_clock':clock,'location':location,
                   'memory_ref':m['id'],'memory_event_ref':origins[0],
                   'memory_experience_ref':m['experience'],'historical_received_cue_refs':cues,
                   'affect_ref':ar,'possible_means':means}
            if comparison:
                basis['comparison_source_location']=source_location
            if received is not None:basis['received_event_memory']=copy(received)
            if pm:
                from .relational_metabolism import affective_motif_object
                obj=affective_motif_object(actor,m,pm['motif_ref'])
                if not obj:continue
                basis['private_motif_memory']=copy(pm)
                basis['affective_motif_object']=obj
            if 'private_product_memory' in m:
                # Product memory is a distinct optional comparison source. Do not
                # silently degrade an invalid product to generic remembered content.
                if not comparison or not private_product_memory_standing(actor,aid,m):continue
                basis['private_product_memory']=copy(m['private_product_memory'])
            if aff is not None and m.get('ordinary_affect_memory'):
                basis['ordinary_affect_memory']=copy(m['ordinary_affect_memory'])
            if m.get('undertaking_attention'):
                receipt=m['undertaking_attention']
                if (path.get('undertaking_attention')!=receipt
                        or receipt.get('cue_ref') not in cues):continue
                basis['undertaking_attention']=copy(receipt)
            if m.get('correspondence_attention'):
                receipt=m['correspondence_attention']
                if (path.get('correspondence_attention')!=receipt
                        or receipt.get('received_cue_ref') not in cues):continue
                basis['correspondence_attention']=copy(receipt)
            if m.get('focal_encounter'):
                receipt=m['focal_encounter']
                if (path.get('focal_encounter')!=receipt
                        or receipt.get('cue_ref') not in cues):continue
                basis['focal_encounter']=copy(receipt)
            yield {**basis,'rehearsal_id':stable_id('private_rehearsal_option',basis),
                        'remembered_content_hypothesis':m['content'][:400],
                        'affective_object':copy(aff) if aff else None,
                        'not_current_perception_or_accurate_memory_proof':True,
                        'carrier_operation':'WAIT','grade':GRADE}


def offer_private_rehearsals(actor,clock,location,available_operations,*,body=None, comparison=False,
                             _ordinary_memory_refs=None):
    from itertools import islice
    return list(islice(_iter_private_rehearsals(actor,clock,location,available_operations,body=body,
                           comparison=comparison,_ordinary_memory_refs=_ordinary_memory_refs),12))


def _historical_relation_object(history, memory, relation_ref):
    """Original acquired relation, not today's activation or a worldly fact.

    Revision of its efficacy must not retroactively invalidate the memory
    through which it was personally considered. Verify the founding identity.
    """
    from .historical_formation import reconstitutive_link_standing
    from .relational_metabolism import link_ref
    links=[l for l in _history_rows(history,'links') if link_ref(l)==relation_ref]
    if len(links)!=1:return None
    link=links[0];forms=_get_relation_forms(history)
    form=forms.get(link.get('source'),{});receipt=form.get('historical_formation') or {}
    if (not link.get('historically_reconstitutive_edge') or not receipt
            or memory.get('origin')!=[receipt.get('event')]
            or memory.get('experience')!=receipt.get('experience_ref')
            or not reconstitutive_link_standing(history if isinstance(history,dict) else {**vars(history),'id':_relation_actor(history)},link)):
        return None
    # A personally received independent sign can be the founding source
    # of the relation. Do not require a fabricated own attempted episode.
    # Admit this narrow entrance only when the exact sign in the memory is
    # also a retained constitutive sign of this very relation.
    received=memory.get('received_event_memory')
    if received is not None:
        aid=_relation_actor(history)
        current=receipt.get('reconstitutive_current_witness',{})
        if (not isinstance(received,dict) or not received_event_memory_standing(history,aid,memory)
                or current.get('kind')!='RECEIVED_OTHER_SIGN'
                or received.get('sign_ref') not in current.get('received_sign_refs',[])
                or len([q for q in receipt.get('received_signs',[])
                        if q.get('ref')==received.get('sign_ref')
                        and q.get('source_actor')==received.get('source_actor')
                        and q.get('kind')==received.get('sign_kind')])!=1):return None
    return {'relation_ref':relation_ref,'source_form_ref':link['source'],'target_form_ref':link['target'],
            'original_receipt_digest':digest(receipt),'original_contexts':copy(link.get('contexts',[])),
            'not_current_activation_or_objective_fact':True}


def _historical_own_play_investment_object(history,memory,record,basis):
    """Own selected play can become an object of reflection, not a new act.

    Only the personally performed formation course qualifies this entrance.
    A later investment formed through receiving another person's act needs
    its own received-memory owner; it cannot impersonate an own episode.
    """
    from .material_investments import material_investment_standing,_performed_material_course
    from .historical_new_direction import _view,_one
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    aid=_relation_actor(history);obj=record.get('material_object_ref')
    ev=record.get('origin_event');ex=record.get('experience_ref')
    if (not isinstance(basis,dict) or basis.get('actor')!=aid
            or basis.get('material_object_ref')!=obj
            or basis.get('origin_event')!=ev or basis.get('origin_experience_ref')!=ex):return None
    cross=record.get('cross_object_play_basis')
    later=basis.get('actual_receiving_activity') if cross is not None else basis.get('later_independent_course')
    if not isinstance(later,dict):return None
    encounter=later.get('encounter')
    if not isinstance(encounter,dict):return None
    op=encounter.get('own_attempt_as_felt');sign=later.get('cue_ref')
    if (not isinstance(op,str) or op not in MATERIAL_PLAY_ACTIVITIES
            or not isinstance(sign,str) or not sign
            or encounter.get('event_ref')!=ev or encounter.get('experience_ref')!=ex
            or encounter.get('encounter_ref') not in record.get('source_personal_encounter_refs',[])):return None
    a=_view(history)
    path=_one([p for p in a['evidence_paths'] if p.get('event')==ev and p.get('experience_ref')==ex])
    if not path:return None
    receipt=_one([s for s in path.get('lived_affect_signs_analytic_only',[])
        if s.get('ref')==sign and s.get('kind')=='performed_'+op.lower() and s.get('source_actor')==aid])
    terms=memory.get('cue_terms',[])
    if not receipt or type(terms) is not list or not set(t for t in terms if isinstance(t,str))&set(receipt.get('tags',[])):return None
    if _performed_material_course(history,encounter,op)!=later or not material_investment_standing(history,record):return None
    origin={'event_ref':ev,'experience_ref':ex,'clock':later['clock'],'sign_ref':sign,
            'operation':op,'encounter_ref':encounter['encounter_ref'],'episode_ref':later['episode_ref']}
    result={'investment_ref':record['id'],'material_object_ref':obj,'investment_digest':digest(record),
            'origin_own_material_play':origin,'not_current_activation_or_verified_self_explanation':True}
    if cross is not None:
        result['cross_object_play_source']={k:cross[k] for k in ('source_material_object_ref','prior_investment_ref','prior_investment_digest')}
        result['cross_object_play_source']['basis_digest']=digest(cross)
    return result


def _historical_received_play_investment_object(history,memory,record,basis):
    """Particular received Other's act, never an inferred own performance."""
    from .material_investments import material_investment_standing
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    aid=_relation_actor(history);obj=record.get('material_object_ref')
    ev=record.get('origin_event');ex=record.get('experience_ref')
    w=memory.get('received_event_memory')
    if (not isinstance(w,dict) or not received_event_memory_standing(history,aid,memory)
            or basis.get('actor')!=aid or basis.get('material_object_ref')!=obj
            or basis.get('origin_event')!=ev or basis.get('origin_experience_ref')!=ex
            or not isinstance(obj,str) or not obj):return None
    later=basis.get('later_other_encounter')
    if not isinstance(later,dict):return None
    ref=later.get('encounter_ref')
    other=basis.get('other_as_received')
    kinds={'performed_'+op.lower() for op in MATERIAL_PLAY_ACTIVITIES}
    if (later.get('event_ref')!=ev or later.get('experience_ref')!=ex
            or later.get('own_attempt_as_felt') is not None
            or ref not in record.get('source_personal_encounter_refs',[])
            or not isinstance(other,str) or not other or other==aid
            or w.get('source_actor')!=other or w.get('sign_kind') not in kinds):return None
    encounters=[q for q in _history_rows(history,'object_encounters') if q.get('id')==ref]
    if len(encounters)!=1:return None
    q=encounters[0];sign=w['sign_ref']
    if (q.get('actor')!=aid or q.get('material_object_ref')!=obj
            or q.get('event_ref')!=ev or q.get('experience_ref')!=ex
            or q.get('personally_attempted_operation') is not None
            or q.get('perceived_cue_ref')!=sign or q.get('source_kind')!=w['sign_kind']
            or q.get('received_material_variation')!=later.get('received_material_variation')
            or not isinstance(q.get('received_material_variation'),dict)
            or q['received_material_variation'].get('source_actor_as_received')!=other
            or digest(q)!=later.get('encounter_digest')):return None
    path=_unique_origins(_history_rows(history,'evidence_paths'),'event',{ev}).get(ev)
    signs=[s for s in (path or {}).get('lived_affect_signs_analytic_only',[]) if s.get('ref')==sign]
    terms=memory.get('cue_terms',[])
    if (len(signs)!=1 or type(terms) is not list
            or not set(t for t in terms if isinstance(t,str))&set(signs[0].get('tags',[]))
            or not material_investment_standing(history,record)):return None
    origin={k:w[k] for k in ('event_ref','experience_ref','clock','location','sign_ref',
                              'source_actor','sign_kind','received_source_digest')}
    origin['encounter_ref']=ref
    return {'investment_ref':record['id'],'material_object_ref':obj,'investment_digest':digest(record),
            'origin_received_material_play':origin,'not_current_activation_or_verified_self_explanation':True}


def received_play_reflection_sign(history,aid,option,origin):
    """A selected received-memory option supplies its own exact outward sign."""
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    if not isinstance(origin,dict):return None
    memories=[m for m in _history_rows(history,'memories') if m.get('id')==option.get('memory_ref')]
    if len(memories)!=1:return None
    m=memories[0];w=m.get('received_event_memory')
    if (not isinstance(w,dict) or w!=option.get('received_event_memory')
            or not received_event_memory_standing(history,aid,m)
            or any(origin.get(k)!=w.get(k) for k in ('event_ref','experience_ref','clock','location',
                    'sign_ref','source_actor','sign_kind','received_source_digest'))
            or w.get('sign_kind') not in {'performed_'+op.lower() for op in MATERIAL_PLAY_ACTIVITIES}):return None
    path=_unique_origins(_history_rows(history,'evidence_paths'),'event',{w['event_ref']}).get(w['event_ref'])
    signs=[s for s in (path or {}).get('lived_affect_signs_analytic_only',[]) if s.get('ref')==w['sign_ref']]
    return signs[0] if len(signs)==1 else None


def _historical_material_investment_object(history, memory, investment_ref):
    """An exact previously acquired material concern as object of reflection.

    Require a retained memory of the exact formative own act or received Other.
    This is an analytic object identity, never a report of conscious access to
    the underlying investment, its personal_meaning, or the object's true state.
    The independently settled historical source need not be currently recruited.
    """
    from .material_investments import material_investment_standing
    from .historical_new_direction import _view, _one, _occurrence
    aid=_relation_actor(history)
    rows=[r for r in _history_rows(history,'material_investments') if r.get('id')==investment_ref]
    if len(rows)!=1:return None
    r=rows[0]
    typed=[k for k in ('material_revision_basis','open_material_basis',
                       'reciprocal_material_basis','own_product_reencounter_basis',
                       'material_play_investment_basis','material_play_reconstitution_basis','cross_object_play_basis',
                       'material_affect_play_basis',
                       'material_variation_basis') if k in r]
    if len(typed)!=1:return None
    b=r[typed[0]]
    if (r.get('actor')!=aid or not isinstance(b,dict)
            or any(k in memory for k in ('private_product_memory','private_motif_memory','ordinary_affect_memory'))
            or memory.get('origin')!=[r.get('origin_event')]
            or memory.get('experience')!=r.get('experience_ref')):return None
    if typed[0]=='material_play_reconstitution_basis':
        return _historical_received_play_investment_object(history,memory,r,b)
    if 'received_event_memory' in memory:return None
    if typed[0] in ('material_play_investment_basis','cross_object_play_basis','material_affect_play_basis'):
        return _historical_own_play_investment_object(history,memory,r,b)
    if typed[0]=='material_variation_basis':return None
    later=b.get('later_inspection');obj=r.get('material_object_ref')
    if (not isinstance(later,dict) or later.get('operation')!='INSPECT'
            or later.get('event_ref')!=r.get('origin_event')
            or later.get('experience_ref')!=r.get('experience_ref')
            or not isinstance(obj,str) or not obj):return None
    a=_view(history)
    path=_one([p for p in a['evidence_paths'] if p.get('event')==later['event_ref']
               and p.get('experience_ref')==later['experience_ref']])
    if not path:return None
    sign=_one([s for s in path.get('lived_affect_signs_analytic_only',[]) if s.get('ref')==later.get('sign_ref')
               and s.get('kind')=='performed_inspect' and s.get('source_actor')==aid])
    # A generic contemporaneous memory with no personally received material
    # cue is not automatically a memory of this material occurrence.
    terms=memory.get('cue_terms',[])
    if not sign or type(terms) is not list or not set(t for t in terms if isinstance(t,str))&set(sign.get('tags',[])):return None
    # This receiving cut has the native unprojected inspection owner only.
    # Project-origin inspection requires its own independently received reader.
    if later.get('project_ref') is not None:return None
    own=_occurrence(a,later['event_ref'],later['experience_ref'],'INSPECT',obj,later.get('sign_ref'))
    if not own:return None
    if typed[0] in ('reciprocal_material_basis','own_product_reencounter_basis'):
        # These origins carry an enriched, independently qualified own
        # occurrence. Recheck it in its native owner; keep the comparison's
        # incumbent analytic projection, rather than exposing custody fields.
        from .historical_productive_reciprocity import _receipt, _own
        rec=_receipt(a,later.get('encounter_ref'),obj)
        if not rec or _own(a,rec,'INSPECT')!=later:return None
    elif own!=later:return None
    if not material_investment_standing(history,r):return None
    return {'investment_ref':r['id'],'material_object_ref':obj,'investment_digest':digest(r),
            'origin_inspection':copy(own),'not_current_activation_or_verified_self_explanation':True}


def _get_relation_forms(history):
    return history.get('forms',{}) if isinstance(history,dict) else history.forms


def _relation_actor(history):
    return history.get('id') if isinstance(history,dict) else history.actor


def _comparison_source_witness(history, aid, option, *, product_validator=None):
    """Exact personally retained source, not a claim of truthful recollection.
    Explicitly cited comparison sources retain their original witnesses; this
    does not impose raw-episode retention on every kind of implicit memory.
    """
    basis={k:copy(v) for k,v in option.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
    if option.get('actor')!=aid or option.get('rehearsal_id')!=stable_id('private_rehearsal_option',basis):return None
    ref=option.get('memory_event_ref')
    memories=[m for m in _history_rows(history,'memories') if m.get('id')==option.get('memory_ref')]
    path=_unique_origins(_history_rows(history,'evidence_paths'),'event',{ref}).get(ref)
    ep=_unique_origins(_history_rows(history,'lived_genesis_episodes'),'event_ref',{ref}).get(ref)
    if len(memories)!=1 or not path:return None
    m=memories[0];received=m.get('received_event_memory')
    if received is not None or 'received_event_memory' in option:
        if (not received or received!=option.get('received_event_memory') or not received_event_memory_standing(history,aid,m)
                or type(option.get('as_of_clock')) is not int or received['clock']>option['as_of_clock']
                or option.get('affect_ref') is not None or 'affective_motif_object' in option):return None
        if 'lived_affect_object' in option:
            from .historical_private_self import addressed_affect_memory_object
            obj=option['lived_affect_object']
            if type(obj) is not dict or addressed_affect_memory_object(history,m,obj.get('form_ref'))!=obj:return None
    elif not ep or type(ep.get('clock')) is not int or type(option.get('as_of_clock')) is not int or ep['clock']>option['as_of_clock']:return None
    if m.get('ordinary_affect_memory') and not _ordinary_memory_origin_qualified(history,aid,m,option['as_of_clock']):return None
    # A later loss cannot erase a previously qualified comparison. A broken
    # restoration cannot retroactively qualify a subsequent selection either.
    from .historical_memory_access import _is_comparison_access,_comparison_access_chain
    if _is_comparison_access(m):
        owner=history if isinstance(history,dict) else {**vars(history),'id':aid}
        if _comparison_access_chain(owner,m,option['as_of_clock'])!='ACCESSIBLE':return None
    if 'private_product_memory' in m or 'private_product_memory' in option:
        if ('private_product_memory' not in m or m['private_product_memory']!=option.get('private_product_memory')
                or not (product_validator or private_product_memory_standing)(history,aid,m)):return None
    if 'remembered_content_hypothesis' in option and option['remembered_content_hypothesis']!=m['content'][:400]:return None
    if (m.get('origin')!=[ref] or m.get('experience')!=option.get('memory_experience_ref')
            or path.get('experience_ref')!=m['experience']):return None
    if received is not None:
        if received['location']!=option.get('comparison_source_location') or [received['sign_ref']]!=option.get('historical_received_cue_refs'):return None
    elif (ep.get('actor')!=aid or ep.get('location')!=option.get('comparison_source_location')
            or ep.get('experience_ref')!=m['experience']
            or sorted(set(path.get('received_cue_refs',[]))&set(ep.get('received_sign_refs',[])))!=option.get('historical_received_cue_refs')):return None
    for k in ('focal_encounter','undertaking_attention','correspondence_attention'):
        if m.get(k)!=option.get(k) or (m.get(k) and path.get(k)!=m[k]):return None
    pm=m.get('private_motif_memory')
    if pm or option.get('private_motif_memory'):
        from .relational_metabolism import private_motif_memory_witness
        if not pm or pm!=option.get('private_motif_memory') or private_motif_memory_witness(history,m,pm.get('motif_ref'))!=pm:return None
        if option.get('affective_motif_object',{}).get('motif_ref')!=pm['motif_ref']:return None
        if option.get('affect_ref') is not None or option.get('relation_object') or option.get('lived_affect_object'):return None
    if 'relation_object' in option:
        obj=option['relation_object']
        if not isinstance(obj,dict) or _historical_relation_object(history,m,obj.get('relation_ref'))!=obj:return None
    if 'lived_affect_object' in option:
        from .expectation_afterlife import lived_affect_standing,_lived_affect_object
        obj=option['lived_affect_object'];f=_get_relation_forms(history).get(obj.get('form_ref'))
        if not f or not f.get('lived_affect') or f.get('origin')!=[ref] or not lived_affect_standing(history,f) or _lived_affect_object(history,f)!=obj:return None
    if 'affective_motif_object' in option:
        from .relational_metabolism import affective_motif_object
        obj=option['affective_motif_object']
        if affective_motif_object(history,m,obj.get('motif_ref'))!=obj:return None
    if 'operative_self_object' in option:
        from .historical_private_self import historical_self_object,OTHER_OBJECTS
        obj=option['operative_self_object']
        if (type(obj) is not dict or option.get('affect_ref') is not None
                or any(k in option for k in OTHER_OBJECTS if k!='operative_self_object')
                or historical_self_object(history,m,obj.get('self_ref'))!=obj):return None
    if 'material_investment_object' in option:
        obj=option['material_investment_object']
        if (not isinstance(obj,dict) or option.get('affect_ref') is not None
                or any(k in option for k in ('relation_object','lived_affect_object','affective_motif_object','private_motif_memory','private_product_memory','ordinary_affect_memory'))
                or _historical_material_investment_object(history,m,obj.get('investment_ref'))!=obj):return None
    ar=option.get('affect_ref');aff=None
    if ar is not None:
        matches=[a for a in _affects_at_origins(history,aid,{ref}).get(ref,[]) if a.get('id')==ar]
        if len(matches)!=1:return None
        aff=matches[0]
        if m.get('ordinary_affect_memory') and not _qualified_ordinary_memory_link(m,aff,path,ep):return None
        if 'affective_object' in option and aff!=option['affective_object']:return None
    immutable={k:copy(m.get(k)) for k in ('id','origin','experience','content','cue_terms','ordinary_affect_memory','focal_encounter','undertaking_attention','correspondence_attention')}
    if received is not None:
        if any(k in m for k in ('private_motif_memory','private_product_memory','ordinary_affect_memory')):return None
        immutable['received_event_memory']=copy(received)
    if 'private_product_memory' in m:immutable['private_product_memory']=copy(m['private_product_memory'])
    return {'option':{**basis,'rehearsal_id':option['rehearsal_id']},'memory_digest':digest(immutable),'path_digest':digest(path),'episode_digest':None if received is not None else digest(ep),'affect_digest':digest(aff)}


def _particular_received_comparison_options(actor,clock,location,available_operations,rows,*,body=None):
    """Bounded extra opportunities, not a measure of personal importance.

    Old still-accessible receipts from independently acting others can enter
    reflection even after many more recent events. Preserve the original
    roster; spend at most eight extra slots, first covering unrepresented
    sources and then a second distinct occasion. No current presence needed.
    """
    if (not _capacity(actor['body'] if body is None else body)
            or 'WAIT' not in available_operations
            or not any(m in available_operations for m in _PRIVATE_MEANS)):
        return []
    from .historical_memory_access import restored_access_qualified
    aid=actor['id'];used={q['memory_event_ref'] for q in rows}
    represented={}
    for q in rows:
        w=q.get('received_event_memory')
        if w:
            represented.setdefault(w['source_actor'],set()).add(q['memory_event_ref'])
    groups={};seen=set(used)
    for m in reversed(actor.get('memories',[])):
        w=m.get('received_event_memory')
        if (not isinstance(w,dict) or m.get('status')!='ACTOR_ACCESSIBLE'
                or not isinstance(m.get('id'),str) or not isinstance(m.get('content'),str)
                or not m['content'].strip() or type(w.get('clock')) is not int or w['clock']>clock
                or not isinstance(w.get('source_actor'),str) or w['source_actor'] in ('',aid)
                or not isinstance(w.get('event_ref'),str) or w['event_ref'] in seen
                or any(k in m for k in ('private_motif_memory','private_product_memory','ordinary_affect_memory'))):
            continue
        other=w['source_actor'];count=len(represented.get(other,()))
        if count+len(groups.get(other,[]))>=2:continue
        if not restored_access_qualified(actor,m,clock) or not received_event_memory_standing(actor,aid,m):continue
        groups.setdefault(other,[]).append(m['id']);seen.add(w['event_ref'])
    budget=min(8,max(0,52-len(rows)))
    if not budget:return []
    refs=[]
    for level in (0,1):
        for other,group in groups.items():
            i=level-len(represented.get(other,()))
            if 0<=i<len(group):refs.append(group[i])
            if len(refs)>=budget:break
        if len(refs)>=budget:break
    if not refs:return []
    offered=offer_private_rehearsals(actor,clock,location,available_operations,body=body,
                                    comparison=True,_ordinary_memory_refs=set(refs))
    by_ref={q['memory_ref']:q for q in offered if q.get('received_event_memory')
            and q.get('affect_ref') is None and _comparison_source_witness(actor,aid,q)}
    return [by_ref[r] for r in refs if r in by_ref]


def _older_relation_comparison_options(actor,clock,location,available_operations,variants,*,body=None):
    """Reserve at most two of the existing eight relation-object slots.

    An accessible founding memory must not disappear from this typed family
    merely because twelve recent generic options arrived. Use the same
    private option issuer and exact witness. Neither age nor link standing
    alone authorizes recollection. Oldest retained eligible *unrepresented*
    relations are a provisional diversity policy, not personal importance.
    """
    if (not _capacity(actor['body'] if body is None else body)
            or 'WAIT' not in available_operations
            or not any(m in available_operations for m in _PRIVATE_MEANS)):
        return []
    from .relational_metabolism import link_ref
    from collections import deque
    aid=actor['id']
    represented={q['relation_object']['relation_ref'] for q in variants}
    by_event={}
    for link in actor.get('links',[]):
        if not link.get('historically_reconstitutive_edge'):continue
        ref=link_ref(link);orig=link.get('origin')
        if ref in represented or not isinstance(orig,list) or len(orig)!=1 or not isinstance(orig[0],str):continue
        by_event.setdefault(orig[0],[]).append(ref)
    if not by_event:return []
    memories={m['id']:m for m in actor.get('memories',[]) if isinstance(m.get('id'),str)
              and m.get('status')=='ACTOR_ACCESSIBLE' and isinstance(m.get('origin'),list)
              and len(m['origin'])==1 and isinstance(m['origin'][0],str)
              and m['origin'][0] in by_event}
    if not memories:return []
    # The native iterator is newest-first and validates access and bodily
    # eligibility. Retain the final two distinct qualified relation identities
    # rather than building an unbounded second prompt roster.
    oldest=deque(maxlen=2);seen=set(represented)
    for q in _iter_private_rehearsals(actor,clock,location,available_operations,body=body,
                                     comparison=True,_ordinary_memory_refs=set(memories)):
        if q.get('affect_ref') is not None or q.get('private_motif_memory'):continue
        m=memories.get(q['memory_ref'])
        if not m:continue
        for ref in by_event.get(q['memory_event_ref'],[]):
            if ref in seen:continue
            obj=_historical_relation_object(actor,m,ref)
            if obj is None:continue
            opt={**copy(q),'relation_object':obj}
            basis={k:copy(v) for k,v in opt.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
            opt['rehearsal_id']=stable_id('private_rehearsal_option',basis)
            if not _comparison_source_witness(actor,aid,opt):continue
            oldest.append(opt);seen.add(ref)
    return list(reversed(oldest))


def offer_private_comparisons(actor,clock,location,available_operations,*,body=None):
    """Flat bounded source roster; the semantic actor may select two distinct
    origins, not a Cartesian product or a pre-authored meaning association.
    Cross-setting recollection grants no transferred practical capacity.
    """
    from itertools import islice
    source=_iter_private_rehearsals(actor,clock,location,available_operations,body=body,comparison=True)
    rows=[q for q in islice(source,12) if _comparison_source_witness(actor,actor['id'],q)]
    # Offer separately selected relation objects only from actual accessible
    # memories of their founding event. No arbitrary private iceberg browse.
    variants=[]
    for q in rows:
        if q.get('affect_ref') is not None or q.get('private_motif_memory'):continue
        m=next(m for m in actor['memories'] if m['id']==q['memory_ref'])
        for link in actor.get('links',[]):
            if not link.get('historically_reconstitutive_edge'):continue
            from .relational_metabolism import link_ref
            obj=_historical_relation_object(actor,m,link_ref(link))
            if obj is None:continue
            opt={**copy(q),'relation_object':obj}
            basis={k:copy(v) for k,v in opt.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
            opt['rehearsal_id']=stable_id('private_rehearsal_option',basis)
            if _comparison_source_witness(actor,actor['id'],opt):variants.append(opt)
            if len(variants)>=8:break
        if len(variants)>=8:break
    older=_older_relation_comparison_options(actor,clock,location,available_operations,variants,body=body)
    if older:
        # Keep all ordinary options and the existing relation-family ceiling.
        # Only actual qualified unrepresented alternatives consume reserve.
        variants=variants[:8-len(older)]+older
    rows+=variants
    from .expectation_afterlife import lived_affect_standing,_lived_affect_object
    typed=[]
    for q in rows:
        if q.get('affect_ref') is not None or q.get('relation_object') or q.get('private_motif_memory') or q.get('received_event_memory'):continue
        for f in actor['forms'].values():
            if not f.get('lived_affect') or f.get('origin')!=[q['memory_event_ref']] or not lived_affect_standing(actor,f):continue
            opt={**copy(q),'lived_affect_object':_lived_affect_object(actor,f)}
            basis={k:copy(v) for k,v in opt.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
            opt['rehearsal_id']=stable_id('private_rehearsal_option',basis)
            if _comparison_source_witness(actor,actor['id'],opt):typed.append(opt)
            if len(typed)>=8:break
        if len(typed)>=8:break
    rows+=typed
    # An independently received address can be the founding event of a
    # particular social valuation, not a fabricated own performed episode.
    # Give this family a bounded distinct roster even for older accessible
    # memories; the existing option issuer remains the access authority.
    from .historical_private_self import addressed_affect_memory_object
    from .historical_memory_access import restored_access_qualified
    addressed_origins={}
    for f in actor['forms'].values():
        b=(f.get('lived_affect') or {}).get('basis',{})
        if b.get('source_kind')=='ADDRESSED_SELF_ENCOUNTER':
            addressed_origins.setdefault(b.get('current_event_ref'),[]).append(f['id'])
    targets=[];seen=set()
    for m in reversed(actor.get('memories',[])):
        recv=m.get('received_event_memory')
        if (type(recv) is not dict or m.get('status')!='ACTOR_ACCESSIBLE'
                or not restored_access_qualified(actor,m,clock)):continue
        for fid in addressed_origins.get(recv.get('event_ref'),[]):
            if fid in seen:continue
            obj=addressed_affect_memory_object(actor,m,fid)
            if obj:targets.append((m['id'],obj));seen.add(fid)
            if len(targets)>=8:break
        if len(targets)>=8:break
    ordinary={q['memory_ref']:q for q in rows if q.get('received_event_memory') and q.get('affect_ref') is None}
    missing={ref for ref,_ in targets if ref not in ordinary}
    if missing:
        for q in offer_private_rehearsals(actor,clock,location,available_operations,body=body,
                comparison=True,_ordinary_memory_refs=missing):
            if q.get('received_event_memory') and q.get('affect_ref') is None:ordinary[q['memory_ref']]=q
    for ref,obj in targets:
        q=ordinary.get(ref)
        if not q:continue
        opt={**copy(q),'lived_affect_object':obj}
        basis={k:copy(v) for k,v in opt.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
        opt['rehearsal_id']=stable_id('private_rehearsal_option',basis)
        if _comparison_source_witness(actor,actor['id'],opt):rows.append(opt)
    from .relational_metabolism import affective_motif_object
    motifs=[]
    for q in rows:
        if q.get('affect_ref') is not None or q.get('relation_object') or q.get('lived_affect_object') or q.get('private_motif_memory'):continue
        m=next(m for m in actor['memories'] if m['id']==q['memory_ref'])
        for motif in actor.get('relational_motifs',[]):
            obj=affective_motif_object(actor,m,motif['id'])
            if obj is None:continue
            opt={**copy(q),'affective_motif_object':obj}
            basis={k:copy(v) for k,v in opt.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
            opt['rehearsal_id']=stable_id('private_rehearsal_option',basis)
            if _comparison_source_witness(actor,actor['id'],opt):motifs.append(opt)
            if len(motifs)>=8:break
        if len(motifs)>=8:break
    rows+=motifs
    material=[]
    for q in rows:
        if (q.get('affect_ref') is not None or any(k in q for k in ('relation_object','lived_affect_object','affective_motif_object','private_motif_memory','private_product_memory','ordinary_affect_memory'))):continue
        m=next(m for m in actor['memories'] if m['id']==q['memory_ref'])
        for investment in actor.get('material_investments',[]):
            if q['memory_event_ref']!=investment.get('origin_event'):continue
            obj=_historical_material_investment_object(actor,m,investment.get('id'))
            if not obj:continue
            opt={**copy(q),'material_investment_object':obj}
            basis={k:copy(v) for k,v in opt.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
            opt['rehearsal_id']=stable_id('private_rehearsal_option',basis)
            if _comparison_source_witness(actor,actor['id'],opt):material.append(opt)
            if len(material)>=8:break
        if len(material)>=8:break
    rows+=material
    from .historical_private_self import historical_self_object,OTHER_OBJECTS,SPECIAL_MEMORY
    # Select distinct self-organizations through actual accessible founding
    # memories, independently of the generic latest-12 memory roster. This
    # is an extra bounded typed family, not deletion of general memories.
    from .historical_memory_access import restored_access_qualified
    self_origins={}
    for row in actor.get('self_model',{}).get('operative',[]):
        self_origins.setdefault(row.get('origin_event'),[]).append(row)
    targets=[];seen=set()
    for m in reversed(actor.get('memories',[])):
        origin=m.get('origin')
        if (m.get('status')!='ACTOR_ACCESSIBLE' or type(origin) is not list or len(origin)!=1
                or origin[0] not in self_origins or any(k in m for k in SPECIAL_MEMORY)
                or not restored_access_qualified(actor,m,clock)):continue
        for row in self_origins[origin[0]]:
            if row['id'] in seen:continue
            obj=historical_self_object(actor,m,row['id'])
            if obj:
                targets.append((m['id'],obj));seen.add(row['id'])
            if len(targets)>=8:break
        if len(targets)>=8:break
    ordinary={q['memory_ref']:q for q in rows if q.get('affect_ref') is None
              and not any(k in q for k in (*OTHER_OBJECTS,*SPECIAL_MEMORY))}
    missing={ref for ref,_ in targets if ref not in ordinary}
    if missing:
        for q in offer_private_rehearsals(actor,clock,location,available_operations,body=body,
                                         comparison=True,_ordinary_memory_refs=missing):
            if q.get('affect_ref') is None and not any(k in q for k in (*OTHER_OBJECTS,*SPECIAL_MEMORY)):
                ordinary[q['memory_ref']]=q
    self_objects=[]
    for ref,obj in targets:
        q=ordinary.get(ref)
        if not q:continue
        opt={**copy(q),'operative_self_object':obj}
        basis={k:copy(v) for k,v in opt.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
        opt['rehearsal_id']=stable_id('private_rehearsal_option',basis)
        if _comparison_source_witness(actor,actor['id'],opt):self_objects.append(opt)
    rows+=self_objects
    def motif_consistent(q):
        return not q.get('private_motif_memory') or q.get('affective_motif_object',{}).get('motif_ref')==q['private_motif_memory']['motif_ref']
    rows=[q for q in rows if motif_consistent(q)]
    rows+=_particular_received_comparison_options(actor,clock,location,available_operations,rows,body=body)
    from .comparison_reserve import complete_distinct_roster
    # M1's independent founding-memory/self-object recovery above stays
    # untouched. Seek a reserve ONLY if every native family still fails to
    # provide a pair. Nothing becomes accessible merely by age or type.
    return complete_distinct_roster(rows,source,lambda q: motif_consistent(q) and _comparison_source_witness(actor,actor['id'],q))


def private_comparison_standing(history, aid, rec, *, product_validator=None):
    sources=rec.get('comparison_sources')
    if not isinstance(sources,list) or len(sources)!=2:return False
    options=[s.get('option',{}) for s in sources]
    if (len({o.get('memory_ref') for o in options})!=2 or len({o.get('memory_event_ref') for o in options})!=2
            or any(o.get('actor')!=aid or o.get('location')!=rec.get('location') for o in options)
            or options[0].get('memory_ref')!=rec.get('memory_ref')):return False
    if any(_comparison_source_witness(history,aid,o,product_validator=product_validator)!=s for o,s in zip(options,sources)):return False
    ref=rec.get('event_ref')
    path=_unique_origins(_history_rows(history,'evidence_paths'),'event',{ref}).get(ref)
    if not (path and path.get('experience_ref')==rec.get('experience_ref')
            and path.get('own_action')=='WAIT' and path.get('selected_project_refs')==[]
            and path.get('private_comparison_analytic_only')==[o['rehearsal_id'] for o in options]):return False
    # Legacy analyst-proposed imagined content is still a legitimate
    # historical comparison, but cannot gain the authority of the actual
    # later private expression operation by changing a record's marker.
    selected=path.get('private_comparison_realization_analytic_only')
    produced=path.get('private_language_product_analytic_only')
    if selected is None:
        return 'realization_mode' not in rec and produced is None
    return bool(selected=='ACTOR_LIMITED_SELF_LANGUAGE'
                and rec.get('realization_mode')==selected
                and rec.get('not_public_speech_or_verified_reason') is True
                and rec.get('actor')==aid
                and produced=={'comparison_ref':rec.get('id'),'product_digest':digest(rec)})



def _product_local_source(history,aid,m,ref):
    """Find an actual earlier comparison product, not a generic memory on WAIT.

    Separate local receipt and chronological graph checks from source standing
    so long qualified chains do not require Python recursion per generation.
    """
    from .historical_formation import _explicit_prior_witnesses
    orig=m.get('origin');ex=m.get('experience')
    if (type(ref) is not str or not ref or not isinstance(orig,list) or len(orig)!=1
            or type(orig[0]) is not str or type(ex) is not str):return None
    event=orig[0]
    found=[(host,r) for host in _history_rows(history,'memories') for r in host.get('private_rehearsals',[])
           if r.get('id')==ref]
    if len(found)!=1:return None
    host,rec=found[0]
    sources=rec.get('comparison_sources')
    if (not isinstance(sources,list) or len(sources)!=2 or any(not isinstance(q,dict) for q in sources)
            or rec.get('actor')!=aid or rec.get('event_ref')!=event or rec.get('experience_ref')!=ex
            or rec.get('memory_ref')!=host.get('id') or type(rec.get('clock')) is not int
            or type(rec.get('imagined_content')) is not str or not rec['imagined_content'].strip()
            or m.get('content')!=rec['imagined_content']):return None
    options=[q.get('option') for q in sources]
    if any(not isinstance(o,dict) for o in options):return None
    if (ref!=stable_id('private_rehearsal',{'actor':aid,'event':event,'option':options[0].get('rehearsal_id')})
            or any(o.get('as_of_clock')!=rec['clock']-1 or o.get('location')!=rec.get('location') for o in options)):
        return None
    ep=_unique_origins(_history_rows(history,'lived_genesis_episodes'),'event_ref',{event}).get(event)
    if not ep or ep.get('clock')!=rec['clock'] or ep.get('location')!=rec.get('location') or ep.get('actor_felt_attempt')!='WAIT':return None
    identity=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':ex})
    own=_explicit_prior_witnesses(history,[{'ref':identity,'event':event,'experience_ref':ex}],retain_participation=True)
    if not own or own[0].get('own_status')!='PERFORMED':return None
    # Each dependency must be an actual strictly earlier lived origin. In
    # particular a forged self-reference or cycle cannot become a product.
    parents=[]
    for opt in options:
        rows=[p for p in _history_rows(history,'memories') if p.get('id')==opt.get('memory_ref')]
        prior=_unique_origins(_history_rows(history,'lived_genesis_episodes'),'event_ref',{opt.get('memory_event_ref')}).get(opt.get('memory_event_ref'))
        if len(rows)!=1:return None
        received=rows[0].get('received_event_memory')
        if received is not None:
            if (not received_event_memory_standing(history,aid,rows[0]) or received!=opt.get('received_event_memory')
                    or received['clock']>=rec['clock']):return None
        elif not prior or type(prior.get('clock')) is not int or prior['clock']>=rec['clock']:return None
        if 'private_product_memory' in rows[0]:parents.append(rows[0])
    receipt={'actor':aid,'memory_ref':m['id'],'comparison_ref':ref,'event_ref':event,
             'experience_ref':ex,'clock':rec['clock'],'comparison_digest':digest(rec),
             'interval_witness':own[0],'remembered_private_product_not_world_fact':True}
    return receipt,rec,parents


def private_product_memory_standing(history,aid,m):
    """Verify an explicitly retained product through its finite actual ancestry.

    Accessibility is separately checked when offering an operation. Later loss
    of access does not itself erase the fact of earlier private activity.
    Raw-history compaction successors are not inferred here.
    """
    verified=set(); visiting=set(); stack=[(m,False)]
    while stack:
        current,expanded=stack.pop();ident=current.get('id');stored=current.get('private_product_memory')
        if ident in verified:continue
        if not isinstance(stored,dict) or type(ident) is not str:return False
        local=_product_local_source(history,aid,current,stored.get('comparison_ref'))
        if not local or local[0]!=stored:return False
        _,rec,parents=local
        if not expanded:
            if ident in visiting:return False
            visiting.add(ident);stack.append((current,True));stack.extend((p,False) for p in parents if p['id'] not in verified)
            continue
        if any(p['id'] not in verified for p in parents):return False
        if not private_comparison_standing(history,aid,rec,product_validator=lambda h,a,p: p.get('id') in verified):return False
        visiting.remove(ident);verified.add(ident)
    return m.get('id') in verified


def private_language_speech_sources(actor, clock, location, available_operations, comparison_options):
    """Re-use the exact accessible retained product reader for prospective speech.

    Not a new motive, an automatic disclosure, or an utterance. Only actual
    actor-limited products (not legacy analyst-proposed content) may supply
    this narrow speech source. One product is enough; no manufactured rival.
    """
    if 'SPEAK' not in available_operations or not _capacity(actor['body']):return []
    rows=comparison_options or offer_private_rehearsals(actor,clock,location,
        available_operations,comparison=True)
    out=[]; seen=set()
    for q in rows:
        if (not q.get('private_product_memory') or q.get('affect_ref') is not None
                or any(k in q for k in ('relation_object','lived_affect_object','affective_motif_object','material_investment_object'))
                or q.get('memory_ref') in seen):continue
        m=[m for m in actor['memories'] if m.get('id')==q.get('memory_ref')]
        if len(m)!=1:continue
        m=m[0];loc=_product_local_source(actor,actor['id'],m,m['private_product_memory']['comparison_ref'])
        if not loc or loc[1].get('realization_mode')!='ACTOR_LIMITED_SELF_LANGUAGE':continue
        witness=_comparison_source_witness(actor,actor['id'],q)
        if not witness:continue
        seen.add(m['id'])
        basis={'actor':actor['id'],'memory_ref':m['id'],'as_of_clock':clock,'location':location,
               'comparison_ref':loc[1]['id'],'product_digest':digest(loc[1]),
               'memory_witness':witness,'content_digest':digest(m['content'])}
        out.append({**basis,'option_id':stable_id('private_language_speech_source',basis),
                    'remembered_content':m['content'],'not_public_or_verified_truth':True})
        if len(out)>=8:break
    return out


def selected_private_language_for_speech(actor, source):
    """Requalify the selected prior product before actual lexical realization."""
    if type(source) is not dict or source.get('actor')!=actor['id']:return None
    rows=[m for m in actor.get('memories',[]) if m.get('id')==source.get('memory_ref')]
    if len(rows)!=1:return None
    m=rows[0];basis={k:copy(v) for k,v in source.items() if k not in ('option_id','remembered_content','not_public_or_verified_truth')}
    if (source.get('option_id')!=stable_id('private_language_speech_source',basis)
            or source.get('content_digest')!=digest(m.get('content'))
            or not private_product_memory_standing(actor,actor['id'],m)):return None
    local=_product_local_source(actor,actor['id'],m,source.get('comparison_ref'))
    if (not local or local[1].get('realization_mode')!='ACTOR_LIMITED_SELF_LANGUAGE'
            or digest(local[1])!=source.get('product_digest')):return None
    witness=source.get('memory_witness') or {}
    option=witness.get('option') or {}
    if (option.get('as_of_clock')!=source.get('as_of_clock') or option.get('location')!=source.get('location')
            or option.get('memory_ref')!=m['id'] or _comparison_source_witness(actor,actor['id'],option)!=witness):return None
    if m.get('status')!='ACTOR_ACCESSIBLE':return None
    from .historical_memory_access import restored_access_qualified
    if not restored_access_qualified(actor,m,source['as_of_clock']):return None
    return m['content']


def qualify_private_product_memory(actor,experience,event_ref,entry,candidate):
    """Optional specific memory of actual imagining. Ordinary MEMORY remains lawful."""
    ref=candidate.get('private_product_ref')
    if (candidate.get('kind')!='MEMORY' or set(candidate)-{'kind','content','cue_terms','manifestation','private_product_ref'}
            or experience.get('actor')!=actor['id'] or experience.get('own_action')!='WAIT'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or entry.get('origin')!=[event_ref] or entry.get('experience')!=experience.get('ref')
            or any(m.get('private_product_memory',{}).get('comparison_ref')==ref for m in actor.get('memories',[]))):
        raise ValueError('PRIVATE_PRODUCT_MEMORY_UNQUALIFIED')
    local=_product_local_source(actor,actor['id'],entry,ref)
    if not local:raise ValueError('PRIVATE_PRODUCT_MEMORY_UNQUALIFIED')
    entry['private_product_memory']=local[0]
    if not private_product_memory_standing(actor,actor['id'],entry):raise ValueError('PRIVATE_PRODUCT_MEMORY_UNQUALIFIED')
    return entry['private_product_memory']


def perform_private_rehearsal(actor,experience,event_ref,selection,before,*,realize=None):
    """Retain an explicitly selected internal act in the existing memory owner.

    A world WAIT has actually consumed time. Its private accompaniment is a
    separate sourcefree semantic construction, not a public sign.
    """
    chosen=selection.get('private_rehearsal')
    if chosen is None:return None
    if 'nondeclarative_options' in chosen:return perform_nondeclarative_representation(actor,experience,event_ref,selection,before)
    opt=chosen.get('option');content=chosen.get('imagined_content')
    deferred=chosen.get('realization')=='ACTOR_LIMITED_SELF_LANGUAGE'
    if (type(opt) is not dict
            or ('realization' in chosen and not deferred)
            or (deferred and (not callable(realize) or 'imagined_content' in chosen or not chosen.get('companion')))
            or (not deferred and (type(content) is not str or not content.strip() or len(content)>512))
            or experience.get('actor')!=actor['id']
            or experience.get('own_practical_selection')!=selection
            or experience.get('own_action')!='WAIT' or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True
            or selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or selection.get('selected_project_refs')!=[]
            or selection.get('possible_end_trial') is not None
            or experience.get('clock')!=opt.get('as_of_clock',-2)+1
            or opt.get('location')!=experience.get('location')):
        raise ValueError('PRIVATE_REHEARSAL_NO_ACTUAL_SELECTED_INTERVAL')
    companion=chosen.get('companion')
    offers=(offer_private_comparisons if companion is not None else offer_private_rehearsals)(
        actor,opt['as_of_clock'],opt['location'],['WAIT',*opt['possible_means']],body=before)
    if opt not in offers:raise ValueError('PRIVATE_REHEARSAL_STALE_OR_FOREIGN_SOURCE')
    comparison_sources=None
    if companion is not None:
        if (companion not in offers or companion['memory_ref']==opt['memory_ref']
                or companion['memory_event_ref']==opt['memory_event_ref']):
            raise ValueError('PRIVATE_COMPARISON_UNQUALIFIED_DISTINCT_SOURCE')
        comparison_sources=[_comparison_source_witness(actor,actor['id'],q) for q in (opt,companion)]
        if not all(comparison_sources):raise ValueError('PRIVATE_COMPARISON_SOURCE_STANDING')
    if deferred:
        # Requalification above has already established exact source standing,
        # accessibility, distinctness and actually settled WAIT. The expression
        # service sees only the selected remembered content, never the option's
        # analytic object, motive, ancestry or possible operative effect.
        memories=[q['remembered_content_hypothesis'] for q in (opt,companion)]
        content=realize(memories)
        if content is None:return None  # actual interval, lawful nonproduction
        if type(content) is not str or not content.strip() or len(content)>512:
            raise ValueError('PRIVATE_SELF_LANGUAGE_INVALID_CONTENT')
    m=next(x for x in actor['memories'] if x['id']==opt['memory_ref'])
    rec={'id':stable_id('private_rehearsal',{'actor':actor['id'],'event':event_ref,
                     'option':opt['rehearsal_id']}),'actor':actor['id'],
         'event_ref':event_ref,'experience_ref':experience['ref'],'clock':experience['clock'],
         'location':opt['location'],'memory_ref':m['id'],'memory_event_ref':opt['memory_event_ref'],
         'historical_received_cue_refs':copy(opt['historical_received_cue_refs']),
         'affect_ref':opt['affect_ref'],'imagined_content':content.strip(),
         'possible_means':copy(opt['possible_means']),
         'private_activity_not_new_world_event':True,
         'reconstructed_not_verified_recollection':True,
         'no_new_perception_skill_or_permission':True,'grade':GRADE}
    if deferred:
        rec['realization_mode']='ACTOR_LIMITED_SELF_LANGUAGE'
        rec['not_public_speech_or_verified_reason']=True
    if opt.get('ordinary_affect_memory'):
        rec['ordinary_affect_memory']=copy(opt['ordinary_affect_memory'])
    if opt.get('undertaking_attention'):
        rec['undertaking_attention']=copy(opt['undertaking_attention'])
    if opt.get('correspondence_attention'):
        rec['correspondence_attention']=copy(opt['correspondence_attention'])
    if opt.get('focal_encounter'):
        rec['focal_encounter']=copy(opt['focal_encounter'])
    if comparison_sources is not None:
        rec['comparison_sources']=comparison_sources
        if deferred:
            # The actual interval's pre-expression selection was frozen in the
            # actor-local path. Only an actual nonempty returned private product
            # can complete its separate receipt, in the same native transaction.
            path=_unique_origins(actor.get('evidence_paths',[]),'event',{event_ref}).get(event_ref)
            if (not path or path.get('experience_ref')!=experience['ref']
                    or path.get('private_comparison_realization_analytic_only')!='ACTOR_LIMITED_SELF_LANGUAGE'
                    or 'private_language_product_analytic_only' in path):
                raise ValueError('PRIVATE_SELF_LANGUAGE_NO_QUALIFIED_SELECTION_RECEIPT')
            path['private_language_product_analytic_only']={'comparison_ref':rec['id'],'product_digest':digest(rec)}
        if not private_comparison_standing(actor,actor['id'],rec):raise ValueError('PRIVATE_COMPARISON_NO_ACTUAL_INTERVAL')
    m.setdefault('private_rehearsals',[]).append(rec)
    return rec


def admit_private_possible_end(actor,experience,event_ref,proposal):
    """Private comparison can form a genuinely new object for a future trial."""
    allowed={'kind','rehearsal_ref','possible_object','possible_means'}
    if set(proposal)!=allowed:raise ValueError('PRIVATE_END_INVALID_FIELDS')
    matches=[r for m in actor.get('memories',[]) for r in m.get('private_rehearsals',[])
             if r.get('id')==proposal['rehearsal_ref'] and r.get('actor')==actor['id']
             and r.get('event_ref')==event_ref and r.get('experience_ref')==experience.get('ref')]
    if len(matches)!=1 or experience.get('actor')!=actor['id']:
        raise ValueError('PRIVATE_END_NO_ACTUAL_REHEARSAL')
    rec=matches[0];obj=proposal['possible_object'];means=proposal['possible_means']
    if (type(obj) is not str or not obj.strip() or len(obj)>512
            or type(means) is not list or not means or len(means)>len(_PRIVATE_MEANS)
            or any(type(m) is not str or m not in rec['possible_means'] for m in means)
            or len(set(means))!=len(means)):
        raise ValueError('PRIVATE_END_UNQUALIFIED_OBJECT_OR_MEANS')
    if any(e.get('private_rehearsal_ref')==rec['id'] for e in actor.get('possible_ends',[])):
        raise ValueError('PRIVATE_END_DUPLICATE_REHEARSAL')
    ident=stable_id('private_possible_end',{'actor':actor['id'],'rehearsal':rec['id'],'object':obj})
    end={'id':ident,'possible_object':obj.strip(),'possible_means':copy(means),
         'cue_terms':[],'status':'POSSIBLE_NOT_ACQUIRED_MOTIVE',
         'origin_event':event_ref,'experience_ref':experience['ref'],
         'origin_clock':rec['clock'],'eliciting_actor_action':None,
         'genesis_family':'ACTUAL_PRIVATE_REHEARSAL',
         'private_rehearsal_ref':rec['id'],'private_memory_ref':rec['memory_ref'],
         'private_affect_ref':rec['affect_ref'],'private_location':rec['location'],
         'historical_received_cue_refs':copy(rec['historical_received_cue_refs']),
         'actor_perceived_cue_ref':None,'not_a_new_received_world_sign':True,
         'meaning_hypothesis_not_empirical_learning_law':True,'grade':GRADE}
    if rec.get('ordinary_affect_memory'):
        end['private_ordinary_affect_memory']=copy(rec['ordinary_affect_memory'])
    if rec.get('undertaking_attention'):
        end['private_undertaking_attention']=copy(rec['undertaking_attention'])
    if rec.get('correspondence_attention'):
        end['private_correspondence_attention']=copy(rec['correspondence_attention'])
    if rec.get('focal_encounter'):
        end['private_focal_encounter']=copy(rec['focal_encounter'])
    if rec.get('comparison_sources'):
        if not private_comparison_standing(actor,actor['id'],rec):raise ValueError('PRIVATE_COMPARISON_END_SOURCE_STANDING')
        end['private_comparison_sources']=copy(rec['comparison_sources'])
    actor.setdefault('possible_ends',[]).append(end)
    return {'kind':'NOTICE_PRIVATE_POSSIBLE_END','possible_end':ident,'grade':GRADE}


def private_end_ground(memories,end,aid,location,clock,*,history=None):
    if end.get('genesis_family')!='ACTUAL_PRIVATE_REHEARSAL':return None
    rows=[r for m in memories if m.get('id')==end.get('private_memory_ref')
          for r in m.get('private_rehearsals',[])
          if r.get('id')==end.get('private_rehearsal_ref') and r.get('actor')==aid
          and r.get('event_ref')==end.get('origin_event')
          and r.get('experience_ref')==end.get('experience_ref')
          and r.get('location')==location==end.get('private_location')
          and r.get('clock',clock)<=clock
          and r.get('affect_ref')==end.get('private_affect_ref')
          and r.get('comparison_sources')==end.get('private_comparison_sources')
          and (not r.get('comparison_sources') or (history is not None and private_comparison_standing(history,aid,r)))
          and r.get('ordinary_affect_memory')==end.get('private_ordinary_affect_memory')
          and (r.get('ordinary_affect_memory') is None
               or (r['ordinary_affect_memory']==m.get('ordinary_affect_memory')
                   and r.get('affect_ref')==r['ordinary_affect_memory'].get('affect_ref')
                   and history is not None
                   and _ordinary_memory_origin_qualified(history,aid,m,clock)))]
    return rows[0] if len(rows)==1 else None


def ordinary_private_project_site(constitution,project,access):
    """The later acquired concern is distinct from its private rehearsal.
    Do not erase it upon departure, or export a site-specific formation
    as a general capacity or permanent need. Verify its lived ancestry.
    """
    takeup=project.get('takeup_evidence',{}).get('private_takeup_basis',{})
    source=takeup.get('ordinary_affect_memory')
    comparison=takeup.get('comparison_sources')
    if source is None and comparison is None:
        return not any(e.get('id')==project.get('possible_end_ref') and e.get('private_comparison_sources') for e in constitution.possible_ends)
    if (takeup.get('location', (source or {}).get('location'))!=access.location
            or constitution.actor!=access.actor
            or type(project.get('means')) is not list
            or len(project['means'])!=1 or project['means'][0] not in _PRIVATE_MEANS):return False
    operation=project['means'][0]
    ends=[e for e in constitution.possible_ends
          if e.get('id')==project.get('possible_end_ref')
          and e.get('status')=='TAKEN_UP_AS_PRACTICAL_PROJECT'
          and e.get('private_ordinary_affect_memory')==source
          and e.get('private_comparison_sources')==comparison
          and e.get('private_rehearsal_ref')==takeup.get('rehearsal_ref')
          and any(t.get('project_ref')==project['id']
                  and t.get('event')==takeup.get('later_event_ref')
                  for t in e.get('subsequent_takeup',[]))]
    if len(ends)!=1:return False
    end=ends[0]
    ground=private_end_ground(constitution.memories,end,constitution.actor,
                              access.location,access.world_clock,history=constitution)
    if not ground:return False
    trials=[t for t in end.get('trial_history',[])
            if t.get('id')==takeup.get('prior_trial_ref')
            and t.get('private_rehearsal_ref')==ground['id']
            and t.get('actor_experienced_status')=='PERFORMED'
            and t.get('operation')==operation
            and private_trial_path_matches(constitution,t)]
    if len(trials)!=1:return False
    t=trials[0]
    paths=constitution.evidence_paths
    a=[i for i,p in enumerate(paths) if p.get('event')==t.get('event_ref')]
    b=[i for i,p in enumerate(paths) if p.get('event')==takeup.get('later_event_ref')]
    if len(a)!=1 or len(b)!=1 or a[0]>=b[0]:return False
    later=paths[b[0]]
    return (later.get('experience_ref')==project.get('takeup_evidence',{}).get('later_experience_ref')
            and later.get('own_action')==operation
            and later.get('selected_project_refs')==[]
            and later.get('provisional_end_trial_ref_analytic_only') is None)


# A-G21: historically acquired nondeclarative re-presentation. A bounded
# actor-selected actual interval can bring two retained sensible-affective
# sources into relation without an adult remembered proposition. This is
# explicitly a fictional hypothesis, not a universal developmental stage.
def _nondeclarative_capacity(body):
    return all(type(body.get(k)) in (int,float) and math.isfinite(body[k])
               and body[k]>=v for k,v in (('sensor',.12),('motor',.08),('regulation',.05),('rest',.12)))


def nondeclarative_trace_source(owner,trace,form_ref,cue_ref):
    from .expectation_afterlife import _lived_receipt,_lived_owner
    from .historical_formation import historical_form_standing
    a=_lived_owner(owner);orig=trace.get('origin',[])
    if (trace.get('status')!='NONDECLARATIVE' or trace.get('content')!='' or trace.get('cue_terms')!=[]
            or len(orig)!=1 or type(cue_ref) is not str or type(form_ref) is not str):return None
    f=a['forms'].get(form_ref)
    if not f or f.get('origin')!=orig or not historical_form_standing(a,f):return None
    receipt=_lived_receipt(a,orig[0],trace.get('experience'))
    if not receipt:return None
    path,ep=receipt
    if cue_ref not in path.get('received_cue_refs',[]) or cue_ref not in ep.get('received_sign_refs',[]):return None
    rows=[q for q in path.get('lived_affect_signs_analytic_only',[]) if q['ref']==cue_ref]
    if len(rows)!=1 or rows[0].get('kind') in ('coactor_present','material_object_present','visitor_vocal_partner','public_notice_visible'):return None
    basis=f.get('lived_affect') or f.get('historical_formation')
    if not basis:return None
    if f.get('lived_affect'):
        if basis['basis'].get('current_cue_ref')!=cue_ref:return None
    elif cue_ref not in {q.get('ref') for q in basis.get('received_signs',[])}:return None
    # These are historical receipt tags, not infant words, categories or
    # proof of acquired feature discrimination. Coarse body access remains.
    tags=sorted({str(x).lower() for x in [rows[0].get('kind'),*rows[0].get('tags',[])] if x})[:16]
    if not tags:return None
    return {'actor':a['id'],'trace_ref':trace['id'],'form_ref':form_ref,'event_ref':orig[0],
        'experience_ref':trace['experience'],'clock':ep['clock'],'location':ep['location'],
        'cue_ref':cue_ref,'path_digest':digest(path),'episode_digest':digest(ep),'form_source_digest':digest(basis),
        'analyst_source_terms_not_actor_words':tags,'source_kind':'TYPED_AFFECT' if f.get('lived_affect') else 'ACQUIRED_FORM',
        'not_verified_memory_or_proposition':True}


def qualify_nondeclarative_trace(actor,entry,candidate):
    if (set(candidate)-{'kind','cue_terms','content','nondeclarative_form_ref','nondeclarative_cue_ref'}
            or candidate.get('kind')!='TRACE' or not _nondeclarative_capacity(actor['body'])):
        raise ValueError('NONDECLARATIVE_TRACE_FIELDS_OR_BODY')
    source=nondeclarative_trace_source(actor,entry,candidate.get('nondeclarative_form_ref'),candidate.get('nondeclarative_cue_ref'))
    if not source:raise ValueError('NONDECLARATIVE_TRACE_UNQUALIFIED_RECEIPT')
    if any(all(t.get('nondeclarative_source',{}).get(k)==source[k] for k in ('event_ref','form_ref','cue_ref')) for t in actor.get('traces',[])):
        raise ValueError('NONDECLARATIVE_TRACE_DUPLICATE')
    entry['nondeclarative_source']=source


def _nondeclarative_source_standing(owner,source):
    from .expectation_afterlife import _lived_owner
    a=_lived_owner(owner);rows=[t for t in a.get('traces',[]) if t.get('id')==source.get('trace_ref')]
    return len(rows)==1 and rows[0].get('nondeclarative_source')==source and nondeclarative_trace_source(a,rows[0],source.get('form_ref'),source.get('cue_ref'))==source


def offer_nondeclarative_representations(actor,clock,location,operations,*,body=None,carrier_operation='WAIT'):
    # Nonlinguistic representation persists into maturity. Mature memory
    # comparison has its own gate and never manufactures a memory of infancy.
    b=actor['body'] if body is None else body
    if carrier_operation not in ('WAIT','REST') or not _nondeclarative_capacity(b) or carrier_operation not in operations:return []
    rows=[]
    for t in reversed(actor.get('traces',[])):
        s=t.get('nondeclarative_source')
        if not s or s['clock']>=clock or not _nondeclarative_source_standing(actor,s):continue
        basis={'actor':actor['id'],'as_of_clock':clock,'location':location,'source':copy(s),
               'carrier_operation':carrier_operation,'not_current_perception_or_inner_speech':True}
        rows.append({**basis,'rehearsal_id':stable_id('nondeclarative_representation_option',basis)})
        if len(rows)>=(4 if carrier_operation=='REST' else 12):break
    return rows


def _mature_nondeclarative_companion(owner,option,form_ref):
    from .expectation_afterlife import _lived_owner
    from .historical_formation import historical_form_standing
    a=_lived_owner(owner);aid=a['id'];f=a.get('forms',{}).get(form_ref)
    w=_comparison_source_witness(a,aid,option)
    if (not w or not f or option.get('affect_ref') is not None
            or f.get('origin')!=[option.get('memory_event_ref')]
            or not f.get('enables') or not historical_form_standing(a,f)):return None
    receipt=f.get('historical_formation')
    if not receipt or receipt.get('experience_ref')!=option.get('memory_experience_ref'):return None
    basis={'actor':aid,'memory_option':copy(option),'memory_witness':w,'form_ref':form_ref,
           'form_source_digest':digest(receipt),'as_of_clock':option['as_of_clock'],'location':option['location'],
           'later_memory_not_early_trace_recollection':True}
    return {**basis,'companion_id':stable_id('mature_nondeclarative_companion',basis)}


def offer_mature_nondeclarative_companions(actor,clock,location,operations,*,body=None):
    # The mature companion retains its own existing reflective capacity gate,
    # memory accessibility and actual historically received cues.
    if not _capacity(actor['body'] if body is None else body):return []
    prior=offer_nondeclarative_representations(actor,clock,location,operations,body=body)
    if not prior:return []
    rows=[]
    for q in offer_private_rehearsals(actor,clock,location,operations,body=body,comparison=True):
        ep=_unique_origins(actor.get('lived_genesis_episodes',[]),'event_ref',{q['memory_event_ref']}).get(q['memory_event_ref'])
        if not ep or not any(x['source']['clock']<ep['clock'] for x in prior):continue
        for f in actor['forms'].values():
            if (v:=_mature_nondeclarative_companion(actor,q,f['id'])) is not None:rows.append(v)
            if len(rows)>=12:return rows
    return rows


def nondeclarative_representation_standing(owner,rec):
    from .expectation_afterlife import _lived_owner,_lived_receipt
    from .historical_symbolic_means import performed_episode
    a=_lived_owner(owner);rows=rec.get('representation_sources',[])
    if len(rows) not in (1,2) or len({q.get('source',{}).get('event_ref') for q in rows})!=len(rows):return False
    companion=rec.get('mature_memory_companion')
    from .private_activity_carrier import carrier_for_rows,rest_path
    carrier=carrier_for_rows(rows,companion)
    if carrier is None or (carrier=='REST')!=(rec.get('concurrent_carrier_operation')=='REST'):return False
    ident={'actor':a['id'],'event':rec.get('event_ref'),'options':[q.get('rehearsal_id') for q in rows]}
    if companion:ident['mature_companion']=companion.get('companion_id')
    if rec.get('actor')!=a['id'] or rec.get('id')!=stable_id('nondeclarative_representation',ident):return False
    receipt=_lived_receipt(a,rec.get('event_ref'),rec.get('experience_ref'))
    if not receipt:return False
    path,ep=receipt
    if carrier=='REST' and not rest_path(path,ep):return False
    if carrier=='WAIT' and ('concurrent_carrier_operation' in rec or 'concurrent_nondeclarative_carrier_analytic_only' in path):return False
    if (not performed_episode(a,ep) or path.get('own_action')!=carrier or path.get('selected_project_refs')!=[] or ep.get('actor_felt_attempt')!=carrier
            or path.get('nondeclarative_representation_analytic_only')!=[q['rehearsal_id'] for q in rows]
            or ep.get('clock')!=rec.get('clock') or ep.get('location')!=rec.get('location')):return False
    if companion:
        if (len(rows)!=1 or path.get('mature_nondeclarative_companion_analytic_only')!=companion.get('companion_id')
                or companion.get('as_of_clock')!=rec['clock']-1 or companion.get('location')!=rec['location']
                or _mature_nondeclarative_companion(a,companion.get('memory_option',{}),companion.get('form_ref'))!=companion):return False
        me=companion['memory_option']['memory_event_ref'];later=_unique_origins(a.get('lived_genesis_episodes',[]),'event_ref',{me}).get(me)
        if not later or later['clock']<=rows[0]['source']['clock']:return False
    elif path.get('mature_nondeclarative_companion_analytic_only') is not None:return False
    for q in rows:
        b={k:v for k,v in q.items() if k!='rehearsal_id'};s=q.get('source',{})
        if (q.get('actor')!=a['id'] or q.get('location')!=rec['location'] or q.get('as_of_clock')!=rec['clock']-1
                or q.get('rehearsal_id')!=stable_id('nondeclarative_representation_option',b)
                or s.get('clock',rec['clock'])>=q['as_of_clock'] or not _nondeclarative_source_standing(a,s)):return False
    return True


def perform_nondeclarative_representation(actor,experience,event_ref,selection,before):
    ch=selection['private_rehearsal'];rows=ch['nondeclarative_options']
    from .private_activity_carrier import carrier_for_rows,rest_selection
    carrier=carrier_for_rows(rows,ch.get('mature_memory_companion'))
    if (carrier=='REST' and experience.get('actor')==actor['id'] and experience.get('own_practical_selection')==selection
            and experience.get('own_action')=='REST' and rest_selection(selection)
            and experience.get('status') in ('BLOCKED','PARTIAL')):return None
    if (carrier is None or experience.get('own_practical_selection')!=selection or experience.get('own_action')!=carrier
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or selection.get('selected_project_refs')!=[]
            or selection.get('possible_end_trial') is not None or experience.get('actor')!=actor['id']):
        raise ValueError('NONDECLARATIVE_NO_ACTUAL_SELECTED_INTERVAL')
    if carrier=='REST' and not rest_selection(selection):raise ValueError('CONCURRENT_REST_INVALID_SELECTION')
    options=offer_nondeclarative_representations(actor,experience['clock']-1,experience['location'],[carrier],body=before,carrier_operation=carrier)
    if not all(q in options for q in rows) or len({q['source']['event_ref'] for q in rows})!=len(rows):raise ValueError('NONDECLARATIVE_STALE_OR_SAME_SOURCE')
    companion=ch.get('mature_memory_companion')
    ident={'actor':actor['id'],'event':event_ref,'options':[q['rehearsal_id'] for q in rows]}
    if companion:
        # Qualify exact selected offer (actual available means are retained in
        # the issued memory option; reissuance uses that original means roster).
        offers=offer_mature_nondeclarative_companions(actor,experience['clock']-1,experience['location'],['WAIT',*companion['memory_option']['possible_means']],body=before)
        if len(rows)!=1 or companion not in offers:raise ValueError('MATURE_NONDECLARATIVE_COMPANION_UNQUALIFIED')
        ident['mature_companion']=companion['companion_id']
    rec={'id':stable_id('nondeclarative_representation',ident),
        'actor':actor['id'],'event_ref':event_ref,'experience_ref':experience['ref'],'clock':experience['clock'],'location':experience['location'],
        'representation_sources':copy(rows),**({'concurrent_carrier_operation':'REST'} if carrier=='REST' else {}),**({'mature_memory_companion':copy(companion)} if companion else {}),'private_activity_not_new_world_event':True,'no_inner_speech_or_verified_memory':True,'grade':GRADE}
    if not nondeclarative_representation_standing(actor,rec):raise ValueError('NONDECLARATIVE_RECEIPT_NO_STANDING')
    t=next(x for x in actor['traces'] if x['id']==rows[0]['source']['trace_ref']);t.setdefault('private_representations',[]).append(rec)
    return rec
