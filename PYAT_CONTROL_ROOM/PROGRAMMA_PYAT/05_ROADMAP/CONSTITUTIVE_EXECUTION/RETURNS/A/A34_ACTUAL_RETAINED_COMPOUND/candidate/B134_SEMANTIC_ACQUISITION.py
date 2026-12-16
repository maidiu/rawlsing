"""Conserve incumbent acquisition accounting across refusal and interruption.

One local invocation budget, not an issuer ledger, global spend limit or
proof of durable external effects. A returned product is counted even if
adoption fails; an entered but unreturned invocation reserves one job.
"""
from mastra.families import Held
from mastra.custody import local_transaction
from mastra.rivals import _receive
from B125_SEMANTIC_ORIGINATION import read_cut


def acquire_one(study, request, issuer, jobs, before, *, parent):
    """Return an action, remaining invocation capacity and optional stop."""
    if type(jobs) is not int or jobs < 0 or (jobs and issuer is None):
        raise ValueError("explicit nonnegative acquisition budget")
    calls = study.calls
    if type(calls) is not int or calls < 0:
        raise Held("invalid incumbent call accounting")
    entered = returned = False

    def counted(scope):
        nonlocal entered, returned
        if entered or scope != request:
            raise Held("changed or repeated issuance request")
        entered = True
        product = issuer(scope)
        returned = True
        return product

    action = dict(parent=parent, scope=list(request))
    error = None
    try:
        with local_transaction(study):
            received, fresh = _receive(study, request, counted if jobs else None)
            if (type(fresh) is not int or fresh != int(returned)
                    or study.calls != calls + fresh or (entered and not returned)
                    or (returned and not received)):
                raise Held("incumbent acquisition accounting disagreement")
            if received:
                after = read_cut(study)
                if (after["basis"] != before["basis"] or
                    any(after["meanings"].get(a) != m for a,m in before["meanings"].items()) or
                    any(p not in after["pins"] for p in before["pins"]) or
                    request not in study.panels):
                    raise Held("acquisition did not conserve prior scientific grounds")
    except Exception as exc:
        error = exc
    # The callback boundary distinguishes a returned invocation from a call
    # which may have effected an external transaction before raising.
    delta = study.calls - calls if type(study.calls) is int else None
    capacity = jobs - int(entered)
    if delta != int(returned) or capacity < 0:
        return (dict(action, state="ACCOUNTING_HELD", returned_callbacks=int(returned),
                     observed_call_delta=delta, reason="incumbent call accounting disagreement"),
                None, "ACQUISITION_ACCOUNTING_HELD")
    if entered and not returned:
        return (dict(action, state="UNSETTLED_EXTERNAL_EFFECT", new_issuances=0,
                     reserved_unsettled=1, error_type=type(error).__name__),
                capacity, "ACQUISITION_UNSETTLED")
    if error is not None:
        return (dict(action, state="HELD" if isinstance(error, Held) else "FAILED",
                     new_issuances=int(returned), error_type=type(error).__name__,
                     reason=str(error)), capacity, "ACQUISITION_HELD" if isinstance(error, Held)
                     else "ACQUISITION_FAILED")
    return (dict(action, state="RECEIVED" if received else "NO_RETAINED_OR_ISSUER",
                 new_issuances=fresh), capacity,
            None if received else "NO_ELIGIBLE_ACQUISITION")
