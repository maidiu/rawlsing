"""C28: transport admitted participation conditions into one material field.

One common finite empirical frame only. No respondent join, new cohort law,
independent draws per practice, source issuance or actor assignment.
"""
from dataclasses import dataclass
from C26_INTERPENETRATION import plan, compose


@dataclass(frozen=True)
class LinkPlan:
    activity: str
    bearer: str
    profile: object
    origin: tuple


@dataclass(frozen=True)
class ParticipationPlan:
    material: object
    basis: object
    axes: tuple
    links: tuple[LinkPlan, ...]
    sources: tuple


def translate(study, fields, premise, models, *, admitted):
    """Conserve each local condition, even on the same act and bearer.

    The incumbent assigns one profile to each bearer across active links.
    Conditions on the same bearer therefore intersect rather than consume
    two cohort members. Distinct roles consume distinct cohort members.
    """
    fields,models,admitted=tuple(fields),tuple(models),frozenset(admitted)
    p=plan(fields,premise,admitted=admitted)
    basis,domains,_=study.evidence()
    if not basis.frame or len(fields)!=len(models):
        raise ValueError('one finite common frame and matching views required')
    axes,links,sources={},[],[]
    acts={a.key:a for a in p.acts}
    for f,b,m in zip(fields,premise.bindings,models):
        if (m not in admitted or m.scope!=f.scope or m.basis!=basis
                or not m.source or not m.links):
            raise ValueError('unadmitted correspondence or different cohort')
        focus=tuple(a for a,_,_ in m.axes)
        if (not focus or len(set(focus))!=len(focus)
                or set(focus)!={a for link in m.links for a in link.profile.axes}):
            raise ValueError('unbound local interpretation')
        study._roles(focus)
        for a,ref,reading in m.axes:
            if a not in domains or study.refs[a]!=ref or study.meanings[a]!=reading:
                raise ValueError('changed empirical reference or reading')
            axes[a]=(a,ref,reading)
        A,P=dict(b.activities),dict(b.parties)
        sources.append((f.scope,m.source,b.warrant))
        for l in m.links:
            e=l.profile
            if (not l.source or l.activity not in A or l.bearer not in P
                    or l.bearer not in f.rules[l.activity].parties
                    or P[l.bearer] not in acts[A[l.activity]].parties):
                raise ValueError('unbound participant')
            if (len(set(e.axes))!=len(e.axes) or not set(e.axes)<=set(focus)
                    or any(len(c)!=len(e.axes) or any(v not in domains[k]
                         for k,v in zip(e.axes,c)) for c in e.cells)):
                raise ValueError('unbound cohort profile')
            links.append(LinkPlan(A[l.activity],P[l.bearer],e,
                         (f.scope,l.activity,l.bearer,l.source,m.source,b.warrant)))
    study._roles(tuple(axes))
    return ParticipationPlan(p,basis,tuple(axes.values()),tuple(links),tuple(sources))


def local_hypothesis_source(link):
    # Local scope + original source; profile is separately the owner's key.
    return repr(('C28_LOCAL',link.origin[0],link.origin[3]))


@dataclass(frozen=True)
class JoinedParticipation:
    plan: ParticipationPlan
    field: object
    correspondence: object
    grade: str = 'DERIVED_SCENARIO__EXTERNAL_ADMISSION_REQUIRED'


def materialize(study,fields,premise,models,*,admitted):
    from mastra.families import Event
    from mastra.participation import Correspondence,Participation
    fields,models=tuple(fields),tuple(models)
    if any(type(m) is not Correspondence or any(type(l) is not Participation
            or type(l.profile) is not Event for l in m.links) for m in models):
        raise ValueError('actual owner correspondence required')
    p=translate(study,fields,premise,models,admitted=admitted)
    q,f=compose(fields,premise,admitted=admitted)
    if p.material!=q:
        raise ValueError('material plan changed during translation')
    # The owner groups by (source, profile) across linked acts. Keep
    # one local hypothesis identity while retaining every origin in p.links.
    links=tuple(Participation(l.activity,l.bearer,l.profile,local_hypothesis_source(l)) for l in p.links)
    m=Correspondence(p.basis,f.scope,p.axes,links,repr(p.sources))
    return JoinedParticipation(p,f,m)


@dataclass(frozen=True)
class Profile:
    axes: tuple
    cells: frozenset


@dataclass(frozen=True)
class Link:
    activity: str
    bearer: str
    profile: object
    source: str


