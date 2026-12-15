"""Independent proposed reader of existing scope history, not native integration.
Historical scope at a named evidence cut is distinct from present scope.
"""
from copy import deepcopy


def scope_at_unique_event_cut(actor, form, event_ref):
    paths=actor.get('evidence_paths',[])
    positions={}
    for i,p in enumerate(paths):
        event=p.get('event')
        if isinstance(event,str):positions.setdefault(event,[]).append(i)
    cut=positions.get(event_ref,[])
    if len(cut)!=1:return None
    history=form.get('prior_scopes',[])
    current=form.get('scope',{})
    if not isinstance(history,list) or not isinstance(current,dict):return None
    prev=-1;first_after=None
    for row in history:
        if not isinstance(row,dict) or not isinstance(row.get('scope'),dict):return None
        rank=positions.get(row.get('event'),[])
        if len(rank)!=1 or rank[0]<=prev:return None
        prev=rank[0]
        # The ordinary writer records an event, not candidate ordering.
        # Do not silently invent which scope existed within that event.
        if prev==cut[0]:return None
        if prev>cut[0] and first_after is None:first_after=row['scope']
    return deepcopy(current if first_after is None else first_after)


def prior_feeding_basis_with_scope_cut(actor, motif, target, before_event, read, digest):
    """Keep the exact original qualifier; replace only mutable scope in digest.
    Do not lend past scope to current recruitment, or assert source standing.
    """
    old=read(actor,motif,target,before_event)
    if old is None:return None
    form=actor['forms'][target]
    scope=scope_at_unique_event_cut(actor,form,before_event)
    if scope is None:return None
    basis={k:deepcopy(form.get(k)) for k in ('id','actor','kind','origin','evidence','enables','content','scope')}
    basis['scope']=scope
    return {**old,'form_digest':digest(basis)}
