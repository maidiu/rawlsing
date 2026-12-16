"""Use MASTRA's actual succession owner for prospective course alternatives.

The successor has separately admitted rules, account/practice dispositions and
an empty intervening record. It changes the future, not the scientific past.
No selected new institution, actual new historical event or actor is asserted.
"""
from copy import copy
from dataclasses import dataclass
from mastra.families import Held


@dataclass(frozen=True)
class PreparedSuccession:
    before: object
    after: object
    change: object
    joined_scope: tuple
    derived_record: object
    excluded: tuple


def _revision(field, record, before, after, change, admitted, *, observed=False, replayed=None):
    from mastra.horizon import DatedInquiry
    from mastra.succession import identity, revise
    if (type(before) is not DatedInquiry or type(after) is not DatedInquiry
            or before not in admitted or after not in admitted
            or before.records!=(record,)
            or len(after.fields)!=1 or len(after.records)!=1
            or bool(after.records[0].decisions)!=observed):
        raise Held('unadmitted prospective institutional succession or intervening observation')
    if replayed is None:
        if before.fields!=(field,):
            raise Held('unadmitted prospective institutional succession or intervening observation')
        actual=before
    else:
        # Only the enclosing itinerary reader supplies the live owner-rebuilt
        # predecessor. Keep the captured admitted inquiry as the exact warrant,
        # never as the solver substrate and never as a free scope alias.
        if (type(replayed) is not DatedInquiry or replayed.fields!=(field,)
                or replayed.records!=(record,) or identity(replayed)!=identity(before)
                or replayed.budget!=before.budget):
            raise Held('changed replayed succession predecessor')
        actual=replayed
    return revise(actual,after,change,admitted=admitted)


def _prepared(before, after, change, revision):
    return PreparedSuccession(before,after,change,revision.inquiry.fields[0].scope,
                              revision.inquiry.records[0],revision.excluded)


def prepare_successor(field, record, before, after, change, *, admitted):
    """Derive a scope for independent prospective correspondence admission."""
    revision=_revision(field,record,before,after,change,admitted)
    return _prepared(before,after,change,revision)


def resolve_successor(field, record, prepared, admitted, *, replayed=None):
    if type(prepared) is not PreparedSuccession or prepared not in admitted:
        raise Held('independent prepared succession admission required')
    revision=_revision(field,record,prepared.before,prepared.after,prepared.change,admitted,replayed=replayed)
    if _prepared(prepared.before,prepared.after,prepared.change,revision)!=prepared:
        raise Held('changed prepared institutional succession')
    return revision.inquiry.fields[0]


def successor_prefix(field, prefix, joined):
    """Pin the owner's joined solver to an original compatible past.

    Owner revise already enforces conservation of the compatible past domain.
    Do not enumerate the successor's simulated prior history or create a new
    independently observed Record. Preserve every occurred past commitment.
    """
    import z3 as z
    if prefix.prefix is None or prefix.prefix.record.scope!=field.scope:
        raise Held('unmatched predecessor prefix')
    cut=prefix.prefix.record.through
    past={k for k,a in field.rules.items() if a.at<=cut}
    if past!={k for k,a in joined.rules.items() if a.at<=cut} or joined.unknown:
        raise Held('unmatched successor past or unresolved future')
    result=copy(joined); result.solver=z.Solver(); result.solver.set(timeout=10000)
    result.solver.add(*joined.solver.assertions(),
                      *(joined.choices[k]==(k in prefix.prefix.occurred) for k in past))
    result.committed=joined.obligations|prefix.prefix.occurred
    if not result._sat(): raise Held('owner succession lost an original compatible past')
    return result,()