@dataclass(frozen=True)
class Model:
    basis: object
    scope: tuple
    axes: tuple
    links: tuple
    source: str


@dataclass(frozen=True)
class Frame:
    frame: tuple


class StudyDouble:
    refs={'A':'ref-A','B':'ref-B'}
    meanings={'A':'reading-A','B':'reading-B'}
    basis=Frame(('members',4))
    def evidence(self):
        return self.basis,dict.fromkeys('AB',(0,1)),()
    def _roles(self,focus):
        assert set(focus)<=self.refs.keys()


def _test_inputs():
    from C26_INTERPENETRATION import _fixture
    a,b,c,admitted=_fixture()
    s=StudyDouble()
    def m(f,act,role,axis):
        return Model(s.basis,f.scope,((axis,s.refs[axis],s.meanings[axis]),),
            (Link(act,role,Profile((axis,),frozenset({(1,)})),'local link'),),'local model')
    x,y=m(a,'training','p','A'),m(b,'course','person','B')
    return s,(a,b),c,(x,y),(*admitted,x,y)


def test_same_bearer_same_act_retains_both_conditions():
    s,fields,c,models,admitted=_test_inputs()
    p=translate(s,fields,c,models,admitted=admitted)
    assert [l.activity for l in p.links]==['study','study']
    assert [l.bearer for l in p.links]==['p','p']
    assert tuple(a for a,_,_ in p.axes)==('A','B')
    assert [l.profile.axes for l in p.links]==[('A',),('B',)]
    assert p.links[0].origin!=p.links[1].origin
    # Exact finite reference over 4 members with both margins 2.
    from itertools import combinations
    cohorts=[(set(a),set(b)) for a in combinations(range(4),2)
                            for b in combinations(range(4),2)]
    assert sum(bool(a&b) for a,b in cohorts)==30
    assert sum(not (a&b) for a,b in cohorts)==6
    assert all(a and b for a,b in cohorts) # separate local feasibility cannot prove joint feasibility


def test_wrong_membership_and_reading_refused():
    from dataclasses import replace
    import pytest
    s,fields,c,(x,y),admitted=_test_inputs()
    z=replace(y,basis=Frame(('different members',4)))
    with pytest.raises(ValueError,match='different cohort'):
        translate(s,fields,c,(x,z),admitted=(*admitted,z))
    z=replace(y,axes=(('B','ref-B','changed reading'),))
    with pytest.raises(ValueError,match='changed empirical'):
        translate(s,fields,c,(x,z),admitted=(*admitted,z))
    with pytest.raises(ValueError,match='unadmitted correspondence'):
        translate(s,fields,c,(x,y),admitted=admitted[:-1])


def test_actual_incumbent_reach():
    from fractions import Fraction
    from C26_INTERPENETRATION import _fixture
    from mastra.families import Basis,Bound,match
    from mastra.inquiry import Study,Reading
    from mastra.participation import Correspondence,Participation,reach
    basis=Basis('model','one shift','count','generated',('four',4))
    class Four(Study):
        def evidence(self):
            half=Fraction(1,2)
            return basis,dict.fromkeys('AB',(0,1)),tuple(
                Bound(basis,k,match(**{k:1}),half,half) for k in 'AB')
    s=Four(None,None,{k:k for k in 'AB'},
        {k:Reading(k,(k,),'1',frozenset(),'',frozenset()) for k in 'AB'},())
    a,b,c,admitted=_fixture(actual=True)
    def m(f,act,role,axis):
        return Correspondence(basis,f.scope,((axis,s.refs[axis],s.meanings[axis]),),
          (Participation(act,role,match(**{axis:1}),'local scenario'),),'model')
    x,y=m(a,'training','p','A'),m(b,'course','person','B')
    assert reach(s,a,x,{'goal':(('training',),)},minimum=1).conclusion=='ALL_COHORTS'
    assert reach(s,b,y,{'goal':(('course',),)},minimum=1).conclusion=='ALL_COHORTS'
    h=materialize(s,(a,b),c,(x,y),admitted=(*admitted,x,y))
    r=reach(s,h.field,h.correspondence,{'one goal':(('study',),)},minimum=1,offers=('AB',))
    assert r.conclusion=='DEPENDS_ON_COHORT'
    assert len(r.possible[2])==1 and r.possible[2]['p']==(1,1)
    assert r.packages==((('A','B'),),)
