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
                                  allowed_actions):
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
        method_basis=qualify_method(actor,experience,event_ref,proposal)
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


def offer_private_rehearsals(actor,clock,location,available_operations,*,body=None, comparison=False):
    """Actor-local, finite recollective opportunities; no matching external cue required.

    Historical memory is fallible acquired content, not a replay of a world
    archive. An affect acquired in the same lived event may be its object.
    Nondeclarative traces do not become explicit remembered propositions.
    """
    if not _capacity(actor['body'] if body is None else body):return []
    if 'WAIT' not in available_operations:return []
    means=[m for m in _PRIVATE_MEANS if m in available_operations]
    if not means:return []
    aid=actor['id'];out=[]
    # Limit what is offered, not the age of evidence. A memory that remains
    # explicitly accessible is not silently forgotten because unrelated
    # events displaced its origin from an arbitrary tail window.
    from .historical_memory_access import restored_access_qualified
    memories=[m for m in actor.get('memories',[]) if m.get('status')=='ACTOR_ACCESSIBLE'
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
        path=paths.get(origins[0]);episode=episodes.get(origins[0])
        if (not path or not episode or path.get('experience_ref')!=m.get('experience')
                or episode.get('experience_ref')!=m.get('experience')
                or episode.get('actor')!=aid
                or type(episode.get('clock')) is not int or episode['clock']>clock
                or (not comparison and episode.get('location')!=location)):continue
        cues=sorted(set(path.get('received_cue_refs',[]))&set(episode.get('received_sign_refs',[])))
        if not cues:continue
        if m.get('ordinary_affect_memory'):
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
        for aff in [*linked,None]:
            ar=aff['id'] if aff else None
            if not comparison and any(x.get('affect_ref')==ar for x in m.get('private_rehearsals',[])):continue
            basis={'actor':aid,'as_of_clock':clock,'location':location,
                   'memory_ref':m['id'],'memory_event_ref':origins[0],
                   'memory_experience_ref':m['experience'],'historical_received_cue_refs':cues,
                   'affect_ref':ar,'possible_means':means}
            if comparison:
                basis['comparison_source_location']=episode['location']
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
            out.append({**basis,'rehearsal_id':stable_id('private_rehearsal_option',basis),
                        'remembered_content_hypothesis':m['content'][:400],
                        'affective_object':copy(aff) if aff else None,
                        'not_current_perception_or_accurate_memory_proof':True,
                        'carrier_operation':'WAIT','grade':GRADE})
            if len(out)>=12:return out
    return out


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
    return {'relation_ref':relation_ref,'source_form_ref':link['source'],'target_form_ref':link['target'],
            'original_receipt_digest':digest(receipt),'original_contexts':copy(link.get('contexts',[])),
            'not_current_activation_or_objective_fact':True}


def _get_relation_forms(history):
    return history.get('forms',{}) if isinstance(history,dict) else history.forms


def _relation_actor(history):
    return history.get('id') if isinstance(history,dict) else history.actor


def _comparison_source_witness(history, aid, option):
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
    if len(memories)!=1 or not path or not ep:return None
    m=memories[0]
    if type(ep.get('clock')) is not int or type(option.get('as_of_clock')) is not int or ep['clock']>option['as_of_clock']:return None
    if m.get('ordinary_affect_memory') and not _ordinary_memory_origin_qualified(history,aid,m,option['as_of_clock']):return None
    if 'remembered_content_hypothesis' in option and option['remembered_content_hypothesis']!=m['content'][:400]:return None
    if (m.get('origin')!=[ref] or m.get('experience')!=option.get('memory_experience_ref')
            or ep.get('actor')!=aid or ep.get('location')!=option.get('comparison_source_location')
            or path.get('experience_ref')!=m['experience'] or ep.get('experience_ref')!=m['experience']
            or sorted(set(path.get('received_cue_refs',[]))&set(ep.get('received_sign_refs',[])))!=option.get('historical_received_cue_refs')):return None
    for k in ('focal_encounter','undertaking_attention','correspondence_attention'):
        if m.get(k)!=option.get(k) or (m.get(k) and path.get(k)!=m[k]):return None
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
    ar=option.get('affect_ref');aff=None
    if ar is not None:
        matches=[a for a in _affects_at_origins(history,aid,{ref}).get(ref,[]) if a.get('id')==ar]
        if len(matches)!=1:return None
        aff=matches[0]
        if m.get('ordinary_affect_memory') and not _qualified_ordinary_memory_link(m,aff,path,ep):return None
        if 'affective_object' in option and aff!=option['affective_object']:return None
    immutable={k:copy(m.get(k)) for k in ('id','origin','experience','content','cue_terms','ordinary_affect_memory','focal_encounter','undertaking_attention','correspondence_attention')}
    return {'option':{**basis,'rehearsal_id':option['rehearsal_id']},'memory_digest':digest(immutable),'path_digest':digest(path),'episode_digest':digest(ep),'affect_digest':digest(aff)}


def offer_private_comparisons(actor,clock,location,available_operations,*,body=None):
    """Flat bounded source roster; the semantic actor may select two distinct
    origins, not a Cartesian product or a pre-authored meaning association.
    Cross-setting recollection grants no transferred practical capacity.
    """
    rows=offer_private_rehearsals(actor,clock,location,available_operations,body=body,comparison=True)
    # Keep distinct origins; a memory's affective and memory-only forms are
    # both legitimate but are not two different historical occurrences.
    rows=[q for q in rows if _comparison_source_witness(actor,actor['id'],q)]
    # Offer separately selected relation objects only from actual accessible
    # memories of their founding event. No arbitrary private iceberg browse.
    variants=[]
    for q in rows:
        if q.get('affect_ref') is not None:continue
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
    rows+=variants
    from .expectation_afterlife import lived_affect_standing,_lived_affect_object
    typed=[]
    for q in rows:
        if q.get('affect_ref') is not None or q.get('relation_object'):continue
        for f in actor['forms'].values():
            if not f.get('lived_affect') or f.get('origin')!=[q['memory_event_ref']] or not lived_affect_standing(actor,f):continue
            opt={**copy(q),'lived_affect_object':_lived_affect_object(actor,f)}
            basis={k:copy(v) for k,v in opt.items() if k not in ('rehearsal_id','remembered_content_hypothesis','affective_object','not_current_perception_or_accurate_memory_proof','carrier_operation','grade')}
            opt['rehearsal_id']=stable_id('private_rehearsal_option',basis)
            if _comparison_source_witness(actor,actor['id'],opt):typed.append(opt)
            if len(typed)>=8:break
        if len(typed)>=8:break
    rows+=typed
    from .relational_metabolism import affective_motif_object
    motifs=[]
    for q in rows:
        if q.get('affect_ref') is not None or q.get('relation_object') or q.get('lived_affect_object'):continue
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
    return rows if len({q['memory_event_ref'] for q in rows})>=2 else []


def private_comparison_standing(history, aid, rec):
    sources=rec.get('comparison_sources')
    if not isinstance(sources,list) or len(sources)!=2:return False
    options=[s.get('option',{}) for s in sources]
    if (len({o.get('memory_ref') for o in options})!=2 or len({o.get('memory_event_ref') for o in options})!=2
            or any(o.get('actor')!=aid or o.get('location')!=rec.get('location') for o in options)
            or options[0].get('memory_ref')!=rec.get('memory_ref')):return False
    if any(_comparison_source_witness(history,aid,o)!=s for o,s in zip(options,sources)):return False
    ref=rec.get('event_ref')
    path=_unique_origins(_history_rows(history,'evidence_paths'),'event',{ref}).get(ref)
    return bool(path and path.get('experience_ref')==rec.get('experience_ref')
                and path.get('own_action')=='WAIT' and path.get('selected_project_refs')==[]
                and path.get('private_comparison_analytic_only')==[o['rehearsal_id'] for o in options])


def perform_private_rehearsal(actor,experience,event_ref,selection,before):
    """Retain an explicitly selected internal act in the existing memory owner.

    A world WAIT has actually consumed time. Its private accompaniment is a
    separate sourcefree semantic construction, not a public sign.
    """
    chosen=selection.get('private_rehearsal')
    if chosen is None:return None
    opt=chosen.get('option');content=chosen.get('imagined_content')
    if (type(opt) is not dict or type(content) is not str or not content.strip()
            or len(content)>512 or experience.get('actor')!=actor['id']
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
