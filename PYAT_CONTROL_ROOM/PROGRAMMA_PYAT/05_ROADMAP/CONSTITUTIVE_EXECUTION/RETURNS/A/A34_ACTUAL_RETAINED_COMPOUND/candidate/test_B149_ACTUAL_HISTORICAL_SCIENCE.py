"""Actual C90/C91 owner integration. NOT_RUN in B's isolated environment."""
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from B149_HISTORICAL_SCIENCE import read_owner,assess
from test_C91_JOINT_HISTORY_INQUIRY import fixture


def test_actual_non_survey_rival_discriminants():
    q,ad,_=fixture()
    full,support=read_owner(q,admitted=ad)
    assert set(full.packages)=={('joint',),('A','B')}
    assert {x for x,_,_ in support.rows}=={(0,0),(0,1),(2,0),(2,1)}
    packet=dict(reason='Different material reproduction requirements',concepts=[
        dict(name='gross requirement',meaning='Nonzero gross use in the dated material account',
             expr=['gt',['target','A-use'],['int',0]])],
        rivals=[dict(name='requirement',account='Gross requirement',claims=[['concept','gross requirement']]),
                dict(name='no requirement',account='Absence of gross requirement',claims=[['not',['concept','gross requirement']]])])
    result=assess(support,packet)
    assert set(result['packages'])=={('A',),('joint',)}
    assert result['truth_vectors']==((False,True),(True,False))
    for x in (q.offers[0],q.trajectories.search.evidence[0],q.trajectories):
        with pytest.raises(DiscoveryHold):read_owner(q,admitted=tuple(v for v in ad if v!=x))
