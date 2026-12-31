"""Universal explicit relational composition and cross-ontology alignment.

Relations are named roles over typed entities. Composition rules are explicit
inner joins plus projections; no role equality, identity or category merge is
assumed from shared labels. Ontologies align only through declared mappings:
EXACT merges terms, taxonomic grades add directed edges, RELATED is retained
without subsumption, and cycles or disjointness contradictions are reported.
Generated architecture only; no fixed domain vocabulary.
"""
from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping

from UNIVERSAL_EVIDENCE_INTERFACE import Entity, digest


def _required(value, label):
    if type(value) is not str or not value.strip():
        raise ValueError(label + ' required')
    return value


@dataclass(frozen=True)
class RelationSchema:
    name: str
    roles: tuple
    role_kinds: tuple = ()

    def __post_init__(self):
        _required(self.name, 'relation name')
        if type(self.roles) is not tuple or not self.roles:
            raise ValueError('relation roles must be a nonempty tuple')
        if any(type(r) is not str or not r.strip() for r in self.roles):
            raise ValueError('relation role names must be nonempty text')
        if len(set(self.roles)) != len(self.roles):
            raise ValueError('duplicate relation role')
        if type(self.role_kinds) is not tuple:
            raise ValueError('role kinds must be an immutable tuple')
        kinds = []
        seen = set()
        for pair in self.role_kinds:
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError('role kind must be a role/kind pair')
            role, kind = pair
            if role not in self.roles or type(kind) is not str or not kind.strip():
                raise ValueError('role kind must name a declared role and nonempty kind')
            if role in seen:
                raise ValueError('duplicate role kind')
            seen.add(role)
            kinds.append((role, kind))
        object.__setattr__(self, 'role_kinds', tuple(sorted(kinds)))


@dataclass(frozen=True)
class RelationalFact:
    relation: str
    bindings: tuple

    def __post_init__(self):
        _required(self.relation, 'fact relation')
        if type(self.bindings) is not tuple or not self.bindings:
            raise ValueError('fact bindings must be a nonempty tuple')
        rows = []
        seen = set()
        for pair in self.bindings:
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError('fact binding must be a role/entity pair')
            role, entity = pair
            _required(role, 'fact role')
            if type(entity) is not Entity:
                raise ValueError('fact binding requires an Entity')
            if role in seen:
                raise ValueError('duplicate fact binding role')
            seen.add(role)
            rows.append((role, entity))
        object.__setattr__(self, 'bindings', tuple(sorted(rows, key=lambda x: x[0])))

    @property
    def id(self):
        return digest({'relation': self.relation,
                       'bindings': [[role, entity.kind, entity.key]
                                    for role, entity in self.bindings]})

    def binding_map(self):
        return dict(self.bindings)


@dataclass(frozen=True)
class RelationalRule:
    name: str
    left: str
    right: str
    joins: tuple
    result: str
    projections: tuple

    def __post_init__(self):
        _required(self.name, 'rule name')
        _required(self.left, 'left relation')
        _required(self.right, 'right relation')
        _required(self.result, 'result relation')
        if type(self.joins) is not tuple:
            raise ValueError('joins must be an immutable tuple')
        left_joined = set()
        right_joined = set()
        for pair in self.joins:
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError('join must be a left/right role pair')
            left_role, right_role = pair
            _required(left_role, 'join left role')
            _required(right_role, 'join right role')
            if left_role in left_joined or right_role in right_joined:
                raise ValueError('join role repeated on one side')
            left_joined.add(left_role)
            right_joined.add(right_role)
        if type(self.projections) is not tuple or not self.projections:
            raise ValueError('projections must be a nonempty tuple')
        outputs = set()
        for row in self.projections:
            if type(row) is not tuple or len(row) != 3:
                raise ValueError('projection must be result role, side, source role')
            result_role, side, source_role = row
            _required(result_role, 'result role')
            if side not in ('left', 'right'):
                raise ValueError('projection side must be left or right')
            _required(source_role, 'projection source role')
            if result_role in outputs:
                raise ValueError('duplicate result projection role')
            outputs.add(result_role)


@dataclass(frozen=True)
class Derivation:
    rule: str
    premises: tuple
    conclusion: str


@dataclass(frozen=True)
class HeldComposition:
    rule: str
    premises: tuple
    reason: str


@dataclass(frozen=True)
class RelationalClosure:
    facts: tuple
    derivations: tuple
    held: tuple
    rounds: int
    complete: bool


