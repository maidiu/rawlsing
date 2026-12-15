"""Compose C26/C27/C28 and deliver to the existing D10/A29 reader.
No independent field sampling, empirical join, scenario or actor admission.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Prepared:
    history: object
    participation_plan: object
    correspondence: object
    grade: str = 'DERIVED_OPERANDS__EXTERNAL_ADMISSION_REQUIRED'


def prepare(study,fields,premise,histories,models,*,admitted):
    from C27_JOINED_HISTORY import materialize as history
    from C28_JOINED_PARTICIPATION import materialize as participation
    fields,models,admitted=tuple(fields),tuple(models),frozenset(admitted)
    histories=tuple((r,tuple(c)) for r,c in histories)
    h=history(fields,premise,histories,admitted=admitted)
    p=participation(study,fields,premise,models,admitted=admitted)
    if h.plan.material!=p.plan.material or h.field.scope!=p.field.scope:
        raise ValueError('history and participation disagree on material identity')
    # Both incumbent materializations share one exact root scope; only the
    # historical Field instance is subsequently used. No independent draws.
    return Prepared(h,p.plan,p.correspondence)


def read(study,finding,prepared,request,*,admitted,**limits):
    from history_recipient import read_coupled_provisions
    from mastra.families import Held
    if type(prepared) is not Prepared:
        raise Held('expected a prepared joined material scenario')
    h=prepared.history
    if (h.field.scope!=prepared.correspondence.scope
            or h.plan.material!=prepared.participation_plan.material):
        raise Held('prepared material scopes disagree')
    admitted=frozenset(admitted)
    if (h.record not in admitted or prepared.correspondence not in admitted
            or any(c not in admitted for c in h.exposures)):
        raise Held('derived scenario requires external admission')
    claims=tuple(c for c in h.exposures if c.role==request.role)
    if not claims:
        raise Held('no admitted exposure meaning for requested recipient')
    return read_coupled_provisions(study,finding,h.field,h.record,claims,request,
                                   prepared.correspondence,admitted=admitted,**limits)
