"""Pass 3 authoritative runtime uniting DunyaPass3Runtime, ParticipantP3, EncounterPlannerP3, SparseSemanticBoundaryP3, and zero-leak ProductSurface witnessing."""
from copy import deepcopy
from dataclasses import asdict
from functools import lru_cache
import json
import sqlite3

from astra_engage_iii import CoverMask, ParticipantP3, SomaticEnvelopeP3, StrainVector
from dunya_i.smr_household import initialize_smr_dunya_household
from dunya_i.transaction import (
    DunyaRuntime as Control,
    _apply_surface_marks as _base_apply_marks,
    _somatic_changes_tuple,
    _strain_triple,
)
from germ import Result, View, digest
from material import axes, changes, field
from um_sorok_organism.bodily_care_contact import project_direct_contact
from um_sorok_organism.institutional_lifecycle import entry_allowed, phase_at, settle_boundary
from um_sorok_organism.organism import apply_body, eligible
from um_sorok_organism.types import Attempt as NativeAttempt, stable_id
from um_sorok_organism.world import IndependentWorldAuthority, add_cue

from .encounter_p3 import EncounterPlannerP3
from .ledger import AUTH, Conflict, Ledger, request_for
from .organism_p3 import enforce_existential_and_kappa_floors
from .room import SituationBuilderP3 as S, episode_p3, perceptual_product_surface, surface_bounds
from .semantic_p3 import SparseSemanticBoundaryP3

MEAL = {'nutrition': 500}
INTENT = 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
SUPPORTED_MEDIA = frozenset({'graphite', 'linen', 'warp', 'links'})


def save_p3(actor: dict, p: ParticipantP3) -> None:
    actor['dunya_participant'] = dict(implementation=AUTH, format=2, **p.trace.export())


def load_p3(actor: dict) -> ParticipantP3:
    from astra_engage_iii.chronicle import Chronicle
    record = actor['dunya_participant']
    if record['implementation'] != AUTH:
        raise ValueError('UNKNOWN_PERSON')
    if record.get('format') == 2:
        base = record['legacy']
        if base is not None and 'format' in base:
            raise ValueError('NESTED_BASE')
        p = load_p3({'dunya_participant':base}) if base else ParticipantP3()
        p.trace.replay(record['operations'])
        if digest([p.state(),asdict(p.somatic)]) != record['check']:
            raise ValueError('COLD_PARTICIPANT_MISMATCH')
        return p
    # The old reader is confined to the frozen prefix. Never decorate its earlier
    # decisions with the somatic state of a later continuation.
    p = ParticipantP3.replay(
        record['log'],
        record.get('periods', ()),
        roots=record.get('roots', ()),
        somatic_dict=record.get('somatic'),
    )
    if 'somatic' in record and record['somatic']:
        p.somatic = SomaticEnvelopeP3(
            **{
                k: (dict(v) if k == 'co_subjectivity' else v)
                for k, v in record['somatic'].items()
            }
        )
    if record.get('cover_log'):
        p.cover_log = deepcopy(record['cover_log'])
    if record['implementation'] != AUTH or record['replay_digest'] != digest(p.state()):
        raise ValueError('COLD_PARTICIPANT_MISMATCH')
    p.trace = p.germ.trace = Chronicle(p, deepcopy(record))
    return p


@lru_cache(maxsize=1)
def _formation_p3():
    seed, _ = initialize_smr_dunya_household(':memory:')
    try:
        w = seed.ledger.world()[1]
        actors = seed.ledger.actors()
    finally:
        seed.close()
    w.update(positions={}, engine_authority=AUTH, trays={}, day=0, occupied={}, portable_artifacts={})
    for actor in actors.values():
        p = ParticipantP3.replay(actor['dunya_participant']['log'])
        enforce_existential_and_kappa_floors(actor, p.somatic)
        save_p3(actor, p)
    return w, actors


def initialize(path, *, conditions=None, extra_actors=()):
    w, actors = deepcopy(_formation_p3())
    for extra in extra_actors:
        actors[extra['id']] = deepcopy(extra)
    if conditions:
        conditions(w, actors)
    rt = DunyaPass3Runtime(path)
    try:
        rt.ledger.initialize(w, [actors[k] for k in sorted(actors)])
    except BaseException:
        rt.close()
        raise
    return rt


