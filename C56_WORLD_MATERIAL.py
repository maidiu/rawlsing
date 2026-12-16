"""Actual selected TEST_ONLY values -> independently modeled future restrictions.

The incumbent permits these fields for CONTEXT, not native causal use. This
adapter constructs a hypothetical modeled operand under a separate explicit
activity, unit and clock correspondence; no native structural crosswalk.
"""
from collections import Counter
from dataclasses import asdict, dataclass, field
from mastra.families import Held
from C55_MATERIAL_OVERLAY import FutureChange, FutureOverlay, validate_overlay


@dataclass(frozen=True)
class WorldRule:
    activity: str
    key: str
    operation: str
    resource: str | None
    correspondence: str
    unit_warrant: str = ''


@dataclass(frozen=True)
class WorldMaterialSpec:
    scope: tuple
    through: int
    target_tick: int
    snapshot_hash: str
    catalog_hash: str
    valid_at: str
    published_asof: str
    rules: tuple[WorldRule, ...]
    clock_warrant: str
    warrant: str


@dataclass(frozen=True)
class PreparedWorldMaterial:
    spec: WorldMaterialSpec
    catalog: object  # exact configured incumbent catalog instance
    reads: tuple  # ordered native field keys and exact receipt digests
    overlay: FutureOverlay


@dataclass(frozen=True)
class WorldMaterialInput:
    prepared: PreparedWorldMaterial
    snapshot: object = field(compare=False, hash=False, repr=False)


_OPS={'training_access':'ALLOW_TRUE','civil_open':'ALLOW_TRUE',
      'civil_sanction':'ALLOW_FALSE','training_fee':'ADD_TOKENS','exit_cost':'ADD_TOKENS'}


def _frontier(catalog):
    from rawlsing_next.pre553_empirical_objects import semantic_hash
    return semantic_hash([catalog.revocations, sorted(catalog.revoked)])