def _schema_map(schemas):
    if not isinstance(schemas, Mapping):
        raise ValueError('schemas mapping required')
    out = {}
    for name, schema in schemas.items():
        if type(schema) is not RelationSchema:
            raise ValueError('typed relation schemas required')
        if schema.name != name:
            raise ValueError('schema mapping key must match relation name')
        out[name] = schema
    return out


def _validate_fact(fact, schemas):
    if type(fact) is not RelationalFact:
        raise ValueError('typed relational fact required')
    schema = schemas.get(fact.relation)
    if schema is None:
        raise ValueError('fact relation schema not declared')
    bindings = fact.binding_map()
    if set(bindings) != set(schema.roles):
        raise ValueError('fact roles do not match relation schema')
    for role, kind in schema.role_kinds:
        if bindings[role].kind != kind:
            raise ValueError('fact entity kind violates role kind constraint')
    return fact


def _validate_rule(rule, schemas):
    if type(rule) is not RelationalRule:
        raise ValueError('typed relational rule required')
    left = schemas.get(rule.left)
    right = schemas.get(rule.right)
    result = schemas.get(rule.result)
    if left is None or right is None or result is None:
        raise ValueError('rule relation schema not declared')
    for left_role, right_role in rule.joins:
        if left_role not in left.roles or right_role not in right.roles:
            raise ValueError('join role missing from relation schema')
    projected = set()
    for result_role, side, source_role in rule.projections:
        source_schema = left if side == 'left' else right
        if source_role not in source_schema.roles:
            raise ValueError('projection source role missing from schema')
        projected.add(result_role)
    if projected != set(result.roles):
        raise ValueError('projections must cover exactly result schema roles')
    return left, right, result


def compose_relations(facts, schemas, rules, *, max_rounds=32):
    schemas = _schema_map(schemas)
    if type(max_rounds) is not int or max_rounds < 1:
        raise ValueError('max_rounds must be a positive integer')
    rules = tuple(rules)
    names = set()
    validated_rules = []
    for rule in rules:
        if type(rule) is not RelationalRule:
            raise ValueError('typed relational rule required')
        if rule.name in names:
            raise ValueError('duplicate rule name')
        names.add(rule.name)
        validated_rules.append((rule, _validate_rule(rule, schemas)))

    by_id = {}
    for fact in facts:
        checked = _validate_fact(fact, schemas)
        by_id[checked.id] = checked

    derivations = []
    held = []
    rounds = 0
    complete = True
    while rounds < max_rounds:
        rounds += 1
        new_count = 0
        for rule, (_, _, result_schema) in validated_rules:
            pool = sorted(by_id.values(), key=lambda x: x.id)
            lefts = [f for f in pool if f.relation == rule.left]
            rights = [f for f in pool if f.relation == rule.right]
            for left_fact in lefts:
                left_map = left_fact.binding_map()
                for right_fact in rights:
                    right_map = right_fact.binding_map()
                    if any(left_map[lr] != right_map[rr] for lr, rr in rule.joins):
                        continue
                    projected = {}
                    conflict = False
                    for out_role, side, source_role in rule.projections:
                        entity = left_map[source_role] if side == 'left' else right_map[source_role]
                        if out_role in projected and projected[out_role] != entity:
                            conflict = True
                            break
                        projected[out_role] = entity
                    premises = (left_fact.id, right_fact.id)
                    if conflict:
                        held.append(HeldComposition(rule.name, premises, 'PROJECTION_ROLE_CONFLICT'))
                        continue
                    try:
                        candidate = _validate_fact(
                            RelationalFact(rule.result, tuple(sorted(projected.items()))), schemas)
                    except ValueError:
                        held.append(HeldComposition(rule.name, premises, 'RESULT_KIND_CONSTRAINT'))
                        continue
                    if candidate.id not in by_id:
                        by_id[candidate.id] = candidate
                        derivations.append(Derivation(rule.name, premises, candidate.id))
                        new_count += 1
        if new_count == 0:
            break
        if rounds == max_rounds:
            complete = False
    facts_out = tuple(sorted(by_id.values(), key=lambda x: x.id))
    return RelationalClosure(facts_out, tuple(derivations), tuple(held), rounds, complete)


@dataclass(frozen=True)
class OntologyTerm:
    name: str
    parents: tuple = ()

    def __post_init__(self):
        _required(self.name, 'ontology term name')
        if type(self.parents) is not tuple:
            raise ValueError('term parents must be an immutable tuple')
        if any(type(p) is not str or not p.strip() for p in self.parents):
            raise ValueError('term parent names must be nonempty text')
        if len(set(self.parents)) != len(self.parents):
            raise ValueError('duplicate term parent')
        if self.name in self.parents:
            raise ValueError('term cannot be its own parent')