def _apply_surface_marks_p3(surface: dict, words: tuple[str, ...]) -> None:
    medium = surface['medium']
    if medium in ('graphite', 'linen'):
        _base_apply_marks(surface, words)
        return
    if medium == 'links':
        space = field(View((), (), (), sample=tuple(surface['links'])))
        seq = tuple(surface.get('marks', ())) + tuple(words)
        ops = changes(space, seq)
        if not words or not ops:
            raise ValueError('INVALID_LINKS_COURSE')
        surface['marks'] = list(seq)
        surface['moving'] = list(words)
        return
    if medium == 'warp':
        bounds = surface_bounds(surface)
        seq = tuple(surface.get('marks', ())) + tuple(words)
        xs = tuple(axes(mark) for mark in seq)
        if not words or xs[0] != bounds[::2]:
            raise ValueError('INVALID_WARP_ORIGIN')
        for a, b in zip(xs, xs[1:]):
            if len(b) != 3 or not (
                bounds[0] <= b[0] <= bounds[1]
                and bounds[2] <= b[1] <= bounds[3]
                and min(bounds[4], bounds[5]) <= b[2] <= max(bounds[4], bounds[5])
                and a != b
            ):
                raise ValueError('WARP_OUT_OF_BOUNDS')
        surface['marks'] = list(seq)
        surface['moving'] = list(words)
        return
    raise ValueError(f'UNSUPPORTED_SURFACE_MEDIUM:{medium}')


def _active_supervision(w, loc: str) -> list[dict]:
    clock = w['clock']
    return [
        c
        for c in w.get('cues', ())
        if c.get('location') == loc
        and c.get('kind') == 'supervisor_inspection'
        and c.get('clock', -1) <= clock <= c.get('last_access_clock', -1)
    ]


def _resolve(authority, w, actors, native, failures, *, allow_partner: bool = False):
    aid, act = native.actor, native.action
    ok, why = eligible(actors[aid]['body'], act)
    if not ok:
        failures.append(why)
    loc = w['positions'][aid]
    if act == 'MOVE':
        dest = native.object_ref
        if not entry_allowed(w, dest, w['clock'] + 1):
            failures.append('ENTRY_CLOSED')
        site_gate = w.get('institutional_gates', {}).get(dest)
        if site_gate and not site_gate.get('open', True) and aid not in site_gate.get('admitted', ()):
            failures.append('SUPERVISOR_GATE_DENIED')
    else:
        site_gate = w.get('institutional_gates', {}).get(loc)
        if (
            site_gate
            and act in site_gate.get('governed_operations', ())
            and aid not in site_gate.get('authorized_workers', ())
        ):
            failures.append('SUPERVISOR_ACCESS_REVOKED')
    phase = phase_at(w, loc, w['clock'] + 1)
    if phase and act in phase['operations'] and phase['phase'] != 'OPERATING':
        failures.append('INSTITUTION_CLOSED')
    positions, rules = w['positioned_material_records'], w['institutional_access_rules']
    if failures:
        fld = stable_id('dunya_p3_access', [aid, act, w['clock'], failures])
        positions.append(dict(actor=aid, field=fld, source_ref=fld, value='blocked'))
        rules.append(
            dict(
                operation=act,
                location=loc,
                source_ref=fld,
                all_of=[dict(kind='RECORDED_POSITION', field=fld, equals='granted')],
            )
        )
    try:
        result, partner, _ = authority.resolve(w, actors, native)
    finally:
        if failures:
            positions.pop()
            rules.pop()
    if (partner is not None and not allow_partner) or (failures and result.status != 'BLOCKED'):
        raise ValueError('UNSETTLED_NATIVE_CONFLICT')
    if w['public_history'][-1]['status'] != result.status:
        raise ValueError('PUBLIC_RESULT_CONFLICT')
    settle_boundary(w)
    apply_body(actors[aid], act, result.status)
    return result


def _cost(w, aid, s, words):
    hh = w['dunya_household']
    medium = s['medium']
    sewing = medium == 'linen'
    if sewing:
        minutes = hh['order_terms']['minutes']
    elif medium == 'graphite':
        x, y = s['origin'], s['length']
        units = len(words) > 1 and axes(words[1])[0] - x == 1
        minutes = 8 + (x + y) // 2 if units else 4 + len(words)
    else:
        minutes = int(s.get('minutes', 6 + 2 * len(words)))
    failures = []
    if hh['free_minutes'].get(aid, 0) < minutes:
        failures.append('FREE_MINUTES')
    if sewing:
        machine = w['material_objects'].get(hh['machine_object_id'])
        if (
            not machine
            or machine['location'] != w['positions'][aid]
            or aid not in machine['authorized_users']
            or aid not in hh['machine_access_actors']
            or machine.get('custodian', aid) != aid
            or any(k != aid and job['machine'] == machine['id'] for k, job in w['occupied'].items())
        ):
            failures.append('MACHINE_CUSTODY')
        if hh['machine_minutes'] < minutes:
            failures.append('MACHINE_TIME')
        if hh['cloth_stock_pieces'] < 1:
            failures.append('CLOTH_STOCK')
        if aid.upper() not in hh['terms']:
            failures.append('NO_CONTRACT')
    return ('WORK' if sewing else 'PRACTICE'), minutes, failures


