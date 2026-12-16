"""CEI-C23: detached extension for MASTRA Field historical-prefix projection.

Exact dependency: mastra/field.py at 6fa7bfa24012f7a991f3407c9104c99f61b32bdd,
blob 1a213a8e7d26eb60669dfeab2e152aea051a1ac8. No native change.
The sole solver is the existing Field._prefixes. No probability, actual
encounter, psychic appropriation, source issuance or history selection.
"""
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Exposure:
    scope: tuple
    key: str
    role: str
    # Disjunction of explicitly warranted, ordered activity conjunctions.
    paths: tuple[tuple[str, ...], ...]
    source: str


@dataclass(frozen=True)
class Witness:
    present: tuple[str, ...]
    prefix: object


@dataclass(frozen=True)
class Projection:
    scope: tuple
    record: object
    claims: tuple[Exposure, ...]
    witnesses: tuple[Witness, ...]

    @property
    def possible(self):
        return frozenset(k for w in self.witnesses for k in w.present)

    @property
    def necessary(self):
        return frozenset.intersection(
            *(frozenset(w.present) for w in self.witnesses)
        )

    def jointly_possible(self, *, present=(), absent=()):
        yes, no = frozenset(present), frozenset(absent)
        keys = {c.key for c in self.claims}
        if yes & no or not (yes | no) <= keys:
            raise ValueError("invalid exposure conjunction")
        return any(yes <= set(w.present) and no.isdisjoint(w.present)
                   for w in self.witnesses)

    def incompatible_pairs(self):
        return tuple((a, b) for a, b in combinations(sorted(self.possible), 2)
                     if not self.jointly_possible(present=(a, b)))


def validate_exposures(field, record, claims, admitted, budget):
    if (record.scope != field.scope or record not in admitted
            or type(record.through) is not int
            or record.through > field.scope[2]):
        raise ValueError("unbound or future record")
    if (not claims or type(budget) is not int or budget < 1
            or any(type(c) is not Exposure for c in claims)
            or len({c.key for c in claims}) != len(claims)):
        raise ValueError("invalid claims or budget")
    retain = set()
    for c in claims:
        if (c.scope != field.scope or c not in admitted or not c.source
                or not c.role or not c.key or not c.paths):
            raise ValueError("unbound exposure mapping")
        for path in c.paths:
            if (not path or len(set(path)) != len(path)
                    or not set(path) <= field.rules.keys()):
                raise ValueError("unbound activity path")
            rules = [field.rules[k] for k in path]
            if (any(a.at > record.through for a in rules)
                    or any(a.at >= b.at for a, b in zip(rules, rules[1:]))
                    or c.role not in rules[-1].parties):
                raise ValueError("future, unordered or wrong-recipient path")
            retain.update(path)
    return retain


def exposure_signature(claims, past):
    return tuple(sorted(c.key for c in claims
                        if any(set(path) <= past for path in c.paths)))


def project_exposure(field, record, claims, *, admitted, budget=128):
    """Exact finite joint support of named historical exposure conditions.

    'Admitted' is the external caller's set of warranted Record and Exposure
    values, not authority minted by this function. A path is a stipulated
    sufficient material exposure condition, not a learned psychological effect.
    Preserve full witnesses rather than assign equal mass to projected rows.
    """
    claims, admitted = tuple(claims), frozenset(admitted)
    retain = validate_exposures(field, record, claims, admitted, budget)
    # Preserve every activity on which the named exposure truth depends.
    # Incumbent also retains future stocks/exclusions. Its budget/unknown
    # refusal propagates; a truncated search never certifies necessity.
    worlds = field._prefixes(record, admitted, budget, retain)
    if not worlds:
        raise ValueError("no compatible historical witness")
    grouped = {}
    for w in worlds:
        past = w.prefix.occurred
        sig = exposure_signature(claims, past)
        # One witness suffices for this question only; not a reusable
        # replacement for the full source, all histories, or future options.
        grouped.setdefault(sig, w.prefix)
    return Projection(field.scope, record, claims,
                      tuple(Witness(k, grouped[k]) for k in sorted(grouped)))
