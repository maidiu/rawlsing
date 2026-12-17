"""Generated universal relational composition and cross-ontology alignment court."""
from pathlib import Path
import importlib.util

import pytest

from UNIVERSAL_EVIDENCE_INTERFACE import Entity
from UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION import (
    RelationSchema, RelationalFact, RelationalRule, compose_relations,
    OntologyTerm, Ontology, OntologyMapping, compose_ontologies,
)


def person(name):
    return Entity('person', name)


def schemas():
    return {
        'parent': RelationSchema('parent', ('child', 'parent'),
                                 (('child', 'person'), ('parent', 'person'))),
        'ancestor': RelationSchema('ancestor', ('descendant', 'ancestor'),
                                   (('descendant', 'person'), ('ancestor', 'person'))),
        'works_at': RelationSchema('works_at', ('employee', 'organization'),
                                   (('employee', 'person'), ('organization', 'organization'))),
        'located_in': RelationSchema('located_in', ('organization', 'place'),
                                     (('organization', 'organization'), ('place', 'place'))),
        'commutes': RelationSchema('commutes', ('employee', 'place'),
                                   (('employee', 'person'), ('place', 'place'))),
        'corridor': RelationSchema('corridor', ('organization', 'area')),
        'qualified_corridor': RelationSchema(
            'qualified_corridor', ('employee', 'area'), (('area', 'zone'),)),
    }


def rules():
    return (
        RelationalRule('ancestor_step', 'parent', 'parent',
                       (('parent', 'child'),), 'ancestor',
                       (('descendant', 'left', 'child'), ('ancestor', 'right', 'parent'))),
        RelationalRule('ancestor_closure', 'parent', 'ancestor',
                       (('parent', 'descendant'),), 'ancestor',
                       (('descendant', 'left', 'child'), ('ancestor', 'right', 'ancestor'))),
        RelationalRule('employee_location', 'works_at', 'located_in',
                       (('organization', 'organization'),), 'commutes',
                       (('employee', 'left', 'employee'), ('place', 'right', 'place'))),
    )


def test_explicit_relation_composition_closes_finite_joins_and_dedupes():
    facts = (
        RelationalFact('parent', (('child', person('A')), ('parent', person('B')))),
        RelationalFact('parent', (('child', person('B')), ('parent', person('C')))),
        RelationalFact('parent', (('child', person('C')), ('parent', person('D')))),
        RelationalFact('ancestor', (('descendant', person('A')), ('ancestor', person('C')))),
        RelationalFact('works_at', (('employee', person('E')), ('organization', Entity('organization', 'O')))),
        RelationalFact('located_in', (('organization', Entity('organization', 'O')),
                                      ('place', Entity('place', 'P')))),
    )
    result = compose_relations(facts, schemas(), rules())
    assert result.complete and result.held == ()
    ancestors = {(dict(f.bindings)['descendant'].key, dict(f.bindings)['ancestor'].key)
                 for f in result.facts if f.relation == 'ancestor'}
    assert ancestors == {('A', 'C'), ('B', 'D'), ('A', 'D')}
    commutes = [f for f in result.facts if f.relation == 'commutes']
    assert len(commutes) == 1
    assert dict(commutes[0].bindings) == {
        'employee': person('E'), 'place': Entity('place', 'P')}
    assert {d.rule for d in result.derivations} == {
        'ancestor_step', 'ancestor_closure', 'employee_location'}
    assert all(d.conclusion in {f.id for f in result.facts} for d in result.derivations)
    assert len({f.id for f in result.facts}) == len(result.facts)


def test_no_implicit_join_identity_or_kind_bypass():
    facts = (
        RelationalFact('works_at', (('employee', person('E')), ('organization', Entity('organization', 'O1')))),
        RelationalFact('located_in', (('organization', Entity('organization', 'O2')),
                                      ('place', Entity('place', 'P')))),
        RelationalFact('corridor', (('organization', Entity('organization', 'O1')),
                                    ('area', Entity('sector', 'Z1')))),
    )
    result = compose_relations(facts, schemas(), rules() + (
        RelationalRule('bad_kind_edge', 'works_at', 'corridor',
                       (('organization', 'organization'),), 'qualified_corridor',
                       (('employee', 'left', 'employee'), ('area', 'right', 'area'))),
    ))
    assert not any(f.relation in ('commutes', 'qualified_corridor') for f in result.facts)
    assert any(h.rule == 'bad_kind_edge' and h.reason == 'RESULT_KIND_CONSTRAINT'
               for h in result.held)
    with pytest.raises(ValueError):
        compose_relations((RelationalFact('parent', (
            ('child', Entity('organization', 'bad')), ('parent', person('B')))),), schemas(), ())
    with pytest.raises(ValueError):
        compose_relations((), schemas(), (RelationalRule(
            'bad_join', 'parent', 'parent', (('parent', 'missing'),), 'ancestor',
            (('descendant', 'left', 'child'), ('ancestor', 'right', 'parent'))),))
    bounded = compose_relations((
        RelationalFact('parent', (('child', person('A')), ('parent', person('B')))),
        RelationalFact('parent', (('child', person('B')), ('parent', person('C')))),
        RelationalFact('parent', (('child', person('C')), ('parent', person('D')))),
    ), schemas(), rules()[:1], max_rounds=1)
    assert bounded.complete is False and bounded.rounds == 1


