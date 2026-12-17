from dataclasses import replace
from fractions import Fraction as F
import pytest
from B122_CONTINUING_INQUIRY_CHAIN import open_chain,advance,replan,replay
from B106_PARTIAL_QUANTITATIVE_POLICY import policy,certify
from B102_PROOF_WIRE import encode,decode
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup,train,AX


def ready():
    g,a,b=setup();f=train(g,a,b)['frozen'];row,n=b[0];b=[(row,n-3),((*row[:-1],None),3),*b[1:]]
    a=(f,('v0','v1'),a,b,AX);k=dict(left_n=32,right_n=32,field_costs={x:F(1) for x in 'CXY'},sizes=(1,),max_order=1,depth=3,cost_cap=F(3),completion_mode='HYBRID')
    c=certify(policy(*a,**k),*a,**k)['certificate'];return a,k,c


def test_two_replans_three_measurements_conserve_chain_and_wire():
    a,k,c=ready();chain=open_chain(c,*a,**k)
    for i in range(3):
        stage=chain.stages[-1];s=replay(chain,*a,**k)['next_offer']
        # Select the branch where the remaining unknowns still matter.
        ans=next((ans for ans,child in stage.certificate.proof[2] if child[0]=='OFFER'),stage.certificate.proof[2][0][0])
        z=advance(chain,s,ans,*a,**k);chain=z['chain'];state=z['state'];assert state['total_spent']==i+1 and state['remaining_cash']==2-i
        if i<2:
            assert state['status']=='NEXT_MEASUREMENT';z=replan(chain,*a,revised_minimum=F(1),**k);assert z['status']=='CERTIFIED';chain=decode(encode(z['chain']))
        else:assert state['status']=='SETTLED' and state['stage_count']==3 and state['remaining_depth']==0
    assert replay(chain,*a,**k)['total_attempt_steps']==3
    with pytest.raises(ValueError,match='nonterminal'):replan(chain,*a,revised_minimum=F(1),**k)


def test_breach_and_tampered_lineage_refused():
    a,k,c=ready();chain=open_chain(c,*a,**k);s=c.proof[1];z=advance(chain,s,(1,0,0),*a,**k);chain=z['chain'];state=z['state']
    assert state['status']=='RESPONSE_PREMISE_BREACH' and state['total_spent']==1
    q=replan(chain,*a,revised_minimum=F(0),**k);assert q['status']=='UNPROVED_POLICY' and q['chain']==chain
    with pytest.raises(ValueError):advance(chain,s,(0,1,0),*a,**k)
    with pytest.raises(ValueError):replan(chain,*a,revised_minimum=F(2),**k)
    forged=replace(chain,stages=(replace(chain.stages[0],minimum=F(0)),))
    with pytest.raises(ValueError,match='premise'):replay(forged,*a,**k)


def test_new_stage_cannot_reuse_old_proof_or_reorder_history():
    a,k,c=ready();chain=open_chain(c,*a,**k);ans,child=next((ans,child) for ans,child in c.proof[2] if child[0]=='OFFER');chain=advance(chain,c.proof[1],ans,*a,**k)['chain'];new=replan(chain,*a,revised_minimum=F(1),**k)['chain']
    forged=replace(new,stages=(new.stages[0],replace(new.stages[1],certificate=c)))
    with pytest.raises(ValueError,match='certificate'):replay(forged,*a,**k)
    forged=replace(new,stages=new.stages[::-1])
    with pytest.raises(ValueError,match='certificate'):replay(forged,*a,**k)
