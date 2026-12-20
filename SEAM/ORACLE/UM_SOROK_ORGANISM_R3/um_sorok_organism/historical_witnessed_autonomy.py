"""Changing dependence through personally witnessed ordinary activity.

The independent material owner can settle self-provision and the aggregate
burden it changes. Neither is a privileged psychological observation. Here an
actor's own earlier addressed care and a personally received, actual later
outward EAT occurrence can occasion a new relation-local undertaking. The
model constructs its content, optionally; it does not establish another's
competence, intention, nutritional condition, stock or future dependence.
"""
from .types import copy, stable_id, GRADE
from .historical_relational_formation import _episode_receipt


def _get(owner, key, default=None):
    return owner.get(key, default) if isinstance(owner, dict) else getattr(owner, key, default)


def _actor(owner):
    return _get(owner, 'id', _get(owner, 'actor'))


def _unique(rows):
    return rows[0] if len(rows) == 1 else None


def _care_sources(owner, target, clock, location):
    """Reuse the existing qualified, independently selected addressed care join."""
    query = {'actor': _actor(owner), 'target_actor_ref': target, 'clock': clock}
    for episode in reversed(_get(owner, 'lived_genesis_episodes', [])):
        if (episode.get('location') != location or
                episode.get('actor_felt_attempt') not in ('CARE', 'FEED')):
            continue
        receipt = _episode_receipt(owner, episode, query)
        if receipt is not None:
            yield receipt


def received_witnessed_autonomy(owner, experience, event_ref, summary):
    """Bind to the actual outward occurrence, not its hidden material source.

    Objective summary is used only to qualify the matching received public
    occurrence. An observationally identical EAT is not distinguished by
    an analyst-only food source, plan, stock, or later aggregate relief.
    """
    aid = _actor(owner)
    target = summary.get('actor')
    clock = experience.get('clock')
    location = experience.get('location')
    if (experience.get('actor') != aid or not isinstance(target, str) or target == aid
            or summary.get('action') != 'EAT' or summary.get('status') != 'PERFORMED'
            or type(clock) is not int or not isinstance(location, str)
            or not isinstance(event_ref, str) or not isinstance(experience.get('ref'), str)):
        return None
    signs = experience.get('perceived_cues', [])
    sign = _unique([c for c in signs if c.get('id') == summary.get('primary_occurrence_cue_ref')
        and c.get('source_actor') == target and c.get('kind') == 'performed_eat'
        and c.get('location') == location and c.get('clock') == clock
        and c.get('private_to') is None and c.get('modality') == 'visual'])
    presence = _unique([c for c in signs if c.get('kind') == 'coactor_present'
        and c.get('source_actor') == target and isinstance(c.get('id'), str)])
    if not sign or not presence:
        return None
    # At most one recent independently exercised course per operation. This
    # is a bounded qualification handle, not a claim that older history is lost.
    sources = {}
    for row in _care_sources(owner, target, clock, location):
        sources.setdefault(row['operation'], row)
        if len(sources) == 2:
            break
    if not sources:
        return None
    basis = {'actor': aid, 'recipient_ref': target, 'location': location,
        'clock': clock, 'event_ref': event_ref, 'experience_ref': experience['ref'],
        'witnessed_eat_cue_ref': sign['id'], 'recipient_presence_ref': presence['id'],
        'prior_care_sources': [sources[k] for k in sorted(sources)],
        'outward_act_not_private_autonomy_or_need': True, 'grade': GRADE}
    return {'id': stable_id('witnessed_ordinary_autonomy', basis), **basis}