def _finish(w, aid, sid, act, minutes, sheet):
    hh = w['dunya_household']
    hh['free_minutes'][aid] -= minutes
    tray = w['trays'].get(sid)
    if tray is None:
        item = w['portable_artifacts'][sid]
        item.update(marks=list(sheet['marks']), maker=aid, completed=w['clock'], as_surface=False)
        tray = dict(sheets=[sheet],done=[])
    tray['sheets'].pop(0)
    tray['done'].append(sheet)
    sheet.update(maker=aid, completed=w['clock'])
    w['occupied'].pop(aid, None)
    if tray['sheets'] and aid in tray['sheets'][0]['users']:
        w['occupied'][aid] = dict(
            place=sid,
            since=w['clock'],
            machine=hh['machine_object_id'] if act == 'WORK' else None,
        )
    if act == 'WORK':
        hh['machine_minutes'] -= minutes
        hh['cloth_stock_pieces'] -= 1
        terms = hh['order_terms']
        expected = list(range(0, terms['length'] + 1, hh['piece_pin_gap']))
        accepted = list(map(int, sheet['marks'])) == expected
        sheet['accepted'] = accepted
        if accepted:
            hh['claims'].append(
                dict(
                    id=stable_id('claim', [aid, sid, w['clock']]),
                    by=aid,
                    surface_id=sid,
                    created_clock=w['clock'],
                    due_clock=w['clock'] + hh['terms'][aid.upper()]['lag'],
                    gross=terms['fee'],
                    paid=False,
                )
            )
        else:
            if sid in w['trays']:
                hh['rework_queue'].append([sid, len(tray['done']) - 1])
            else:
                w['portable_artifacts'][sid]['needs_rework'] = True


def bodily(before, actor, made, *, acute_aversive_load: int = 0):
    after = actor['body']
    return Result(
        made,
        _strain_triple(before, after, acute_aversive_load=acute_aversive_load),
        (),
        _somatic_changes_tuple(before, after),
    )


def hearth_links():
    from dunya_i.fac124_movement_e import _make_hearth_links

    return _make_hearth_links('H3', (3,), dual_means=True)


def levels(actor):
    return {k: round(actor['body'][k] * 1000) for k in MEAL}


def hearth(w, actor):
    _, links = hearth_links()
    site = w['positions'][actor['id']]
    return S.local(w, actor, site + ':hearth_table', dict(site=site, milieu=('hearth', 'cradle'), links=links))


