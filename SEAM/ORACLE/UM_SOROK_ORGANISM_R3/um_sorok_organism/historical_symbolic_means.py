"""Historically composed symbolic means on the incumbent form/project owner.

An actually acquired object-reference practice and social vocal coordination,
plus independently exercised vocal activity, can occasion a new personal use
of a public material sign. The semantic construction is a particular end and
meaning, not an inferred word or another person's consent. No second state
owner: the basis is retained on the existing form and project; requalification
uses their actor's native historical receipts.
"""
from .types import copy, stable_id, GRADE
from .organism import eligible
from .social_vocal_development import qualified_ordinary_vocal_ancestry
from .cultural_mediation import qualified_exercised_cultural_sources


def _path(actor, event, experience, cue=None, operation=None):
    rows = [p for p in actor.get('evidence_paths', [])
            if p.get('event') == event and p.get('experience_ref') == experience]
    return (len(rows) == 1 and (cue is None or cue in rows[0].get('received_cue_refs', []))
            and (operation is None or rows[0].get('own_action') == operation))


def performed_episode(actor, episode):
    """Independent settlement, not merely absence of an incomplete flag.

    Match the incumbent participation receipt retained before semantic admission.
    Historical attempts remain available as experiences without granting means.
    """
    rows = [p for p in actor.get('participation_history', [])
            if p.get('actor') == actor['id'] and p.get('event_ref') == episode.get('event_ref')
            and p.get('experience_ref') == episode.get('experience_ref')
            and p.get('own_attempted_operation') == episode.get('actor_felt_attempt')]
    return (len(rows) == 1 and rows[0].get('own_status') == 'PERFORMED'
            and not episode.get('unfinished_own_activity')
            and _path(actor, episode['event_ref'], episode['experience_ref'],
                      operation=episode['actor_felt_attempt']))


def _own_vocal_sources(actor, location, clock):
    for row in actor.get('power_exercises', []):
        if (row.get('actor') != actor['id'] or row.get('operation') != 'SING'
                or row.get('encounter_location') != location
                or row.get('attempt_status_analyst_receipt') != 'PERFORMED'
                or row.get('participation_configuration') != 'NO_PERCEIVED_JOINT_PARTICIPATION'
                or type(row.get('event_clock')) is not int or row['event_clock'] >= clock):
            continue
        eps = [e for e in actor.get('lived_genesis_episodes', [])
               if e.get('event_ref') == row['event_ref'] and e.get('experience_ref') == row['experience_ref']
               and e.get('actor') == actor['id'] and e.get('actor_felt_attempt') == 'SING'
               and e.get('selection_source') == 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
               and not e.get('selected_addressed_party_ref') and not e.get('selected_possible_end_trial_ref')]
        if len(eps) == 1 and performed_episode(actor, eps[0]):
            yield row