def historical_autonomy_basis_available(owner, basis, operations=None):
    if not isinstance(basis, dict) or basis.get('actor') != _actor(owner):
        return False
    if set(basis) != {'id','actor','recipient_ref','location','clock','event_ref',
        'experience_ref','witnessed_eat_cue_ref','recipient_presence_ref','prior_care_sources',
        'outward_act_not_private_autonomy_or_need','grade'}:
        return False
    if (type(basis['clock']) is not int or basis['outward_act_not_private_autonomy_or_need'] is not True
            or basis['grade'] != GRADE or basis['id'] != stable_id('witnessed_ordinary_autonomy',
                {k:v for k,v in basis.items() if k != 'id'})):
        return False
    path = _unique([p for p in _get(owner,'evidence_paths',[]) if p.get('event') == basis['event_ref']
        and p.get('experience_ref') == basis['experience_ref']
        and p.get('witnessed_autonomy_basis_analytic_only') == basis
        and {basis['witnessed_eat_cue_ref'],basis['recipient_presence_ref']} <= set(p.get('received_cue_refs',[]))])
    if path is None:
        return False
    sources = basis['prior_care_sources']
    if (type(sources) is not list or not 1 <= len(sources) <= 2 or
            any(not isinstance(r,dict) or not isinstance(r.get('id'),str) or
                r.get('operation') not in ('CARE','FEED') for r in sources)
            or len({r['operation'] for r in sources}) != len(sources)):
        return False
    # Re-check exact original selected receipts rather than replacing the
    # earlier source by whichever newer practice happens to be available.
    if operations is not None and (type(operations) is not list or not operations
            or len(operations)!=len(set(operations)) or not set(operations)<={r['operation'] for r in sources}):
        return False
    wanted = {r['id']:r for r in sources if operations is None or r['operation'] in operations}
    query = {'actor':_actor(owner),'target_actor_ref':basis['recipient_ref'],'clock':basis['clock']}
    for episode in _get(owner,'lived_genesis_episodes',[]):
        if episode.get('id') not in wanted or episode.get('location') != basis['location']:
            continue
        receipt = _episode_receipt(owner,episode,query)
        if receipt != wanted[episode['id']]:
            return False
        del wanted[episode['id']]
    return not wanted


def possible_autonomy_formation(owner, experience, event_ref):
    paths = owner.get('evidence_paths', [])
    path = paths[-1] if paths else {}
    if path.get('event') != event_ref or path.get('experience_ref') != experience.get('ref'):
        return []
    basis = path.get('witnessed_autonomy_basis_analytic_only')
    if not basis or not historical_autonomy_basis_available(owner,basis):
        return []
    # These are handles to the witness's own actual experiences, not to the
    # Other's project, food receipt, body or analyst's period account.
    return [{k:copy(basis[k]) for k in ('id','recipient_ref','location',
            'witnessed_eat_cue_ref','recipient_presence_ref')} | {
        'prior_exercised_care':[{'episode_ref':r['id'],'operation':r['operation']}
                               for r in basis['prior_care_sources']],
        'optional_personal_meaning_not_other_mind_or_need':True}]


def qualify_autonomy_formation(owner, experience, event_ref, candidate, form, formation):
    offer = _unique([o for o in possible_autonomy_formation(owner,experience,event_ref)
        if o['id'] == candidate.get('witnessed_autonomy_basis_ref')])
    project = candidate.get('new_undertaking') or {}
    if not offer or form.get('kind') not in ('RELATIONAL_INVESTMENT','TENSION'):
        raise ValueError('AUTONOMY_FORMATION_UNQUALIFIED_WITNESS')
    means = form.get('enables',[])
    prior = {r['operation']:r['episode_ref'] for r in offer['prior_exercised_care']}
    if (not means or not set(means) <= prior.keys() or project.get('means') != means
            or project.get('addressed_party_ref') != offer['recipient_ref']
            or form.get('scope') != {'locations':[offer['location']],'counterpart':offer['recipient_ref']}
            or form.get('cues') != [offer['recipient_ref'].lower()]
            or any(t.get('action') not in means for t in form.get('tendencies',[]))
            or not {offer['witnessed_eat_cue_ref'],offer['recipient_presence_ref']} <=
                {r['ref'] for r in formation['received_signs']}
            or not {prior[op] for op in means} <= {r['ref'] for r in formation['prior_episodes']}):
        raise ValueError('AUTONOMY_FORMATION_UNQUALIFIED_MEANS_OR_CONTEXT')
    return {'offer':copy(owner['evidence_paths'][-1]['witnessed_autonomy_basis_analytic_only']),
            'selected_operations':copy(means)}


def autonomy_basis_available(owner, access, basis):
    if basis is None:
        return True
    if not isinstance(basis,dict) or set(basis)!={'offer','selected_operations'}:
        return False
    offer=basis['offer']
    return (historical_autonomy_basis_available(owner,offer,basis['selected_operations'])
        and access.location == offer['location']
        and any(c.get('kind') == 'coactor_present' and c.get('source_actor') == offer['recipient_ref']
                for c in access.cues))
