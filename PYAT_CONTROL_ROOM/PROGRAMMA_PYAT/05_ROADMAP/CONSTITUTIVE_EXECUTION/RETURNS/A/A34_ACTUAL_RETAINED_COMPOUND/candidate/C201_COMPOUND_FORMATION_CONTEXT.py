"""Independently qualified plural material/scientific courts in one proposal context.

Each existing owner still computes its own court. No averaging, causal
transport, selection, automatic reconciliation or nested universal authority.
"""
from dataclasses import dataclass
from hashlib import sha256
from C115_BECOMING_FORMATIONS import require,episode_id,canonical
from C124_FORWARD_RECIPIENT import replay


@dataclass(frozen=True)
class NamedCourt:
    label: str
    context: object
    warrant: str


@dataclass(frozen=True)
class CompoundContext:
    parent_id: str
    field_scope: tuple
    courts: tuple
    warrant: str
    court_budget: int = 8
    payload_budget: int = 131072


def _text(x,n=3000):return type(x) is str and 0<len(x.strip())<=n


def context(parent,field,fabric,history,structural,*,admitted):
    from C179_STRUCTURAL_FORMATION_CONTEXT import StructuralContext,context as read_court
    from C193_TEMPORAL_FORMATION_CONTEXT import TemporalContext
    from C197_COMPARATIVE_FORMATION_CONTEXT import ComparativeContext
    from C200_COLLECTIVE_FORMATION_CONTEXT import PowerContext
    require(type(admitted) is tuple and type(structural) is CompoundContext and structural in admitted
            and structural.parent_id==episode_id(parent) and structural.field_scope==parent.scope==field.scope
            and history is not None and history in admitted and _text(structural.warrant)
            and type(structural.courts) is tuple and 2<=len(structural.courts)<=8
            and type(structural.court_budget) is int and 1<=structural.court_budget<=8
            and type(structural.payload_budget) is int and 1<=structural.payload_budget<=196608,
            'unadmitted or stale compound formation context')
    labels=set();contexts=[]
    for row in structural.courts:
        require(type(row) is NamedCourt and row in admitted and _text(row.label,200) and row.label not in labels
                and _text(row.warrant) and type(row.context) in (StructuralContext,TemporalContext,ComparativeContext,PowerContext)
                and row.context in admitted and row.context not in contexts
                and row.context.parent_id==structural.parent_id and row.context.field_scope==structural.field_scope,
                'unadmitted, duplicate, nested or mismatched constituent court')
        labels.add(row.label);contexts.append(row.context)
    family,pairs=replay(history,admitted=admitted)
    require(family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' and sum(e==parent and f.scope==field.scope for e,f in pairs)==1,
            'unbound compound material parent')
    rows=[];used=0;computed=0;included=0
    for i,row in enumerate(structural.courts):
        base=dict(label=row.label,warrant=row.warrant,kind=type(row.context).__name__)
        if i>=structural.court_budget:
            rows.append(dict(base,recruitment='UNSEARCHED_COURT_BUDGET',payload=None,payload_digest=None,payload_bytes=None));continue
        # An actual held result is retained as such. Invalid/stale context
        # raises through the owner rather than being concealed as a hold.
        result=read_court(parent,field,fabric,history,row.context,admitted=admitted)
        require(type(result) is dict and result.get('parent')==structural.parent_id and result.get('selected') is None,
                'changed constituent court parent or selection')
        raw=canonical(result).encode();n=len(raw);computed+=1
        identity=sha256(raw).hexdigest()
        if n>structural.payload_budget-used:
            rows.append(dict(base,recruitment='COMPUTED_PAYLOAD_OMITTED_BUDGET',payload=None,payload_digest=identity,payload_bytes=n));continue
        used+=n;included+=1
        rows.append(dict(base,recruitment='RETAINED_COURT_PAYLOAD',payload=result,payload_digest=identity,payload_bytes=n))
    return dict(grade='PLURAL_INDEPENDENT_FORMATION_COURTS_NOT_SYNTHETIC_VERDICT',parent=structural.parent_id,
                scope=field.scope,warrant=structural.warrant,
                recruitment_state='COMPLETE_BOUNDED_COURT_RECRUITMENT' if included==len(rows) else 'PARTIAL_COURT_RECRUITMENT',
                courts=tuple(rows),computed=computed,included=included,unsearched=len(rows)-computed,
                omitted_computed=computed-included,payload_bytes=used,payload_budget=structural.payload_budget,
                caution='Each court retains its own scope, evidence, uncertainty and contradictions. Complete recruitment does not certify court completeness. Use combined context to propose and independently challenge alternative material formations, not a pooled verdict or mandated transformation.',selected=None)
