"""Use the one actual C30 Field for science and guarded plural entrance.
No independent historical draw, empirical join, scenario or actor admission.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Prepared:
    joined: object
    grade: str = 'DERIVED_OPERANDS__EXTERNAL_ADMISSION_REQUIRED'

    @property
    def history(self):
        return self.joined.history

    @property
    def participation_plan(self):
        return self.joined.revision.joined.plan

    @property
    def correspondence(self):
        return self.joined.correspondence


def prepare(study,fields,premise,histories,models,*,admitted,equivalences=()):
    from C30_JOINED_READER import assemble
    return Prepared(assemble(study,fields,premise,histories,models,
                             admitted=admitted,equivalences=equivalences))


def _bound(prepared,admitted):
    from mastra.families import Held
    if type(prepared) is not Prepared:
        raise Held('expected a prepared joined material scenario')
    h=prepared.history
    if (h.field is not prepared.joined.revision.joined.field
            or h.field.scope!=prepared.correspondence.scope
            or h.plan.material!=prepared.participation_plan.material):
        raise Held('prepared material scopes disagree')
    admitted=frozenset(admitted)
    if (h.record not in admitted or prepared.correspondence not in admitted
            or any(c not in admitted for c in h.exposures)):
        raise Held('derived scenario requires external admission')
    return h,admitted


def read(study,finding,prepared,request,*,admitted,**limits):
    from history_recipient import read_coupled_provisions
    from mastra.families import Held
    h,admitted=_bound(prepared,admitted)
    claims=tuple(c for c in h.exposures if c.role==request.role)
    if not claims:
        raise Held('no admitted exposure meaning for requested recipient')
    return read_coupled_provisions(study,finding,h.field,h.record,claims,request,
                                   prepared.correspondence,admitted=admitted,**limits)


def read_science(study,prepared,demands,*,admitted,**limits):
    """Separate research output from C6; same prepared Field and warrants."""
    from C30_JOINED_READER import read as read_joined
    _,admitted=_bound(prepared,admitted)
    return read_joined(study,prepared.joined,demands,admitted=admitted,**limits)


def read_profile(study,finding,prepared,binding,demands,*,minimum,admitted,**limits):
    """One C30 scientific/material read with D12 profile-specific C6 support.

    The separately admitted prospective binding is not inferred from the C6
    packet. Preserve research witnesses and expose only recipient grades.
    The older history-only read remains available for empty partial records.
    """
    from compound_profile_recipient import read_compound
    _,admitted=_bound(prepared,admitted)
    return read_compound(study,prepared.joined,demands,minimum=minimum,
                         admitted=admitted,binding=binding,finding=finding,**limits)
