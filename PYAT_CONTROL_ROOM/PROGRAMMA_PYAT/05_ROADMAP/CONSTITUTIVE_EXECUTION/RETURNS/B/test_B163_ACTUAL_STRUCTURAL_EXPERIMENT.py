"""Full incumbent B162/U01 adapter court; not executed in B163 local kernel run."""
import pytest
from dataclasses import replace
from B155_OBSERVATION_SCIENCE import ScienceHold
from B162_STRUCTURAL_ABDUCTION import abduct
from B163_STRUCTURAL_EXPERIMENT import Arm,Experiment,Design,plan,replay
from test_B162_STRUCTURAL_ABDUCTION import setup


def test_actual_mechanism_discrimination_and_live_replay():
    s,f,ad,p,rows=setup()
    r=abduct(s,f,p,admitted=ad)
    arms=(Arm('dependent','control','independently qualified conditional forcing'),Arm('opposed','control','independently qualified conditional forcing'))
    e=Experiment('control true',True,('stock condition',),arms,'conditional experiment only')
    d=Design(r.identity,(e,),'qualified same input assumption')
    ad=(*ad,*arms,e,d)
    a=plan(r,f,d,admitted=ad)
    assert a.all_rival_packages==(('control true',),)
    assert a.outcome_support[0][2][0][0]==((True,),)
    assert a.outcome_support[1][2][0][0]==((False,),)
    assert replay(a,r,f,admitted=ad)==a
    for item in (d,e,*arms,rows[0]):
        with pytest.raises(ScienceHold):replay(a,r,f,admitted=tuple(x for x in ad if x!=item))
    with pytest.raises(ScienceHold):replay(a,r,f.revoke(rows[1].id),admitted=ad)
