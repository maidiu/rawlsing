from fractions import Fraction as F
from itertools import product
import pytest
from rawlsing_next.tests import test_pre553_empirical_query as native
from rawlsing_next.pre553_s04_observed_research import receive_s04_i03_research
from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralJointWorkspace
from mastra.motifs import discover, challenge
from mastra.families import Held


def generated(tag,invert=False):
    # A locally unanimous global minority plus an overlapping alternative.
    # X and its proxy G coincide on this frame. They remain different items.
    rows=[]
    for x,y,z in product(range(2),repeat=3):
        for i in range(6):
            a = (x and y and z) or (not x and not y and z and i<2)
            rows.append(dict(id=str(len(rows)),responses=dict(X=x,G=x,Y=y,Z=z,
                            A=int(bool(a)^invert),D=i%2)))
    src=native._build_source(tag,rows)
    auth=native._query_authority(tag)
    pred=native._branch_predicate(src,auth)
    q=native._query(src,auth,pred,tuple("XGYZAD"))
    k=receive_s04_i03_research(query=q,execution=native._run(src,auth,pred,q))
    return S04GeneralJointWorkspace(knowledge=k,expected_knowledge_ref=k.ref)


def test_minorities_and_equivalent_generators():
    w=generated("minority")
    args=dict(target=4,value="1",predictors=(0,1,2,3),exchangeable=True)
    atlas=discover(w,budget=40,**args)
    assert atlas.complete and len(atlas.motifs)==27 and atlas.syntactic_questions==80
    assert atlas.motifs[0].rate==F(1,6)
    m = max(atlas.motifs,key=lambda x:x.rate)
    assert m.rate==1 and m.n==6 and len(m.generator)==3 and len(m.closure)==4
    assert atlas.adjusted(m)<F(1,100)
    f,r,y=challenge(w,atlas,m,(5,))
    assert [a.material()["raw_selected_full_case_n"] for a in (f,r,y)]==[6,8,6]
    assert [c["raw_count"] for c in y.material()["complete_output_cells"]]==[3,3]
    partial=discover(w,budget=3,**args)
    assert not partial.complete and len(partial.motifs)==3
    with pytest.raises(Held):
        challenge(generated("reverse",True),atlas,m,(5,))
    print("patterns",atlas.syntactic_questions,"distinct extents",len(atlas.motifs),
          "intersections",atlas.intersections,"local/global",str(m.rate),str(atlas.motifs[0].rate))
