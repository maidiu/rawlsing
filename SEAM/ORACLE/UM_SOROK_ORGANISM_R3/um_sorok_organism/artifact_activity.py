"""Bounded actor-side circulation possibilities, not material authority.

The world owner qualifies actual title, charter and custody. A participant
can act on a particular visible object, addressed offer or personally enacted
acceptance; the actor policy gets neither the complete charter nor its audit.
No new persistent store or automatic competence/assent.
"""
from types import SimpleNamespace
from .types import GRADE, stable_id, copy
from .material_objects import ARTIFACT_LOAN_ACTIONS, _loan_charter, _loan_state, _has_loan_succession, artifact_return_only
from .organism import eligible


def _source_event(world, obj, row):
    events = [e for e in world.get('public_history', [])
              if e.get('artifact_custody_ref') == row['id']
              and e.get('action') == row['kind'] and e.get('clock') == row['clock']
              and e.get('actor') == row['actor'] and e.get('target') == row['target']
              and e.get('object_ref') == obj['id'] and e.get('status') == 'PERFORMED']
    if len(events) != 1 or type(events[0].get('primary_occurrence_cue_ref')) is not str:
        return None
    return events[0]['primary_occurrence_cue_ref']


def _received_path(actor, cue_ref, operation=None):
    if cue_ref is None:
        return False
    rows = [p for p in actor.get('evidence_paths', [])
            if cue_ref in p.get('received_cue_refs', [])
            and (operation is None or p.get('own_action') == operation)]
    if len(rows) != 1:
        return False
    if operation is None:
        return True
    # An attempted acceptance is not custody. Require own actual participation
    # receipt, not the absence of a failure flag on a general episode.
    return len([p for p in actor.get('participation_history', [])
                if p.get('actor') == actor['id'] and p.get('event_ref') == rows[0].get('event')
                and p.get('experience_ref') == rows[0].get('experience_ref')
                and p.get('own_attempted_operation') == operation
                and p.get('own_status') == 'PERFORMED'
                and cue_ref in p.get('received_cue_refs', [])]) == 1


def projected_loan_opportunities(actor, world, access):
    """Role-scoped prospective capabilities, with actor receipt before use.

    The sourcefree charter is treated as a current institutional opportunity
    for its authorized lender/borrower, not a claim about what they understand.
    Borrower receives only their actual addressed offer or their own acceptance.
    Permitted destinations must also be personally lived sites (or the origin
    of this actual acceptance). No enumeration of other people or their loans.
    """
    if actor['id'] != access.actor or access.world_clock != world['clock']:
        return []
    from .practical_difference import familiar_destination_rows
    aid = actor['id']; now = world['clock']; loc = access.location
    visible = {c.get('material_object_ref') for c in access.cues
               if c.get('kind') == 'material_object_present'}
    if not visible:
        return []
    present = {c.get('source_actor') for c in access.cues if c.get('kind') == 'coactor_present'}
    familiar = None  # only consult deeper history for an actually qualified borrower
    rows = []
    def offer(op, obj, target, basis, cue_ref=None):
        if not eligible(actor['body'], op)[0]:
            return
        ref = stable_id('actor_artifact_opportunity', {'actor':aid, 'clock':now,
            'location':loc, 'operation':op, 'object':obj['id'], 'target':target,
            'basis':basis, 'source':cue_ref})
        rows.append({'id':ref,'kind':'actor_artifact_custody_opportunity','clock':now,
            'location':loc,'tags':['artifact_custody_opportunity'],
            'modality':'practical','operation':op,'material_object_ref':obj['id'],
            'practical_target_ref':target,'qualified_own_source_cue_ref':cue_ref,
            'binding_status':basis,'not_actor_assent_or_knowledge':True,
            'not_world_outcome':True,'grade':GRADE})
    for ref in sorted(visible - {None}):
        obj = world.get('material_objects', {}).get(ref)
        if not obj or obj.get('location') != loc:
            continue
        # Qualify only the immediately attempted settlement, not an actor
        # prediction or a disclosure of the authored future policy history.
        charter = _loan_charter(world,obj,now+1)
        if charter is None and not _has_loan_succession(world,obj):
            continue
        pending, active, _ = _loan_state(world,obj)
        origin = obj['material_source_location']
        if (charter is not None and active is None and loc == origin and aid in charter['lenders']
                and (pending is None or now+1 > pending['deadline']
                     or (_has_loan_succession(world,obj) and pending['charter_basis']!=charter))):
            for other in sorted(present - {None,aid}):
                offer('OFFER_ARTIFACT_LOAN',obj,other,'PRESENT_OBJECT_AUTHORIZED_OFFER_NOT_ASSENT')
        if pending and not active and pending['borrower'] == aid and loc == origin:
            if pending['charter_basis'] != charter or now+1 > pending['deadline']:
                continue
            cue = _source_event(world,obj,pending)
            current = any(c.get('id') == cue and c.get('kind') == 'performed_offer_artifact_loan'
                       and c.get('source_actor') == pending['lender'] and c.get('material_object_ref') == ref
                       and c.get('clock') == pending['clock'] and c.get('location') == origin
                       for c in access.cues)
            if current or _received_path(actor,cue):
                offer('ACCEPT_ARTIFACT_LOAN',obj,pending['lender'],'OWN_RECEIVED_LIVE_OFFER_NOT_ASSENT',cue)
        return_only=artifact_return_only(world,obj,active,now+1)
        if active and active['borrower'] == aid and (active['charter_basis'] == charter or return_only):
            cue = _source_event(world,obj,active)
            if not _received_path(actor,cue,'ACCEPT_ARTIFACT_LOAN'):
                continue
            if familiar is None:
                familiar = {p['site'] for p in familiar_destination_rows(SimpleNamespace(
                    actor=aid, evidence_paths=actor.get('evidence_paths', []),
                    lived_genesis_episodes=actor.get('lived_genesis_episodes', [])), access)}
            for dest in sorted((set(active['charter_basis']['destinations']) & (familiar|{origin}))-{loc}):
                if (not return_only and now+1 <= active['deadline']) or dest == origin:
                    offer('CARRY_ARTIFACT',obj,dest,'OWN_ENACTED_CUSTODY_FAMILIAR_DESTINATION',cue)
            if loc == origin:
                offer('RETURN_ARTIFACT_LOAN',obj,active['lender'],'OWN_ENACTED_CUSTODY_AT_DEPOSIT_SITE',cue)
    return rows


def loan_alternatives(constitution, access, operation):
    """Translate only issued actor-local practical bindings, never an audit."""
    if operation not in ARTIFACT_LOAN_ACTIONS or constitution.actor != access.actor:
        return []
    rows=[]
    for c in access.cues:
        if (c.get('kind') != 'actor_artifact_custody_opportunity' or c.get('operation') != operation
                or c.get('clock') != access.world_clock or c.get('location') != access.location):
            continue
        rows.append({'option_id':stable_id('artifact_practical_option',{
            'actor':constitution.actor,'opportunity':c['id']}),
            'actor':constitution.actor,'as_of_clock':constitution.clock,'operation':operation,
            'project_id':None,'grounds_status':'ACTOR_ACCESSIBLE_ARTIFACT_CUSTODY_COURSE',
            'world_request':{'operation':operation,'addressed_party_ref':c['practical_target_ref'],
                             'material_object_ref':c['material_object_ref']},
            'binding_status':c['binding_status'],'qualified_artifact_opportunity_ref':c['id'],
            'qualified_own_source_cue_ref':c['qualified_own_source_cue_ref'],
            'anticipated_difference':None,'beneficiary_as_apprehended':None,
            'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE})
    return rows
