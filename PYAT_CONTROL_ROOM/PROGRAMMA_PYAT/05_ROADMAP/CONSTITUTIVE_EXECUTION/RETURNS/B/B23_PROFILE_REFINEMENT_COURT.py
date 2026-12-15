"""Execute exact discover_profiles body with enumerated finite owner doubles.
No Z3, actual retained I03, or native MASTRA integration is claimed.
"""
from dataclasses import dataclass
from itertools import combinations, product
from types import ModuleType, SimpleNamespace as N
from pathlib import Path
import ast
import sys


class Held(RuntimeError):
    pass


@dataclass(frozen=True)
class Event:
    axes: tuple
    cells: frozenset


@dataclass(frozen=True)
class Participation:
    activity: str
    bearer: str
    profile: Event
    source: str


@dataclass(frozen=True)
class Correspondence:
    basis: object
    scope: tuple
    axes: tuple
    links: tuple
    source: str


@dataclass(frozen=True)
class ProfileRival:
    predictors: tuple
    counts: tuple
    unseen: Event
    narrow: Correspondence
    broad: Correspondence
    narrow_test: object
    broad_test: object

    @property
    def conclusion(self):
        if self.broad_test.conflicts:
            return 'CONTRADICTED'
        if self.narrow_test.conflicts:
            return 'REQUIRES_UNSEEN_PROFILE'
        return 'COMPATIBLE'


@dataclass(frozen=True)
class PracticeDiscovery:
    analogy: object
    record: object
    min_excluded: int
    rivals: tuple
    trials: int
    refinements_visited: tuple = ()
    refinement_next: tuple | None = None
    refinement_status: str = 'NOT_REQUESTED'


def boundary(indices, evaluate, passes):
    # Exhaustively enumerate the same monotone source criterion, no Z3.
    vals = {k:evaluate(k) for n in range(len(indices)+1)
            for k in combinations(indices,n)}
    good = [(k,v) for k,v in vals.items() if passes(v)
            and all(not passes(vals[tuple(x for x in k if x!=i)]) for i in k)]
    return tuple(good),(),None


def load(path):
    node = next(n for n in ast.parse(Path(path).read_text()).body
                if isinstance(n, ast.FunctionDef) and n.name=='discover_profiles')
    env = dict(Held=Held, Event=Event, Participation=Participation,
               Correspondence=Correspondence, ProfileRival=ProfileRival,
               PracticeDiscovery=PracticeDiscovery)
    exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),env)
    return env


def run(path, width, **kwargs):
    env = load(path)
    names = tuple('ABC'[:width])
    panel = names+('Y',)
    raw = []
    for row in product((0,1), repeat=width+1):
        pair,y = row[:2],row[-1]
        # Positive report only 00; negatives 01,10; 11 genuinely unobserved.
        n = int((pair==(0,0) and y==1) or (pair in ((0,1),(1,0)) and y==0))
        raw.append((row,n))
    receipt = N(ref='origin')
    meanings = {k:N(positive={1}) for k in panel}
    source = N(panels={panel:N(receipt=receipt)}, meanings=meanings,
               _roles=lambda axes:None,_read=lambda axes:{'answer':receipt},
               _partition=lambda name,states:None)
    study = N(_roles=lambda axes:None, evidence=lambda:('receiving',dict.fromkeys(names,(0,1)),()),
              refs=dict(zip(names,names)),meanings=meanings)
    field = N(scope=('district','edition',2,'rules'),rules={'meet':N(parties=('r',))})
    analogy = N(panel=panel, receipt='origin',readings=tuple(meanings[k] for k in panel),
                outcome='Y',alignment=tuple((k,k,k,meanings[k]) for k in names),basis='receiving',
                scope=field.scope,participants=(('meet','r'),),premise='hypothetical transfer')
    observed = dict(zip(names,(1,1,0)[:width]))
    evaluated=[]
    def challenge(study,field,model,record,**kw):
        event=model.links[0].profile
        # Exactly one known receiving participant in this finite court.
        ok=tuple(observed[k] for k in event.axes) in event.cells
        evaluated.append((event,ok))
        return N(conflicts=() if ok else ('recorded participation impossible',))
    predict = ModuleType('mastra.predict')
    predict.cells=lambda answer: raw
    predict.monotone_boundary=boundary
    sys.modules['mastra.predict']=predict
    env['challenge_links']=challenge
    result=env['discover_profiles'](source,study,field,analogy,'attendance',admitted=('attendance',),
                                    min_excluded=1,budget=128,**kwargs)
    return result,evaluated


def main(path, old=False):
    base,_=run(path,2)
    assert {r.predictors:r.conclusion for r in base.rivals}=={
        ('A',):'CONTRADICTED',('B',):'CONTRADICTED'}
    print('minimal failure reproduced; both coarse negative-only profiles excluded')
    if old:
        return
    result,probes=run(path,2,refinement_budget=1)
    assert result.rivals[:2]==base.rivals
    joint=result.rivals[-1]
    assert joint.predictors==('A','B') and joint.counts==(1,0,2)
    assert joint.unseen.cells=={(1,1)} and joint.conclusion=='REQUIRES_UNSEEN_PROFILE'
    assert result.refinement_status=='EXHAUSTED' and result.refinement_next is None
    assert len(probes)==4
    print('PASS unseen interaction recovered; strict impossible and broad compatible')
    partial,_=run(path,3,refinement_budget=1)
    assert partial.refinements_visited==(('A','B'),)
    assert partial.refinement_next==('A','C') and partial.refinement_status=='PARTIAL'
    complete,_=run(path,3,refinement_budget=4)
    assert complete.refinement_status=='EXHAUSTED'
    assert complete.refinements_visited==(('A','B'),('A','C'),('B','C'),('A','B','C'))
    assert complete.rivals[:3]==partial.rivals
    print('PASS finite budget, exact next candidate and no duplicate supersets')
    try:
        run(path,2,refinement_budget=-1)
    except ValueError:
        print('PASS invalid budget refused')
    else:
        raise AssertionError('negative budget')
    assert base.refinement_status=='NOT_REQUESTED' and not base.refinements_visited
    print('PASS default behavior conserved')


if __name__=='__main__':
    main(sys.argv[1], '--old' in sys.argv)
