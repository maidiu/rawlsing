"""Actual B162/B163 and C124/C174 owner integration; generated sources only."""
from B162_STRUCTURAL_ABDUCTION import abduct
from B163_STRUCTURAL_EXPERIMENT import Arm,Experiment,Design,plan
from test_B162_STRUCTURAL_ABDUCTION import setup
from test_C124_FORWARD_RECIPIENT import material
from C174_MATERIAL_SITUATED_RECIPIENT import Demand
from C178_STRUCTURAL_MATERIAL_COMPARISON import Binding,Comparison,compare


def joint_fixture():
    s,f,sa,p,_=setup();record=abduct(s,f,p,admitted=sa)
    arms=tuple(Arm(n,'control','generated conditional forcing') for n in ('dependent','opposed'))
    e=Experiment('control true',True,('stock condition',),arms,'conditional experiment only')
    design=Design(record.identity,(e,),'generated shared input interpretation')
    sa=(*sa,*arms,e,design);planned=plan(record,f,design,admitted=sa);sa=(*sa,planned)
    h,ma,_=material(resolved=True)
    demand=Demand(h,'worker','generated work and care conjunction',activities=('labor','care'))
    b=Binding(e.key,'stock condition',demand,'explicit generated analogy of stock condition to reproduction course feasibility, not measured effect')
    c=Comparison(planned.identity,(b,),'generated cross-model comparison')
    return planned,record,f,c,sa,(*ma,demand,b,c)


def test_actual_structural_predictions_resist_distinct_material_formations():
    planned,record,f,c,sa,ma=joint_fixture()
    result=compare(planned,record,f,c,scientific_admitted=sa,admitted=ma)
    cases=result['cases']
    assert {case['cells'][0][2] for case in cases}=={True,False}
    for case in cases:
        value=case['cells'][0][2]
        assert [x[1] for x in case['rivals']]==(
            ['JOINT_MODELED_COMPATIBILITY','JOINT_MODELED_CONTRADICTION'] if value else
            ['JOINT_MODELED_CONTRADICTION','JOINT_MODELED_COMPATIBILITY'])
    assert result['receipt'] is result['actual_history'] is result['selected'] is None