@dataclass(frozen=True)
class Ontology:
    name: str
    terms: tuple
    disjoint: tuple = ()

    def __post_init__(self):
        _required(self.name, 'ontology name')
        if type(self.terms) is not tuple or not self.terms:
            raise ValueError('ontology requires a nonempty term tuple')
        if any(type(t) is not OntologyTerm for t in self.terms):
            raise ValueError('typed ontology terms required')
        names = [t.name for t in self.terms]
        if len(set(names)) != len(names):
            raise ValueError('duplicate ontology term')
        known = set(names)
        for term in self.terms:
            for parent in term.parents:
                if parent not in known:
                    raise ValueError('term parent is not declared in ontology')
        if type(self.disjoint) is not tuple:
            raise ValueError('disjointness must be an immutable tuple')
        for pair in self.disjoint:
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError('disjoint declaration must be a term pair')
            a, b = pair
            if a not in known or b not in known or a == b:
                raise ValueError('disjoint pair must name two distinct declared terms')
        states = {}
        edges = {t.name: t.parents for t in self.terms}

        def visit(name):
            state = states.get(name, 0)
            if state == 1:
                raise ValueError('ontology parent cycle')
            if state == 2:
                return
            states[name] = 1
            for parent in edges[name]:
                visit(parent)
            states[name] = 2

        for name in names:
            visit(name)


@dataclass(frozen=True)
class OntologyMapping:
    source_ontology: str
    source_term: str
    target_ontology: str
    target_term: str
    grade: str = 'EXACT'

    def __post_init__(self):
        for name in ('source_ontology', 'source_term', 'target_ontology', 'target_term'):
            _required(getattr(self, name), 'mapping ' + name)
        if self.grade not in ('EXACT', 'NARROWER', 'BROADER', 'RELATED'):
            raise ValueError('unsupported ontology mapping grade')


@dataclass(frozen=True)
class OntologyComposition:
    components: tuple
    parent_components: tuple
    disjoint_components: tuple
    related_mappings: tuple
    conflicts: tuple

    def _key_component(self):
        out = {}
        for component, members in self.components:
            for key in members:
                out[key] = component
        return out

    def component(self, ontology, term):
        _required(ontology, 'ontology name')
        _required(term, 'ontology term')
        found = self._key_component().get((ontology, term))
        if found is None:
            raise ValueError('unknown ontology term')
        return found

    def members(self, component):
        for cid, members in self.components:
            if cid == component:
                return members
        raise ValueError('unknown ontology component')

    def parent_components_of(self, component):
        for cid, parents in self.parent_components:
            if cid == component:
                return parents
        raise ValueError('unknown ontology component')

    def ancestors(self, component):
        parent_map = dict(self.parent_components)
        if component not in parent_map:
            raise ValueError('unknown ontology component')
        seen = {component}
        todo = [component]
        while todo:
            current = todo.pop()
            for parent in parent_map[current]:
                if parent not in seen:
                    seen.add(parent)
                    todo.append(parent)
        return frozenset(seen)

    def subsumes(self, parent_ontology, parent_term, child_ontology, child_term):
        parent = self.component(parent_ontology, parent_term)
        child = self.component(child_ontology, child_term)
        return parent in self.ancestors(child)

    @property
    def consistent(self):
        return not self.conflicts


