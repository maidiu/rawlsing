"""C29: preserve local scientific hypotheses, with explicit cross-view identity.

Material identity alone does not identify a theory. Use the incumbent
challenge_links and its minimal revisions/discriminants without changing
what one dropped hypothesis means. No empirical or actor authority.
"""
from dataclasses import dataclass, replace
from C28_JOINED_PARTICIPATION import materialize as joined_materialize, local_hypothesis_source


@dataclass(frozen=True)
class Hypothesis:
    scope: tuple
    source: str
    profile: object


@dataclass(frozen=True)
class Equivalence:
    name: str
    members: tuple[Hypothesis, ...]
    warrant: str


def hypothesis(link):
    return Hypothesis(link.origin[0],link.origin[3],link.profile)


def group_sources(links,equivalences=(),*,admitted=()):
    """Keep original (source, profile) groups within each local scope.

    Only an admitted explicit assertion can identify hypotheses across
    different scopes, and only for the exact same profile. Return per-link
    source keys, never discard local evidence/provenance.
    """
    links,equivalences,admitted=tuple(links),tuple(equivalences),frozenset(admitted)
    hypotheses=tuple(hypothesis(l) for l in links)
    known=set(hypotheses)
    groups,names={},set()
    for e in equivalences:
        if (type(e) is not Equivalence or e not in admitted or not e.name or not e.warrant
                or e.name in names or len(e.members)<2 or len(set(e.members))!=len(e.members)
                or not set(e.members)<=known or set(e.members)&groups.keys()
                or len({h.scope for h in e.members})!=len(e.members)
                or len({h.profile for h in e.members})!=1):
            raise ValueError('unadmitted, overlapping or nonidentical hypothesis equivalence')
        names.add(e.name)
        key=repr(('C29_SHARED',e.name,e.warrant))
        groups.update((h,key) for h in e.members)
    return tuple(groups.get(h,local_hypothesis_source(l)) for h,l in zip(hypotheses,links))


@dataclass(frozen=True)
class RevisionScenario:
    joined: object
    correspondence: object
    equivalences: tuple
    origins: tuple
    grade: str = 'DERIVED_REVISION_SCENARIO__EXTERNAL_ADMISSION_REQUIRED'


def materialize(study,fields,premise,models,*,admitted,equivalences=()):
    admitted,equivalences=frozenset(admitted),tuple(equivalences)
    j=joined_materialize(study,fields,premise,models,admitted=admitted)
    keys=group_sources(j.plan.links,equivalences,admitted=admitted)
    links=tuple(replace(l,source=k) for l,k in zip(j.correspondence.links,keys))
    m=replace(j.correspondence,links=links)
    origins=tuple((k,l.profile,l.origin) for k,l in zip(keys,j.plan.links))
    return RevisionScenario(j,m,equivalences,origins)


def explain(challenge,scenario):
    """Transport exact incumbent conflicts/revisions back to local warrants.

    Revision witnesses are possibilities, never observations. Test packages
    remain owner results. A dropped group does not establish which source
    or particular practice was wrong.
    """
    index={}
    for key,profile,origin in scenario.origins:
        index.setdefault((key,profile),[]).append(origin)
    if (challenge.record.scope!=scenario.joined.field.scope
            or set(challenge.assumptions)!=index.keys()):
        raise ValueError('challenge belongs to different field or hypothesis set')
    def decode(groups):
        return tuple((g,tuple(index[g])) for g in groups)
    return {'conflicts':tuple(decode(g) for g in challenge.conflicts),
            'revisions':tuple((decode(g),w) for g,w in challenge.revisions),
            'observational_packages':tuple(decode(g) for g in challenge.discriminants()),
            'record':challenge.record,'sources':challenge.sources}


def _links():
    from C28_JOINED_PARTICIPATION import LinkPlan,Profile
    p=Profile(('A',),frozenset({(1,)}))
    a=('work','one',2,'a'); b=('care','one',2,'b')
    return (LinkPlan('shift','p',p,(a,'shift','p','H','work model','map')),
            LinkPlan('study','p',p,(a,'training','p','H','work model','map')),
            LinkPlan('study','p',p,(b,'course','person','H','care model','map')))


def test_preserve_local_group_not_cross_scope_text_match():
    l=_links(); keys=group_sources(l)
    assert keys[0]==keys[1] and keys[1]!=keys[2]
    assert len({(k,x.profile) for k,x in zip(keys,l)})==2
    e=Equivalence('same theory',(hypothesis(l[0]),hypothesis(l[2])),'admitted shared theory')
    assert len(set(group_sources(l,(e,),admitted=(e,))))==1
    import pytest
    with pytest.raises(ValueError,match='unadmitted'):
        group_sources(l,(e,))


def test_refuse_alias_of_different_profile_and_wrong_group():
    import pytest
    from C28_JOINED_PARTICIPATION import Profile
    l=_links(); changed=replace(l[2],profile=Profile(('A',),frozenset({(0,)})))
    e=Equivalence('wrong',(hypothesis(l[0]),hypothesis(changed)),'asserted')
    with pytest.raises(ValueError,match='nonidentical'):
        group_sources((*l[:2],changed),(e,),admitted=(e,))
    e=Equivalence('same',(hypothesis(l[0]),hypothesis(l[2])),'asserted')
    q=replace(e,name='also same')
    with pytest.raises(ValueError,match='overlapping'):
        group_sources(l,(e,q),admitted=(e,q))


def test_explain_retains_all_local_origins_and_witness():
    from types import SimpleNamespace
    l=_links(); keys=group_sources(l)
    origins=tuple((k,x.profile,x.origin) for k,x in zip(keys,l))
    a,b=tuple(dict.fromkeys((k,p) for k,p,_ in origins))
    scope=('joined','one',2,'digest')
    c=SimpleNamespace(assumptions=(a,b),conflicts=((a,b),),
        revisions=(((a,),('witness-a',)),((b,),('witness-b',))),
        discriminants=lambda:((a,),(b,)),record=SimpleNamespace(scope=scope),sources=('evidence',))
    scenario=SimpleNamespace(origins=origins,joined=SimpleNamespace(field=SimpleNamespace(scope=scope)))
    out=explain(c,scenario)
    assert len(out['conflicts'][0][0][1])==2
    assert out['revisions'][0][1]==('witness-a',)
    assert len(out['observational_packages'][0][0][1])==2
    import pytest
    c.record.scope=('other',)
    with pytest.raises(ValueError,match='different field'):
        explain(c,scenario)