def _basis_rows(actor, location, clock, object_ref):
    # An earlier independently acquired public reference is distinct from
    # the learner's own later solo vocal use. No age-to-adult target.
    vocal = qualified_ordinary_vocal_ancestry(actor, location, clock)
    solo = list(_own_vocal_sources(actor, location, clock))
    if not vocal or not solo:
        return
    for practice, demo, inquiry in qualified_exercised_cultural_sources(
            actor['id'], clock, actor.get('cultural_reference_practices', []),
            actor.get('cultural_demonstrations', []), actor.get('object_encounters', [])):
        if practice.get('object_ref') != object_ref or practice.get('location') != location:
            continue
        if not (_path(actor, demo['event_ref'], demo['experience_ref'], demo['received_public_sign_ref'])
                and _path(actor, inquiry['event_ref'], inquiry['experience_ref'], inquiry['perceived_cue_ref'], 'INSPECT')):
            continue
        inquiries = [e for e in actor.get('lived_genesis_episodes', [])
                     if e.get('event_ref') == inquiry['event_ref'] and e.get('experience_ref') == inquiry['experience_ref']
                     and e.get('actor_felt_attempt') == 'INSPECT' and e.get('actor') == actor['id']
                     and e.get('selection_source') == 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE']
        if len(inquiries) != 1 or not performed_episode(actor, inquiries[0]):
            continue
        for v in vocal:
            for s in solo:
                if s['event_clock'] <= v['later_turn']['clock']:
                    continue  # independent exercise of already acquired coordination
                yield {'actor':actor['id'], 'location':location, 'object_ref':object_ref,
                       'operation':'SPEAK', 'cultural_reference_ref':practice['id'],
                       'demonstration_ref':demo['id'], 'inquiry_ref':inquiry['id'],
                       'vocal_coordination_ref':v['practice_ref'], 'solo_exercise_ref':s['id'],
                       'source_event_refs':[demo['event_ref'],inquiry['event_ref'],
                           v['earlier_turn']['event_ref'],v['later_turn']['event_ref'],s['event_ref']],
                       'grade':GRADE}


def _portable_rows_from_project(actor,p,location,clock,object_ref):
    """One edge only: retain an actually exercised particular symbolic course.

    The caller independently qualifies the parent's ancestry. No recursion or
    authority is supplied by this local reader.
    """
    basis=p.get('symbolic_means_basis')
    if (type(basis) is not dict or basis.get('actor')!=actor['id']
            or basis.get('object_ref')!=object_ref or basis.get('location')==location
            or type(basis.get('formation_clock')) is not int or basis['formation_clock']>=clock
            or p.get('material_object_ref')!=object_ref or p.get('means')!=['SPEAK']
            or not isinstance(p.get('id'),str)
            or not isinstance(basis.get('source_event_refs'),list)
            or not all(isinstance(ref,str) for ref in basis['source_event_refs'])
            or not isinstance(basis.get('formation_event_ref'),str)):return
    form_ref=(p.get('historical_undertaking_basis') or {}).get('form_ref')
    f=actor.get('forms',{}).get(form_ref)
    if (not f or f.get('actor')!=actor['id']
            or (f.get('historical_formation') or {}).get('symbolic_means_basis')!=basis
            or f.get('origin')!=[basis['formation_event_ref']]
            or p.get('origin')!=[basis['formation_event_ref']]
            or not any(l.get('source')==form_ref and l.get('target')==p['id']
                       and l.get('relation')=='RECRUITS_ACTIVITY'
                       and l.get('origin')==[basis['formation_event_ref']]
                       for l in actor.get('activity_links',[]))):
        return
    for e in actor.get('lived_genesis_episodes',[]):
        if (e.get('actor')!=actor['id'] or e.get('location')!=basis['location']
                or e.get('actor_felt_attempt')!='SPEAK'
                or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or e.get('selected_project_refs')!=[p['id']]
                or e.get('selected_possible_end_trial_ref') is not None
                or type(e.get('clock')) is not int
                or not basis['formation_clock']<e['clock']<clock
                or e.get('id')!=stable_id('personally_lived_genesis_episode',{
                    'actor':actor['id'],'event':e.get('event_ref'),'experience':e.get('experience_ref')})
                or not performed_episode(actor,e)):
            continue
        paths=[q for q in actor.get('evidence_paths',[]) if q.get('event')==e['event_ref']
               and q.get('experience_ref')==e['experience_ref']
               and q.get('selected_project_refs')==[p['id']]
               and q.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
               and q.get('practical_option_ref')==e.get('selected_practical_option_ref')]
        acts=[q for q in p.get('operational_history',[]) if q.get('event')==e['event_ref']
              and q.get('project')==p['id'] and q.get('operation')=='SPEAK'
              and q.get('performed_status')=='PERFORMED'
              and q.get('objective_outcome')=='SPEECH_WITH_PRESENT_MATERIAL_OBJECT'
              and q.get('selected_at_actor_attempt') is True]
        signs=[q for q in e.get('personally_perceived_sign_sources',[])
               if q.get('kind')=='performed_speak' and q.get('source_actor')==actor['id']
               and q.get('cue_ref') in e.get('received_sign_refs',[])
               and _path(actor,e['event_ref'],e['experience_ref'],q.get('cue_ref'),'SPEAK')]
        if len(paths)==len(acts)==len(signs)==1 and _symbolic_material_occurrence(
                actor,e['event_ref'],e['experience_ref'],signs[0]['cue_ref'],e['location'],
                object_ref,e['clock'],'SPEAK'):
            yield {'actor':actor['id'],'location':location,'object_ref':object_ref,
                   'operation':'SPEAK','transfer_kind':'RECONSTITUTED_CROSS_SETTING_SYMBOLIC_MEANS',
                   'origin_location':basis['location'],'source_form_ref':form_ref,
                   'source_project_ref':p['id'],'source_symbolic_basis_ref':basis['id'],
                   'prior_expression_episode_ref':e['id'],
                   'prior_expression_sign_ref':signs[0]['cue_ref'],
                   'source_event_refs':list(dict.fromkeys(basis['source_event_refs']+
                      [basis['formation_event_ref'],e['event_ref']])), 'grade':GRADE}


def _portable_basis_rows(actor, location, clock, object_ref):
    """Actual local exercise can reconstitute again, not just at the first site.

    Each new site requires its own selected inspection and semantic formation.
    Existing project/form owners remain distinct; no acquired authority moves.
    """
    for p in actor.get('projects', []):
        basis=p.get('symbolic_means_basis')
        if (type(basis) is not dict or basis.get('object_ref')!=object_ref
                or basis.get('location')==location
                or not isinstance(p.get('id'),str)
                or sum(q.get('id')==p['id'] for q in actor.get('projects',[]))!=1
                or not symbolic_basis_standing(actor,basis)):
            continue
        yield from _portable_rows_from_project(actor,p,location,clock,object_ref)


def _symbolic_material_occurrence(actor,event,ex,sign,site,obj,clock,operation):
    """One actual selected, performed and personally retained material act."""
    aid=actor.get('id')
    if operation not in ('INSPECT','SPEAK'):return False
    kind='performed_'+operation.lower()
    if (not all(type(x) is str and x for x in (aid,event,ex,sign,site,obj))
            or type(clock) is not int):return False
    def one(rows):return rows[0] if len(rows)==1 else None
    ep=one([e for e in actor.get('lived_genesis_episodes',[]) if e.get('actor')==aid
            and e.get('event_ref')==event and e.get('experience_ref')==ex])
    path=one([p for p in actor.get('evidence_paths',[]) if p.get('event')==event and p.get('experience_ref')==ex])
    part=one([p for p in actor.get('participation_history',[]) if p.get('actor')==aid
              and p.get('event_ref')==event and p.get('experience_ref')==ex
              and p.get('own_attempted_operation')==operation])
    if not ep or not path or not part:return False
    option=ep.get('selected_practical_option_ref')
    if (ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':ex})
            or ep.get('clock')!=clock or ep.get('location')!=site or ep.get('actor_felt_attempt')!=operation
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or ep.get('selected_possible_end_trial_ref') is not None
            or type(option) is not str or not option or type(ep.get('selected_project_refs')) is not list
            or path.get('practical_option_ref')!=option or path.get('selected_project_refs')!=ep['selected_project_refs']
            or path.get('provisional_end_trial_ref_analytic_only') is not None
            or not performed_episode(actor,ep)
            or part.get('id')!=stable_id('participation',{'actor':aid,'event':event,'experience':ex,'operation':operation})
            or part.get('experienced_clock')!=clock
            or sign not in ep.get('received_sign_refs',[])
            or any(sign not in r.get('received_cue_refs',[]) for r in (path,part))):return False
    signs=[q for q in ep.get('personally_perceived_sign_sources',[]) if q.get('cue_ref')==sign
           and q.get('kind')==kind and q.get('source_actor')==aid]
    retained=[q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign
              and q.get('kind')==kind and q.get('source_actor')==aid]
    receipt=one([q for q in actor.get('object_encounters',[]) if q.get('actor')==aid
                and q.get('event_ref')==event and q.get('experience_ref')==ex and q.get('perceived_cue_ref')==sign])
    return (len(signs)==len(retained)==1 and bool(receipt)
            and receipt.get('id')==stable_id('object_experience',{'actor':aid,'event':event,'cue':sign,'object':obj})
            and receipt.get('material_object_ref')==obj and receipt.get('source_kind')==kind
            and receipt.get('personally_attempted_operation')==operation)


def _symbolic_formation_occurrence(actor,basis):
    return _symbolic_material_occurrence(actor,
        *(basis.get(k) for k in ('formation_event_ref','formation_experience_ref',
                                'formation_sign_ref','location','object_ref','formation_clock')),
        'INSPECT')


def _symbolic_header_standing(actor,basis):
    return (type(basis) is dict and basis.get('actor')==actor.get('id')
            and type(basis.get('formation_clock')) is int
            and all(type(basis.get(k)) is str and basis[k] for k in
                ('location','object_ref','formation_event_ref','formation_experience_ref','formation_sign_ref'))
            and basis.get('transfer_kind') in (None,'RECONSTITUTED_CROSS_SETTING_SYMBOLIC_MEANS')
            and basis.get('id')==stable_id('symbolic_means_formation_basis',
                                          {k:v for k,v in basis.items() if k!='id'})
            and _symbolic_formation_occurrence(actor,basis))


def symbolic_basis_standing(actor, basis):
    """Exact historical ancestry, independent of present access.

    A chain has strictly decreasing formation clocks and reaches an original
    acquired symbolic basis. Read only the specified parent and its actual
    selected exercise; never infer an alternative parent or recurse through
    all projects. The reader is not a bodily, permission or motive verdict.
    """
    projects={}
    for p in actor.get('projects',[]):
        ref=p.get('id')
        if isinstance(ref,str):projects.setdefault(ref,[]).append(p)
    seen=set()
    current=basis
    while _symbolic_header_standing(actor,current):
        ident=current['id']
        if ident in seen:return False
        seen.add(ident)
        loc,clock,obj=(current[k] for k in ('location','formation_clock','object_ref'))
        if not current.get('transfer_kind'):
            return any(all(current.get(k)==v for k,v in row.items())
                       for row in _basis_rows(actor,loc,clock,obj))
        ref=current.get('source_project_ref')
        if not isinstance(ref,str) or len(projects.get(ref,[]))!=1:return False
        parent_project=projects[ref][0]
        parent=parent_project.get('symbolic_means_basis')
        if (type(parent) is not dict or parent.get('id')!=current.get('source_symbolic_basis_ref')
                or type(parent.get('formation_clock')) is not int or parent['formation_clock']>=clock):
            return False
        if not any(all(current.get(k)==v for k,v in row.items())
                   for row in _portable_rows_from_project(actor,parent_project,loc,clock,obj)):
            return False
        current=parent
    return False


def symbolic_formation_sources(actor, experience, event_ref, *, world=None):
    """Expose qualified source ingredients, not a menu of meanings or ends."""
    if (experience.get('actor') != actor['id'] or experience.get('own_action') != 'INSPECT'
            or experience.get('status') != 'PERFORMED' or not eligible(actor['body'], 'SPEAK')[0]):
        return []
    sel = experience.get('own_practical_selection') or {}
    if sel.get('status') != 'ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial'):
        return []
    obj = (sel.get('world_request') or {}).get('material_object_ref')
    if type(obj) is not str:
        return []
    signs = [c for c in experience.get('perceived_cues', [])
             if c.get('kind') == 'performed_inspect' and c.get('source_actor') == actor['id']
             and c.get('material_object_ref') == obj]
    if len(signs) != 1:return []
    occurrence={'formation_event_ref':event_ref,'formation_experience_ref':experience['ref'],
                'formation_sign_ref':signs[0]['id'],'formation_clock':experience['clock'],
                'location':experience['location'],'object_ref':obj}
    if not _symbolic_formation_occurrence(actor,occurrence):return []
    if world is not None:
        from .social_vocal_development import _vocal_practice_view
        actor=_vocal_practice_view(actor,world)
    rows = []
    from itertools import chain
    for b in chain(_basis_rows(actor,experience['location'],experience['clock'],obj),
                   _portable_basis_rows(actor,experience['location'],experience['clock'],obj)):
        b.update({'formation_event_ref':event_ref,'formation_experience_ref':experience['ref'],
                  'formation_sign_ref':signs[0]['id'], 'formation_clock':experience['clock'],
                  'not_a_learned_word_or_other_consent':True})
        b['id'] = stable_id('symbolic_means_formation_basis', b)
        rows.append(b)
    # Latest qualified pair first. Bounded working set, full native ancestry
    # retained and exact older basis still requalified on recruitment.
    return rows[-8:]


