"""Actual owner discovery/assignment; controlled retained-panel boundary only."""
from dataclasses import dataclass, replace
from types import SimpleNamespace
import pytest
from mastra.families import Held
from mastra.participation import PracticeAnalogy
from C41_PRACTICE_CHANGE import DiscoverySpec, Identity, Menu, prepare_learned, read_learned
from test_C41_PRACTICE_CHANGE import fixture, joint


@dataclass(frozen=True)
class Meaning:
    positive: frozenset
    edition: str='one'


class Origin:
    def __init__(self,name,positive):
        self.axes=('r','report')
        self.meanings={'r':Meaning(frozenset({1})), 'report':Meaning(frozenset({1}))}
        self.receipt=SimpleNamespace(ref=name,rows=tuple(((r,y),2 if y==(r==positive) else 0)
                                                        for r in (0,1) for y in (0,1)))
        self.panels={self.axes:SimpleNamespace(receipt=self.receipt)}
        self.reads=0
    def _roles(self,axes): assert tuple(axes)==self.axes
    def _partition(self,name,states): assert name=='report' and states=={0,1}
    def _read(self,axes):
        assert tuple(axes)==self.axes
        self.reads+=1
        return {'answer':self.receipt}


def setup(monkeypatch,positive=(0,1)):
    # Only the retained S04 reader boundary is controlled. Actual owner
    # discover_profiles, monotone_boundary, challenge_links, C41/C42 solver.
    import mastra.predict as predict
    monkeypatch.setattr(predict,'cells',lambda receipt: receipt.rows,raising=False)
    s,f,p,ad=fixture(joint({(0,1,0):2,(0,0,0):2}),joint({(0,1,1):2,(0,0,0):2}))
    origins=tuple(Origin('origin-'+str(i),v) for i,v in enumerate(positive))
    specs=[]
    for o,study,field,a in zip(origins,s,f,p.arms):
        analogy=PracticeAnalogy(o.axes,o.receipt.ref,tuple(o.meanings[k] for k in o.axes),
                                'report',(('r','R',study.refs['R'],study.meanings['R']),),
                                study.basis,field.scope,(('work','p'),),'qualified hypothetical transfer')
        specs.append(DiscoverySpec(analogy,2))
    ad=(*ad,*specs,*(x.analogy for x in specs))
    return origins,s,f,p,tuple(specs),ad


def test_actual_owner_discovery_to_revalidated_rival_comparison(monkeypatch):
    sources,s,f,p,specs,ad=setup(monkeypatch)
    prep,ds=prepare_learned(sources,s,f,p,specs,admitted=ad)
    assert prep.disposition=='CANDIDATES_FOR_EXTERNAL_ADMISSION'
    assert tuple(d.rivals[0].counts for d in ds)==((2,0,2),(2,0,2))
    left,right=(row[0] for row in prep.candidates)
    assert left.model.links[0].profile.cells=={(0,)} and right.model.links[0].profile.cells=={(1,)}
    identity=Identity(left.name,right.name,'DISTINCT','separately admitted distinct report conditions')
    menu=Menu(p,prep.candidates,(identity,),'bounded learned pair')
    admitted=(*ad,prep,menu,identity,left,right,left.model,right.model)
    result,latest=read_learned(sources,s,f,prep,menu,admitted=admitted)
    assert len(result.alternatives)==1 and result.alternatives[0].identity=='DISTINCT'
    assert result.disposition=='CROSS_DATE_IDENTITY_UNRESOLVED' # no same rule tested
    assert tuple(d.rivals[0].counts for d in latest)==((2,0,2),(2,0,2))
    assert all(o.reads>=3 for o in sources)
    with pytest.raises(Held,match='independent learned menu admission'):
        read_learned(sources,s,f,prep,menu,admitted=ad)
    sources[1].meanings['report']=replace(sources[1].meanings['report'],edition='changed')
    with pytest.raises(Held,match='changed source practice interpretation'):
        read_learned(sources,s,f,prep,menu,admitted=admitted)


def test_empty_qualified_discovery_not_claimed_as_absence_of_mechanism(monkeypatch):
    sources,s,f,p,specs,ad=setup(monkeypatch)
    revised=replace(specs[1],min_excluded=3)
    prep,_=prepare_learned(sources,s,f,p,(specs[0],revised),admitted=(*ad,revised))
    assert prep.disposition=='NO_LEARNED_CANDIDATE_IN_AT_LEAST_ONE_ARM'
    assert prep.candidates[0] and not prep.candidates[1]
