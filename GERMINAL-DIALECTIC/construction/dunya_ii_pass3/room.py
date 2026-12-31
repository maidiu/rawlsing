"""Pass 3.1 Remont SituationBuilderP3: strips raw len(tray['done']) leakage (Fix B2-c), circulates portable ProductSurface artifacts (Seam 2), enforces Layer (v) observer recognition gating with non-propositional structural/synchrony homology (Remont 6.5d), and severs legacy cultural_mediation/artifact_activity monolith imports."""
from dataclasses import asdict

from astra_engage_iii import ParticipantP3, ProductSurface, SituationP3, apprehend_features
from dunya_i.situation import SituationBuilder as Base, surface_bounds as _base_bounds
from germ import View, Words, signature
from material import point

TACTILE_RAISED_MEDIA = frozenset({'linen', 'warp', 'links'})


def surface_bounds(surface: dict) -> tuple[int, ...]:
    if 'bounds' in surface:
        return tuple(int(x) for x in surface['bounds'])
    if surface['medium'] == 'warp':
        ox, oy, oz = surface.get('origin_3d', (0, 0, int(surface['length'])))
        lx, ly = int(surface.get('width_x', 20)), int(surface.get('width_y', 30))
        return (int(ox), int(ox) + lx, int(oy), int(oy) + ly, int(oz), 0)
    return _base_bounds(surface)


def perceptual_product_surface(sid: str, done_sheet: dict, *, portable: bool = False) -> ProductSurface:
    """Fix B2-c: constructs ProductSurface strictly from perceptible features with zero len(tray['done']) integer index."""
    marks = tuple(str(x) for x in done_sheet.get('marks', ()))
    medium = str(done_sheet.get('medium', 'links'))
    medium_cues = tuple(str(x) for x in done_sheet.get('milieu', (medium,)))
    feat_sig = (medium, *medium_cues, f'arity:{len(marks)}')
    shape = surface_bounds(done_sheet) if ('bounds' in done_sheet or medium == 'warp') else ()
    return ProductSurface(
        place=sid,
        feature_sig=feat_sig,
        marks=marks,
        shape=shape,
        origin_cues=medium_cues,
        portable=bool(portable or done_sheet.get('portable', False)),
    )