class DunyaPass3Runtime:
    world_id = 'w1'
    settle_matured_claims = Control.settle_matured_claims

    def __init__(self, path):
        self.db_path = str(path)
        self.ledger = Ledger(path)
        self.semantic = SparseSemanticBoundaryP3()
        self.encounter_planner = EncounterPlannerP3(load_p3)
        self.world_authority = IndependentWorldAuthority(self.encounter_planner.plan_coactor)

    def close(self):
        self.ledger.close()

    def verify(self):
        self.ledger.validate_binding()
        report = self.ledger.verify_chain()
        for actor in self.ledger.actors().values():
            load_p3(actor)
        return report

    def world(self):
        return self.ledger.world()[1]

    def person(self, aid) -> ParticipantP3:
        return load_p3(self.ledger.actor(aid)[1])

    def situation(self, w, actor):
        room = S.situation(w, actor)
        loc = w['positions'][actor['id']]
        if loc in w.get('meal_tables', {}):
            _, links = hearth_links()
            v = S.local(w, actor, loc + ':hearth_table', dict(site=loc, milieu=('hearth', 'cradle'), links=links))
            if v.sample:
                return type(room)(
                    surfaces=room.surfaces + (v,),
                    products=room.products,
                    somatic=((v.place, levels(actor), MEAL),),
                    world_hazard=room.world_hazard,
                    threat_cues=room.threat_cues,
                    communal_synchrony=room.communal_synchrony,
                )
        return room

    def preview(self, aid, p: ParticipantP3 | None = None):
        actor = self.ledger.actor(aid)[1]
        return (p or load_p3(actor)).engage(self.situation(self.world(), actor))

    def _mature(self, w):
        hh = w['dunya_household']
        for who in hh['purses_lbp']:
            if who in w['accounts']:
                hh['purses_lbp'][who] = w['accounts'][who]
        paid = self.settle_matured_claims(w)
        w['accounts'].update(hh['purses_lbp'])
        return paid

    def _run(self, operation, aid, inputs, nonce, fn):
        req = request_for(nonce, operation, [aid, inputs])
        hit = self.ledger.lookup(req)
        if hit:
            return hit
        version, w = self.ledger.world()
        versions, actors = self.ledger.actors_with_versions()
        hit = self.ledger.lookup(req)
        if hit:
            return hit
        old = {k: digest(a) for k, a in actors.items()}
        row = fn(w, actors)
        row.update(clock=w['clock'], matured=self._mature(w))
        row = json.loads(json.dumps(row))
        changed = {k: a for k, a in actors.items() if digest(a) != old[k]}
        for actor in changed.values():
            load_p3(actor)
        payload = dict(operation=operation, inputs=inputs, summary=row, retry=req)
        kind = row.pop('_event_kind', 'DUNYA_OCCASION')
        if row.get('action'):
            kind = 'ACTOR_LIFE_TRANSITION'
            payload.update(actual=w['public_history'][-1], actor_selection_grade=INTENT)
        try:
            event = self.ledger.commit(
                self.world_id,
                version,
                w,
                changed,
                {k: versions[k] for k in changed},
                kind,
                aid,
                payload,
            )
        except (Conflict, sqlite3.IntegrityError):
            hit = self.ledger.lookup(req)
            if hit:
                return hit
            raise
        return dict(row, event_ref=event['id'], receipt=event['id'])

    def lay(self, sid, sheets, *, nonce=None):
        def apply(w, actors):
            if sid in w['trays'] or not sheets:
                raise ValueError('TRAY_ALREADY_PRESENT_OR_EMPTY')
            if any(
                s['medium'] not in SUPPORTED_MEDIA
                or not set(s['users']).issubset(actors)
                or s['site'] != sheets[0]['site']
                for s in sheets
            ):
                raise ValueError('UNSUPPORTED_SURFACE')
            w['trays'][sid] = dict(site=sheets[0]['site'], sheets=deepcopy(sheets), done=[])
            return dict(laid=sid, units=len(sheets))

        return self._run('lay', None, [sid, sheets], nonce, apply)

    def window(self, minutes, *, machine=None, visual=None, hearing=None, supply=0, next_day=False, nonce=None):
        def apply(w, actors):
            hh = w['dunya_household']
            if any(type(v) is not int or v < 0 for v in [*minutes.values(), supply]):
                raise ValueError('INVALID_RESOURCE')
            if not set(minutes).issubset(actors):
                raise ValueError('UNKNOWN_ACTOR')
            for k in minutes:
                w['occupied'].pop(k, None)
            hh['free_minutes'].update(minutes)
            if machine is not None:
                if not 0 <= machine <= hh['machine_max_minutes']:
                    raise ValueError('INVALID_MACHINE_TIME')
                hh['machine_minutes'] = machine
            for k, v in (visual or {}).items():
                w.setdefault('neighbor_sensory_source', {}).setdefault('actor_conditions', {}).setdefault(k, {})[
                    'visual'
                ] = v
            for k, v in (hearing or {}).items():
                w.setdefault('neighbor_sensory_source', {}).setdefault('actor_conditions', {}).setdefault(k, {})[
                    'hearing'
                ] = v
            w['sites']['home']['food'] += supply
            if next_day:
                w['day'] += 1
                w['clock'] += 1
                settle_boundary(w)
            return dict(day=w['day'], supplied=supply, windows=minutes)

        return self._run('window', None, [minutes, machine, visual, hearing, supply, next_day], nonce, apply)

    def supervisor_rule(
        self,
        supervisor_id: str,
        site: str,
        *,
        open_gate: bool | None = None,
        authorized_workers: list[str] | None = None,
        governed_operations: list[str] | None = None,
        custodian: str | None = None,
        quota_minutes: dict[str, int] | None = None,
        machine_minutes: int | None = None,
        inspect_window_ticks: int = 0,
        audit_pressure: bool = False,
        nonce: str | None = None,
    ):
        def apply(w, actors):
            if supervisor_id not in actors:
                raise ValueError('UNKNOWN_SUPERVISOR')
            sup = actors[supervisor_id]
            inst = w.get('institutions', {}).get(site + '_authority')
            if not inst or inst.get('supervisor') != supervisor_id or w['positions'][supervisor_id] != site:
                raise ValueError('UNAUTHORIZED_OR_ABSENT_SUPERVISOR')
            gate = w.setdefault('institutional_gates', {}).setdefault(
                site,
                {
                    'open': True,
                    'admitted': [supervisor_id],
                    'authorized_workers': sorted(actors),
                    'governed_operations': ['WORK', 'PRACTICE', 'SING'],
                    'audit_pressure': False,
                },
            )
            if open_gate is not None:
                gate['open'] = bool(open_gate)
            if authorized_workers is not None:
                gate['authorized_workers'] = sorted(set(authorized_workers))
                gate['admitted'] = sorted(set(authorized_workers) | {supervisor_id})
            if governed_operations is not None:
                gate['governed_operations'] = sorted(set(governed_operations))
            gate['audit_pressure'] = bool(audit_pressure)
            hh = w['dunya_household']
            if custodian is not None and hh['machine_object_id'] in w['material_objects']:
                w['material_objects'][hh['machine_object_id']]['custodian'] = custodian
            if quota_minutes is not None:
                for k, v in quota_minutes.items():
                    if k not in actors or type(v) is not int or v < 0:
                        raise ValueError('INVALID_QUOTA')
                    w['occupied'].pop(k, None)
                    hh['free_minutes'][k] = v
            if machine_minutes is not None:
                if not 0 <= machine_minutes <= hh['machine_max_minutes']:
                    raise ValueError('INVALID_MACHINE_TIME')
                hh['machine_minutes'] = machine_minutes

            before = dict(sup['body'])
            v = View((), (), (), site)
            obj_ref = next(
                (oid for oid, obj in sorted(w.get('material_objects', {}).items()) if obj.get('location') == site),
                None,
            )
            native = NativeAttempt(
                supervisor_id,
                'INSPECT',
                object_ref=obj_ref,
                intention=INTENT,
                scene_hash=digest(asdict(v)),
            )
            failures = []
            res = _resolve(self.world_authority, w, actors, native, failures)
            if res.status == 'PERFORMED' and inspect_window_ticks > 0:
                add_cue(
                    w,
                    'supervisor_inspection',
                    ['supervisor_inspection', site],
                    location=site,
                    modality='auditory',
                    source_actor=supervisor_id,
                    lasting_ticks=inspect_window_ticks,
                )
            p_sup = load_p3(sup)
            r_sup = p_sup.settle(
                p_sup.prepare(v),
                bodily(before, sup, False),
                episode={'contact': 'INSPECT', 'site': site, 'audit_pressure': bool(audit_pressure)},
            )
            save_p3(sup, p_sup)
            return dict(
                action='INSPECT',
                status=res.status,
                refused=failures,
                receipt_ref=r_sup.ref,
                gate=deepcopy(gate),
                inspect_window_ticks=inspect_window_ticks,
            )

        return self._run(
            'supervisor_rule',
            supervisor_id,
            [
                site,
                open_gate,
                authorized_workers,
                governed_operations,
                custodian,
                quota_minutes,
                machine_minutes,
                inspect_window_ticks,
                audit_pressure,
            ],
            nonce,
            apply,
        )

    def work(self, aid, opportunities, *, nonce=None):
        """One person, one ordinary public turn. No turn knows who goes next.

        Each surface has either a new material entrance or a reference to a
        public mark in the same location. Reconstruct the room at commit time.
        """
        def apply(w, actors):
            actor = actors[aid]
            p = load_p3(actor)
            site = w['positions'][aid]
            items = w.setdefault('workpieces',{})
            clock = w['clock']
            surfaces = []
            authors = {}
            visible = S.sensory_open(w,actor)['visual']
            for surface in opportunities:
                key = surface['place']
                if not visible or surface['site'] != site:
                    continue
                if 'source' in surface:
                    product = items.get(surface['source'])
                    if not product or product['site'] != site:
                        continue
                    words = tuple(product['marks'])
                    authors[key] = product['maker']
                    handles = None
                else:
                    words = tuple(surface.get('matter',()))
                    handles = tuple(surface['handles']) if 'handles' in surface else None
                surfaces.append(View(tuple(surface['x']),tuple(surface['y']),
                    tuple(surface['milieu']),key,matter=words,handles=handles))
            room, d = self.encounter_planner.deliberate(p, surfaces)
            key = d.selected
            result = dict(selected=key, grounds=d.grounds,
                          alternatives={k:list(a.words) for k,a in d.attempts.items()},
                          issued=[], actor=aid, cost=0, status='UNRESOLVED')
            if key is None:
                return result
            a = d.attempts[key]
            free = w['dunya_household']['free_minutes']
            gate = w.get('institutional_gates',{}).get(site,{})
            cost = max(1,abs(a.motion.effort))
            access = (gate.get('open', True) and
                ('PRACTICE' not in gate.get('governed_operations',()) or
                 aid in gate.get('authorized_workers',())))
            can, _ = eligible(actor['body'],'PRACTICE')
            made = bool(a.words) and access and can and free.get(aid,0) >= cost
            before = dict(actor['body'])
            if made:
                free[aid] -= cost
                apply_body(actor,'PRACTICE','PERFORMED')
                items[key] = dict(maker=aid,site=site,marks=list(a.words),clock=clock)
            source = authors.get(key)
            info = episode_p3(room,False)
            if not made:
                info['experienced_obstruction'] = ['ACCESS' if not access else 'CAPACITY']
            r = p.settle(a,bodily(before,actor,made),episode=info,decision=d,
                         co_actor_id=source if made and source!=aid else None)
            save_p3(actor,p)
            w['clock'] += 1
            settle_boundary(w)
            result.update(status='PERFORMED' if made else 'BLOCKED',issued=r.issued,
                          cost=cost if made else 0,receipt_ref=r.ref)
            return result
        return self._run('work',aid,opportunities,nonce,apply)

    def propose(self, aid, reply, refs, centers, *, nonce=None):
        from .semantic_p3 import Contract3WilliamsianTipProjector as Projector
        def apply(w,actors):
            actor = actors[aid]
            p = load_p3(actor)
            draft = Projector.apply_retrospective_tip(
                p,reply,place=w['positions'][aid],source_refs=tuple(refs),target_centers=tuple(centers))
            if draft is not None:
                if actor.get('pending_material'):
                    raise ValueError('PENDING_ACTIVITY')
                actor['pending_material'] = draft
            return dict(queued=draft is not None)
        return self._run('propose',aid,[reply,refs,centers],nonce,apply)

    def step(self, aid, *, nonce=None):
        def apply(w, actors):
            actor = actors[aid]
            p = load_p3(actor)
            room = self.situation(w, actor)
            choice = p.engage(room)
            self.semantic.dispatch_if_warranted(p, choice)
            sid = choice.selected
            row = dict(
                grounds=choice.grounds,
                sources=choice.sources,
                selected=sid,
                existential_mode=choice.existential_mode,
                powers={k: a.words for k, a in choice.attempts.items()},
                semantic_calls=self.semantic.call_count,
            )
            draft = actor.pop('pending_material',None)
            if draft and sid is None and choice.grounds == 'no_grounded_act':
                from astra_engage_iii import PrivateTipAct
                free = w['dunya_household']['free_minutes']
                if (free.get(aid,0)>0 and w['positions'][aid]==draft['place']
                        and draft['packet']==digest(p.packet_p3())
                        and eligible(actor['body'],'PRACTICE')[0]):
                    free[aid] -= 1
                    w['clock'] += 1
                    settle_boundary(w)
                    apply_body(actor,'PRACTICE','PERFORMED')
                    p.reenter_private_tip(PrivateTipAct('REHEARSAL',draft['place'],(),
                        tuple(draft['refs']),tuple(draft['words']),tuple(draft['centers'])),StrainVector())
                    save_p3(actor,p)
                    return dict(row,status='PRIVATE',issued=[],action=None)
            if sid is None:
                return dict(row, status='UNRESOLVED', issued=[], action=None)
            a = choice.attempts[sid]
            if any(k == sid for k, _, _ in room.somatic):
                source = w['meal_tables'][w['positions'][aid]]
                return dict(row, **_settle_meal_p3(self, w, actors, aid, p, a, source, False, choice))
            tray = w['trays'].get(sid)
            item = w.get('portable_artifacts',{}).get(sid)
            if tray is not None and item is not None:
                raise ValueError('AMBIGUOUS_SURFACE')
            if tray is None:
                if not item or not item.get('as_surface') or not S.marks_accessible(w,actor,sid,item):
                    raise ValueError('INACCESSIBLE_PORTABLE')
                sheet = dict(deepcopy(item),site=w['positions'][aid])
            else:
                sheet = deepcopy(tray['sheets'][0])
            act, minutes, failures = _cost(w, aid, sheet, a.words)
            _apply_surface_marks_p3(sheet, a.words)
            native = NativeAttempt(
                aid,
                act,
                intention=INTENT,
                practical_selection=dict(surface_id=sid, attempted_words=list(a.words)),
                basis=[f'center:{i}' for i in a.motion.via],
                scene_hash=digest(asdict(a.view)),
            )
            before = dict(actor['body'])
            res = _resolve(self.world_authority, w, actors, native, failures)
            made = res.status == 'PERFORMED'
            loc = w['positions'][aid]
            gate = w.get('institutional_gates', {}).get(loc, {})
            active_insp = _active_supervision(w, loc)
            aversive_load = 0
            enclosure_load = 0
            if made and active_insp and gate.get('audit_pressure'):
                tight_ratio = 1 if w['dunya_household']['free_minutes'].get(aid, 0) <= minutes else 0
                actor['body']['pain'] = round(min(1.0, actor['body']['pain'] + 0.08 + 0.04 * tight_ratio), 5)
                actor['body']['comfort'] = round(max(0.0, actor['body']['comfort'] - 0.09), 5)
                actor['body']['rest'] = round(max(0.0, actor['body']['rest'] - 0.05), 5)
                aversive_load = 8 + 4 * tight_ratio
                enclosure_load = 6 + 2 * tight_ratio
            witnesses = []
            if made:
                _finish(w, aid, sid, act, minutes, sheet)
                ps_obs = perceptual_product_surface(sid, sheet)
                for who, other in actors.items():
                    if who == aid:
                        continue
                    v_obs = S.observe(w, other, aid, sid, sheet['marks'], sheet=sheet)
                    if v_obs:
                        observer = load_p3(other)
                        # Fix B2-c: zero 'sheet': len(tray['done']) leak!
                        observer.settle(
                            observer.prepare(v_obs),
                            Result(False, (0, 0, 0)),
                            episode={'observed': aid, 'product_sig': list(ps_obs.feature_sig)},
                        )
                        save_p3(other, observer)
                        witnesses.append(who)
            else:
                w['occupied'].pop(aid, None)
            info = episode_p3(room, aid in w['occupied'])
            info['encounter'] = res.objective_description
            if not made:
                info['experienced_obstruction'] = list(failures) or [res.objective_description]
            res_body = bodily(before, actor, made, acute_aversive_load=aversive_load)
            svec = (
                StrainVector(
                    physical_pain=res_body.strain,
                    enclosure_saturation=(0, enclosure_load, enclosure_load),
                )
                if enclosure_load
                else None
            )
            r = p.settle(a, res_body, episode=info, decision=choice, strain_vec=svec)
            save_p3(actor, p)
            return dict(
                row,
                action=act,
                status=res.status,
                refused=failures,
                issued=r.issued,
                receipt_ref=r.ref,
                witnesses=sorted(witnesses),
                accepted=sheet.get('accepted'),
            )

        return self._run('step', aid, {}, nonce, apply)