def compose_ontologies(ontologies: Iterable[Ontology], mappings: Iterable[OntologyMapping]):
    by_name = {}
    for ontology in ontologies:
        if type(ontology) is not Ontology:
            raise ValueError('typed ontologies required')
        if ontology.name in by_name:
            raise ValueError('duplicate ontology name')
        by_name[ontology.name] = ontology
    terms = set()
    for ontology in by_name.values():
        for term in ontology.terms:
            terms.add((ontology.name, term.name))
    mappings = tuple(mappings)
    for mapping in mappings:
        if type(mapping) is not OntologyMapping:
            raise ValueError('typed ontology mappings required')
        if (mapping.source_ontology, mapping.source_term) not in terms:
            raise ValueError('mapping source term not declared')
        if (mapping.target_ontology, mapping.target_term) not in terms:
            raise ValueError('mapping target term not declared')

    parent_of = {key: key for key in terms}

    def find(key):
        while parent_of[key] != key:
            parent_of[key] = parent_of[parent_of[key]]
            key = parent_of[key]
        return key

    def union(left, right):
        root_left, root_right = find(left), find(right)
        if root_left == root_right:
            return
        if root_left <= root_right:
            parent_of[root_right] = root_left
        else:
            parent_of[root_left] = root_right

    for mapping in mappings:
        if mapping.grade == 'EXACT':
            union((mapping.source_ontology, mapping.source_term),
                  (mapping.target_ontology, mapping.target_term))

    groups = defaultdict(list)
    for key in sorted(terms):
        groups[find(key)].append(key)
    key_to_component = {}
    components = []
    for members in sorted(groups.values()):
        component = 'component:' + digest([[o, t] for o, t in members])[:24]
        components.append((component, tuple(members)))
        for key in members:
            key_to_component[key] = component
    components.sort(key=lambda x: x[0])

    edges = defaultdict(set)
    for ontology in by_name.values():
        for term in ontology.terms:
            child = key_to_component[(ontology.name, term.name)]
            for parent_name in term.parents:
                parent = key_to_component[(ontology.name, parent_name)]
                edges[child].add(parent)

    related = []
    for mapping in mappings:
        source = key_to_component[(mapping.source_ontology, mapping.source_term)]
        target = key_to_component[(mapping.target_ontology, mapping.target_term)]
        if mapping.grade == 'NARROWER':
            edges[source].add(target)
        elif mapping.grade == 'BROADER':
            edges[target].add(source)
        elif mapping.grade == 'RELATED':
            related.append(mapping)
        elif mapping.grade == 'EXACT':
            pass
        else:
            raise ValueError('unsupported ontology mapping grade')

    conflicts = []
    colors = {}
    for start in sorted(key_to_component.values()):
        if colors.get(start, 0):
            continue

        def walk(node, trail):
            colors[node] = 1
            trail.append(node)
            for parent in sorted(edges.get(node, ())):
                state = colors.get(parent, 0)
                if state == 1:
                    cycle = trail[trail.index(parent):] + [parent]
                    conflicts.append(('CYCLE', tuple(cycle)))
                elif state == 0:
                    walk(parent, trail)
            trail.pop()
            colors[node] = 2

        walk(start, [])

    disjoint_pairs = set()
    for ontology in by_name.values():
        for left, right in ontology.disjoint:
            a = key_to_component[(ontology.name, left)]
            b = key_to_component[(ontology.name, right)]
            disjoint_pairs.add(tuple(sorted((a, b))))
    disjoint_pairs = tuple(sorted(disjoint_pairs))
    all_components = tuple(sorted({key_to_component[k] for k in terms}))
    parent_rows = tuple((component, tuple(sorted(edges.get(component, ()))))
                        for component in all_components)
    parent_map = dict(parent_rows)
    ancestor_map = {}
    for component in all_components:
        seen = {component}
        todo = [component]
        while todo:
            current = todo.pop()
            for parent in parent_map[current]:
                if parent not in seen:
                    seen.add(parent)
                    todo.append(parent)
        ancestor_map[component] = seen
    for a, b in disjoint_pairs:
        if a == b:
            conflicts.append(('DISJOINT_MERGE', a))
            continue
        for component in all_components:
            if a in ancestor_map[component] and b in ancestor_map[component]:
                conflicts.append(('DISJOINT_SUBSUMPTION', component, a, b))
    conflicts = tuple(sorted(set(conflicts)))
    return OntologyComposition(tuple(components), parent_rows, disjoint_pairs,
                               tuple(related), conflicts)


from typing import Sequence
from UNIVERSAL_EVIDENCE_INTERFACE import canonical

SEVEN_POWER_AXES: tuple[str, ...] = (
    'prevalence',
    'cross_position_reach',
    'high_position_alignment',
    'independent_power_alignment',
    'centrality',
    'persistence',
    'organized_countercomplexes',
)
FOUR_RELATIONAL_MODALITIES: tuple[str, ...] = (
    'conversion',
    'dependency',
    'care',
    'gatekeepers',
)