class SituationBuilderP3:
    sensory_open = staticmethod(Base.sensory_open)
    accessible_public_cues = Base.accessible_public_cues
    witness_channel_open = Base.witness_channel_open

    @classmethod
    def access(cls, w, actor, sid):
        ch = cls.sensory_open(w, actor)
        contact = (
            w.get('touch', {}).get(actor['id']) == sid
            and actor['body']['sensor'] >= 0.05
            and actor['body']['illness'] <= 0.95
        )
        return ch['visual'] or contact

    @classmethod
    def marks_accessible(cls, w, actor, sid, surface):
        ch = cls.sensory_open(w, actor)
        if ch['visual']:
            return True
        return cls.access(w, actor, sid) and surface.get('medium', 'links') in TACTILE_RAISED_MEDIA

    @classmethod
    def local(cls, w, actor, sid, surface):
        loc = w['positions'][actor['id']]
        if surface['site'] != loc:
            raise ValueError('REMOTE_SURFACE')
        if not cls.access(w, actor, sid):
            return View((), (), cls.accessible_public_cues(w, actor))
        can_read_marks = cls.marks_accessible(w, actor, sid, surface)
        if 'links' in surface:
            sample = tuple(surface['links'])
            mil = cls.accessible_public_cues(w, actor, tuple(surface.get('milieu', (surface.get('medium', 'links'),))))
            marks = tuple(surface.get('marks', ())) if can_read_marks else ()
            return View((), (), mil, sid, matter=marks, handles=(sample[0],), sample=sample)
        if 'acoustic_shape' in surface:
            x_tr, y_tr = surface['acoustic_shape']
            mil = cls.accessible_public_cues(w, actor, tuple(surface.get('milieu', ('portable_media',))))
            marks = tuple(surface.get('marks', ()))
            return View(tuple(x_tr), tuple(y_tr), mil, sid, matter=marks, beside=tuple(surface.get('beside', ())))
        b = surface_bounds(surface)
        signs = cls.accessible_public_cues(w, actor, (surface['medium'],))
        marks = tuple(surface.get('marks', ())) if can_read_marks else ()
        return View(b[:2], (0, 0), signs, sid, matter=marks, handles=(point(b[::2]),), sample=b)

    @classmethod
    def situation(cls, w, actor) -> SituationP3:
        views: list[View] = []
        products: list[ProductSurface] = []
        aid = actor['id']
        loc = w['positions'][aid]
        for sid, tray in sorted(w.get('trays', {}).items()):
            if tray['site'] != loc or not cls.access(w, actor, sid):
                continue
            if tray['done'] and cls.marks_accessible(w, actor, sid, tray['done'][-1]):
                products.append(perceptual_product_surface(sid, tray['done'][-1]))
            if tray['sheets'] and aid in tray['sheets'][0]['users']:
                views.append(cls.local(w, actor, sid, tray['sheets'][0]))
        for art_id, art in sorted(w.get('portable_artifacts', {}).items()):
            holder = art.get('custodian')
            site_here = art.get('location') == loc
            if ((holder == aid or (holder is None and site_here))
                    and cls.marks_accessible(w, actor, art_id, art)):
                ps = perceptual_product_surface(art_id, art, portable=True)
                products.append(ps)
                if art.get('as_surface') and (not art.get('users') or aid in art['users']):
                    views.append(cls.local(w, actor, art_id, dict(art, site=loc)))
        clock = w.get('clock', 0)
        threat_cues = tuple(
            str(tok)
            for c in w.get('cues', ())
            if c.get('location') in (loc, '*')
            and c.get('kind') == 'collective_threat'
            and c.get('clock', -1) <= clock <= c.get('last_access_clock', clock)
            for tok in c.get('tokens', (c.get('kind'),))
        )
        hazard = float(w.get('site_hazard', {}).get(loc, 0.0))
        synchrony = float(w.get('communal_synchrony', {}).get(loc, 0.0))
        return SituationP3(
            surfaces=tuple(views),
            products=tuple(products),
            world_hazard=hazard,
            threat_cues=threat_cues,
            communal_synchrony=synchrony,
        )

    @classmethod
    def observe(cls, w, actor, source, sid, marks, *, sheet=None):
        if (
            w['positions'][actor['id']] != w['positions'][source]
            or not cls.witness_channel_open(w, actor, source)['visual']
        ):
            return None
        sample = tuple(sheet['links']) if isinstance(sheet, dict) and 'links' in sheet else ()
        return View((), (), (source,), sid, beside=tuple(marks), sample=sample)

    @classmethod
    def observe_projection(
        cls,
        w: dict,
        observer: dict,
        observer_participant: ParticipantP3,
        speaker_id: str,
        utterance: Words,
        *,
        surface_marks: Words = (),
        required_center_recognition: bool = True,
    ) -> dict:
        """Contract 3 Layer (v), AD-07 & Remont 6.5d: recognizes structural pattern homology & embodied RŪḤ synchrony, not just literal word overlap."""
        loc = w['positions'].get(observer['id'])
        same_loc = loc is not None and loc == w['positions'].get(speaker_id)
        channels = cls.witness_channel_open(w, observer, speaker_id) if same_loc else {'visual': False, 'auditory': False}
        heard = tuple(utterance) if (same_loc and channels.get('auditory')) else ()
        seen = tuple(surface_marks) if (same_loc and channels.get('visual')) else ()
        recognized_relation = False
        if required_center_recognition and (heard or seen):
            probe = heard or seen
            synchrony = float(w.get('communal_synchrony', {}).get(loc, 0.0))
            for c in observer_participant.germ.centers.values():
                # Synchrony may broaden correspondence, but never names the
                # structure. Even a widened reading needs a witnessed pattern.
                attuned = (synchrony >= 0.65 and c.exercise and
                           observer_participant.somatic.co_subjectivity.get(speaker_id,0.) >= .50)
                # 2. Structural opening signature homology across distinct surface vocabularies
                for path, _ in observer_participant.germ.openings(c):
                    sig = signature(path)
                    content = tuple(x for x in path if x is not None)
                    if len(probe) >= 3 and content and any(
                        signature(f) == sig and len(set(x for x in f if x is not None)) >= 2
                        for idx in range(len(probe))
                        for f in apprehend_features(probe[idx:idx+1], probe, aperture=1.5 if attuned else 1.)
                    ):
                        recognized_relation = True
                        break
                if recognized_relation:
                    break
                # 3. Direct exercised mark familiarity
                for ref in c.exercise:
                    prior = observer_participant.germ.history[ref].issued
                    if prior and set(prior).intersection(probe):
                        recognized_relation = True
                        break
                if recognized_relation:
                    break
        return {
            'observer': observer['id'],
            'source_actor': speaker_id,
            'claim_type': 'TESTIMONIAL_UTTERANCE' if heard else ('OBSERVED_TRACE' if seen else 'UNPERCEIVED'),
            'heard_tokens': list(heard),
            'seen_marks': list(seen if recognized_relation else seen[:1]),
            'recognized_structural_significance': recognized_relation,
        }

    @classmethod
    def vocal_exchange_view(
        cls,
        w,
        recipient,
        speaker_id: str,
        place: str,
        utterance: tuple[str, ...],
        *,
        acoustic_shape: tuple[tuple[int, ...], tuple[int, ...]],
        extra_milieu: tuple[str, ...] = (),
    ) -> View:
        """Constitutes auditory receipt including partial/scaffolded infant vocal uptake (Astra Omission IV)."""
        rec_id = recipient['id']
        loc = w['positions'][rec_id]
        ch = cls.witness_channel_open(w, recipient, speaker_id)
        milieu = cls.accessible_public_cues(w, recipient, extra_milieu)
        if not ch['auditory'] or not utterance:
            return View((), (), milieu, place)
        clock = w['clock']
        active_own_cries = [
            c
            for c in w.get('cues', ())
            if c.get('location') == loc
            and c.get('source_actor') == rec_id
            and c.get('kind') == 'infant_vocal_signal'
            and c.get('modality') == 'auditory'
            and c.get('clock', -1) <= clock <= c.get('last_access_clock', -1)
            and isinstance(c.get('vocal_token'), str)
        ]
        x_tr, y_tr = acoustic_shape
        if len(active_own_cries) == 1:
            tok = active_own_cries[0]['vocal_token']
            return View(x_tr, y_tr, milieu, place, matter=(tok, *utterance, tok), beside=(tok,))
        return View(x_tr, y_tr, milieu, place, matter=tuple(utterance), beside=())


def episode_p3(room: SituationP3, more: bool) -> dict:
    """Serializes SituationP3 without any raw len(tray['done']) integer (INV-B2C)."""
    return dict(
        available=[asdict(v) for v in sorted(room.surfaces, key=lambda x: x.place)],
        products=[asdict(p) for p in sorted(room.products, key=lambda x: (x.place, x.marks))],
        somatic=room.somatic,
        world_hazard=room.world_hazard,
        threat_cues=list(room.threat_cues),
        communal_synchrony=room.communal_synchrony,
        more=more,
    )


__all__ = [
    'SituationBuilderP3',
    'episode_p3',
    'perceptual_product_surface',
    'surface_bounds',
]
