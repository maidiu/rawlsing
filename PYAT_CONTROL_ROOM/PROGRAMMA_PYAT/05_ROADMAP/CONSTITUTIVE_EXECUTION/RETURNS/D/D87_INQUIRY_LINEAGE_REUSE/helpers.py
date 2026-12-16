def _reusable_inputs(args,options):
    """Exact finite value inputs; one-shot or foreign objects keep cold replay."""
    from dataclasses import fields,is_dataclass
    stack=[args,options];seen=set();budget=100000
    while stack:
        budget-=1
        if budget<0:return False
        v=stack.pop();t=type(v)
        if v is None or t in (str,int,bool,F,bytes):continue
        # Do not rescan shared value subtrees; owners validate actual grammar.
        if id(v) in seen:continue
        seen.add(id(v))
        if t in (tuple,list):stack.extend(v);continue
        if t is dict:
            stack.extend(v.keys());stack.extend(v.values());continue
        if (is_dataclass(v) and not isinstance(v,type) and t.__module__.startswith('B')
                and t.__dataclass_params__.frozen):
            stack.extend(getattr(v,f.name) for f in fields(v));continue
        return False
    return True


def _continue_verified(c,stage,prior,stage_count,*,new_stage=False):
    """Same invocation only: no public checkpoint or retained authority."""
    c.nodes=c.answers=0
    if new_stage:
        if not _verified(stage.certificate,c):raise ValueError('stage certificate not verified')
        c.nodes=c.answers=0
    state=follow_verified(stage.certificate,stage.history,c)
    total=prior['total_spent']+state['spent_cost']-(F() if new_stage else prior['spent_cost'])
    attempts=prior['total_attempt_steps']+len(stage.history)-(0 if new_stage else len(prior['history']))
    limit=prior['remaining_depth']+prior['total_attempt_steps']
    initial_cash=None if prior['remaining_cash'] is None else prior['remaining_cash']+prior['total_spent']
    if attempts>limit or state['remaining_depth']!=limit-attempts or initial_cash is not None and state['remaining_cash']!=initial_cash-total:raise AssertionError('chain budget not conserved')
    return dict(state,total_spent=total,total_attempt_steps=attempts,stage_count=stage_count,grade='DECLARED_INQUIRY_CHAIN_NOT_ACTUAL_MEASUREMENT_OR_ISSUER_AUTHORITY')


