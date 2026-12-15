"""Independent objective world with material effects and separately authored coactivity.
World consequences can be unilateral, imposed, cooperative, or refused.
"""
from .types import Attempt, Resolution, copy, stable_id, digest, GRADE
from .organism import eligible
from .material_succession import OPERATIONS as TITLE_OPERATIONS,settle_title_action
from .ordinary_mobility import route_available, record_crossing, settle_dependent_mobility, departure_release, route_fare_plan
from .household_reproduction import OPERATIONS as HOUSEHOLD_OPERATIONS, settle_household_action
from .earned_household_cash import OPERATIONS as EARNED_CASH_OPERATIONS
from .standing_earned import OPERATIONS as EARNED_STANDING_OPERATIONS
from .residential_tenure import OPERATIONS as RESIDENCE_OPERATIONS, settle_residential_action, residence_entry_allowed
from .dependent_care import OPERATIONS as DEPENDENT_CARE_OPERATIONS, settle_care_arrangement
from .institutional_reproduction import (
    contribute_to_hall_petition, settle_actual_care, recognize_actual_practice_opening,
    finite_hall_procedure, finite_hall_state, settle_finite_hall_window)
from .material_conjunction import evaluate_material_conjunction, commons_reserve_model
from .practical_inquiry import notices_present
from .material_objects import (
    produce_artifact, repair_artifact, material_objects_present, apparent_material_condition,
    ARTIFACT_LOAN_ACTIONS, settle_artifact_custody, ordinary_surface,
    ordinary_surface_tags, ordinary_surface_text, ordinary_actor_visual_access,
    ORDINARY_OBJECT_ACTIONS, settle_ordinary_object, ordinary_object_state, ordinary_glance_features,
    ordinary_arrangement, ordinary_arrangement_tags, ordinary_arrangement_text)
from .mediated_efficacy import objective_arrangement
from .expectation_afterlife import realized_vocal_cadence, CADENCES
from .material_provisioning import (perform_one_actual_feeding, visitor_held_food_available, commons_draw_available,
                                   settle_selected_self_meal, plan_detailed_food_production, commit_food_production,
                                   material_conversion_contract)
from .food_access_struggle import (
    contribute_food_petition,can_draw_shared_food)
from .food_power_reproduction import (
    INSTALL,MAINTAIN,SANCTION,COMMONS,install_gate,
    maintain_gate,sanction_gate,contribute_food_commons,
    OFFER,ACCEPT,offer_control_transfer,accept_control_transfer)
from .labor_dependency import (
    ACCEPT as WORK_ACCEPT,SUSPEND as WORK_SUSPEND,RESIGN as WORK_RESIGN,
    CONTRIBUTE as WORK_POOL,DRAW as WORK_DRAW,
    accept_work_terms,suspend_worker,withdraw_labor,
    fund_worker_relief,draw_worker_relief,work_permission,
    retain_wage_arrears,settle_arrears_from_sale,inspect_own_wage_statement,ARREARS_POLICY)
from dataclasses import asdict
import hmac, hashlib, os, json, math
from decimal import Decimal

COOPERATIVE={'SIGNAL':{'CARE','JOIN','FEED','SPEAK'},'SING':{'JOIN','SING','MAKE_SPACE'},'PRACTICE':{'CARE','JOIN','MAKE_SPACE'},
             'MAKE_SPACE':{'JOIN','SING'},'SHARE':{'JOIN','CARE'}}


def add_cue(world,kind,tags,location='all',modality='visual',description='',source_actor=None,
            private_to=None,threshold=.05,clock_offset=0,lasting_ticks=0):
    # Objective sensory records become actor-accessible, possibly influencing
    # future recruitment. Reject malformed observations before any world write:
    # list('care') is not the single cue 'care', and an untyped 'present'
    # modality must not bypass an organism's sensory threshold.
    if not isinstance(kind,str) or not kind:
        raise ValueError('INVALID_CUE_KIND')
    if (not isinstance(tags,list) or any(not isinstance(t,str) or not t for t in tags)):
        raise ValueError('INVALID_CUE_TAGS')
    if modality not in ('visual','auditory','tactile','olfactory'):
        raise ValueError('INVALID_CUE_MODALITY')
    if (isinstance(threshold,bool) or not isinstance(threshold,(int,float)) or
            not math.isfinite(threshold) or not 0<=threshold<=1):
        raise ValueError('INVALID_CUE_THRESHOLD')
    if (type(lasting_ticks) is not int or lasting_ticks<0 or
            type(clock_offset) is not int or clock_offset<0):
        raise ValueError('INVALID_CUE_TIME')
    if not isinstance(location,str) or not location:
        raise ValueError('INVALID_CUE_LOCATION')
    if private_to is not None and (not isinstance(private_to,str) or not private_to):
        raise ValueError('INVALID_CUE_PRIVATE_ACTOR')
    moment=world['clock']+clock_offset
    cue={'clock':moment,'last_access_clock':moment+lasting_ticks,'id':stable_id('cue',{'n':world['clock'],'tags':tags,'s':source_actor,'d':description,'index':len(world['cues'])}),
         'kind':kind,'tags':list(tags),'location':location,'modality':modality,
         'description':description or kind,'source_actor':source_actor,
         'private_to':private_to,'threshold':threshold}
    world['cues'].append(cue)
    return cue