def _settle_meal_p3(rt, w, actors, aid, p, course, source, assisted, decision=None):
    if not course or changes(field(course.view), course.words) != ('self_portion',) * 2:
        return dict(status='UNRESOLVED', action=None, issued=[])
    if source not in ('SHARED_SITE_FOOD', 'GIVER_HELD_FOOD'):
        raise ValueError('MEAL_SOURCE')
    actor = actors[aid]
    before = dict(actor['body'])
    native = NativeAttempt(
        aid,
        'EAT',
        intention=INTENT,
        practical_selection={'selected_self_meal_source': source},
        scene_hash=digest(asdict(course.view)),
    )
    failures = []
    result = _resolve(rt.world_authority, w, actors, native, failures)
    w['occupied'].pop(aid, None)
    info = dict(
        contact='EAT',
        encounter=result.objective_description,
        assisted=assisted,
        thresholds=MEAL,
    )
    r = p.settle(course, bodily(before, actor, result.status == 'PERFORMED'), episode=info, decision=decision)
    save_p3(actor, p)
    return dict(
        action='EAT',
        status=result.status,
        outcome=result.objective_description,
        receipt_ref=r.ref,
        refused=failures,
        issued=r.issued,
        changes=r.result.changes,
        location=w['positions'][aid],
        money=w['accounts'][aid],
        food=w['holdings'][aid]['food'],
    )