def ontologies():
    alpha = Ontology('alpha', (
        OntologyTerm('Entity'),
        OntologyTerm('Organism', ('Entity',)),
        OntologyTerm('Animal', ('Organism',)),
        OntologyTerm('Dog', ('Animal',)),
        OntologyTerm('Plant', ('Organism',)),
    ), disjoint=(('Animal', 'Plant'),))
    beta = Ontology('beta', (
        OntologyTerm('Thing'),
        OntologyTerm('Living', ('Thing',)),
        OntologyTerm('Creature', ('Living',)),
        OntologyTerm('Tree', ('Living',)),
        OntologyTerm('Animal'),
    ))
    mappings = (
        OntologyMapping('alpha', 'Entity', 'beta', 'Thing', 'EXACT'),
        OntologyMapping('alpha', 'Organism', 'beta', 'Living', 'EXACT'),
        OntologyMapping('alpha', 'Animal', 'beta', 'Creature', 'NARROWER'),
        OntologyMapping('alpha', 'Plant', 'beta', 'Tree', 'BROADER'),
        OntologyMapping('alpha', 'Dog', 'beta', 'Creature', 'RELATED'),
    )
    return alpha, beta, mappings


def test_ontology_alignment_merges_only_exact_and_keeps_direction_and_conflicts():
    alpha, beta, mappings = ontologies()
    result = compose_ontologies((alpha, beta), mappings)
    assert result.consistent
    assert result.component('alpha', 'Entity') == result.component('beta', 'Thing')
    assert result.component('alpha', 'Organism') == result.component('beta', 'Living')
    assert result.component('alpha', 'Animal') != result.component('beta', 'Animal')
    assert result.subsumes('alpha', 'Entity', 'beta', 'Tree')
    assert result.subsumes('beta', 'Creature', 'alpha', 'Dog')
    assert result.subsumes('alpha', 'Plant', 'beta', 'Tree')
    assert not result.subsumes('alpha', 'Dog', 'beta', 'Tree')
    assert not result.subsumes('alpha', 'Animal', 'beta', 'Animal')
    assert not result.subsumes('beta', 'Animal', 'alpha', 'Animal')
    assert len(result.related_mappings) == 1
    assert result.related_mappings[0].source_term == 'Dog'
    open_members = result.members(result.component('alpha', 'Dog'))
    assert ('alpha', 'Dog') in open_members

    merged_disjoint = compose_ontologies((alpha,), (
        OntologyMapping('alpha', 'Animal', 'alpha', 'Plant', 'EXACT'),
    ))
    assert not merged_disjoint.consistent
    assert any(c[0] == 'DISJOINT_MERGE' for c in merged_disjoint.conflicts)
    cyclic = compose_ontologies((alpha,), (
        OntologyMapping('alpha', 'Entity', 'alpha', 'Dog', 'EXACT'),
    ))
    assert any(c[0] == 'CYCLE' for c in cyclic.conflicts)


def test_ontology_validation_and_no_fixed_vocabulary():
    alpha, beta, mappings = ontologies()
    with pytest.raises(ValueError):
        Ontology('bad', (OntologyTerm('A'), OntologyTerm('A')))
    with pytest.raises(ValueError):
        Ontology('bad', (OntologyTerm('A', ('Missing',)),))
    with pytest.raises(ValueError):
        Ontology('bad', (OntologyTerm('A', ('B',)), OntologyTerm('B', ('A',))))
    with pytest.raises(ValueError):
        Ontology('bad', (OntologyTerm('A'),), disjoint=(('A', 'Missing'),))
    with pytest.raises(ValueError):
        OntologyMapping('', 'Entity', 'beta', 'Thing')
    with pytest.raises(ValueError):
        OntologyMapping('alpha', 'Entity', 'beta', 'Thing', 'MAYBE')
    with pytest.raises(ValueError):
        compose_ontologies((alpha, alpha), mappings)
    with pytest.raises(ValueError):
        compose_ontologies((alpha,), (OntologyMapping('alpha', 'Missing', 'beta', 'Thing'),))
    text = Path(importlib.util.find_spec(
        'UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION').origin).read_text().lower()
    for token in ('survey', 'respondent', 'questionnaire', 'barometer', 'world values',
                  'arab', 'i03', 's04', 'country', 'wave'):
        assert token not in text
