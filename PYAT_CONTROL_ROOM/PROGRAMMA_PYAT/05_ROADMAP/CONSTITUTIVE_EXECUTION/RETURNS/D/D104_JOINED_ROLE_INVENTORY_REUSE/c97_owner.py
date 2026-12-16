def source_dependencies(s):return (s,s.snapshot,*course_dependencies(s.courses),*s.conditions)


def dependencies(p):return (p,*source_dependencies(p.search),*p.links)


def receive(study,p,*,admitted,warrant,history_limits=None,lineage_limits=None):
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_SITUATED_PROFILE_CORRESPONDENCE' or not warrant
            or any(x not in admitted for x in dependencies(p))
            or prepare(study,p.search,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                       link_budget=p.link_budget)!=p):
        raise DiscoveryHold('unadmitted or changed situated scientific derivation')
    s=p.search
    return ParticipationIntent(s.courses.search.root,s.snapshot,s.courses.claims,p.links,s.minimum,s.offers,s.withdrawals,warrant,p)


def verify(study,intent,*,admitted,history_limits=None,lineage_limits=None):
    p=intent.derivation
    if (type(p) is not Prepared or receive(study,p,admitted=admitted,warrant=intent.warrant,
            history_limits=history_limits,lineage_limits=lineage_limits)!=intent):
        raise DiscoveryHold('changed situated participation intent')