def train_motor_p3(rt: DunyaPass3Runtime, aid: str, *, nonce=None):
    def apply(w, actors):
        actor = actors[aid]
        p = load_p3(actor)
        if not S.access(w, actor, 'train_self'):
            raise ValueError('UNSEEN_DEMONSTRATION')
        v = View(
            (),
            (),
            ('hearth', 'cradle'),
            'train_self',
            matter=('c0', 'c1'),
            sample=('c0', 'c0', 'self_portion', 'c1', 'c1', 'self_portion', 'c2'),
        )
        r = p.settle(p.prepare(v), Result(True, (0, 0, 0)))
        save_p3(actor, p)
        return dict(demonstration=r.ref, issued=r.issued)

    return rt._run('motor_demonstration', aid, {}, nonce, apply)


def occasion_p3(
    rt: DunyaPass3Runtime,
    aid: str,
    action: str,
    *,
    destination=None,
    source=None,
    assisted=False,
    recipient=None,
    vocal_token=None,
    contingency_ticks=1,
    allow_partner=False,
    nonce=None,
):
    if action not in ('MOVE', 'BUY_FOOD', 'EAT', 'REST', 'FEED', 'CARE', 'SIGNAL'):
        raise ValueError('UNSUPPORTED_OCCASION')

    def apply(w, actors):
        actor = actors[aid]
        p = load_p3(actor)
        before = dict(actor['body'])
        if action == 'EAT':
            v = hearth(w, actor)
            course = p.prepare(v) if assisted else p.maintenance(v, levels(actor), MEAL)
            return _settle_meal_p3(rt, w, actors, aid, p, course, source, assisted)

        selection = {}
        prior_other = None
        if action in ('FEED', 'CARE') and recipient is not None:
            other = actors[recipient]
            prior_other = dict(other['body'])
            selection.update(world_request=dict(addressed_party_ref=recipient))
            if action == 'FEED':
                selection['selected_feeding_source'] = source
        elif recipient is not None:
            selection.update(world_request=dict(addressed_party_ref=recipient))

        loc = w['positions'][aid]
        if action == 'SIGNAL' and vocal_token:
            from fixture import view as _r102v

            _vp = _r102v('play', '_')
            v = View(_vp.x, _vp.y, ('cradle',), f'{loc}:vocal', pulse=(vocal_token,), handles=(vocal_token,))
        else:
            v = View((), (), (), loc)
        native = NativeAttempt(
            aid,
            action,
            target=recipient,
            object_ref=destination,
            intention=INTENT,
            practical_selection=selection,
            scene_hash=digest(asdict(v)),
        )
        failures = []
        result = _resolve(rt.world_authority, w, actors, native, failures, allow_partner=allow_partner)
        made = result.status == 'PERFORMED'
        if destination and action == 'MOVE' and made:
            actors[aid]['location'] = w['positions'][aid]
        w['occupied'].pop(aid, None)
        if action == 'SIGNAL' and made and vocal_token:
            cue = add_cue(
                w,
                'infant_vocal_signal',
                ['infant_vocal_signal', vocal_token],
                location=loc,
                modality='auditory',
                source_actor=aid,
                lasting_ticks=max(0, int(contingency_ticks)),
            )
            cue['vocal_token'] = str(vocal_token)

        info = dict(
            contact=action,
            encounter=result.objective_description,
            assisted=assisted,
            destination=destination,
            experienced_obstruction=list(failures),
        )
        r = p.settle(
            p.prepare(v),
            bodily(before, actor, bool(made and action == 'SIGNAL' and vocal_token)),
            episode=info,
        )
        save_p3(actor, p)
        tactile_receipt = None
        if action in ('FEED', 'CARE') and recipient is not None and made and prior_other is not None:
            other = actors[recipient]
            tactile = [
                x
                for c in w.get('cues', ())
                if c.get('clock') == w['clock']
                and (x := project_direct_contact(w, other, c, w['positions'][recipient])) is not None
            ]
            tactile_signs = ('bodily_contact',) if tactile else ()
            tactile_receipt = tactile[0] if tactile else None
            q = load_p3(other)
            q.settle(
                q.prepare(View((), (), (aid, *tactile_signs), other['location'])),
                bodily(prior_other, other, False),
                episode={'contact': 'received_' + action.lower(), 'tactile': bool(tactile)},
                co_actor_id=aid,
            )
            save_p3(other, q)
        return dict(
            action=action,
            status=result.status,
            outcome=result.objective_description,
            receipt_ref=r.ref,
            refused=failures,
            issued=r.issued,
            changes=r.result.changes,
            location=w['positions'][aid],
            money=w['accounts'][aid],
            food=w['holdings'][aid]['food'],
            tactile_contact=tactile_receipt,
        )

    return rt._run(
        'occasion',
        aid,
        [action, destination, source, assisted, recipient, vocal_token, contingency_ticks],
        nonce,
        apply,
    )