def prepare_world_material(field, record, spec, catalog, snapshot, *, admitted):
    from rawlsing_next.pre553_empirical_objects import semantic_hash
    from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog, SelectedSnapshot, UNITS, iso
    from mastra.field import Field, Record
    if (type(spec) is not WorldMaterialSpec or spec not in admitted
            or type(field) is not Field or field.prefix is not None
            or type(record) is not Record or record not in admitted
            or spec.scope!=field.scope or record.scope!=field.scope
            or type(spec.through) is not int or spec.through!=record.through
            or type(spec.target_tick) is not int or spec.target_tick<=spec.through
            or not spec.clock_warrant or not spec.warrant or type(spec.rules) is not tuple
            or not spec.rules or type(catalog) is not SelectedWorldCatalog
            or type(snapshot) is not SelectedSnapshot):
        raise Held('unadmitted modeled world material correspondence')
    catalog.verify(); snapshot.verify()
    m=snapshot.material
    if (snapshot.snapshot_hash!=spec.snapshot_hash or catalog.catalog_hash!=spec.catalog_hash
            or m['catalog_hash']!=spec.catalog_hash or m['purpose']!='TEST_ONLY_CONTEXT'
            or m['operative_N9'] or m['operative_CURRENT']
            or m['valid_at']!=spec.valid_at or m['published_asof']!=spec.published_asof
            or iso(spec.published_asof)>iso(spec.valid_at)):
        raise Held('unmatched selected world material identity or clock')
    seen=set()
    for r in spec.rules:
        if (type(r) is not WorldRule or not r.correspondence or r.key not in _OPS
                or r.operation!=_OPS[r.key] or r.activity not in field.rules
                or field.rules[r.activity].at!=spec.target_tick
                or (r.activity,r.key) in seen):
            raise Held('unbound modeled activity-to-world correspondence')
        if r.operation=='ADD_TOKENS':
            if r.resource not in field.initial or not r.unit_warrant:
                raise Held('unbound modeled resource unit')
        elif r.resource is not None or r.unit_warrant:
            raise Held('permission is not a material charge')
        seen.add((r.activity,r.key))
    frontier=_frontier(catalog); reads={}
    for key in dict.fromkeys(r.key for r in spec.rules):
        row=catalog.read(snapshot,key)
        if row.get('state')!='SUPPORTED_TEST_ONLY':
            raise Held('selected world material unavailable: '+key)
        payload=row.get('payload')
        if (row!=m['fields'].get(key) or row.get('requested_permission')!='CONTEXT'
                or row.get('unit')!=UNITS[key] or not isinstance(payload,dict)
                or payload.get('key')!=key or payload.get('unit')!=UNITS[key]
                or payload.get('epistemic_class')!='MODELED_NOT_OBSERVED'
                or semantic_hash(payload)!=row.get('payload_hash')
                or type(payload.get('value')) is not type(row.get('value'))
                or payload.get('value')!=row.get('value')
                or not all(row.get(k) for k in ('field_ref','resolution_ref','validation_ref','currentness_ref'))
                or not iso(payload['effective_from'])<=iso(spec.valid_at)<iso(payload['effective_to'])
                or iso(payload['publication'])>iso(spec.published_asof)):
            raise Held('changed selected structural value or native receipt')
        reads[key]=row
    catalog.verify(); snapshot.verify()
    if _frontier(catalog)!=frontier: raise Held('world material permission frontier changed')
    permits={}; charges={}; sources={}
    for r in spec.rules:
        row=reads[r.key]; v=row['value']
        permits.setdefault(r.activity,True); charges.setdefault(r.activity,Counter()); sources.setdefault(r.activity,[])
        if r.operation=='ADD_TOKENS':
            if type(v) is not int or v<0: raise Held('invalid selected material charge')
            charges[r.activity][r.resource]+=v
        else:
            if type(v) is not bool: raise Held('invalid selected permission value')
            permits[r.activity]&=(v if r.operation=='ALLOW_TRUE' else not v)
        sources[r.activity].append((r.key,semantic_hash(row)))
    pin=tuple((key,semantic_hash(row)) for key,row in reads.items())
    origin=semantic_hash({'spec':asdict(spec),'reads':pin})
    changes=tuple(FutureChange(k,permits[k],tuple(sorted(charges[k].items())),
                'TEST_ONLY selected world '+spec.snapshot_hash+' '+semantic_hash(sources[k]))
                for k in permits)
    overlay=FutureOverlay(field.scope,record.through,changes,spec.warrant,origin)
    return PreparedWorldMaterial(spec,catalog,pin,overlay)


def resolve_world_material(field, record, material, admitted):
    if (type(material) is not WorldMaterialInput or material not in admitted
            or type(material.prepared) is not PreparedWorldMaterial
            or material.prepared not in admitted):
        raise Held('independent prepared world material admission required')
    p=material.prepared
    current=prepare_world_material(field,record,p.spec,p.catalog,material.snapshot,admitted=admitted)
    if current!=p: raise Held('changed prepared world material')
    return validate_overlay(field,record,p.overlay,admitted,world_qualified=True),_frontier(p.catalog)


def check_world_material(field, record, material, admitted, expected):
    if _frontier(material.prepared.catalog)!=expected:
        raise Held('world material permission frontier changed')
    _,current=resolve_world_material(field,record,material,admitted)
    if current!=expected: raise Held('world material permission frontier changed')


def verify_context_world(context, catalog, snapshot):
    """D19 co-receipt guard; no inferred native route or actor association."""
    from C41_PRACTICE_CHANGE import CourseContextInput, CourseContextScope, Continuation, ContinuationChoice, _course_members
    if type(context) is not CourseContextInput or type(context.scope) is not CourseContextScope:
        raise Held('exact modeled course context required')
    for row in context.scope.courses:
        if type(row) is not tuple or len(row)!=2 or type(row[1]) not in (Continuation,ContinuationChoice):
            raise Held('unadmitted modeled course context scope')
        for _,member in _course_members(row[1]):
            if type(member) is not Continuation: raise Held('invalid prospective choice menu')
            material=member.material
            if type(material) is WorldMaterialInput and (material.prepared.catalog is not catalog
                    or material.prepared.spec.snapshot_hash!=snapshot.snapshot_hash):
                raise Held('modeled world material and contextual snapshot differ')