@dataclass(frozen=True)
class MultiAxisPowerRelationProfile:
    axis_states: tuple[tuple[str, str, object], ...]
    modality_states: tuple[tuple[str, str], ...]
    retained_contradictions: tuple[tuple[str, str, str], ...]
    authorized_orientation_links: tuple[tuple[str, str], ...]
    scalar_hegemony_value: None
    profile_digest: str

    def __post_init__(self) -> None:
        if self.scalar_hegemony_value is not None:
            raise ValueError('scalar_hegemony_value must remain None')
        if type(self.profile_digest) is not str or len(self.profile_digest) != 64:
            raise ValueError('profile_digest must be a 64-hex digest')
        expected_payload = {
            'axes': list(self.axis_states),
            'modalities': list(self.modality_states),
            'contradictions': list(self.retained_contradictions),
            'links': list(self.authorized_orientation_links),
        }
        if digest(canonical(expected_payload)) != self.profile_digest:
            raise ValueError('MultiAxisPowerRelationProfile digest mismatch')


def compose_orthogonal_power_modalities(
    *,
    seven_axes: Mapping[str, object],
    modalities: Mapping[str, str],
    contradictions: Sequence[tuple[str, str, str]] = (),
    authorized_orientation_links: Sequence[tuple[str, str, bool]] = (),
    collapse_to_scalar: bool = False,
    missing_as_zero: bool = False,
    equate_public_recognition_to_interior_belief: bool = False,
) -> MultiAxisPowerRelationProfile:
    """Represent seven distinct power dimensions and four modalities without scalar collapse or belief conflation."""
    if type(collapse_to_scalar) is not bool or collapse_to_scalar:
        raise ValueError('single scalar hegemony collapse is forbidden')
    if type(missing_as_zero) is not bool or missing_as_zero:
        raise ValueError('missing evidence cannot be coerced to zero')
    if type(equate_public_recognition_to_interior_belief) is not bool or equate_public_recognition_to_interior_belief:
        raise ValueError('public recognition cannot be equated to interior belief')
    if not isinstance(seven_axes, Mapping) or set(seven_axes.keys()) - set(SEVEN_POWER_AXES):
        raise ValueError('seven_axes keys must belong to SEVEN_POWER_AXES')
    if not isinstance(modalities, Mapping) or set(modalities.keys()) != set(FOUR_RELATIONAL_MODALITIES):
        raise ValueError('all four relational modalities (conversion, dependency, care, gatekeepers) are required')

    contr_rows = []
    contradicted_axes = set()
    for c_item in contradictions:
        if type(c_item) is not tuple or len(c_item) != 3 or any(type(x) is not str or not x.strip() for x in c_item):
            raise ValueError('each contradiction must be (axis_name, witness_a, witness_b)')
        if c_item[0] not in SEVEN_POWER_AXES:
            raise ValueError(f'unknown contradiction axis: {c_item[0]}')
        contr_rows.append((c_item[0], c_item[1].strip(), c_item[2].strip()))
        contradicted_axes.add(c_item[0])

    axis_rows = []
    for ax in SEVEN_POWER_AXES:
        val = seven_axes.get(ax)
        if val is None:
            axis_rows.append((ax, 'EXPLICIT_UNKNOWN', None))
        else:
            if type(val) is bool or isinstance(val, float):
                raise ValueError(f'axis {ax} value cannot be bool or float')
            state = 'CONTRADICTED' if ax in contradicted_axes else 'AUTHORIZED'
            axis_rows.append((ax, state, canonical(val)))

    mod_rows = []
    for mk in FOUR_RELATIONAL_MODALITIES:
        mv = modalities[mk]
        if type(mv) is not str or not mv.strip():
            raise ValueError(f'modality {mk} requires a non-empty state token')
        mod_rows.append((mk, mv.strip()))

    link_rows = []
    for lk in authorized_orientation_links:
        if type(lk) is not tuple or len(lk) != 3:
            raise ValueError('orientation link must be (axis_name, comparison_id, is_authorized)')
        ax_n, comp_id, is_auth = lk
        if is_auth is not True:
            raise ValueError('dispositions may attach only via authorized relation links')
        if ax_n not in SEVEN_POWER_AXES or type(comp_id) is not str or not comp_id.strip():
            raise ValueError('invalid authorized orientation link')
        link_rows.append((ax_n, comp_id.strip()))

    payload = {
        'axes': axis_rows,
        'modalities': mod_rows,
        'contradictions': sorted(contr_rows),
        'links': sorted(link_rows),
    }
    return MultiAxisPowerRelationProfile(
        axis_states=tuple(axis_rows),
        modality_states=tuple(mod_rows),
        retained_contradictions=tuple(sorted(contr_rows)),
        authorized_orientation_links=tuple(sorted(link_rows)),
        scalar_hegemony_value=None,
        profile_digest=digest(canonical(payload)),
    )
