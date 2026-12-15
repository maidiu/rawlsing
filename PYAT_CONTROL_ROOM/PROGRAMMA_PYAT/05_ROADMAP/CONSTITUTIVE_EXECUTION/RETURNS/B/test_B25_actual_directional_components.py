"""Actual Z3 owner court. Requires patched C25 and pinned MASTRA; NOT_RUN here."""
from fractions import Fraction as F
from itertools import combinations, product
from C25_CONTRAST_PROFILE import Profile, Standard
from mastra.families import Basis, Bound, match, separate_each


def test_actual_joint_and_component_decisions():
    axes=('G','Y','L')
    b=Basis('fixture','wave','raw','common',('members',4))
    d=dict.fromkeys(axes,(0,1))
    pairs=tuple(combinations(axes,2))
    bounds=[Bound(b,'pair',match(**dict(zip(k,v))),F(1,4),F(1,4))
            for k in pairs for v in product((0,1),repeat=2)]
    p=Profile((('G',1),),1,((0,1,1),(1,1,1)),(),
              (Standard('balanced',((0,F(1,2)),(1,F(1,2)))),))
    for package_budget in (None,128):
        joint,*parts=separate_each(d,b,bounds,axes,p.decision_vector,(*pairs,axes),
                                    package_budget=package_budget)
        want=axes if package_budget is None else (axes,)
        assert joint.selected==want
        assert tuple(x.selected for x in parts)==((),want,want,())
        assert p.concrete(joint.example)[0]==p.concrete(joint.example)[3]==0
        held,*parts=separate_each(d,b,bounds,axes,p.decision_vector,pairs,
                                   package_budget=package_budget)
        assert held.selected is None
        assert tuple(x.selected for x in parts)==((),None,None,())
