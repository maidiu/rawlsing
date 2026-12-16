def _validate_rule(rule,admitted,pair_budget):
    from C133_TEMPORAL_FORMATION_RECIPIENT import Plan
    from C129_FORWARD_PROFILE_STAFFING import Plan as ProfilePlan
    require(type(rule) is TransitionRule and rule in admitted and rule.warrant and rule.bearer
            and type(rule.temporal_plan) is Plan and rule.temporal_plan in admitted
            and all(type(p) is ProfilePlan and p in admitted and p.bearer==rule.bearer
                    for p in (rule.earlier_profile_plan,rule.later_profile_plan))
            and type(pair_budget) is int and pair_budget>0,'unadmitted same-bearer transition hypothesis')
    plans=(rule.earlier_profile_plan,rule.later_profile_plan)
    require(plans[0].claim==plans[1].claim,
            'continuing claim required; retirement/emergence remains separate material history')
    if rule.allowed is not None:
        domains=tuple(tuple(next(a.states for a in p.snapshot.axes if a.name==k)
                            for k,_,_ in p.source_axes) for p in plans)
        require(type(rule.allowed) is tuple and all(type(pair) is tuple and len(pair)==2
                and all(type(cell) is tuple and len(cell)==len(ds)
                        and all(v in d for v,d in zip(cell,ds))
                        for cell,ds in zip(pair,domains)) for pair in rule.allowed)
                and len(set(rule.allowed))==len(rule.allowed),'unbound explicit profile transition relation')
    return plans


def read(left_study,right_study,left_finding,right_finding,rule,*,admitted,entrances,registry,
         pair_budget=65536,profile_limits=None):
    plans=_validate_rule(rule,admitted,pair_budget)
    base=temporal_read(left_study,right_study,left_finding,right_finding,rule.temporal_plan,
                admitted=admitted,entrances=entrances,registry=registry,profile_plans=plans,
                profile_limits=profile_limits)
    result=_join(base,rule,budget=pair_budget)
    # Joining independent evidence after the F7/C129 closing check cannot
    # create a new source lease.
    from C35_TARGET_FAMILY import capture
    from mastra import recipient as r
    for p,s,f in zip(plans,(left_study,right_study),(left_finding,right_finding)):
        require(capture(s)==p.snapshot and p in admitted,'changed local profile source')
        r._resolve(s,f)
    require(rule in admitted,'changed hypothetical transition premise')
    return result