# Independent site conditions, conserved by ordinary passage. These are
# objective material premises, not observer attention or a human calendar.
def visible_notice_alternatives(world,actor,access):
    """An actual public sign can be inspected before a named inquiry exists.

    Only presence and particular identity are exposed; private statements,
    public words, comprehension and institutional success are not inferred.
    """
    a=actor['id'];loc=access.location;now=world['clock']
    if (access.actor!=a or access.world_clock!=now or not eligible(actor['body'],'INSPECT')[0]
            or not ordinary_actor_visual_access(world,actor,loc)):return []
    posted=notices_present(world,loc,now);out=[];seen=set()
    for c in access.cues:
        ref=c.get('public_notice_ref')
        if (c.get('kind')!='public_notice_visible' or type(ref) is not str or ref in seen
                or c.get('id')!='public_notice_visible:'+ref+':'+str(now) or c.get('location')!=loc
                or c.get('clock')!=now or c.get('modality')!='visual' or c.get('public_content_not_yet_experienced') is not True
                or len([n for n in posted if n['id']==ref])!=1):continue
        seen.add(ref)
        out.append({'option_id':stable_id('visible_notice_inspection',{'actor':a,'clock':now,'cue':c['id']}),
            'actor':a,'as_of_clock':now,'operation':'INSPECT','project_id':None,
            'grounds_status':'ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE','binding_status':'EXACT_PRESENT_NOTICE_NOT_CONTENT_OR_SUCCESS',
            'notice_presence_ref':c['id'],'world_request':{'operation':'INSPECT','addressed_party_ref':None,'material_object_ref':ref},
            'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
            'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE})
    return out[:24]


def general_visible_notice_alternatives(world,actor,access):
    """Existing general notice course, excluding separately owned desks."""
    specialized={n['id'] for n in world.get('public_notices',[]) if isinstance(n,dict)
        and ('public_dependent_care' in n.get('public_terms',[]) or any(site.get('prospective_course_statement_notice_ref')==n.get('id') for site in world['sites'].values()))}
    return [q for q in visible_notice_alternatives(world,actor,access)
            if q['world_request']['material_object_ref'] not in specialized]


def is_posted_notice_ref(world,ref):
    return isinstance(ref,str) and any(n.get('id')==ref for n in world.get('public_notices',[]) if isinstance(n,dict))


def _site_environment_contract(world,location):
    spec=world.get('sites',{}).get(location,{}).get('ordinary_environment')
    if spec is None:return None
    if (type(spec) is not dict or set(spec)!={'source_ref','origin_clock','phases'}
            or type(spec['source_ref']) is not str or not spec['source_ref']
            or type(spec['origin_clock']) is not int or spec['origin_clock']<0
            or type(spec['phases']) is not list or not 2<=len(spec['phases'])<=32):
        raise ValueError('INVALID_ORDINARY_ENVIRONMENT_CONTRACT')
    for phase in spec['phases']:
        if (type(phase) is not dict or set(phase)-{'ambient_features'}!={'ticks','light','sound_path'}
                or type(phase['ticks']) is not int or not 1<=phase['ticks']<=3650
                or phase['light'] not in ('lit','dark','unknown')
                or phase['sound_path'] not in ('audible','blocked','unknown')):
            raise ValueError('INVALID_ORDINARY_ENVIRONMENT_PHASE')
        from .ambient_sensory import validate_features
        validate_features(phase.get('ambient_features',[]))
    if len({digest({'light':x['light'],'sound_path':x['sound_path'],
                    'ambient_features':sorted(x.get('ambient_features',[]),key=lambda r:r['id'])}) for x in spec['phases']})<2:
        raise ValueError('ORDINARY_ENVIRONMENT_NO_VARIATION')
    return spec


def site_environment_at(world,location,clock=None):
    """Read current world-owned physical conditions; never advance time."""
    spec=_site_environment_contract(world,location)
    if spec is None:return None
    clock=world['clock'] if clock is None else clock
    if type(clock) is not int or clock<0:raise ValueError('INVALID_ORDINARY_ENVIRONMENT_CLOCK')
    origin=spec['origin_clock']
    if clock<origin:return None
    cycle=sum(x['ticks'] for x in spec['phases']);offset=(clock-origin)%cycle
    for i,phase in enumerate(spec['phases']):
        if offset<phase['ticks']:
            return {'source_ref':spec['source_ref'],'source_digest':digest(spec),'phase_index':i,
                    'light':phase['light'],'sound_path':phase['sound_path'],
                    **({'ambient_features':copy(phase['ambient_features'])} if 'ambient_features' in phase else {}),
                    'next_boundary':clock+phase['ticks']-offset}
        offset-=phase['ticks']
    raise ValueError('INVALID_ORDINARY_ENVIRONMENT_PHASE')


def effective_site_sensory_conditions(world,location,row):
    """Environmental obstruction can withhold, never manufacture access.

    An open/lighted place is not proof of any particular observer's ability,
    direction, recognition, semantic understanding or current attention.
    """
    out=copy(row);current=site_environment_at(world,location)
    if current is None:return out
    for key,open_value in (('light','lit'),('sound_path','audible')):
        if current[key]!=open_value:out[key]=current[key]
    return out


def site_environment_interval(world,start,end):
    """Exact phase durations in [start,end), without invented daily events.

    Whole-cycle arithmetic is bounded by authored phase count, not duration.
    A prior period records physical time, never who noticed a transition.
    """
    if type(start) is not int or type(end) is not int or not 0<=start<end:
        raise ValueError('INVALID_ORDINARY_ENVIRONMENT_INTERVAL')
    rows=[]
    for site in sorted(world.get('sites',{})):
        spec=_site_environment_contract(world,site)
        if spec is None or end<=spec['origin_clock']:continue
        origin=spec['origin_clock'];phases=spec['phases'];cycle=sum(x['ticks'] for x in phases)
        def cumulative(clock):
            length=max(0,clock-origin);full,extra=divmod(length,cycle);counts=[]
            for phase in phases:
                ticks=phase['ticks'];counts.append(full*ticks+min(extra,ticks));extra=max(0,extra-ticks)
            return counts
        before,after=cumulative(start),cumulative(end)
        record={'site':site,'source_ref':spec['source_ref'],'source_digest':digest(spec),
            'start_clock':start,'end_clock':end,'unmodeled_ticks':max(0,min(end,origin)-start),
            'phase_durations':[{'phase_index':i,'ticks':after[i]-before[i],
                'light':phase['light'],'sound_path':phase['sound_path'],
                **({'ambient_features':copy(phase['ambient_features'])} if 'ambient_features' in phase else {})} for i,phase in enumerate(phases)],
            'no_individual_experience_or_microevents':True,'grade':GRADE}
        record['id']=stable_id('ordinary_environment_interval',record);rows.append(record)
    return rows


def present_environment_boundary(world,horizon):
    """A visible-world transition can end a present encounter interval.

    Absent life does not become a sequence of forced actor callbacks at every
    periodic boundary: aggregate durations conserve the physical process.
    No extra scheduler and no inferred human conduct.
    """
    now=world['clock'];locations={u.get('location') for u in world.get('neighbor_users',{}).values()
        if u.get('present') is True};rows=[]
    for site in sorted(x for x in locations if type(x) is str):
        spec=_site_environment_contract(world,site)
        if spec is None:continue
        current=site_environment_at(world,site)
        at=spec['origin_clock'] if current is None else current['next_boundary']
        if now<at<=now+horizon:rows.append({'at':at,'kind':'ORDINARY_ENVIRONMENT_TRANSITION',
            'actor':None,'source_ref':spec['source_ref'],'site':site,
            'no_inferred_observer_experience':True,'grade':GRADE})
    return min(rows,key=lambda r:(r['at'],r['site'],r['source_ref']),default=None)


# Source adaptation: NEIGHBOR R6 neighbor_runtime.sensory_evidence,
# exact donor 3dd615548bdce06de0ec1f173a3c5089e1345da7,
# blob 30192d5c927e52c3a8256f5a5ab8ebd0a17e0080 (P6/MIII-derived).
# Unlike visitor ingress, this reader concerns two constituted actors.
# Directional paths are explicitly fictional WORLD conditions, not inferred
# by a semantic proposal, a viewer's private gaze, or actor co-presence.

def register_recursive_encounter_paths(world, actors, spec):
    """Install finite, directed material paths in the existing world owner."""
    if (type(spec) is not dict or set(spec)!={'grade','source_ref','paths'}
            or spec['grade']!='SOURCEFREE_TEST_ONLY'
            or type(spec['source_ref']) is not str or not spec['source_ref']
            or type(spec['paths']) is not list or not 1<=len(spec['paths'])<=256):
        raise ValueError('ENCOUNTER_PATH_SOURCE_UNQUALIFIED')
    fields={'observer','source_actor','location','from_clock','through_clock',
            'hearing','sound_path','visual','light','sightline','facing'}
    history=world.get('recursive_encounter_paths',[])
    if type(history) is not list:
        raise ValueError('ENCOUNTER_PATH_HISTORY_INVALID')
    prepared=[]
    participants=set(actors)|set(world.get('neighbor_users',{}))
    for row in spec['paths']:
        if type(row) is not dict or set(row)!=fields:
            raise ValueError('ENCOUNTER_PATH_INVALID_FIELDS')
        observer=row['observer']; source=row['source_actor']
        start=row['from_clock']; end=row['through_clock']
        if (type(observer) is not str or type(source) is not str
                or observer==source or observer not in participants or source not in participants
                or (observer not in actors and source not in actors)
                or type(row['location']) is not str
                or row['location'] not in world['sites']
                or type(start) is not int or type(end) is not int
                or start<world['clock'] or not start<=end<=start+3650
                or type(row['hearing']) is not bool or type(row['visual']) is not bool
                or row['sound_path'] not in ('audible','blocked','unknown')
                or row['light'] not in ('lit','dark','unknown')
                or row['sightline'] not in ('unobstructed','partial','blocked','unknown')
                or row['facing'] not in ('source','away','unknown')):
            raise ValueError('ENCOUNTER_PATH_INVALID_CONDITION')
        for prior in history+prepared:
            if (all(prior.get(k)==row[k] for k in (
                    'observer','source_actor','location'))
                    and max(prior['from_clock'],start)<=min(prior['through_clock'],end)):
                raise ValueError('ENCOUNTER_PATH_OVERLAPPING_SOURCE')
        sealed=copy(row)
        sealed.update({'source_ref':spec['source_ref'],'grade':spec['grade'],
                       'id':stable_id('recursive_sensory_path',{
                           'world':world['id'],'source_ref':spec['source_ref'],'path':row})})
        prepared.append(sealed)
    world.setdefault('recursive_encounter_paths',[]).extend(prepared)
    return {'path_refs':[row['id'] for row in prepared],
            'source_ref':spec['source_ref'],
            'not_actor_exposure_or_attention':True,'grade':spec['grade']}


SHARED_ENCOUNTER_POLICY='SOURCEFREE_FINITE_SHARED_ROOM_FIELD_R1'


def _shared_encounter_field_receipt(world,spec):
    """An independently declared coarse material room, not actor attention.

    The open-roster field is restricted to currently co-present constituted
    actors. It supplies a physical possibility only; bodily thresholds,
    explicit directional obstructions, ambient conditions and actual sensory
    reception still apply. A site without this source remains unqualified.
    """
    fields={'policy','source_ref','site','at_world_clock','from_clock','through_clock',
            'hearing','visual','sound_path','light','sightline'}
    if type(spec) is not dict or set(spec)!=fields or spec['policy']!=SHARED_ENCOUNTER_POLICY:
        raise ValueError('SHARED_ENCOUNTER_FIELD_INVALID_SPEC')
    at,start,end=spec['at_world_clock'],spec['from_clock'],spec['through_clock']
    if (type(spec['source_ref']) is not str or not spec['source_ref'].strip()
            or type(spec['site']) is not str or spec['site'] not in world['sites']
            or any(type(x) is not int for x in (at,start,end))
            or not 0<=at<=world['clock'] or not at<=start<=end<=start+3650
            or type(spec['hearing']) is not bool or type(spec['visual']) is not bool
            or spec['sound_path'] not in ('audible','blocked','unknown')
            or spec['light'] not in ('lit','dark','unknown')
            or spec['sightline'] not in ('unobstructed','partial','blocked','unknown')):
        raise ValueError('SHARED_ENCOUNTER_FIELD_INVALID_TERMS')
    basis={'spec':copy(spec),'spec_digest':digest(spec),
        'not_actor_gaze_attention_receipt_or_comprehension':True,'grade':GRADE}
    return {**basis,'id':stable_id('shared_actor_encounter_field',{'world':world['id'],**basis})}


def shared_encounter_fields(world):
    rows=world.get('shared_actor_encounter_fields',[])
    if type(rows) is not list:raise ValueError('SHARED_ENCOUNTER_FIELD_INVALID_HISTORY')
    sources=set();sites={};prior=-1
    for row in rows:
        if type(row) is not dict or row!=_shared_encounter_field_receipt(world,row.get('spec')):
            raise ValueError('SHARED_ENCOUNTER_FIELD_SOURCE_DIVERGENCE')
        q=row['spec'];site=q['site']
        if q['source_ref'] in sources or q['at_world_clock']<prior:
            raise ValueError('SHARED_ENCOUNTER_FIELD_AMBIGUOUS_SOURCE')
        if any(max(q['from_clock'],p['from_clock'])<=min(q['through_clock'],p['through_clock'])
               for p in sites.get(site,[])):
            raise ValueError('SHARED_ENCOUNTER_FIELD_OVERLAP')
        sites.setdefault(site,[]).append(q);sources.add(q['source_ref']);prior=q['at_world_clock']
    return rows


def post_sourcefree_shared_encounter_field(world,spec):
    """Append a new finite shared-room source without rewriting prior access."""
    rows=shared_encounter_fields(world);r=_shared_encounter_field_receipt(world,spec)
    same=[q for q in rows if q['spec']['source_ref']==spec['source_ref']]
    if same:
        if same!=[r]:raise ValueError('SHARED_ENCOUNTER_FIELD_CONFLICTING_REPLAY')
        return {'status':'ALREADY_POSTED','source':copy(r)}
    if spec['at_world_clock']!=world['clock']:raise ValueError('SHARED_ENCOUNTER_FIELD_NOT_CURRENT_CUT')
    staged={**world,'shared_actor_encounter_fields':[*rows,r]};shared_encounter_fields(staged)
    world['shared_actor_encounter_fields']=staged['shared_actor_encounter_fields']
    return {'status':'POSTED_SOURCEFREE','source':copy(r)}


def shared_actor_encounter_channels(world,observer,source,location):
    """Explicit common-room conditions only, not a claim of mutual regard."""
    positions=world.get('positions',{})
    if observer==source or observer not in positions or source not in positions or positions[observer]!=location or positions[source]!=location:
        return None
    now=world['clock']
    rows=[r for r in shared_encounter_fields(world) if r['spec']['site']==location
          and r['spec']['from_clock']<=now<=r['spec']['through_clock']]
    if not rows:return None
    r,=rows;p=effective_site_sensory_conditions(world,location,r['spec'])
    return {'path_ref':stable_id('shared_actor_encounter_path',{'field':r['id'],'observer':observer,'source':source}),
            'audible':p['hearing'] is True and p['sound_path']=='audible',
            'visible':p['visual'] is True and p['light']=='lit' and p['sightline']=='unobstructed'}


def recursive_encounter_channels(world, observer, source, location):
    """Pure directional channel read; None preserves the inherited coarse gate.

    A missing active path is UNKNOWN at the original approximation grade,
    not proof of sound or visibility. An explicit blocked/unknown channel
    does not qualify access. The read is anchored in current world time.
    """
    if source==observer or source is None:
        return None
    directed=[p for p in world.get('recursive_encounter_paths',[])
              if p.get('observer')==observer and p.get('source_actor')==source
              and p.get('location')==location]
    matches=[p for p in directed if p['from_clock']<=world['clock']<=p['through_clock']]
    if not matches:
        # An explicit directed path's gap is not reopened by a shared field.
        # No shared source means the incumbent missing-path behavior.
        return None if directed else shared_actor_encounter_channels(world,observer,source,location)
    if len(matches)!=1 or matches[0].get('grade')!='SOURCEFREE_TEST_ONLY':
        raise ValueError('ENCOUNTER_PATH_AMBIGUOUS_OR_UNQUALIFIED')
    p=effective_site_sensory_conditions(world,location,matches[0])
    return {'path_ref':p['id'],
            'audible':p['hearing'] is True and p['sound_path']=='audible',
            'visible':p['visual'] is True and p['light']=='lit'
                and p['sightline']=='unobstructed' and p['facing']=='source'}


def participant_encounter_channels(world, observer, source, location, *, audible, visible):
    """Narrow existing local eligibility by a finite directed human/actor path.

    No registered path preserves the inherited geometry. Once a pair/site has
    an explicit path, gaps and expiry do not silently reopen it. Actor-actor
    readers keep their existing contract. No attention or knowledge inferred.
    """
    rows=[p for p in world.get('recursive_encounter_paths',[]) if
          p.get('observer')==observer and p.get('source_actor')==source and p.get('location')==location]
    if not rows:return bool(audible),bool(visible)
    fields=('observer','source_actor','location','from_clock','through_clock','hearing',
            'sound_path','visual','light','sightline','facing')
    for row in rows:
        raw={k:row[k] for k in fields}
        if row.get('grade')!='SOURCEFREE_TEST_ONLY' or row.get('id')!=stable_id('recursive_sensory_path',{
                'world':world['id'],'source_ref':row.get('source_ref'),'path':raw}):
            raise ValueError('ENCOUNTER_PATH_SOURCE_SEVERED')
    path=recursive_encounter_channels(world,observer,source,location)
    if path is None:return False,False
    return bool(audible and path['audible']),bool(visible and path['visible'])


def next_participant_path_boundary(world,horizon):
    """Temporal opportunity boundaries, not synthesized encounters."""
    clock=world['clock']; humans=world.get('neighbor_users',{}); out=[]
    for p in world.get('recursive_encounter_paths',[]):
        if p.get('observer') not in humans and p.get('source_actor') not in humans:continue
        for at in (p['from_clock'],p['through_clock']+1):
            if clock<at<=clock+horizon:out.append({'at':at,'kind':'PARTICIPANT_SENSORY_PATH_TRANSITION',
                'actor':None,'source_ref':p['id'],'not_actor_attention_or_experience':True,'grade':GRADE})
    for r in shared_encounter_fields(world):
        p=r['spec']
        for at in (p['from_clock'],p['through_clock']+1):
            if clock<at<=clock+horizon:out.append({'at':at,'kind':'PARTICIPANT_SENSORY_PATH_TRANSITION',
                'actor':None,'source_ref':r['id'],'not_actor_attention_or_experience':True,'grade':GRADE})
    return min(out,key=lambda r:(r['at'],r['source_ref']),default=None)


def attach_actual_utterance(world,attempt,summary,text,*,material_reference_realized=None):
    """Attach exact lexical content to the existing uncommitted SPEAK sign.

    Runtime is the sole caller in the same world transaction, before personal
    receipts. No second writer, new action, new voice claim or semantic truth.
    A malformed renderer reply aborts the entire transaction.
    """
    if type(text) is not str or not text.strip() or len(text)>500:
        raise ValueError('LEXICAL_REALIZATION_INVALID_SPEECH')
    cue=world['cues'][-1];public=world['public_history'][-1]
    if (attempt.action!='SPEAK'
            or attempt.intention!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or type(attempt.practical_selection.get('prospective_speech_intent')) is not str
            or summary.get('action')!='SPEAK' or summary.get('actor')!=attempt.actor
            or summary.get('status')!='PERFORMED'
            or summary.get('clock')!=world['clock']
            or any(public.get(k)!=summary.get(k) for k in ('actor','action','status','clock'))
            or cue.get('kind')!='performed_speak' or cue.get('modality')!='auditory'
            or cue.get('source_actor')!=attempt.actor or cue.get('private_to') is not None
            or cue.get('clock')!=world['clock']
            or cue.get('location')!=world['positions'].get(attempt.actor)
            or 'spoken_text' in cue):
        raise ValueError('LEXICAL_REALIZATION_NOT_ACTUAL_SPEAK')
    binding={'utterance_cue_ref':cue['id'],'utterance_text_hash':digest(text),
             'utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'}
    address=attempt.practical_selection.get('selected_speech_address')
    material_basis=address.get('material_reference_basis') if address is not None else None
    if material_reference_realized is not None and (material_basis is None or type(material_reference_realized) is not bool):
        raise ValueError('LEXICAL_MATERIAL_REFERENCE_REALIZATION_INVALID')
    if material_basis is not None:
        if (cue.get('material_object_ref')!=attempt.object_ref
                or cue.get('actual_spoken_object_demonstration') is not True):
            raise ValueError('LEXICAL_MATERIAL_REFERENCE_NOT_BOUND')
        # Authored expressive component, not semantic truth or listener comprehension.
        binding['material_reference_realization']=('AUTHORED_SELECTED_OBJECT_REFERENCE'
            if material_reference_realized is True else 'NOT_REALIZED_OR_UNESTABLISHED')
        if material_reference_realized is not True:
            cue.pop('material_object_ref',None)
            cue.pop('actual_spoken_object_demonstration',None)
            cue['tags']=[t for t in cue['tags'] if t not in ('public_object_reference','object_present')]
    if address is not None:
        if (address.get('recipient')!=attempt.target or summary.get('target')!=attempt.target
                or public.get('target')!=attempt.target):
            raise ValueError('LEXICAL_ADDRESS_TARGET_MISMATCH')
        binding['voluntary_address_ref']=stable_id('voluntary_lexical_address',{
            'cue':cue['id'],'actor':attempt.actor,'recipient':attempt.target})
        cue['voluntary_addressed_party_ref']=attempt.target
    cue.update(binding,spoken_text=text,utterance_claim_truth='NOT_ESTABLISHED')
    # The earlier object-demonstration branch did not encode words; this
    # opt-in lexical realization supersedes only those absence flags.
    cue.pop('spoke_about_material_object_without_encoded_word',None)
    cue.pop('unobserved_semantic_content',None)
    summary.update(binding)
    public.update(binding)


def project_recursive_actor_sign(world, actor, cue, location):
    """Adapt NEIGHBOR's auditory/visual distinction to CO's existing cue read.

    Never mutate the world cue. An anonymous auditory sign retains its exact
    objective cue ID for audit but omits source identity, target, outcome and
    referent. This is not proof of actor attention or speaker recognition.
    """
    source=cue.get('source_actor')
    environment=site_environment_at(world,location)
    if environment is not None and ((cue.get('modality')=='visual' and environment['light']!='lit')
            or (cue.get('modality')=='auditory' and environment['sound_path']!='audible')):
        return None
    if cue.get('kind')=='own_contribution_payment':
        # A newly bound receipt cannot be made a legacy sign by deleting
        # its fields. Locate its actual event and native material source.
        events=[e for e in world.get('public_history',[]) if e.get('own_contribution_payment_cue_ref')==cue.get('id')]
        if len(events)>1:return None
        index=events[0].get('material_claim_ref') if events else None
        claims=world.get('material_claims',[])
        bound=(type(index) is int and 1<=index<=len(claims)
               and 'actual_acquired_contribution_basis' in claims[index-1])
        if bound or 'acquired_contribution_basis_ref' in cue or 'historically_bound_contribution_payment' in cue.get('tags',[]):
            from .labor_dependency import historical_remunerated_contribution
            b=historical_remunerated_contribution(world,actor['id'],index,actor)
            if not b or b['payment_sign_ref']!=cue.get('id'):return None
    if cue.get('kind') in ('own_detailed_wage_payment','addressed_earned_household_terms','own_earned_payments_review','own_earned_household_settlement_review'):
        from .earned_household_cash import qualified_sign
        if not qualified_sign(world,actor,cue,location):return None
    if cue.get('kind')=='ordinary_material_sound':
        # Raw objective source only. Existing ambient access projects the
        # physical sound once, without participant/object/policy identities.
        return None
    if 'material_sound_cue_ref' in cue:
        from .ambient_sensory import qualified_material_sound_orientation_sign
        if not qualified_material_sound_orientation_sign(world,actor,cue,location):return None
    if 'ordinary_surface_object_ref' in cue or 'ordinary_surface_features' in cue:
        from .ambient_sensory import qualified_surface_orientation_sign
        if not qualified_surface_orientation_sign(world,actor,cue,location):return None
    if cue.get('kind')=='care_bodily_contact':
        from .bodily_care_contact import project_direct_contact
        return project_direct_contact(world,actor,cue,location)
    if 'stock_input_inspection' in cue:
        from .material_provisioning import qualified_stock_input_sign
        if not qualified_stock_input_sign(world,actor,cue,location):return None
    if 'own_course_statement' in cue:
        from .prospective_course_statement import qualified_course_sign
        if not qualified_course_sign(world,actor,cue,location):return None
    if 'own_care_time_statement' in cue:
        from .dependent_care import qualified_care_time_sign
        if not qualified_care_time_sign(world,actor,cue,location):return None
    if 'own_care_compensation_statement' in cue:
        from .care_compensation import qualified_statement_sign
        if not qualified_statement_sign(world,actor,cue,location):return None
    if cue.get('kind')=='dependent_care_offer':
        from .dependent_care import qualified_offer_sign
        if not qualified_offer_sign(world,actor,cue,location):return None
    if cue.get('kind')=='addressed_ordinary_occasion_offer':
        from .ordinary_occasions import history as occasion_history,occasion_terms
        ps,offers,accepted,closed,_=occasion_history(world)
        o=offers.get(cue.get('ordinary_occasion_offer_ref'))
        channels=recursive_encounter_channels(world,actor['id'],source,location)
        if (o is None or o['id'] in accepted or o['id'] in closed or actor['id']!=o['other']
            or cue.get('private_to')!=actor['id'] or o['actor']!=source or o['clock']!=cue['clock']
            or actor['body']['language']<.35 or cue.get('modality')!='auditory'
            or (channels is not None and not(channels['audible'] and channels['visible']))
            or world['positions'].get(source)!=location or o['site']!=location
            or cue.get('occasion_terms')!=occasion_terms(o)
            or cue.get('occasion_predecessor_ref')!=o.get('counteroffer_of')):return None
        matches=[e for e in world.get('public_history',[]) if e.get('ordinary_occasion_ref')==o['id'] and e.get('occasion_offer_cue_ref')==cue['id']]
        if len(matches)!=1:return None
    if cue.get('kind')=='addressed_ordinary_occasion_response':
        from .ordinary_occasions import history as occasion_history,ACCEPT,DECLINE
        _,offers,accepted,closed,_=occasion_history(world)
        ref=cue.get('ordinary_occasion_offer_ref');o=offers.get(ref)
        response=accepted.get(ref) if cue.get('occasion_response')==ACCEPT else closed.get(ref)
        channels=recursive_encounter_channels(world,actor['id'],source,location)
        if (o is None or response is None or response['operation'] not in (ACCEPT,DECLINE)
            or response['operation']!=cue.get('occasion_response') or response['id']!=cue.get('ordinary_occasion_response_ref')
            or actor['id']!=o['actor'] or cue.get('private_to')!=actor['id'] or o['other']!=source
            or response['clock']!=cue['clock'] or actor['body']['language']<.35 or cue.get('modality')!='auditory'
            or (channels is not None and not(channels['audible'] and channels['visible']))
            or world['positions'].get(source)!=location or o['site']!=location):return None
        matches=[e for e in world.get('public_history',[]) if e.get('ordinary_occasion_ref')==response['id'] and e.get('occasion_response_cue_ref')==cue['id']]
        if len(matches)!=1:return None
    if cue.get('kind')=='addressed_object_title_offer':
        # The actual terms sign is scoped to its particular intended recipient,
        # not an institutional audit or automatic acceptance/comprehension.
        from .material_succession import title_state
        obj=world.get('material_objects',{}).get(cue.get('material_object_ref'))
        if (type(obj) is not dict or obj.get('visible') is not True or cue.get('private_to')!=actor['id'] or cue.get('modality')!='visual'
                or actor['body']['language']<.35 or not ordinary_actor_visual_access(world,actor,location)):
            return None
        state=title_state(world,obj);offer=state['offer'] if state else None
        if (not offer or offer['id']!=cue.get('ordinary_title_act_ref') or offer['buyer']!=actor['id']
                or offer['actor']!=source or offer['clock']!=cue.get('clock') or offer['location']!=location
                or offer['price']!=cue.get('offered_price')):return None
        events=[e for e in world.get('public_history',[]) if e.get('ordinary_title_act_ref')==offer['id']
                and e.get('title_offer_terms_cue_ref')==cue['id']]
        if len(events)!=1:return None
    if cue.get('ordinary_object_act_ref') is not None:
        # These new physical signs have a source-bound visual opportunity,
        # even in legacy worlds without the separate recursive path matrix.
        # A concealed face or an actor in darkness cannot be supplied by prose.
        obj=world.get('material_objects',{}).get(cue.get('material_object_ref'))
        if (type(obj) is not dict or obj.get('visible') is not True or not ordinary_actor_visual_access(world,actor,location)
                or cue.get('modality')!='visual' or cue.get('location')!=location
                or cue.get('private_to') not in (None,actor['id'])):return None
        state=ordinary_object_state(world,obj)
        rows=[r for r in obj.get('ordinary_handling_history',[]) if r['id']==cue['ordinary_object_act_ref']]
        if (state is None or len(rows)!=1 or rows[0]['after']!=state or state['location']!=location
                or rows[0]['clock']!=cue.get('clock')):return None
        row=rows[0];features=ordinary_surface(world,obj)
        if (cue.get('material_surface_features')!=features
                or any(t not in cue.get('tags',[]) for t in ordinary_surface_tags(features))
                or (row['participant_kind']=='ACTOR' and (source!=row['participant']
                    or cue.get('kind')!='performed_'+row['operation'].lower()))
                or (row['participant_kind']=='HUMAN' and (source is not None
                    or cue.get('visitor_event_ref')!=row['human_event_ref']))):return None
    if cue.get('utterance_grade')=='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE':
        # Typed lexical realization uses the existing directional access
        # owner. A sound without a qualified language/path is not words;
        # audible words do not automatically identify a hidden speaker.
        channels=recursive_encounter_channels(world,actor['id'],source,location)
        own=source==actor['id']
        if not own and channels is not None and not channels['audible']:return None
        text=cue.get('spoken_text')
        qualified=(type(text) is str and bool(text.strip()) and len(text)<=500
            and cue.get('utterance_cue_ref')==cue.get('id')
            and cue.get('utterance_text_hash')==digest(text))
        language=actor.get('body',{}).get('language',0)
        lexical=(qualified and (own or (channels is not None and channels['audible']))
                 and type(language) in (int,float) and .35<=language<=1)
        visible=own or (channels is not None and channels['visible'])
        result={k:copy(cue[k]) for k in (
            'id','clock','last_access_clock','location','modality','threshold','private_to')
            if k in cue}
        result.update(kind='performed_speak' if visible else 'heard_voice',
            tags=['speech'] if lexical else ['voice','speech_sound'],
            description='Speech sounds nearby.',
            source_actor=source if visible else None,
            lexical_comprehension=('SOURCEFREE_CAPACITY_ELIGIBLE' if lexical else 'NOT_ESTABLISHED'),
            speaker_identity_visually_eligible_not_recognition=bool(visible),
            not_actor_attention_or_understanding=True)
        if channels is not None:result['encounter_path_ref']=channels['path_ref']
        if cue.get('vocal_cadence') in CADENCES:
            result['vocal_cadence']=cue['vocal_cadence']
            result['description']=CADENCES[cue['vocal_cadence']]
            result['tags'].append('vocal_cadence:'+cue['vocal_cadence'].lower())
        if visible and cue.get('actual_spoken_object_demonstration') is True:
            # Preserve the inherited cultural-reference route for an actual
            # visible object, not anonymous acoustic access to its identity.
            for key in ('material_object_ref','actual_spoken_object_demonstration',
                        'spoke_about_material_object_without_encoded_word',
                        'unobserved_semantic_content'):
                if key in cue:result[key]=copy(cue[key])
            result['tags']+=['public_object_reference','object_present']
        if lexical and visible and cue.get('voluntary_address_ref'):
            target=cue.get('voluntary_addressed_party_ref')
            if (type(target) is str and cue['voluntary_address_ref']==stable_id(
                    'voluntary_lexical_address',{'cue':cue['id'],'actor':source,'recipient':target})):
                # Only the recipient's own qualified receipt establishes
                # directedness. An overhearer gets words, not another's identity.
                result['lexical_acquisition_route']=(
                    'OWN_ADDRESSED_SPEECH' if own else
                    'VOLUNTARILY_ADDRESSED_TO_SELF' if target==actor['id'] else
                    'AUDIBLE_NOT_ADDRESSED_TO_SELF')
                result['address_does_not_establish_trust_or_confidentiality']=True
        if lexical:
            # There now are words; do not falsely claim they were absent.
            result.pop('spoke_about_material_object_without_encoded_word',None)
            result.pop('unobserved_semantic_content',None)
            result['spoken_text']=text
            result['utterance_claim_truth']='NOT_ESTABLISHED'
            result['utterance_grade']=cue['utterance_grade']
            result['utterance_text_hash']=cue['utterance_text_hash']
        return result
    if cue.get('human_quiet_event_ref') is not None:
        # The MII source join uses the objective cue; ordinary observers receive
        # the resting body, not the other participant's authored-event link.
        cue=copy(cue)
        cue.pop('human_quiet_event_ref',None)
        cue.pop('quiet_company_not_shared_affect',None)
    if source==actor['id']:
        return copy(cue)
    channels=recursive_encounter_channels(world,actor['id'],source,location)
    if channels is None:return copy(cue)
    modality=cue.get('modality','visual')
    if modality=='visual' and not channels['visible']:return None
    if modality=='auditory' and not channels['audible']:return None
    # This source qualifies auditory/visual paths only; inherited tactile and
    # olfactory receipts continue under their own coarse access law.
    if modality not in ('visual','auditory'):return copy(cue)
    speech=cue.get('kind') in ('speech','performed_speak','visitor_speech')
    language=actor.get('body',{}).get('language',0)
    if type(language) not in (int,float) or not math.isfinite(language) or not 0<=language<=1:
        raise ValueError('ENCOUNTER_INVALID_LANGUAGE')
    if modality=='auditory' and (not channels['visible'] or (speech and language<.35)):
        # A child can have a real voice encounter without inheriting an adult
        # propositional description. Preserve source identity only when the
        # simultaneous visual channel is qualified, never by sound alone.
        result={k:copy(cue[k]) for k in (
            'id','clock','last_access_clock','location','modality','threshold')
            if k in cue}
        result.update({'kind':'heard_voice' if speech else 'heard_sound',
            'tags':['voice','speech_sound'] if speech else ['sound'],
            'description':'Speech sounds nearby.' if speech else 'A sound nearby.',
            'source_actor':source if channels['visible'] else None,
            'lexical_comprehension':'NOT_ESTABLISHED',
            'source_identity_visually_eligible_not_recognition':channels['visible'],
            'encounter_path_ref':channels['path_ref'],
            'not_actor_attention_or_understanding':True})
        if speech and cue.get('vocal_cadence') in CADENCES:
            result['vocal_cadence']=cue['vocal_cadence']
            result['description']=CADENCES[cue['vocal_cadence']]
        return result
    result=copy(cue)
    result['encounter_path_ref']=channels['path_ref']
    result['not_actor_attention_or_understanding']=True
    # A visible principal does not confer visibility of other participants.
    for field in ('actor_accessible_target_ref',
                  'actor_accessible_care_responder_ref',
                  'actor_accessible_speech_responder_ref'):
        other=result.get(field)
        other_path=recursive_encounter_channels(world,actor['id'],other,location)
        if other_path is not None and not other_path['visible']:
            result.pop(field,None)
    return result


def visible_vocal_visitors(world, actor, location):
    """Sourcefree bridge, not recognition or a synthetic actor position.
    Preserve the existing NEIGHBOR geometry owner and distinct roster.
    """
    source = world.get('neighbor_sensory_source', {})
    row = effective_site_sensory_conditions(world,location,source.get('actor_conditions', {}).get(actor['id'], {}))
    if (source.get('grade') != 'SOURCEFREE_TEST_ONLY'
            or actor['body']['sensor'] < .05
            or not (row.get('visual') is True and row.get('light') == 'lit'
                    and row.get('sightline') == 'unobstructed'
                    and row.get('facing') == 'entrance')):
        return []
    return sorted(ref for ref, person in world.get('neighbor_users', {}).items()
                  if type(ref) is str and ref not in world['positions']
                  and type(person) is dict and person.get('present') is True
                  and person.get('location') == location
                  and participant_encounter_channels(world,actor['id'],ref,location,
                      audible=True,visible=True)[1])


def qualified_human_vocal_receipt(world, actor, attempt, ledger_event):
    """Read the immediately preceding, actually committed human act.
    No caller-supplied future consent or other-actor Attempt is accepted.
    Adjacent turn coordination only, not simultaneous singing.
    """
    if attempt.action in ('ACCEPT_MEETING','COUNTER_MEETING','MEET_VISITOR'):
        from .continuity_clock import qualified_meeting_receipt
        return qualified_meeting_receipt(world,actor,attempt,ledger_event)
    human_operation = {'SING':'SING', 'SIGNAL':'OFFER_FEED', 'REFUSE':'OFFER_FEED',
                       'REST':'WAIT'}.get(attempt.action)
    if (human_operation is None or attempt.intention !=
            'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or attempt.target not in visible_vocal_visitors(
                world, actor, world['positions'].get(actor['id']))):
        return None
    loc = world['positions'][actor['id']]
    if type(ledger_event) is not dict:
        return None
    env = ledger_event.get('envelope', {})
    payload = env.get('payload', {})
    if (ledger_event.get('kind') != 'NEIGHBOR_USER_CONTRIBUTION'
            or env.get('world') != world['id']
            or ledger_event.get('clock') != world['clock']
            or payload.get('user') != attempt.target
            or payload.get('performed') is not True):
        return None
    matches = [e for e in world.get('neighbor_user_events', [])
               if e.get('event_ref') == payload.get('user_event_ref')]
    if len(matches) != 1:
        return None
    event = matches[0]
    if human_operation == 'OFFER_FEED':
        if (attempt.practical_selection.get('selected_human_food_offer_ref') != event.get('event_ref')
                or not visitor_held_food_available(world, attempt.target, loc)
                or evaluate_material_conjunction(world, attempt.target, loc, 'FEED',recipient_ref=attempt.actor)['decision']
                    in ('BLOCKED','UNRESOLVED')):
            return None
    if human_operation=='WAIT' and (attempt.practical_selection.get('selected_human_quiet_ref')
            != event.get('event_ref') or attempt.object_ref is not None):
        return None
    authored = {'user': attempt.target, 'operation': human_operation,
                'text': None, 'destination': None,
                'target_actor_ref': actor['id']}
    reply_basis=None
    if human_operation=='WAIT' and 'reply_to_cue_ref' in event:
        authored['reply_to_cue_ref']=event['reply_to_cue_ref']
        basis=qualified_addressed_utterance_basis(world,actor['id'],attempt.target,
            event['reply_to_cue_ref'],world['clock']-1,loc)
        witness=event.get('reply_to_actor_utterance')
        if (basis is None or type(witness) is not dict or
                type(witness.get('ledger_ref')) is not str or not witness['ledger_ref'] or
                witness!={**basis,'ledger_ref':witness['ledger_ref']} or
                payload.get('reply_to_actor_utterance')!=witness):return None
        reply_basis=copy(witness)
    if (event.get('user') != attempt.target or event.get('operation') != human_operation
            or event.get('status') != 'PERFORMED'
            or event.get('target_actor_ref') != actor['id']
            or event.get('destination') != loc or event.get('clock') != world['clock']
            or event.get('payload_hash') != digest(authored)
            or payload.get('payload_hash') != event['payload_hash']
            or event['event_ref'] != stable_id('neighbor_user', {
                'user': attempt.target, 'request_id': event.get('request_id'),
                'payload_hash': event['payload_hash']})):
        return None
    senses = world.get('neighbor_sensory_source', {}).get(
        'actor_conditions', {}).get(actor['id'], {})
    if human_operation == 'SING' and not participant_encounter_channels(world,actor['id'],attempt.target,loc,
            audible=senses.get('hearing') is True and senses.get('sound_path')=='audible',visible=True)[0]:
        return None
    sign_kind = {'SING':'visitor_vocal_practice','OFFER_FEED':'visitor_food_offer',
                 'WAIT':'visitor_quiet_offer'}[human_operation]
    address_key = {'SING':'visitor_vocal_addressed_to_recipient',
                   'OFFER_FEED':'visitor_food_addressed_to_recipient',
                   'WAIT':'visitor_quiet_addressed_to_recipient'}[human_operation]
    modality = 'auditory' if human_operation == 'SING' else 'visual'
    signs = [c for c in world['cues'] if c.get('kind') == sign_kind
             and c.get('visitor_ref') == attempt.target
             and c.get('visitor_event_ref') == event['event_ref']
             and c.get(address_key) is True
             and c.get('id') in payload.get('candidate_cue_refs', [])
             and c.get('private_to') == actor['id']
             and c.get('location') == loc and c.get('modality') == modality
             and c.get('clock') == world['clock']
             and c.get('last_access_clock', -1) >= world['clock']
             and actor['body']['sensor'] >= c.get('threshold', .05)]
    if len(signs) != 1 or (human_operation=='WAIT' and
            attempt.practical_selection.get('selected_human_quiet_cue_ref')!=signs[0]['id']):
        return None
    return {'visitor_ref': attempt.target, 'actor': actor['id'],
            'user_event_ref': event['event_ref'], 'ledger_ref': ledger_event['id'],
            'cue': copy(signs[0]), 'clock': world['clock'], 'operation': human_operation, 'grade': GRADE,
            **({'reply_to_actor_utterance':reply_basis} if reply_basis is not None else {})}


def qualified_addressed_utterance_basis(world, actor_id, user_id, cue_ref, clock, location):
    """Historical source of an actual addressed lexical act, not its interpreted intent.

    A caller separately qualifies current sensory availability and the committed
    actor transition at ingress. A later response uses this retained occurrence,
    not a fresh claim that the earlier sound remains audible.
    """
    if type(cue_ref) is not str or not cue_ref or type(clock) is not int:
        return None
    cues=[c for c in world.get('cues',[]) if c.get('id')==cue_ref]
    rows=[r for r in world.get('public_history',[]) if r.get('primary_occurrence_cue_ref')==cue_ref]
    if len(cues)!=1 or len(rows)!=1:return None
    c,r=cues[0],rows[0]
    address=stable_id('voluntary_lexical_address',{'cue':cue_ref,'actor':actor_id,'recipient':user_id})
    text=c.get('spoken_text')
    if (actor_id==user_id or c.get('kind')!='performed_speak' or c.get('source_actor')!=actor_id
            or c.get('clock')!=clock or c.get('location')!=location
            or type(c.get('last_access_clock')) is not int or c['last_access_clock']<clock
            or c.get('modality')!='auditory' or c.get('private_to') is not None
            or c.get('utterance_grade')!='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
            or c.get('utterance_cue_ref')!=cue_ref or c.get('voluntary_addressed_party_ref')!=user_id
            or c.get('voluntary_address_ref')!=address or type(text) is not str or not text.strip()
            or len(text)>500 or c.get('utterance_text_hash')!=digest(text)
            or any(r.get(k)!=v for k,v in {'actor':actor_id,'target':user_id,'action':'SPEAK',
                'status':'PERFORMED','clock':clock,'utterance_cue_ref':cue_ref,
                'utterance_text_hash':digest(text),'utterance_grade':c['utterance_grade'],
                'voluntary_address_ref':address}.items())):
        return None
    return {'cue_ref':cue_ref,'actor':actor_id,'recipient':user_id,'clock':clock,
            'location':location,'utterance_text_hash':digest(text),'voluntary_address_ref':address}


def select_committed_human_event(world, actor, attempt, history):
    """Return a unique already committed and presently qualified human source.

    A same-clock administrative/transport tail is not a new human act. Every
    candidate still passes the existing exact receipt checker (including
    target, payload hash, source identity, current geometry and access).
    Ambiguity fails closed. This does not extend adjacency across clock time.
    """
    matches=[]
    for event in reversed(history):
        if type(event) is not dict:continue
        clock=event.get('clock')
        if type(clock) is int and clock<world['clock']:break
        if clock!=world['clock'] or event.get('kind')!='NEIGHBOR_USER_CONTRIBUTION':continue
        if qualified_human_vocal_receipt(world,actor,attempt,event) is not None:
            matches.append(event)
            if len(matches)>1:return None
    return matches[0] if matches else None


def _field(world,a,b):
    ids=sorted((a,b));key='rel:'+':'.join(ids)
    return world['relations'].setdefault(key,{'id':key,'participants':ids,
       'history':[],'joint_capabilities':[],'observed_patterns':[], 'constraints':[],
       'continuity':'open','objective_grade':'SOURCEFREE_RESEARCH_PROVISIONAL'})


def _qualified_members(owner, field, error):
    """Return only an actual explicit actor-ID roster, never string substring rights.

    These are world-owner permissions; malformed external/fixture types fail
    closed before any site, material, or institutional write. No new powers are
    invented for an actor who merely resembles a listed principal's name.
    """
    members=owner.get(field, [])
    if (not isinstance(members,list) or
            any(not isinstance(member,str) or not member for member in members)):
        raise ValueError(error)
    return members


def _site(world,aid):return world['sites'].get(world['positions'].get(aid),{})

def _effective_material_controller(world, loc, site):
    """Resolve actual institutional control, including non-denormalized sites.

    A site may omit a controller label while an independent institution still
    controls it (e.g. the hall board). Missing/conflicting declarations must
    never turn controlled material into free stock.
    """
    controllers=[name for name,inst in world['institutions'].items()
                 if inst.get('controls')==loc]
    named=site.get('controller')
    if named is not None and (named not in controllers or len(controllers)!=1):
        return None,True
    if len(controllers)>1:
        return None,True
    return (named or (controllers[0] if controllers else None)),False


def _nonnegative_transfer_amount(raw, error):
    """Reject invalid fixture economics before world/actor mutations.

    Research accounts are money claims, not a market law or policy scheduler.
    An invalid negative or nonfinite amount cannot mint money, seize worker
    balances, or poison canonical ledger serialization.
    """
    # Bool is int in Python but not an objective quantity; accepting True as
    # a wage or price creates fictional monetary claims. Sourcefree world
    # receipts use explicit finite numeric inputs rather than coerced strings.
    if isinstance(raw,bool) or not isinstance(raw,(int,float)):
        raise ValueError(error)
    try:
        amount = float(raw)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(error) from None
    if not math.isfinite(amount) or amount < 0:
        raise ValueError(error)
    return amount



def _cash_amount(raw,error):
    """A monetary claim must survive declared five-decimal storage exactly.

    A positive subtick price/wage must not round to zero and transfer goods or
    erase owed compensation. Nonrepresentable balances must not mint value on
    the next transfer. This rejects, rather than silently rounds, input. Not a
    claim that the sourcefree model has real-world currency-calibration rights.
    """
    amount=_nonnegative_transfer_amount(raw,error)
    if amount != round(amount,5):
        raise ValueError(error+'_PRECISION')
    return amount


def _exact_material_delta(before, delta, error):
    """Refuse a material transfer that storage cannot actually represent.

    Current sourcefree accounts and inventories use JSON float numbers. Even
    individually finite/rounded balances can lose a real unit on addition or
    subtraction (e.g. 1e20 + 1 == 1e20). Validate the outcome in decimal space
    then require exact preservation through that existing representation.
    This is an integrity guard, NOT a new currency or labor law.
    """
    intended=Decimal(str(before))+Decimal(str(delta))
    if intended<0:
        raise ValueError(error)
    try:
        stored=float(intended)
    except (OverflowError,ValueError):
        raise ValueError(error) from None
    if not math.isfinite(stored) or Decimal(str(stored))!=intended:
        raise ValueError(error)
    return stored


def _care_address_matches(actors, attempt, recipient, *, response=False):
    """Recheck the selected recipient against the actor's own course(s).

    Explicit external research attempts remain distinguishable from actor
    policy selections. An independently planned action-only response to an
    exact solicitation may address its requester; no other actor-selected
    unbound action becomes addressed by a caller's later override.
    """
    if attempt.intention!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE':
        # Disclosed research injections still go through the owner's actual
        # absent-recipient, self-target and material settlement rules.
        return True
    if type(recipient) is not str or recipient==attempt.actor or recipient not in actors:
        return False
    selected=attempt.practical_selection
    bound=selected.get('world_request',{}).get('addressed_party_ref')
    if bound is not None and bound!=recipient:return False
    refs=selected.get('selected_project_refs',[])
    if type(refs) is not list or any(type(x) is not str for x in refs):return False
    projects=actors[attempt.actor].get('projects',[])
    for pid in refs:
        rows=[p for p in projects if p.get('id')==pid and p.get('status','active')=='active']
        if (len(rows)!=1 or attempt.action not in rows[0].get('means',[])
                or rows[0].get('addressed_party_ref') not in (None,recipient)):
            return False
    # Exact addressed choice or actual independent invitation, not permission
    # inferred from affection, co-presence or a plurality of possible ends.
    return bound==recipient or response


def _resolve_untrusted_core(world,actors,attempt:Attempt,partner_attempt:Attempt|None=None, *, human_vocal=None, ensemble_attempts=()):
    """Contributions must be independently supplied by a trusted runtime planner.
    The world never accepts a caller-provided consent boolean. Consent is not
    required for IMPOSITION; imposed consequences do not imply willing contribution.
    """
    hall_state=finite_hall_state(world)
    if hall_state is not None and world['sites']['hall']['access']!=('public' if hall_state['active'] else 'controlled'):
        raise ValueError('FINITE_HALL_ACCESS_CACHE_MISMATCH')
    aid=attempt.actor
    if aid not in actors or aid not in world['positions']:
        raise ValueError('UNREGISTERED_ACTOR')
    if partner_attempt and (partner_attempt.actor==aid or partner_attempt.actor not in actors):
        raise ValueError('FORGED_COACTOR_IDENTITY')
    loc=world['positions'][aid]
    actor=actors[aid]
    allowed,reason=eligible(actor['body'],attempt.action)
    performed=[];effects={aid:{'action':attempt.action,'bodily':True}}
    status='PERFORMED' if allowed else 'BLOCKED'
    output=''
    target=attempt.target
    from .continuity_clock import pending_actor_opportunity, record_actor_opportunity
    pending_opportunity=(pending_actor_opportunity(world,aid)
        if attempt.intention=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' else None)
    # Structural conditions bite where the world attempts an operation, not
    # as identity scores preloaded into a psychological selector.
    from .ordinary_occasions import gate_object_ref as occasion_gate_object_ref
    material_gate=evaluate_material_conjunction(world,aid,loc,attempt.action,object_ref=occasion_gate_object_ref(world,attempt),recipient_ref=target)
    if material_gate['readset']:
        world.setdefault('material_gate_audit',[]).append({
            'clock':world['clock']+1,'actor':aid,
            'operation':attempt.action,
            'objective_rule_evaluation':copy(material_gate),
            'not_actor_self_knowledge':True})
    partner_valid=False
    policy_receipt=None
    hall_signature_ref=None
    care_labor_receipt=None
    material_feeding_ref=None
    selected_self_meal_receipt=None
    future_care_obligation_ref=None
    actual_meeting_ref=None
    inspected_public_notice=None
    inspected_occasion_terms=None
    oriented_ambient=None
    own_wage_statement=None
    work_obstruction=None
    stock_shortage=None
    stock_input_inspection=None
    own_care_statement=None
    own_care_time_statement=None
    own_course_statement=None
    inspected_material_object=None
    worked_material_object=None
    human_signal_prefix=False
    coactor_material_effect=None
    coactor_contribution_cue_refs=[]
    practice_opening=None
    artifact_custody=None
    ordinary_object_act=None
    mobility_ref=None
    household_support=None
    earned_cash=None
    residential_receipt=None
    title_receipt=None
    product_terminal_receipt=None
    occasion_receipt=None
    from .ordinary_occasions import OPERATIONS as OCCASION_OPERATIONS,bound_activity,settle_action as settle_occasion
    bodily_support_receipt=None
    recovery_production_settled=False
    controllerless_stock_group_ref=None
    dependent_care_receipt=None
    if partner_attempt:
        ok,why=eligible(actors[partner_attempt.actor]['body'],partner_attempt.action)
        partner_gate=evaluate_material_conjunction(world,partner_attempt.actor,loc,partner_attempt.action,object_ref=partner_attempt.object_ref,recipient_ref=partner_attempt.target)
        if partner_gate['readset']:
            world.setdefault('material_gate_audit',[]).append({
                'clock':world['clock']+1,'actor':partner_attempt.actor,
                'operation':partner_attempt.action,
                'objective_rule_evaluation':copy(partner_gate),
                'not_actor_self_knowledge':True})
        partner_valid=(allowed and material_gate['decision'] not in ('BLOCKED','UNRESOLVED')
                       and ok and world['positions'].get(partner_attempt.actor)==loc
                       and partner_attempt.target==aid
                       and partner_gate['decision'] not in ('BLOCKED','UNRESOLVED')
                       and (partner_attempt.action not in ('CARE','FEED')
                            or _care_address_matches(actors,partner_attempt,aid,response=True)))
        performed.append({'actor':partner_attempt.actor,'action':partner_attempt.action,
                         'status':'PERFORMED' if partner_valid else 'BLOCKED',
                         'as_willing':'REFUSE' not in partner_attempt.action})
        effects[partner_attempt.actor]={'action':partner_attempt.action,'bodily':partner_valid}
    performed.insert(0,{'actor':aid,'action':attempt.action,'status':status,'as_willing':True})
    ensemble_occurrence=None
    if ensemble_attempts and (partner_attempt is not None or human_vocal is not None
            or attempt.action!='SING' or attempt.target is not None
            or not attempt.practical_selection.get('selected_ensemble_invitation')):
        raise ValueError('ENSEMBLE_WORLD_CONTRACT')
    if not allowed:
        output='BODILY_'+reason
    elif material_gate['decision']=='BLOCKED':
        status='BLOCKED';output='STRUCTURAL_RULE_PREVENTED_OPERATION'
    elif material_gate['decision']=='UNRESOLVED':
        status='PARTIAL';output='INSTITUTIONAL_PERMISSION_UNRESOLVED'
    elif attempt.action in ('EAT','BUY_FOOD','WORK','REPAIR') and loc not in world['sites']:
        # No phantom production on detached dict returned by _site().
        status='BLOCKED';output='UNKNOWN_MATERIAL_SITE'
    elif attempt.action in OCCASION_OPERATIONS or bound_activity(world,attempt):
        if partner_attempt is not None or ensemble_attempts or human_vocal is not None:
            raise ValueError('OCCASION_SEPARATE_ACTOR_CONDUCT_REQUIRED')
        occasion_receipt=settle_occasion(world,actors,attempt,loc)
        status=occasion_receipt['status'];output=occasion_receipt['outcome']
        inspected_material_object=occasion_receipt.get('inspected_object')
        ordinary_object_act=occasion_receipt.get('ordinary_object_act')
        if ordinary_object_act is not None:output=ordinary_object_act['outcome']
    elif attempt.action=='USE_BODILY_SUPPORT':
        from .bodily_vulnerability import settle_own_support
        bodily_support_receipt=settle_own_support(world,actors,attempt,loc)
        status=bodily_support_receipt['status'];output=bodily_support_receipt['outcome']
        if status=='PERFORMED' and target is not None:
            effects[target]={'action':'RECEIVED_BODILY_SUPPORT','bodily':True}
    elif attempt.action=='RECYCLE_OBJECT':
        from .material_afterlife import settle_recovery
        product_terminal_receipt=settle_recovery(world,actors,attempt,loc)
        status=product_terminal_receipt['status'];output=product_terminal_receipt['outcome']
    elif attempt.action in TITLE_OPERATIONS:
        title_receipt=settle_title_action(world,actors,attempt,loc)
        status=title_receipt['status'];output=title_receipt['outcome']
    elif attempt.action in RESIDENCE_OPERATIONS:
        residential_receipt=settle_residential_action(world,actors,attempt,loc)
        status=residential_receipt['status'];output=residential_receipt['outcome']
    elif attempt.action in EARNED_STANDING_OPERATIONS:
        if partner_attempt is not None:raise ValueError('EARNED_STANDING_SEPARATE_ACTOR_REQUIRED')
        household_support=settle_household_action(world,actors,attempt,loc)
        status=household_support['status'];output=household_support['outcome']
    elif attempt.action in EARNED_CASH_OPERATIONS:
        from .earned_household_cash import settle as settle_earned_cash
        if partner_attempt is not None:raise ValueError('EARNED_CASH_SEPARATE_ACTORS_REQUIRED')
        earned_cash=settle_earned_cash(world,actors,attempt,loc)
        status=earned_cash['status'];output=earned_cash['outcome']
    elif attempt.action in HOUSEHOLD_OPERATIONS:
        household_support=settle_household_action(world,actors,attempt,loc)
        status=household_support['status'];output=household_support['outcome']
    elif attempt.action in DEPENDENT_CARE_OPERATIONS:
        dependent_care_receipt=settle_care_arrangement(world,actors,attempt,loc)
        status=dependent_care_receipt['status'];output=dependent_care_receipt['outcome']
    elif attempt.action=='CARRY_CHILD':
        mobility_ref,output=settle_dependent_mobility(world,actors,aid,target,attempt.object_ref)
        if mobility_ref is None:status='BLOCKED'
        else:
            loc=attempt.object_ref
            effects[target]={'action':'RECEIVED_DEPENDENT_TRANSPORT','bodily':True}
    elif attempt.action in ORDINARY_OBJECT_ACTIONS:
        if not ordinary_actor_visual_access(world,actor,loc):
            status='BLOCKED';output='ORDINARY_OBJECT_NOT_VISUALLY_AVAILABLE'
        elif attempt.action=='CARRY_OBJECT' and (target not in world['sites'] or not residence_entry_allowed(world,aid,target) or not (
                world['sites'][target].get('access')=='public' or aid in _qualified_members(
                    world['sites'][target],'admitted','INVALID_SITE_ADMISSION'))):
            status='BLOCKED';output='INSTITUTIONAL_ACCESS_DENIED'
        elif attempt.action=='CARRY_OBJECT' and (not route_available(world,loc,target,'OBJECT')[0]
                or evaluate_material_conjunction(world,aid,loc,'MOVE')['decision'] in ('BLOCKED','UNRESOLVED')):
            status='BLOCKED';output='OBJECTIVE_ROUTE_UNAVAILABLE'
        elif attempt.action=='CARRY_OBJECT' and departure_release(world,actors,aid,target) is None:
            status='BLOCKED';output='DEPENDENT_ACTUAL_CARE_HANDOFF_UNAVAILABLE'
        elif attempt.action=='CARRY_OBJECT' and route_fare_plan(world,aid,route_available(world,loc,target,'OBJECT')[1]) is None:
            status='BLOCKED';output='MOBILITY_FARE_UNAFFORDABLE'
        else:
            release=departure_release(world,actors,aid,target) if attempt.action=='CARRY_OBJECT' else None
            ordinary_object_act=settle_ordinary_object(world,aid,'ACTOR',loc,attempt.action,attempt.object_ref,target)
            status=ordinary_object_act['status'];output=ordinary_object_act['outcome']
            if status=='PERFORMED' and attempt.action=='CARRY_OBJECT':
                edge=route_available(world,loc,target,'OBJECT')[1]
                if edge is not None:mobility_ref=record_crossing(world,aid,loc,target,'OBJECT',edge,care_release=release)
                world['positions'][aid]=target;actor['location']=target;loc=target
    elif attempt.action=='MOVE':
        if attempt.object_ref in world['sites']:
            site=world['sites'][attempt.object_ref]
            if residence_entry_allowed(world,aid,attempt.object_ref) and (site['access']=='public' or aid in _qualified_members(site,'admitted','INVALID_SITE_ADMISSION')):
                permitted,edge=route_available(world,loc,attempt.object_ref,'ACTOR')
                release=departure_release(world,actors,aid,attempt.object_ref) if permitted else None
                if permitted and release is None:status='BLOCKED';output='DEPENDENT_ACTUAL_CARE_HANDOFF_UNAVAILABLE'
                elif permitted and route_fare_plan(world,aid,edge) is None:status='BLOCKED';output='MOBILITY_FARE_UNAFFORDABLE'
                elif permitted:
                    if edge is not None:mobility_ref=record_crossing(world,aid,loc,attempt.object_ref,'ACTOR',edge,care_release=release)
                    world['positions'][aid]=attempt.object_ref;actor['location']=attempt.object_ref
                    output='MOVED'
                else:status='BLOCKED';output='OBJECTIVE_ROUTE_UNAVAILABLE'
            else:status='BLOCKED';output='INSTITUTIONAL_ACCESS_DENIED'
        else:status='BLOCKED';output='UNKNOWN_DESTINATION'
    elif attempt.action=='EAT' and attempt.practical_selection.get('selected_self_meal_source') is not None:
        status,output,selected_self_meal_receipt=settle_selected_self_meal(
            world,aid,loc,attempt.practical_selection['selected_self_meal_source'],attempt.intention)
    elif attempt.action=='EAT':
        site=_site(world,aid)
        inventory=world.get('holdings',{}).get(aid,{'food':0})
        owned=_nonnegative_transfer_amount(inventory.get('food',0),'INVALID_OWNED_FOOD')
        household=_nonnegative_transfer_amount(site.get('food',0),'INVALID_SITE_FOOD')
        if owned>=1:
            next_owned=_exact_material_delta(owned,-1,'INVALID_OWNED_FOOD_DELTA')
            world.setdefault('holdings',{}).setdefault(aid,{'food':0})['food']=next_owned
            output='ATE_OWNED_FOOD'
        elif (commons_draw_available(world,loc,self_meal=True)>=1
              if commons_reserve_model(world,loc) is not None else
              _nonnegative_transfer_amount(site.get('mutual_aid_food',0),'INVALID_MUTUAL_AID_FOOD')>=1):
            site['mutual_aid_food']=_exact_material_delta(
                site['mutual_aid_food'],-1,
                'INVALID_COMMONS_FOOD_DELTA')
            output='ATE_INDEPENDENT_FOOD_COMMONS'
        elif loc=='home' and household>=1 and (
                can_draw_shared_food(world,aid,loc)):
            site['food']=_exact_material_delta(household,-1,'INVALID_SITE_FOOD_DELTA');output='ATE_SHARED_HOUSEHOLD_FOOD'
        elif loc=='home' and household>=1:
            status='BLOCKED';output='INSTITUTION_RESTRICTED_HOUSEHOLD_FOOD'
        else:status='BLOCKED';output='NO_ACCESSIBLE_FOOD'
    elif attempt.action=='BUY_FOOD':
        site=_site(world,aid)
        cost=_cash_amount(site.get('food_price',1.0), 'INVALID_MATERIAL_PRICE')
        available_food=_nonnegative_transfer_amount(site.get('food',0),'INVALID_SITE_FOOD')
        buyer_balance=_cash_amount(world['accounts'].get(aid,0),'INVALID_BUYER_BALANCE')
        owned_food=_nonnegative_transfer_amount(world.get('holdings',{}).get(aid,{}).get('food',0),
                                                'INVALID_OWNED_FOOD')
        # Ownership of offered goods and the monetary recipient must be
        # objective world relations. Charging the buyer without recording who
        # received the payment destroyed purchasing claims inside the modeled
        # economy. A room with food but no identifiable seller is NOT a shop.
        seller,controller_error=_effective_material_controller(world,loc,site)
        if available_food<1:status='BLOCKED';output='NO_FOOD_TO_PURCHASE'
        elif seller!=aid and buyer_balance<cost:status='BLOCKED';output='INSUFFICIENT_CLAIM_ON_FOOD'
        elif controller_error:status='BLOCKED';output='MATERIAL_CONTROLLER_UNQUALIFIED'
        elif seller is None:status='BLOCKED';output='NO_OBJECTIVE_SELLER'
        else:
            seller_balance=_cash_amount(
                world['accounts'].get(seller,0),'INVALID_SELLER_BALANCE')
            paid=round(cost,5)
            if seller!=aid and buyer_balance<paid:status='BLOCKED';output='INSUFFICIENT_CLAIM_ON_FOOD'
            else:
                # Compute every transfer before mutating any ledger-owned fact.
                # Finite individually valid inputs may still overflow or lose
                # the requested five-decimal or physical-unit change.
                food_next=_exact_material_delta(available_food,-1,'INVALID_SITE_FOOD_DELTA')
                holdings_next=_exact_material_delta(owned_food,1,'INVALID_OWNED_FOOD_DELTA')
                # Existing sourcefree P049 treats self-collection of an owned
                # shop's food as a *performed* movement of material goods. It
                # is not a paid market transaction: the same account cannot
                # be both an outgoing and incoming external claim.
                if seller!=aid:
                    buyer_next=_exact_material_delta(buyer_balance,-paid,'INVALID_BUYER_TRANSFER_PRECISION')
                    seller_next=_exact_material_delta(seller_balance,paid,'INVALID_SELLER_TRANSFER_PRECISION')
                purchase={
                    'clock':world['clock'],'kind':('FOOD_PURCHASE' if seller!=aid else 'SELF_STOCK_REALLOCATION'),
                    'buyer':aid,'site':loc,'seller':seller,'price_paid':(paid if seller!=aid else 0),
                    'goods_transferred':1,'not_actor_psychic_motive':True}
                # Plan the optional independent payroll disposition against the
                # actual purchase receipt, before mutating any sale quantities.
                accounts=copy(world['accounts'])
                if seller!=aid:accounts.update({aid:buyer_next,seller:seller_next})
                claims=[*world.get('material_claims',[]),purchase]
                regime=world.get('work_regimes',{}).get(loc,{})
                settlement=None
                if seller!=aid and seller==regime.get('controller') and regime.get('arrears_repayment_policy')==ARREARS_POLICY:
                    staged={**world,'accounts':accounts,'material_claims':claims,
                            'wage_arrears_settlements':list(world.get('wage_arrears_settlements',[]))}
                    settlement=settle_arrears_from_sale(staged,micro_claim_index=len(claims))
                site['food']=food_next
                world['accounts'].update(accounts)
                world.setdefault('holdings',{}).setdefault(aid,{'food':0})['food']=holdings_next
                world.setdefault('material_claims',[]).append(purchase)
                if settlement is not None:
                    world.setdefault('wage_arrears_settlements',[]).append(settlement)
                output='FOOD_PURCHASED'
    elif attempt.practical_selection.get('selected_remunerated_contribution') is not None:
        from .labor_dependency import settle_remunerated_contribution
        paid_contribution=settle_remunerated_contribution(world,actor,attempt)
        status=paid_contribution['status'];output=paid_contribution['outcome']
    elif attempt.action=='WORK' and work_permission(
            world,aid,loc) not in (
            'QUALIFIED_WORK_CONTRACT_ACTIVE',
            'NO_ADDITIONAL_CONTRACT_REGIME'):
        status='BLOCKED'
        output=work_permission(world,aid,loc)
        from .labor_dependency import work_obstruction_opening
        work_obstruction=work_obstruction_opening(world,aid,loc,output)
    elif attempt.action=='WORK':
        site=_site(world,aid);controller,unqualified=_effective_material_controller(world,loc,site)
        stock=_nonnegative_transfer_amount(site.get('stock',0),'INVALID_SITE_STOCK')
        production_model=material_conversion_contract(world,loc)
        from .material_provisioning import controllerless_stock_contract,settle_controllerless_detailed_stock
        stock_contract=controllerless_stock_contract(world,loc)
        if stock_contract is not None and (controller is not None or unqualified or production_model is not None):
            status='BLOCKED';output='CONTROLLERLESS_STOCK_CONTROL_CONFLICT'
        elif unqualified:
            # Neither a missing issuer nor a mismatched owner converts an
            # institutionally controlled worksite into unowned production.
            status='BLOCKED';output='MATERIAL_CONTROLLER_UNQUALIFIED'
        elif controller==aid:
            if production_model is not None and world['clock']>=production_model['effective_from']:
                raise ValueError('FOOD_PRODUCTION_REQUIRES_INDEPENDENT_EMPLOYER')
            # Self-controlled production is not a transfer of wages between
            # independent parties. Preserve the real performed activity and
            # stock change without minting a bogus employer-to-self salary.
            next_stock=_exact_material_delta(stock,2,'INVALID_SITE_STOCK_DELTA')
            site['stock']=next_stock
            world.setdefault('material_claims',[]).append({
                'clock':world['clock'],'worker':aid,'site':loc,'goods_produced':2,
                'controller':controller,'wage':0,'wage_due':0,'wage_unpaid':0,
                'worker_control_of_output':True,
                'economic_grade':'SOURCEFREE_SELF_CONTROL_NO_EXTERNAL_WAGE'})
            output='SELF_CONTROLLED_GOODS_PRODUCED'
        elif controller is not None:
            institution=world['institutions'][controller]
            from .labor_dependency import detailed_wage_transfer_plan
            due,paid,unpaid,employer_next,worker_next=detailed_wage_transfer_plan(world,aid,controller)
            # Qualify material and monetary deltas BEFORE any persisted write.
            # Rounding separately validated operands does not guarantee a real
            # debit, credit or added stock at large magnitudes.
            production=plan_detailed_food_production(world,loc,aid)
            stock_next=_exact_material_delta(stock,2,'INVALID_SITE_STOCK_DELTA') if production is None else None
            if production is None:site['stock']=stock_next
            else:
                if production.get('output_commodity')=='recovery_stock':
                    from .bodily_vulnerability import history as bodily_material_history
                    bodily_material_history(world)
                    recovery_production_settled=True
                production_row=next(iter(commit_food_production(world,production).values()))
            world['accounts'][controller]=employer_next
            world['accounts'][aid]=worker_next
            regime=world.get('work_regimes',{}).get(loc)
            claim={'clock':world['clock'],'worker':aid,'site':loc,'goods_produced':2 if production is None else 0,
                   **({('recovery_production' if recovery_production_settled else 'food_production'):production_row} if production is not None else {}),
                   'controller':controller,'wage':paid,'wage_due':due,
                   'wage_unpaid':unpaid,'worker_control_of_output':False,
                   **({'work_regime_ref':regime['id']} if regime and regime.get('arrears_repayment_policy')==ARREARS_POLICY else {})}
            world.setdefault('material_claims',[]).append(claim)
            if unpaid>0:
                # A lack of cash does not erase an objectively configured wage
                # claim. This is an employer liability, not a worker's belief.
                retain_wage_arrears(world,{'clock':world['clock'],
                    'worker':aid,'controller':controller,'site':loc,
                    'amount':unpaid,'material_claim_index':len(world['material_claims'])},regime)
            output=('PRODUCED_GOODS_CONTROLLED_BY_OTHER' if production is None or production_row['recovery_output_units' if recovery_production_settled else 'food_output_units']>0
                    else 'PERFORMED_WORK_WITHOUT_AVAILABLE_PRODUCTION_INPUT')
        else:
            # No controller exists: this is not a wage relationship.
            if stock_contract is not None:
                row=settle_controllerless_detailed_stock(world,aid,loc)
                if row is None:
                    status='BLOCKED';output='CONTROLLERLESS_STOCK_INPUT_OR_ACCESS_UNAVAILABLE'
                    from .material_provisioning import stock_shortage_opening
                    stock_shortage=stock_shortage_opening(world,aid,loc)
                else:
                    output='MATERIAL_STOCK_PRODUCED';controllerless_stock_group_ref=row['id']
            else:
                site['stock']=_exact_material_delta(stock,2,'INVALID_SITE_STOCK_DELTA')
                output='MATERIAL_STOCK_PRODUCED'
    elif attempt.action in ARTIFACT_LOAN_ACTIONS:
        artifact_custody=settle_artifact_custody(world,actors,attempt,loc)
        status=artifact_custody['status'];output=artifact_custody['outcome']
        mobility_ref=artifact_custody.get('mobility_ref')
    elif attempt.action=='MAKE_OBJECT':
        worked_material_object=produce_artifact(world,aid,loc,attempt.object_ref)
        status=worked_material_object['status']
        output=worked_material_object['outcome']
    elif attempt.action=='REPAIR':
        if attempt.object_ref is not None:
            worked_material_object=repair_artifact(
                world,aid,loc,attempt.object_ref,actor_state=actors[aid])
            status=worked_material_object['status']
            output=worked_material_object['outcome']
        else:
            site=_site(world,aid);controller,unqualified=_effective_material_controller(world,loc,site)
            stock=_nonnegative_transfer_amount(site.get('stock',0),'INVALID_SITE_STOCK')
            if unqualified:
                status='BLOCKED';output='MATERIAL_CONTROLLER_UNQUALIFIED'
            elif controller is not None and aid not in _qualified_members(site,'material_use_grants','INVALID_MATERIAL_GRANT'):
                # Public entrance ≠ the right to appropriate a controller's goods.
                # Grant is an objective world/site relation, never actor assertion.
                status='BLOCKED';output='MATERIAL_USE_NOT_AUTHORIZED'
            elif stock<1:
                status='BLOCKED';output='MISSING_REPAIR_MATERIAL'
            else:
                site['stock']=_exact_material_delta(stock,-1,'INVALID_SITE_STOCK_DELTA');output='REPAIR_PERFORMED'
    elif attempt.action=='OPEN_HALL':
        members=_qualified_members(world['institutions']['hall_board'],'members','INVALID_INSTITUTION_MEMBERSHIP')
        if finite_hall_procedure(world) is not None:status='BLOCKED';output='COLLECTIVE_FINITE_HALL_PROCEDURE_CONTROLS'
        elif aid not in members:status='BLOCKED';output='NO_INSTITUTIONAL_AUTHORITY'
        else:
            world['sites']['hall']['access']='public';output='HALL_OPENED'
    elif attempt.action=='DENY_HALL':
        members=_qualified_members(world['institutions']['hall_board'],'members','INVALID_INSTITUTION_MEMBERSHIP')
        if finite_hall_procedure(world) is not None:status='BLOCKED';output='COLLECTIVE_FINITE_HALL_PROCEDURE_CONTROLS'
        elif aid not in members:status='BLOCKED';output='NO_INSTITUTIONAL_AUTHORITY'
        else:world['sites']['hall']['access']='controlled';output='HALL_ACCESS_RESTRICTED'
    elif attempt.action in ('ACCEPT_MEETING','COUNTER_MEETING','MEET_VISITOR'):
        from .continuity_clock import perform_meeting_action
        status,output,actual_meeting_ref=perform_meeting_action(world,attempt,human_vocal)
    elif attempt.action=='PLEDGE_CARE':
        # The pledge is this actor's act, not the recipient's promise to
        # accept it, nor any claim that future care has already happened.
        if target in actors and target!=aid and world['positions'].get(target)==loc:
            future_care_obligation_ref=stable_id('care_obligation',{
                'actor':aid,'recipient':target,'at':world['clock']+1})
            world.setdefault('scheduled_obligations',[]).append({
                'id':future_care_obligation_ref,
                'kind':'ACTOR_PROMISED_FUTURE_CARE',
                'responsible_actor':aid,'recipient':target,
                'origin_clock':world['clock']+1,
                'due_clock':world['clock']+4,
                'status':'PENDING',
                'no_recipient_consent_to_future_action_assumed':True,
                'due_not_proof_of_breach_without_coverage':True,
                'grade':'SOURCEFREE_RESEARCH_PROVISIONAL'})
            output='FUTURE_CARE_PROMISED_NOT_FULFILLED'
        else:
            status='PARTIAL';output='PROMISE_ADDRESSEE_NOT_PRESENT'
    elif attempt.action=='SIGN_HALL_PETITION':
        institutional=contribute_to_hall_petition(world,aid,loc)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('policy_receipt')
        hall_signature_ref=institutional.get('signature_ref')
    elif attempt.action==WORK_ACCEPT:
        institutional=accept_work_terms(
            world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('contract_ref')
    elif attempt.action==WORK_SUSPEND:
        institutional=suspend_worker(
            world,actors,aid,target,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('suspension_ref')
    elif attempt.action==WORK_RESIGN:
        institutional=withdraw_labor(
            world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
    elif attempt.action==WORK_POOL:
        institutional=fund_worker_relief(
            world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('relief_ref')
    elif attempt.action==WORK_DRAW:
        institutional=draw_worker_relief(
            world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('relief_ref')
    elif attempt.action==INSTALL:
        institutional=install_gate(world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('enclosure_event_ref')
    elif attempt.action==MAINTAIN:
        institutional=maintain_gate(world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('enforcement_ref')
    elif attempt.action==SANCTION:
        institutional=sanction_gate(
            world,actors,aid,target,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('sanction_ref')
    elif attempt.action==OFFER:
        institutional=offer_control_transfer(
            world,actors,aid,target,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('offer_ref')
    elif attempt.action==ACCEPT:
        institutional=accept_control_transfer(
            world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('transfer_ref')
    elif attempt.action==COMMONS:
        institutional=contribute_food_commons(
            world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('commons_ref')
    elif attempt.action=='SIGN_FOOD_PETITION':
        institutional=contribute_food_petition(
            world,actors,aid,loc,attempt.intention)
        status=institutional['status']
        output=institutional['outcome']
        policy_receipt=institutional.get('policy_ref')
    elif attempt.action=='FEED':
        if not _care_address_matches(actors,attempt,target):
            resolved_food={'status':'BLOCKED','outcome':'FEED_RECIPIENT_NOT_SELECTED','material_feeding_ref':None}
        else:
            resolved_food=perform_one_actual_feeding(
                world,actors,aid,target,loc,
                attempt.intention,
                selected_food_source=attempt.practical_selection.get('selected_feeding_source'))
        status=resolved_food['status']
        output=resolved_food['outcome']
        material_feeding_ref=resolved_food['material_feeding_ref']
        if status=='PERFORMED':
            effects[target]={
                'action':'RECEIVED_FEEDING','bodily':True,
                'material_food_consumed_in_world':True}
    elif attempt.action=='CARE':
        if not _care_address_matches(actors,attempt,target):
            status='BLOCKED';output='CARE_RECIPIENT_NOT_SELECTED'
        else:
            care=settle_actual_care(world,actors,aid,target,loc)
            status=care['status'];output=care['outcome']
            care_labor_receipt=care['care_ref']
            if status=='PERFORMED':
                effects[target]={'action':'RECEIVED_CARE','bodily':True}
    elif attempt.action=='IMPOSE':
        if target in actors and world['positions'].get(target)==loc:
            effects[target]={'action':'IMPOSED_ON','bodily':False}
            output='UNILATERAL_IMPOSITION_NOT_CONSENT'
        else:status='BLOCKED';output='TARGET_NOT_PRESENT'
    elif attempt.action == 'SIGNAL' and target in world.get('neighbor_users', {}) and target not in actors:
        # Only a currently qualified OFFER_FEED and independent actor
        # selection of that actual offer can settle bodily nourishment.
        status='PARTIAL';output='INDEPENDENT_COACTOR_DID_NOT_JOIN'
        # In this branch bodily and material feasibility have already passed.
        # An independently selected signal can really occur although joint
        # completion fails. Do not generalize this to all PARTIAL attempts.
        visitor=world['neighbor_users'][target]
        human_signal_prefix=(attempt.intention=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            and visitor.get('present') is True and visitor.get('location')==loc)
        if human_vocal is not None and human_vocal.get('operation')=='OFFER_FEED':
            supported=perform_one_actual_feeding(
                world,actors,target,aid,loc,'HUMAN_AUTHORED_OFFER',
                qualified_human_offer_ref=human_vocal['user_event_ref'])
            material_feeding_ref=supported['material_feeding_ref']
            if supported['status']=='PERFORMED':
                status='PERFORMED';output='JOINT_ACTIVITY_PERFORMED'
                effects[aid]['received_assistance']=True
                _field(world,aid,target)['history'].append({
                    'clock':world['clock'],'activity':'SIGNAL',
                    'contributions':[{'actor':aid,'act':'SIGNAL'},
                        {'human_participant':target,'act':'FEED',
                         'committed_user_event_ref':human_vocal['user_event_ref']}],
                    'material_effects':[{'recipient':aid,
                        'kind':'SOURCE_QUALIFIED_ACTUAL_FEEDING',
                        'material_feeding_ref':material_feeding_ref}],
                    'no_future_consent_or_shared_motive':True})
    elif attempt.action=='REST' and target in world.get('neighbor_users', {}) and target not in actors:
        # REST remains the actor's own noninstrumental bodily activity.
        # Only an actual, addressed, independently selected human interval
        # can qualify it as shared quiet; no human reserve or affect is made.
        if (human_vocal is not None and human_vocal.get('operation')=='WAIT'
                and human_vocal.get('actor')==aid and human_vocal.get('visitor_ref')==target
                and human_vocal.get('clock')==world['clock']):
            _field(world,aid,target)['history'].append({
                'clock':world['clock'],'activity':'REST',
                'contributions':[{'actor':aid,'act':'REST'},
                    {'human_participant':target,'act':'WAIT',
                     'committed_user_event_ref':human_vocal['user_event_ref']}],
                'material_effects':[],'adjacent_turn_quiet_company':True,
                **({'initiating_actor_utterance':copy(human_vocal['reply_to_actor_utterance'])}
                   if 'reply_to_actor_utterance' in human_vocal else {}),
                'no_future_consent_or_shared_motive':True})
            output='JOINT_ACTIVITY_PERFORMED'
        else:
            # The own rest can occur but the unsupported joint attribution cannot.
            output='BODY_RESTED'
    elif attempt.action == 'SING' and target in world.get('neighbor_users', {}) and target not in actors:
        # Actual prior human contribution is not a prospective synthetic
        # coactor plan. No human body or psyche is updated by this settlement.
        if (human_vocal is not None and human_vocal.get('actor') == aid
                and human_vocal.get('visitor_ref') == target
                and human_vocal.get('clock') == world['clock']):
            field = _field(world, aid, target)
            field['history'].append({'clock': world['clock'],
                'activity': 'SING', 'contributions': [
                    {'actor': aid, 'act': 'SING'},
                    {'human_participant': target, 'act': 'SING',
                     'committed_user_event_ref': human_vocal['user_event_ref']}],
                'material_effects': [], 'adjacent_turn_vocal_coordination': True,
                'no_future_consent_or_shared_motive': True})
            output = 'JOINT_ACTIVITY_PERFORMED'
        else:
            status = 'PARTIAL'
            output = 'INDEPENDENT_COACTOR_DID_NOT_JOIN'
    elif attempt.action in COOPERATIVE and target:
        if partner_attempt and partner_attempt.actor==target and partner_valid and partner_attempt.action in COOPERATIVE[attempt.action]:
            field=_field(world,aid,target)
            joint={'clock':world['clock'],'activity':attempt.action,
                    'contributions':[{'actor':aid,'act':attempt.action},
                                     {'actor':target,'act':partner_attempt.action}],
                    'material_effects':[]}
            if partner_attempt.action=='FEED':
                # The same objective gate applies even without a selected
                # explicit stock origin. A selected source still must settle.
                supported=perform_one_actual_feeding(
                    world,actors,partner_attempt.actor,aid,loc,
                    partner_attempt.intention,
                    selected_food_source=partner_attempt.practical_selection.get('selected_feeding_source'))
                material_feeding_ref=supported['material_feeding_ref']
                if supported['status']=='PERFORMED':
                    effects[aid]['received_assistance']=True
                    coactor_material_effect={'recipient':aid,
                        'kind':'SOURCE_QUALIFIED_ACTUAL_FEEDING',
                        'material_feeding_ref':material_feeding_ref}
                else:
                    status='PARTIAL'
                    output='COACTOR_ATTEMPTED_FEED_WITHOUT_AVAILABLE_STOCK'
            elif partner_attempt.action=='CARE':
                care=settle_actual_care(world,actors,partner_attempt.actor,aid,loc,
                                       contingent=attempt.action=='SIGNAL')
                care_labor_receipt=care['care_ref']
                if care['status']=='PERFORMED':
                    coactor_material_effect={'recipient':aid,
                        'kind':'CONTINGENT_CARE_REGULATION' if attempt.action=='SIGNAL' else 'ACTUAL_COACTOR_CARE',
                        'social_reproductive_labor_ref':care_labor_receipt,
                        'comfort_before':care['comfort_before'],
                        'comfort_after':care['comfort_after']}
                    effects[aid]['received_assistance']=True
                else:
                    status='PARTIAL';output=care['outcome']
            if coactor_material_effect is not None:
                joint['material_effects'].append(coactor_material_effect)
            elif partner_attempt.action in ('CARE','FEED'):
                for row in performed:
                    if row['actor']==partner_attempt.actor:row['status']='BLOCKED'
                effects[partner_attempt.actor]['bodily']=False
                partner_valid=False
            if status=='PERFORMED':
                field['history'].append(joint)
            # PFF noncollapse: two co-occurrences are evidence of repetition,
            # NOT proof of learned relational capability, love, recognition,
            # or a stable social attractor. Keep observed pattern distinct.
            if status=='PERFORMED' and len(field['history'])>=2 and 'REPEATED_JOINT_ACT_OBSERVED' not in field['observed_patterns']:
                field['observed_patterns'].append('REPEATED_JOINT_ACT_OBSERVED')
            if status=='PERFORMED':
                output='JOINT_ACTIVITY_PERFORMED'
                if attempt.action=='SING' and partner_attempt.action=='MAKE_SPACE':
                    practice_opening=recognize_actual_practice_opening(world,actors,attempt,partner_attempt,loc)
                    if practice_opening is not None:
                        joint['material_effects'].append({'kind':'INSTITUTIONAL_PRACTICE_OPENING',
                            'position_record_ref':practice_opening['id']})
        else:
            status='PARTIAL';output='INDEPENDENT_COACTOR_DID_NOT_JOIN'
    elif attempt.action=='SING' and attempt.practical_selection.get('selected_ensemble_invitation'):
        # Independent contributions settle once in the same clock beat.
        # A blocked/refused contribution is not a member of a shared act.
        joined=[aid]
        for other in ensemble_attempts:
            gate=evaluate_material_conjunction(world,other.actor,loc,other.action,object_ref=other.object_ref,recipient_ref=other.target)
            if gate['readset']:
                world.setdefault('material_gate_audit',[]).append({
                    'clock':world['clock']+1,'actor':other.actor,'operation':other.action,
                    'objective_rule_evaluation':copy(gate),'not_actor_self_knowledge':True})
            ok=eligible(actors[other.actor]['body'],other.action)[0]
            # Inherited gates can return a default NOT_APPLICABLE decision.
            permitted=ok and world['positions'].get(other.actor)==loc and gate['decision'] not in ('BLOCKED','UNRESOLVED')
            row={'actor':other.actor,'action':other.action,
                 'status':'PERFORMED' if permitted else 'BLOCKED',
                 'as_willing':other.action!='REFUSE'}
            performed.append(row);effects[other.actor]={'action':other.action,'bodily':permitted}
            if permitted and other.action!='REFUSE':joined.append(other.actor)
        ensemble_occurrence=stable_id('ensemble_occurrence',{'world':world['id'],
            'clock':world['clock']+1,'principal':aid,'contributions':performed})
        world.setdefault('ensemble_occurrences',[]).append({
            'id':ensemble_occurrence,'clock':world['clock']+1,'location':loc,
            'principal':aid,'invited_actor_refs':copy(attempt.practical_selection['selected_ensemble_invitation']['invited_actor_refs']),
            'actual_contributions':copy(performed),'joined_actor_refs':sorted(joined),
            'no_shared_motive_or_future_assent':True,'grade':GRADE})
        output=('PLURAL_VOCAL_ACTIVITY_PERFORMED' if len(joined)>=3 else
                'LIMITED_VOCAL_CONTRIBUTIONS_PERFORMED' if len(joined)==2 else 'SOLO_PRACTICE')
    elif attempt.action in ('SING','PRACTICE','MAKE_SPACE'):
        output='SOLO_PRACTICE'
    elif attempt.action=='SIGNAL':
        output='NONVERBAL_SIGNAL'
    elif attempt.action=='SPEAK':
        address=attempt.practical_selection.get('selected_speech_address')
        if address is not None:
            other=attempt.target
            actor_target=(type(other) is str and other!=aid and other in actors
                          and world['positions'].get(other)==loc)
            channels=(recursive_encounter_channels(world,aid,other,loc)
                      if actor_target else None)
            human_target=other in visible_vocal_visitors(world,actor,loc)
            present=(actor_target and (channels is None or channels['visible'])) or human_target
            expected=(('presence:' if actor_target else 'visitor_vocal_presence:')+
                      str(other)+':'+str(world['clock']))
            if (attempt.intention!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                    or type(address) is not dict or address.get('recipient')!=other
                    or address.get('presence_cue_ref')!=expected or not present
                    or type(attempt.practical_selection.get('prospective_speech_intent')) is not str):
                raise ValueError('VOLUNTARY_ADDRESS_NO_LONGER_QUALIFIED')
            material_basis=address.get('material_reference_basis')
            if material_basis is not None:
                from .material_objects import actual_adult_object_speech_standing
                if (type(material_basis) is not dict or material_basis.get('object')!=attempt.object_ref
                        or material_basis.get('recipient')!=other
                        or not actual_adult_object_speech_standing(world,actor,material_basis,address.get('option_ref'))):
                    raise ValueError('VOLUNTARY_OBJECT_ADDRESS_NO_LONGER_QUALIFIED')
            elif attempt.object_ref is not None:
                raise ValueError('VOLUNTARY_ADDRESS_NO_LONGER_QUALIFIED')
        if attempt.object_ref is None:
            output='SPEECH_PERFORMED'
        else:
            # Publicly referring to a thing requires a thing that is
            # materially THERE. The simulation does not know the word said
            # or the speaker's inner intention, only the enacted conjunction.
            referred=[obj for obj in material_objects_present(world,loc)
                if obj.get('id')==attempt.object_ref]
            if len(referred)==1:
                output='SPEECH_WITH_PRESENT_MATERIAL_OBJECT'
            else:
                status='PARTIAL'
                output='ATTEMPTED_SPEECH_ABOUT_UNAVAILABLE_OBJECT'
    elif attempt.action=='ASK':
        output='REQUEST_EXPRESSED_NOT_AUTOMATICALLY_ACCEPTED'
    elif attempt.action=='REFUSE':
        output='ACTOR_REFUSED'
        if human_vocal is not None and human_vocal.get('operation')=='OFFER_FEED':
            output='PARTICULAR_HUMAN_FOOD_OFFER_REFUSED'
            _field(world,aid,target)['history'].append({
                'clock':world['clock'],'activity':'REFUSE',
                'human_offer_ref':human_vocal['user_event_ref'],
                'actor':aid,'human_participant':target,
                'no_material_transfer':True,
                'future_consent_or_motive_not_inferred':True})
    elif attempt.action=='REST':output='BODY_RESTED'
    elif attempt.action=='ORIENT':
        from .ambient_sensory import is_ambient_ref,qualify_orientation
        if is_ambient_ref(attempt.object_ref):
            oriented_ambient=qualify_orientation(world,actor,attempt,loc)
            if oriented_ambient is None:status='BLOCKED';output='AMBIENT_FEATURE_UNAVAILABLE'
            else:output='AMBIENT_ORIENTATION_PERFORMED'
        else:output='ORIENTING_PERFORMED'
    elif attempt.action=='INSPECT':
        # An investigation has a real object. An arbitrary administrator's
        # private record is not what a posted notice says, and the actor must
        # identify a particular visible object rather than inspect 'society'.
        public=[notice for notice in notices_present(
                    world,loc,world['clock'])
                if notice['id']==attempt.object_ref]
        if len(public)==1 and not ordinary_actor_visual_access(world,actor,loc):
            status='BLOCKED';output='PUBLIC_NOTICE_NOT_VISUALLY_AVAILABLE'
        elif len(public)==1:
            inspected_public_notice=public[0]
            own_wage_statement=inspect_own_wage_statement(world,aid,loc,inspected_public_notice)
            from .care_compensation import inspect_own_statement
            own_care_statement=inspect_own_statement(world,actor,loc,inspected_public_notice)
            from .dependent_care import inspect_own_care_time
            own_care_time_statement=inspect_own_care_time(world,actor,loc,inspected_public_notice)
            # Only a configured course desk recruits the detached prospective consumer.
            # Ordinary notices remain usable on the incumbent owner runtime.
            if world['sites'][loc].get('prospective_course_statement_notice_ref') is not None:
                from .prospective_course_statement import inspect_own_courses
                own_course_statement=inspect_own_courses(world,actor,loc,inspected_public_notice)
            from .material_provisioning import inspect_stock_input
            stock_input_inspection=inspect_stock_input(world,actor,loc,inspected_public_notice)
            if sum(x is not None for x in (own_care_statement,own_wage_statement,own_care_time_statement,own_course_statement,stock_input_inspection))>1:raise ValueError('AMBIGUOUS_PRIVATE_STATEMENT_DESK')
            if stock_input_inspection is not None:
                status=stock_input_inspection['status'];output=stock_input_inspection['outcome']
                if status!='PERFORMED':inspected_public_notice=None
            elif own_course_statement is not None:
                status=own_course_statement['status'];output=own_course_statement['outcome']
                if status!='PERFORMED':inspected_public_notice=None
            elif own_care_time_statement is not None:
                status=own_care_time_statement['status'];output=own_care_time_statement['outcome']
                if status!='PERFORMED':inspected_public_notice=None
            elif own_care_statement is not None:
                status=own_care_statement['status'];output=own_care_statement['outcome']
                if status!='PERFORMED':inspected_public_notice=None
            elif own_wage_statement is not None:
                status=own_wage_statement['status'];output=own_wage_statement['outcome']
                if status!='PERFORMED':inspected_public_notice=None
            else:
                output='PUBLIC_NOTICE_INSPECTED'
                from .ordinary_occasions import posted_occasion
                advertised=posted_occasion(world,inspected_public_notice)
                if advertised is not None:inspected_occasion_terms=copy(advertised[1])
        else:
            objects=[obj for obj in material_objects_present(world,loc)
                     if obj['id']==attempt.object_ref]
            if len(objects)!=1:
                status='PARTIAL';output='NO_ACTOR_SELECTED_PUBLIC_OBJECT'
            elif (('surface_features' in objects[0] or 'ordinary_handling' in objects[0]) and
                    not ordinary_actor_visual_access(world,actors[aid],loc)):
                status='PARTIAL';output='MATERIAL_SURFACE_NOT_VISUALLY_AVAILABLE'
            else:
                inspected_material_object=objects[0]
                output='VISIBLE_MATERIAL_OBJECT_INSPECTED'
    elif attempt.action=='WAIT':output='INACTION_OR_WAIT'
    else:output='ACT_COMPLETED'
    performed[0]['status']=status
    # Validate the opening material history before the objective clock advances.
    # Actual own support already validates before its independent settlement.
    if bodily_support_receipt is None and not recovery_production_settled:
        from .bodily_vulnerability import history as bodily_material_history
        bodily_material_history(world)
    world['clock']+=1
    opportunity_ref=record_actor_opportunity(world,pending_opportunity,aid,attempt.action,status)
    from .continuity_clock import settle_human_offer_deadlines, settle_meeting_deadlines
    settle_human_offer_deadlines(world)
    settle_meeting_deadlines(world)
    # A receipt may only identify a material claim if this action really
    # produced one; a blocked WORK attempt or a non-employer site does not.
    last_claim=world.get('material_claims',[])[-1] if world.get('material_claims') else None
    claim_ref=(len(world['material_claims']) if ((attempt.action=='WORK' and
               output in ('PRODUCED_GOODS_CONTROLLED_BY_OTHER','PERFORMED_WORK_WITHOUT_AVAILABLE_PRODUCTION_INPUT')) or
               (attempt.action=='SING' and output=='REMUNERATED_CONTRIBUTION_PERFORMED')) and last_claim and
               last_claim['worker']==aid and last_claim['clock']==world['clock']-1
               else None)
    event_summary={'clock':world['clock'],'actor':aid,'action':attempt.action,
                   'target':target,'outcome':output,'status':status,
                   'coactor':partner_attempt.actor if partner_attempt else None,
                   'coactor_action':partner_attempt.action if partner_attempt else None,
                   'object_ref':attempt.object_ref,
                   'material_claim_ref':claim_ref,
                   'institutional_policy_ref':policy_receipt,
                   'social_reproductive_labor_ref':care_labor_receipt,
                   'material_feeding_ref':material_feeding_ref,
                   'future_care_obligation_ref':future_care_obligation_ref,
                   'inspected_public_notice_ref':(
                        inspected_public_notice['id'] if inspected_public_notice else None),
                   'worked_material_object_ref':(
                        worked_material_object.get('object_ref')
                        if worked_material_object else None),
                   'inspected_material_object_ref':(
                        inspected_material_object['id']
                        if inspected_material_object else None),
                   'co_present_not_verified_witnessing':True}
    if controllerless_stock_group_ref is not None:
        event_summary['controllerless_stock_group_ref']=controllerless_stock_group_ref
    if oriented_ambient is not None and status=='PERFORMED':
        event_summary['ambient_feature_ref']=oriented_ambient['ambient_feature_ref']
        if 'ordinary_surface_object_ref' in oriented_ambient:
            event_summary['ordinary_surface_object_ref']=oriented_ambient['ordinary_surface_object_ref']
        if 'material_sound_cue_ref' in oriented_ambient:
            event_summary['oriented_material_sound_cue_ref']=oriented_ambient['material_sound_cue_ref']
    if dependent_care_receipt is not None and status=='PERFORMED':
        event_summary['dependent_care_receipt_ref']=dependent_care_receipt['receipt_ref']
        if dependent_care_receipt.get('offer_cue_ref'):event_summary['dependent_care_offer_cue_ref']=dependent_care_receipt['offer_cue_ref']
        if dependent_care_receipt.get('renewal_ref'):event_summary['dependent_care_renewal_ref']=dependent_care_receipt['renewal_ref']
    if household_support is not None and status=='PERFORMED':event_summary['household_support_ref']=household_support['receipt_ref']
    if earned_cash is not None and status=='PERFORMED':event_summary['earned_household_act_ref']=earned_cash['row']['id']
    if residential_receipt is not None and status=='PERFORMED':event_summary['residential_tenure_ref']=residential_receipt['receipt_ref']
    if occasion_receipt is not None and status=='PERFORMED':
        event_summary['ordinary_occasion_ref']=occasion_receipt['receipt_ref']
        event_summary['ordinary_occasion_site']=loc
    if product_terminal_receipt is not None and status=='PERFORMED':event_summary['ordinary_terminal_ref']=product_terminal_receipt['receipt_ref']
    if title_receipt is not None and status=='PERFORMED':event_summary['ordinary_title_act_ref']=title_receipt['receipt_ref']
    if mobility_ref is not None:event_summary['ordinary_mobility_ref']=mobility_ref
    if ordinary_object_act is not None and status=='PERFORMED':
        event_summary['ordinary_object_act_ref']=ordinary_object_act['receipt']['id']
        if occasion_receipt is not None:
            event_summary['ordinary_occasion_request_ref']=attempt.object_ref
            event_summary['object_ref']=ordinary_object_act['receipt']['object_ref']
            event_summary['target']=ordinary_object_act['receipt']['target']
    if hall_signature_ref is not None:event_summary['hall_petition_signature_ref']=hall_signature_ref
    if artifact_custody is not None and status=='PERFORMED':
        event_summary['artifact_custody_ref']=artifact_custody['custody_ref']
    if practice_opening is not None:
        event_summary['practice_opening_record_ref']=practice_opening['id']
    if opportunity_ref is not None:
        event_summary['obligation_opportunity_ref']=opportunity_ref
    if coactor_material_effect is not None:
        event_summary['coactor_material_effect']=copy(coactor_material_effect)
    if (attempt.action=='BUY_FOOD' and status=='PERFORMED' and output=='FOOD_PURCHASED'
            and last_claim and last_claim.get('kind')=='FOOD_PURCHASE'
            and last_claim.get('buyer')==aid and last_claim.get('clock')==world['clock']-1):
        event_summary['material_purchase_basis']=copy(last_claim)
    if ensemble_occurrence:
        event_summary['ensemble_occurrence_ref']=ensemble_occurrence
        event_summary['ensemble_contributions']=copy(performed)
    if actual_meeting_ref is not None:
        event_summary['meeting_ref']=actual_meeting_ref
        event_summary['human_meeting_event_ref']=human_vocal['user_event_ref']
        if attempt.action=='COUNTER_MEETING':
            from .continuity_clock import meeting_record
            event_summary['counter_meeting_ref']=meeting_record(world,actual_meeting_ref)['counter_meeting_ref']
    if human_vocal is not None and output == 'JOINT_ACTIVITY_PERFORMED':
        event_summary[{'OFFER_FEED':'human_food_offer_event_ref','WAIT':'human_quiet_event_ref'}.get(
                      human_vocal.get('operation'),'human_vocal_event_ref')] = human_vocal['user_event_ref']
    if human_signal_prefix:
        event_summary['human_directed_signal_prefix_performed']=True
    if human_vocal is not None and output=='PARTICULAR_HUMAN_FOOD_OFFER_REFUSED':
        event_summary['human_food_offer_refused_event_ref']=human_vocal['user_event_ref']
    # Objective event audit contains the real resolution, but public history
    # must not publish the actor's private financial/material explanation.
    # A blocked act is observable as an unfinished attempt, not an accounting diagnosis.
    perceptible_outcome=(output if status=='PERFORMED' else 'ATTEMPT_NOT_COMPLETED')
    if attempt.action in DEPENDENT_CARE_OPERATIONS and status=='PERFORMED':
        perceptible_outcome='ORDINARY_CARE_ARRANGEMENT_ACTIVITY'
    if attempt.action in RESIDENCE_OPERATIONS and status=='PERFORMED':
        perceptible_outcome='ORDINARY_RESIDENTIAL_ACTIVITY_PERFORMED'
    if attempt.action in EARNED_CASH_OPERATIONS and status=='PERFORMED':
        perceptible_outcome='ORDINARY_HOUSEHOLD_ACTIVITY_PERFORMED'
    if attempt.action in HOUSEHOLD_OPERATIONS and status=='PERFORMED':
        perceptible_outcome='ORDINARY_HOUSEHOLD_ACTIVITY_PERFORMED'
    if attempt.action=='REST' and output=='JOINT_ACTIVITY_PERFORMED':
        # A visible resting body does not reveal a shared occasion.
        perceptible_outcome='BODY_RESTED'
    if output=='REMUNERATED_CONTRIBUTION_PERFORMED':
        # A public sound does not disclose a private wage transfer.
        perceptible_outcome='SING_PERFORMED'
    if ensemble_occurrence:
        # Perceiving the principal alone does not reveal which others
        # responded. Each additional contribution has a separate sign.
        perceptible_outcome='SING_PERFORMED'
    if selected_self_meal_receipt is not None:
        # The objective debit is not another person's view of the meal.
        event_summary['selected_self_meal_receipt']=selected_self_meal_receipt
        perceptible_outcome='ATE_FOOD'
    public_event={k:v for k,v in event_summary.items() if k not in ('selected_self_meal_receipt','material_purchase_basis','ensemble_contributions','coactor_material_effect','obligation_opportunity_ref','practice_opening_record_ref','ordinary_mobility_ref','household_support_ref','dependent_care_receipt_ref')}
    public_event['outcome']=perceptible_outcome
    world['public_history'].append(public_event)
    if controllerless_stock_group_ref is not None:
        from .material_provisioning import actual_controllerless_stock_beat
        if actual_controllerless_stock_beat(world,aid,world['clock']) is None:
            raise ValueError('STOCK_DETAILED_EVENT_SETTLEMENT_DIVERGENCE')
    if care_labor_receipt is not None:
        from .dependent_care import history as validate_dependent_care
        validate_dependent_care(world)
    from .bodily_vulnerability import settle_work_beat,history as bodily_material_history
    bodily_rows=settle_work_beat(world,actors,event_summary,loc)
    if bodily_rows:event_summary['bodily_material_effect_refs']=[x['id'] for x in bodily_rows]
    if bodily_support_receipt is not None and status=='PERFORMED':event_summary['bodily_material_effect_refs']=[bodily_support_receipt['receipt_ref']]
    # A trained remunerated contribution is already materially settled at
    # this clock. Complete its exact event/sign linkage before the same
    # clock's independently due household allocation reads that source.
    # All other actions preserve their existing common boundary ordering.
    contribution_boundary=(output=='REMUNERATED_CONTRIBUTION_PERFORMED' and claim_ref is not None)
    if not contribution_boundary:settle_finite_hall_window(world)
    bodily_material_history(world)
    # New cues are actual public world consequences, not actor introspection.
    # World effects persist even when no participant currently perceives them.
    # Public, witness-accessible sign is not a world-audit report. A refused
    # purchase, for example, does not reveal the purchaser's account deficit.
    if (human_signal_prefix and status=='PERFORMED'
            and output=='JOINT_ACTIVITY_PERFORMED'
            and material_feeding_ref is not None
            and human_vocal is not None and human_vocal.get('operation')=='OFFER_FEED'):
        # A real material settlement can have a visible sign independent of
        # the concurrent signal. Preserve the existing primary cue as LAST
        # for the CO experience reader. This extra sign is scoped to the
        # giver's current encounter, not a disclosure to every bystander.
        transfer_sign=add_cue(world,'performed_human_food_transfer',
            ['material_transfer'],location=loc,modality='visual',
            description='Offered food is taken.',source_actor=aid,private_to=target)
        transfer_sign['material_feeding_ref']=material_feeding_ref
        transfer_sign['human_offer_event_ref']=human_vocal['user_event_ref']
        event_summary['human_food_transfer_cue_ref']=transfer_sign['id']
        public_event['human_food_transfer_cue_ref']=transfer_sign['id']
    if attempt.action=='OFFER_ORDINARY_OCCASION' and occasion_receipt is not None and status=='PERFORMED':
        row=world['ordinary_occasion_history'][-1]
        terms=add_cue(world,'addressed_ordinary_occasion_offer',['ordinary_occasion_offer'],location=loc,
            modality='auditory',private_to=target,source_actor=aid,description='An invitation to an ordinary occasion.',
            lasting_ticks=0)
        from .ordinary_occasions import occasion_terms
        terms.update(ordinary_occasion_offer_ref=row['id'],occasion_terms=occasion_terms(row))
        if row.get('counteroffer_of') is not None:terms['occasion_predecessor_ref']=row['counteroffer_of']
        event_summary['occasion_offer_cue_ref']=terms['id'];public_event['occasion_offer_cue_ref']=terms['id']
    if attempt.action in ('ACCEPT_ORDINARY_OCCASION','DECLINE_ORDINARY_OCCASION') and occasion_receipt is not None and status=='PERFORMED':
        row=next(x for x in world['ordinary_occasion_history'] if x['id']==occasion_receipt['receipt_ref'])
        response=add_cue(world,'addressed_ordinary_occasion_response',['ordinary_occasion_response'],location=loc,
            modality='auditory',private_to=target,source_actor=aid,description='A response to an ordinary invitation.')
        response.update(ordinary_occasion_offer_ref=row['offer_ref'],ordinary_occasion_response_ref=row['id'],occasion_response=row['operation'])
        event_summary['occasion_response_cue_ref']=response['id'];public_event['occasion_response_cue_ref']=response['id']
    if attempt.action=='OFFER_OBJECT_TITLE' and title_receipt is not None and status=='PERFORMED':
        row=world['material_objects'][attempt.object_ref]['ordinary_title_history'][-1]
        terms=add_cue(world,'addressed_object_title_offer',['object_title_offer'],location=loc,
            modality='visual',private_to=target,source_actor=aid,
            description='A particular object is offered for '+str(row['price'])+'.')
        terms.update(material_object_ref=attempt.object_ref,ordinary_title_act_ref=row['id'],
            offered_price=row['price'],not_acceptance_or_private_motive=True)
        event_summary['title_offer_terms_cue_ref']=terms['id'];public_event['title_offer_terms_cue_ref']=terms['id']
    if ensemble_occurrence:
        # Source-specific signs precede the principal sign, which remains
        # last for inherited visitor readers. No other's private selection.
        for row in performed[1:]:
            if row['status']!='PERFORMED':continue
            cue=add_cue(world,'performed_ensemble_'+row['action'].lower(),
                ['ensemble_contribution',row['action'].lower()],location=loc,
                modality='auditory' if row['action']=='SING' else 'visual',
                description='An actual '+row['action'].lower()+' contribution.',
                source_actor=row['actor'])
            cue['ensemble_occurrence_ref']=ensemble_occurrence
    if (partner_attempt is not None and partner_valid and status=='PERFORMED'
            and partner_attempt.action in COOPERATIVE.get(attempt.action,())):
        # Source-specific outward occurrence for the independent contribution.
        # It is not the other actor's private purpose or an assertion of uptake.
        response_sign=add_cue(world,'performed_'+partner_attempt.action.lower(),
            [partner_attempt.action.lower(),'independent_coactor_contribution'],
            location=loc,modality='auditory' if partner_attempt.action in ('SING','SPEAK') else 'visual',
            source_actor=partner_attempt.actor,
            description='An actual '+partner_attempt.action.lower()+' contribution.')
        if partner_attempt.action in ('CARE','FEED'):
            response_sign['actor_accessible_target_ref']=aid
            response_sign['public_person_directed_act_not_private_intention']=True
        if practice_opening is not None:
            # The outward contribution carries a bounded institutional sign,
            # not private charter/position audit or asserted comprehension.
            response_sign['tags']+=['institutional_practice_opening']
            response_sign['description']='An actual contribution opens a period of practice.'
            response_sign['actor_accessible_target_ref']=aid
        coactor_contribution_cue_refs.append(response_sign['id'])
        event_summary['coactor_contribution_cue_refs']=coactor_contribution_cue_refs
        public_event['coactor_contribution_cue_refs']=copy(coactor_contribution_cue_refs)
    if attempt.action=='CARE' and status=='PERFORMED' and world['sites'][loc].get('direct_care_contact') is not None:
        from .bodily_care_contact import retain_direct_contact
        contact_ref=retain_direct_contact(world,event_summary,loc)
        if contact_ref:event_summary['care_contact_cue_ref']=contact_ref
    if ordinary_object_act is not None and status=='PERFORMED':
        from .material_objects import emit_ordinary_material_sound
        obj=world['material_objects'][ordinary_object_act['receipt']['object_ref']]
        acoustic=emit_ordinary_material_sound(world,obj,ordinary_object_act['receipt']['id'])
        if acoustic is not None:
            event_summary['material_sound_cue_ref']=acoustic['id'];public_event['material_sound_cue_ref']=acoustic['id']
    # The public departure sign remains the primary MOVE occurrence.
    # A successful actor-elected public destination course presents a bounded
    # private visual arrival sign. Conserve inherited MOVE semantics outside
    # this exact scope, including externally injected movement.
    arrival_sign=None
    arrival_selection=attempt.practical_selection.get('selected_public_destination_analytic_only')
    if (attempt.action=='MOVE' and status=='PERFORMED' and output=='MOVED'
            and attempt.intention=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            and isinstance(arrival_selection,dict) and arrival_selection.get('actor')==aid
            and arrival_selection.get('world_request')=={'operation':'MOVE','addressed_party_ref':None,'material_object_ref':attempt.object_ref}
            and world['positions'].get(aid)==attempt.object_ref and loc!=attempt.object_ref):
        arrival_sign=add_cue(world,'performed_move',['move','arrival'],
            location=attempt.object_ref,modality='visual',private_to=aid,
            source_actor=aid,description='Arrival in the present setting.')
        event_summary['own_arrival_cue_ref']=arrival_sign['id']
        public_event['own_arrival_cue_ref']=arrival_sign['id']
    if stock_input_inspection is not None and status=='PERFORMED':
        from .material_provisioning import stock_input_description
        sign=add_cue(world,'performed_inspect',['inspect','public_notice','local_stock_input_inquiry'],
            location=loc,modality='visual',private_to=aid,source_actor=aid,description=stock_input_description(stock_input_inspection))
        sign.update(public_notice_ref=stock_input_inspection['notice_ref'],stock_input_inspection=copy(stock_input_inspection))
    elif own_course_statement is not None and status=='PERFORMED':
        from .prospective_course_statement import description
        event_summary['own_course_statement_analyst_only']=copy(own_course_statement)
        sign=add_cue(world,'performed_inspect',['inspect','public_notice','own_course_inquiry'],
            location=loc,modality='visual',private_to=aid,source_actor=aid,description=description(own_course_statement))
        sign.update(public_notice_ref=own_course_statement['notice_ref'],own_course_statement=copy(own_course_statement),world_rule_truth_not_inferred_from_public_text=True)
    elif own_care_time_statement is not None and status=='PERFORMED':
        from .dependent_care import care_time_description
        event_summary['own_care_time_statement_analyst_only']=copy(own_care_time_statement)
        sign=add_cue(world,'performed_inspect',['inspect','public_notice','care_time_inquiry'],
            location=loc,modality='visual',private_to=aid,source_actor=aid,description=care_time_description(own_care_time_statement))
        sign.update(public_notice_ref=own_care_time_statement['notice_ref'],own_care_time_statement=copy(own_care_time_statement),world_rule_truth_not_inferred_from_public_text=True)
    elif own_care_statement is not None and status=='PERFORMED':
        from .care_compensation import statement_description
        event_summary['own_care_compensation_statement_analyst_only']=copy(own_care_statement)
        sign=add_cue(world,'performed_inspect',['inspect','public_notice','care_compensation_inquiry'],
            location=loc,modality='visual',private_to=aid,source_actor=aid,
            description=statement_description(own_care_statement))
        sign.update(public_notice_ref=own_care_statement['notice_ref'],own_care_compensation_statement=copy(own_care_statement),
            world_rule_truth_not_inferred_from_public_text=True)
    elif own_wage_statement is not None and status=='PERFORMED':
        # The source-bound inquiry is an actual own sensory receipt, not
        # the entire accounting archive or a public statement about income.
        event_summary['own_wage_statement_analyst_only']=copy(own_wage_statement)
        sign=add_cue(world,'performed_inspect',
            ['inspect','public_notice','own_wage_statement',
             'repaid_arrears:'+own_wage_statement['repaid_arrears'],
             'outstanding_arrears:'+own_wage_statement['outstanding_arrears']],
            location=loc,modality='visual',private_to=aid,source_actor=aid,
            description='Own wage statement: repaid arrears '+own_wage_statement['repaid_arrears']+
                        '; outstanding arrears '+own_wage_statement['outstanding_arrears']+'.')
        sign['public_notice_ref']=own_wage_statement['notice_ref']
        sign['world_rule_truth_not_inferred_from_public_text']=True
    elif inspected_public_notice is not None:
        # The personally received cue contains only what the institution
        # actually put on its public notice, not its private causal archive.
        # No separate second cue replaces the selected event cue in the
        # actor-specific experienced-event projection.
        terms=inspected_public_notice.get('public_terms',[])
        if type(terms) is not list or any(type(t) is not str for t in terms):
            raise ValueError('PUBLIC_NOTICE_INVALID_TERMS')
        sign=add_cue(world,'performed_inspect',
            ['inspect','public_notice']+terms,
            location=loc,modality='visual',private_to=aid,
            description=inspected_public_notice.get(
                'public_text','PUBLIC_NOTICE_WITHOUT_TEXT'),
            source_actor=aid)
        sign['public_notice_ref']=inspected_public_notice['id']
        if inspected_occasion_terms is not None:sign['public_occasion_terms']=inspected_occasion_terms
        sign['world_rule_truth_not_inferred_from_public_text']=True
    elif oriented_ambient is not None:
        # The performed orienting act receives one present physical quality;
        # no felt meaning, recognition, lexical concept or acquired skill.
        sign=add_cue(world,'performed_orient',['orient','ambient_condition','ambient_'+oriented_ambient['modality']],
            location=loc,modality=oriented_ambient['modality'],private_to=aid,source_actor=aid,
            threshold=oriented_ambient['threshold'],description=oriented_ambient['ambient_quality'])
        sign.update(ambient_feature_ref=oriented_ambient['ambient_feature_ref'],ambient_quality=oriented_ambient['ambient_quality'],
                    not_lexical_comprehension_or_subjective_value=True)
        if 'ordinary_surface_object_ref' in oriented_ambient:
            sign.update(ordinary_surface_object_ref=oriented_ambient['ordinary_surface_object_ref'],
                ordinary_surface_features=copy(oriented_ambient['ordinary_surface_features']))
        if 'material_sound_cue_ref' in oriented_ambient:
            sign['material_sound_cue_ref']=oriented_ambient['material_sound_cue_ref']
    elif inspected_material_object is not None:
        # The actor sees apparent condition, not title, production class,
        # source labor, all past repairs or another person's private meaning.
        condition=inspected_material_object['condition']
        appearance=apparent_material_condition(condition)
        sign=add_cue(world,'performed_inspect',
            ['inspect','material_object',appearance],
            location=loc,modality='visual',private_to=aid,
            description='visible material appearance: '+appearance,
            source_actor=aid)
        sign['material_object_ref']=inspected_material_object['id']
        sign['public_appearance_not_complete_object_history']=True
        features=ordinary_surface(world,inspected_material_object,close=True)
        if features:
            sign['material_surface_features']=features
            sign['tags']+=ordinary_surface_tags(features)
            sign['description']+='; '+ordinary_surface_text(features)
        arrangement=ordinary_arrangement(world,inspected_material_object,close=True)
        if arrangement:
            sign['ordinary_material_arrangement']=arrangement
            sign['tags']+=ordinary_arrangement_tags(arrangement)
            sign['description']+=ordinary_arrangement_text(arrangement)
    else:
        sign=add_cue(world,'performed_'+attempt.action.lower(),
                [attempt.action.lower(),perceptible_outcome.lower()],
                location=loc,modality='auditory' if attempt.action in (
                    'SING','SPEAK','SIGNAL','ASK') else 'visual',
                description=perceptible_outcome,source_actor=aid)
        if output=='PARTICULAR_HUMAN_FOOD_OFFER_REFUSED':
            # A bounded outward refusal, not an utterance or attitude.
            sign['human_food_offer_refused_event_ref']=human_vocal['user_event_ref']
            event_summary['human_food_refusal_cue_ref']=sign['id']
            public_event['human_food_refusal_cue_ref']=sign['id']
        if human_signal_prefix:
            sign['human_directed_signal_prefix_performed']=True
            event_summary['human_directed_signal_cue_ref']=sign['id']
            public_event['human_directed_signal_cue_ref']=sign['id']
        if title_receipt is not None and status=='PERFORMED':
            sign['material_object_ref']=attempt.object_ref
            sign['ordinary_title_act_ref']=title_receipt['receipt_ref']
        if artifact_custody is not None and status=='PERFORMED':
            sign['material_object_ref']=attempt.object_ref
            sign['tags']+=['actual_artifact_custody_act']
        if worked_material_object and worked_material_object.get('object_ref'):
            sign['material_object_ref']=worked_material_object['object_ref']
            sign['actor_sensed_object_not_full_object_provenance']=True
            if status=='PERFORMED' and attempt.action=='REPAIR':
                # Actual visible change, not the private technique, controller,
                # numerical condition or an assertion of acquired mastery.
                before=apparent_material_condition(worked_material_object['condition_prior'])
                after=apparent_material_condition(worked_material_object['condition_after'])
                sign['material_appearance_before']=before
                sign['material_appearance_after']=after
                sign['actual_visible_repair_demonstration']=True
                sign['tags']+=['material_repair_demonstration',after]
        if (attempt.action=='SPEAK' and status=='PERFORMED'
                and output=='SPEECH_WITH_PRESENT_MATERIAL_OBJECT'):
            # In the objective world this speaker enacted speech in the
            # presence of a particular visible material thing. A listener
            # may hear the public sign; no actual lexical token, original
            # message, teaching motive or lexical competence is inferred.
            sign['material_object_ref']=attempt.object_ref
            sign['actual_spoken_object_demonstration']=True
            sign['spoke_about_material_object_without_encoded_word']=True
            sign['unobserved_semantic_content']='NOT_RECONSTRUCTED'
            sign['tags']+=['public_object_reference','object_present']
        if (attempt.action=='SIGNAL' and status=='PERFORMED'
                and partner_attempt is not None and partner_valid
                and partner_attempt.action in ('CARE','FEED')
                and output=='JOINT_ACTIVITY_PERFORMED'):
            # An actual particular-person coaction can be a publicly
            # perceptible part of this event without revealing the responder's
            # underlying motive, lasting disposition or private mind. This
            # sourcefree visibility approximation remains revisable.
            sign['actor_accessible_care_responder_ref']=partner_attempt.actor
            sign['actual_independent_care_response_not_a_motive']=True
            sign['not_automatic_actor_conscious_identification']=True
        if (attempt.action=='SIGNAL' and status=='PERFORMED'
                and partner_attempt is not None and partner_valid
                and partner_attempt.action=='SPEAK'
                and output=='JOINT_ACTIVITY_PERFORMED'):
            # The other person independently answered this particular
            # nonverbal call with speech. This supplies a real auditory
            # coordination occasion; it does NOT disclose a word, dictate
            # the listener's interpretation or teach a language instantly.
            sign['actor_accessible_speech_responder_ref']=partner_attempt.actor
            sign['actual_independent_speech_response']=True
            sign['spoken_content']='NOT_CAPTURED_OR_RECONSTRUCTED'
            sign['vocal_interchange_not_lexical_comprehension']=True
    if status=='PERFORMED' and attempt.action=='CARRY_CHILD':
        sign['actor_accessible_target_ref']=target
        sign['public_person_directed_act_not_private_intention']=True
        sign['description']='An adult carries a child into this place.'
        sign['tags']=['dependent_transport','bodily_relocation']
    if status=='PERFORMED' and attempt.action=='SPEAK':
        cadence=realized_vocal_cadence(actors[aid],attempt,loc)
        if cadence is not None:
            sign['vocal_cadence']=cadence
            sign['description']=CADENCES[cadence]
            sign['tags'].append('vocal_cadence:'+cadence.lower())
    if ordinary_object_act is not None and status=='PERFORMED':
        sign['material_object_ref']=ordinary_object_act['receipt']['object_ref']
        sign['ordinary_object_act_ref']=ordinary_object_act['receipt']['id']
        features=ordinary_glance_features(ordinary_object_act['visible_features'])
        sign['material_surface_features']=features
        sign['tags']+=ordinary_surface_tags(features)
        sign['description']='An object is changed; '+ordinary_surface_text(features)+'.'
    if attempt.action=='REST' and output=='JOINT_ACTIVITY_PERFORMED' and human_vocal is not None:
        sign['human_quiet_event_ref']=human_vocal['user_event_ref']
        sign['quiet_company_not_shared_affect']=True
    # R26: world-owned, actually performed person-directed conduct has an
    # objective two-person history even when neither party interprets it alike.
    # Give *eligible* witnesses the target identity, not the target's mind,
    # relational meaning, consent, or a privileged explanation of this act.
    if (status=='PERFORMED' and attempt.action in ('CARE','FEED','IMPOSE','USE_BODILY_SUPPORT')
            and type(target) is str and target in actors and target!=aid
            and world['positions'].get(target)==loc):
        field=_field(world,aid,target)
        field['history'].append({
            'clock':world['clock'],'actor':aid,'target':target,
            'operation':attempt.action,'performed_status':'PERFORMED',
            'not_consent_or_private_psychological_meaning':True,
            'grade':'SOURCEFREE_RESEARCH_PROVISIONAL'})
        sign['actor_accessible_target_ref']=target
        sign['public_person_directed_act_not_private_intention']=True
    if ensemble_occurrence:
        sign['ensemble_occurrence_ref']=ensemble_occurrence
        sign['ensemble_contribution_not_shared_intention']=True
    if output=='REMUNERATED_CONTRIBUTION_PERFORMED' and claim_ref is not None:
        row=world['material_claims'][claim_ref-1]
        # This explicitly modeled settlement presents the worker with a
        # private receipt, not an inferred recognition of the institution.
        receipt=add_cue(world,'own_contribution_payment',
            ['own_contribution_payment','paid:'+str(row['wage']),'due:'+str(row['wage_due']),'unpaid:'+str(row['wage_unpaid']),'historically_bound_contribution_payment'],
            location=loc,modality='visual',private_to=aid,source_actor=aid,
            description='Own contribution statement: paid '+str(row['wage'])+'; due '+str(row['wage_due'])+'; unpaid '+str(row['wage_unpaid'])+'.')
        receipt.update(wage_claim_index=claim_ref,own_contribution_amounts={'paid':row['wage'],'due':row['wage_due'],'unpaid':row['wage_unpaid']},
                       acquired_contribution_basis_ref=row['actual_acquired_contribution_basis']['id'])
        event_summary['own_contribution_payment_cue_ref']=public_event['own_contribution_payment_cue_ref']=receipt['id']
    # Explicit source identity survives unrelated same-clock transport tails.
    event_summary['primary_occurrence_cue_ref']=sign['id']
    public_event['primary_occurrence_cue_ref']=sign['id']
    if contribution_boundary:
        settle_finite_hall_window(world)
        bodily_material_history(world)
    from .earned_household_cash import payment_sign, terms_sign, history as earned_cash_history
    if attempt.action=='WORK' and status=='PERFORMED' and claim_ref is not None:
        pay_ref=payment_sign(world,aid,claim_ref,loc)
        if pay_ref:event_summary['earned_payment_cue_ref']=public_event['earned_payment_cue_ref']=pay_ref
    if earned_cash is not None and status=='PERFORMED':
        terms_ref=terms_sign(world,earned_cash['row'])
        if terms_ref:event_summary['earned_terms_cue_ref']=public_event['earned_terms_cue_ref']=terms_ref
        from .earned_payment_review import review_sign
        review_ref=review_sign(world,earned_cash['row'])
        if review_ref:event_summary['earned_review_cue_ref']=public_event['earned_review_cue_ref']=review_ref
        from .standing_earned import settlement_review_sign
        standing_ref=settlement_review_sign(world,earned_cash['row'])
        if standing_ref:event_summary['earned_standing_review_cue_ref']=public_event['earned_standing_review_cue_ref']=standing_ref
        earned_cash_history(world)
    if arrival_sign is not None:arrival_sign['departure_occurrence_cue_ref']=sign['id']
    if stock_input_inspection is not None and status=='PERFORMED':
        from .material_provisioning import retain_stock_input_inspection
        retain_stock_input_inspection(world,stock_input_inspection,sign)
    if stock_shortage is not None:
        from .material_provisioning import retain_stock_shortage
        retain_stock_shortage(world,stock_shortage,event_summary,sign)
    if work_obstruction is not None:
        from .labor_dependency import retain_work_obstruction
        retain_work_obstruction(world,work_obstruction,event_summary,sign)
    witnesses=[a for a in actors if world['positions'].get(a)==loc]
    # World-level efficacy is NOT the actor's own explanatory model. Even an
    # independently authored coactor response does not make the principal's
    # body an owner of the jointly produced power. Preserve actual
    # participation and objective permissions as distinct analytic fields.
    genuinely_joined=(
        [partner_attempt.actor] if (
            partner_attempt and partner_valid and
            attempt.action in COOPERATIVE and
            partner_attempt.action in COOPERATIVE[attempt.action] and
            status=='PERFORMED') else [])
    if ensemble_occurrence:
        genuinely_joined.extend(row['actor'] for row in performed[1:]
                               if row['status']=='PERFORMED' and row['action']!='REFUSE')
    if human_vocal is not None and output == 'JOINT_ACTIVITY_PERFORMED':
        genuinely_joined.append(human_vocal['visitor_ref'])
    arrangement=objective_arrangement(
        actors[aid],world,attempt.action,loc,
        actual_other_participants=genuinely_joined)
    return Resolution(status,performed,
        {'event':event_summary,
         'sourcefree_objective_efficacy_arrangement_analyst_only':arrangement},
        effects,witnesses,output)


def _neutral_response(candidate, invited, requester):
    """WAIT selected by the independent planner means no joint contribution.

    It is a prospective decision, not a performed WAIT, explicit refusal,
    or claim that the Other perceived the invitation. Never settle its body
    or attribute the principal's purpose to this actor on that basis.
    """
    return (isinstance(candidate,Attempt) and candidate.actor==invited
            and candidate.action=='WAIT' and candidate.target in (None,requester)
            and candidate.object_ref is None
            and candidate.intention=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            and not candidate.purpose_selection.get('project_ids')
            and not candidate.practical_selection.get('selected_project_refs'))


class IndependentWorldAuthority:
    """Research world entrypoint: independently plan any prospective coactor.

    A caller may request a joint activity by targeting another actor. It may NOT
    supply that actor's voluntary response, a consent Boolean, or a forged
    attempt receipt. The decision is issued by the owner's registered policy
    from the other actor's own committed state. This is an API trust boundary,
    not an OS/Python security sandbox against malicious in-process callers.
    """
    def __init__(self, coactor_planner):
        if not callable(coactor_planner):raise TypeError('QUALIFIED_COACTOR_PLANNER_REQUIRED')
        self.__planner=coactor_planner

    def resolve(self,world,actors,principal:Attempt, *, committed_human_event=None):
        if principal.actor not in actors:raise ValueError('UNREGISTERED_ACTOR')
        partner=None;policy_receipt=None
        ensemble=[]
        invitation=principal.practical_selection.get('selected_ensemble_invitation')
        if invitation is not None:
            from dataclasses import replace
            from .constitution import actor_access
            loc=world['positions'][principal.actor]
            accessible=sorted({q['source_actor'] for q in actor_access(actors[principal.actor],world).cues
                            if q.get('kind')=='coactor_present' and q.get('source_actor') in actors})
            invitees=invitation.get('invited_actor_refs')
            if (principal.action!='SING' or principal.target is not None or principal.object_ref is not None
                    or principal.intention!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                    or invitation.get('clock')!=world['clock'] or invitation.get('location')!=loc
                    or invitation.get('option_ref')!=principal.practical_selection.get('option_id')
                    or invitees!=accessible or not 2<=len(accessible)<=4):
                raise ValueError('ENSEMBLE_INVITATION_NOT_CURRENT')
            dispositions=[]
            if (eligible(actors[principal.actor]['body'],'SING')[0]
                    and evaluate_material_conjunction(world,principal.actor,loc,'SING')['decision'] not in ('BLOCKED','UNRESOLVED')):
                for other in invitees:
                    path=recursive_encounter_channels(world,other,principal.actor,loc)
                    if (path is not None and not path['audible']) or actors[other]['body']['sensor']<.05:
                        dispositions.append({'actor':other,'status':'INVITATION_NOT_SENSORILY_QUALIFIED'})
                        continue
                    request=replace(principal,target=other,practical_selection={
                        **principal.practical_selection,'ensemble_response_request':True})
                    candidate=self.__planner(request,copy(world),copy(actors))
                    if _neutral_response(candidate,other,principal.actor):
                        dispositions.append({'actor':other,'status':'INDEPENDENT_NONPARTICIPATION',
                            'actor_state_hash':digest(actors[other]),
                            'no_performed_wait_or_refusal_inferred':True})
                        continue
                    if (not isinstance(candidate,Attempt) or candidate.actor!=other
                            or candidate.target!=principal.actor or candidate.action not in COOPERATIVE['SING']|{'REFUSE'}
                            or candidate.intention!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'):
                        raise ValueError('ENSEMBLE_INDEPENDENT_POLICY_INVALID')
                    ensemble.append(candidate)
                    dispositions.append({'actor':other,'status':'INDEPENDENT_ATTEMPT',
                        'actor_state_hash':digest(actors[other]),'action':candidate.action})
            policy_receipt={'ensemble_attempts':[x.document() for x in ensemble],
                'invitation_dispositions':dispositions,'world_state_hash':digest(world),
                'policy_grade':'SOURCEFREE_INDEPENDENT_PLURAL_PROSPECTIVE'}
        if (invitation is None and principal.action in COOPERATIVE and principal.target in actors
                and principal.target!=principal.actor and
                world['positions'].get(principal.actor)==world['positions'].get(principal.target)
                and eligible(actors[principal.actor]['body'],principal.action)[0]
                and evaluate_material_conjunction(world,principal.actor,
                    world['positions'][principal.actor],principal.action)['decision']
                    not in ('BLOCKED','UNRESOLVED')):
            candidate=self.__planner(principal,copy(world),copy(actors))
            if not isinstance(candidate,Attempt) or candidate.actor!=principal.target:
                raise ValueError('INDEPENDENT_COACTOR_POLICY_INVALID')
            if _neutral_response(candidate,principal.target,principal.actor):
                policy_receipt={'coactor':candidate.actor,'action':None,
                    'disposition':'INDEPENDENT_NONPARTICIPATION',
                    'actor_state_hash':digest(actors[candidate.actor]),
                    'world_state_hash':digest(world),
                    'no_performed_wait_or_refusal_inferred':True,
                    'policy_grade':'SOURCEFREE_INDEPENDENT_ACTOR_PROSPECTIVE'}
            else:
                if candidate.action not in COOPERATIVE[principal.action]|{'REFUSE'}:
                    raise ValueError('INDEPENDENT_COACTOR_NOT_ELIGIBLE_TO_JOIN')
                if candidate.target!=principal.actor:
                    raise ValueError('INDEPENDENT_COACTOR_TARGET_MISMATCH')
                ok,reason=eligible(actors[candidate.actor]['body'],candidate.action)
                if not ok:raise ValueError('COACTOR_BODILY_INELIGIBLE:'+reason)
                partner=candidate
                policy_receipt={'coactor':partner.actor,'action':partner.action,
                    'actor_state_hash':digest(actors[partner.actor]),
                    'world_state_hash':digest(world),'plan_basis':copy(partner.basis),
                    'policy_grade':'SOURCEFREE_INDEPENDENT_ACTOR_PROSPECTIVE'}
        human_vocal = (qualified_human_vocal_receipt(
            world, actors[principal.actor], principal, committed_human_event)
            if committed_human_event is not None else None)
        out=_resolve_untrusted_core(world,actors,principal,partner,human_vocal=human_vocal,
                                    ensemble_attempts=ensemble)
        return out,partner,policy_receipt


def resolve(*args,**kwargs):
    """Deprecated direct function: solo only. The trusted research runtime
    uses IndependentWorldAuthority with an installed other-actor policy.
    """
    attempt=args[2] if len(args)>=3 else kwargs.get('attempt')
    if (kwargs.get('committed_human_event') is not None or kwargs.get('human_vocal') is not None
            or kwargs.get('partner_attempt') is not None or kwargs.get('ensemble_attempts')
            or len(args)>=4 and args[3] is not None
            or isinstance(attempt,Attempt) and attempt.practical_selection.get('selected_ensemble_invitation')):
        raise ValueError('DIRECT_COACTOR_BYPASS_REFUSED')
    return _resolve_untrusted_core(*args,**kwargs)
