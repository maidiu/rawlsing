"""Schedule independently meaningful conceptual diagnostics via existing Study.

No new evidence owner: a nomination is not an issuance grant, and an
unmeasured diagnostic is not a prediction contradiction or observation.
"""
from math import prod

MISSING='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
BUDGET='HELD_CONCEPT_DIAGNOSTIC_BUDGET'


def candidates(reports,current):
    domains=current['domains'];limit=current['cell_budget']
    panels=tuple(set(p['axes']) for p in current['panels'])
    offers=tuple(map(tuple,current['offers']))
    rows=[]
    for r in reports:
        if r['status']!=MISSING:continue
        scope=tuple(r['scope']);required=set(scope)
        if not scope or len(required)!=len(scope) or not required<=set(domains):
            raise ValueError('unbound conceptual diagnostic scope')
        if any(required<=p for p in panels):continue
        cost=prod(len(domains[a]) for a in scope)
        options=[]
        if cost<=min(limit,4096):
            for i,q in enumerate(offers):
                if not required<=set(q) or len(q)!=len(set(q)) or not set(q)<=set(domains):continue
                n=prod(len(domains[a]) for a in q)
                if n<=limit:options.append((n,i,q))
        option=min(options) if options else None
        rows.append(dict(concept=r['concept'],definition_digest=r['definition_digest'],
            scope=list(scope),cells=cost,
            status=('HELD_DIAGNOSTIC_CELL_BUDGET' if cost>min(limit,4096) else
                    'AUTHORIZED_OFFER_AVAILABLE' if option else 'UNMEASURED_NO_ELIGIBLE_OFFER'),
            request=list(option[2]) if option else None))
    return rows


def qualify(assessment,reports,current):
    """Keep empirical prediction fields intact; attach separate research work."""
    if not reports:return assessment
    rows=candidates(reports,current)
    return dict(assessment,conceptual_diagnostics=reports,conceptual_nominations=rows,
        conceptual_request=next((r for r in rows if r['request'] is not None),None))


def archive_reason(assessment,last,current):
    """Reopen even a settled prediction family when its conceptual audit is due."""
    reports=assessment.get('conceptual_diagnostics',())
    if not reports or 'domains' not in current or 'cell_budget' not in current:return None
    panels=tuple(set(p['axes']) for p in current['panels'])
    for r in reports:
        if r['status']==MISSING and any(set(r['scope'])<=p for p in panels):
            return 'CONCEPT_DIAGNOSTIC_JOINT_NOW_RETAINED'
        if r['status']==BUDGET and last.get('evaluation_options')!=current['evaluation_options']:
            return 'CHANGED_CONCEPT_DIAGNOSTIC_LIMITS'
    if any(r['request'] for r in candidates(reports,current)):
        return 'UNFULFILLED_CONCEPT_DIAGNOSTIC'
    return None


def selection(active,reopened,retrospective):
    """Only after ordinary empirical discrimination has no request."""
    for kind,family,a in [('CONCEPT_ACTIVE',None,active),
            *([('CONCEPT_RETROSPECTIVE',retrospective['family'],retrospective['assessment'])] if retrospective else []),
            *(('CONCEPT_REOPENED',r['family'],r['assessment']) for r in reopened)]:
        q=a.get('conceptual_request')
        if q is not None:
            row=dict(kind=kind,request=q['request'],concept=q['concept'],definition_digest=q['definition_digest'])
            if family is not None:row['family']=family
            return row
    return dict(kind='NONE',request=None)