def qualify_symbolic_means(actor, experience, event_ref, proposal, cue_refs, *, world=None, issued=None):
    rows = [r for r in symbolic_formation_sources(actor, experience, event_ref,world=world)
            if r['id'] == proposal and r['formation_sign_ref'] in cue_refs]
    if len(rows) != 1:
        raise ValueError('H01_SYMBOLIC_MEANS_UNQUALIFIED_SOURCE')
    if issued is not None and sum(r==rows[0] for r in issued)!=1:
        raise ValueError('H01_SYMBOLIC_MEANS_UNISSUED_WORLD_SOURCE')
    return rows[0]


def symbolic_basis_available(constitution, access, basis):
    """Recheck current body, actor access, and exact prior owner relations.

    Absence of original partners is not a loss of this acquired organization.
    Absence of the object or loss of source qualification disables the course,
    without erasing its former life. No source records are written here.
    """
    if (type(basis) is not dict or basis.get('actor') != constitution.actor
            or access.actor != constitution.actor or basis.get('location') != access.location
            or type(basis.get('formation_clock')) is not int or basis['formation_clock'] >= access.world_clock
            or not eligible(constitution.body, 'SPEAK')[0]
            or not any(c.get('kind') == 'material_object_present'
                       and c.get('material_object_ref') == basis.get('object_ref') for c in access.cues)):
        return False
    actor = {'id':constitution.actor,'role':constitution.role}
    for name in ('evidence_paths','lived_genesis_episodes','participation_history','power_exercises',
                 'practice_exposures','vocal_turn_experiences','vocal_coordination_practices',
                 'cultural_reference_practices','cultural_demonstrations','object_encounters',
                 'projects','forms','activity_links','possible_ends'):
        actor[name] = getattr(constitution,name,[])
    return symbolic_basis_standing(actor,basis)
