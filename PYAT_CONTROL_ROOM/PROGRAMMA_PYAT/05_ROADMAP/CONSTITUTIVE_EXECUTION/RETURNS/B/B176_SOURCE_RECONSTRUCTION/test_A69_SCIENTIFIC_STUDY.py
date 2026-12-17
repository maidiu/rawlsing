"""A69: generated retained Study scientific ingress, no source authority."""
import pytest
from B08_ECONOMY_FIXTURE import acquire
from mastra.test_cycle import study
from mastra.predict import cells
from mastra.families import Held

def test_retained_scientific_methods(tmp_path):
    e=acquire(tmp_path,'ALIGNED')
    s=study(e)
    p=s.learn('XWYZ')
    e['path'].unlink()
    rows=cells(s._read(p.axes)['answer'])
    dom={a:tuple(dict.fromkeys(r[i] for r,n in rows)) for i,a in enumerate(p.axes)}
    cv=s.assess_concept_refinement(p.axes,'X',('Y','Z'),(),('W',),
        {a:dom[a] for a in ('X','Y','Z')},(dom['X'],))
    joint=s.assess_joint_prediction(p.axes,('Y','Z'),(),('X','W'),dom,budget=0,max_order=0)
    assert cv['receipt']==joint['receipt']==p.receipt.ref
    assert cv['assessment']['cases']==joint['assessment']['cases']==16
    assert s.calls==0
    with pytest.raises(Held,match='distinct retained basis'):
        s.compare_frozen_minority(p.axes,'source',('Y','Z'),(),('X','W'),dom,
            target_study=s,target_panel=p.axes,target_frame='target',mapping={})
    assert s._scientific_panel(p.axes)[0][0]==p.receipt.ref
    assert s.calls==0
