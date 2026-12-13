"""Run only after applying B04_R5_SELECTED_PROJECTIONS.patch to the exact R5 owner."""
from dataclasses import replace
from unittest.mock import patch
import pytest
from B04_SELECTED_READER_COURT import product
from rawlsing_next.pre553_saved_durable_delivery import (read_country_s04_selected,open_country_product)
from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection,S04GeneralJointWorkspace

def test_selected_projection_batch_actual_equivalence_and_no_extra_blob_reads(product):
    path,opts,joint,unary,_,_=product
    qs=(S04Projection((1,),{0:'1'}),S04Projection((0,),{1:'1'}),S04Projection((),{0:'0',1:'1'}),S04Projection((0,1),{}))
    plan=((joint.ref,None),)
    base=read_country_s04_selected(path,**opts,requests=plan)
    assert base.projection_answers==()
    batched=read_country_s04_selected(path,**opts,requests=plan,projections=tuple((joint.ref,q) for q in qs))
    assert len(batched.projection_answers)==4 and batched.blobs_read==base.blobs_read
    old=open_country_product(path,**opts).joint_workspace(joint.ref)
    assert tuple(x.ref for x in batched.projection_answers)==tuple(old.query(q).ref for q in qs)
    first,reverse,zero,whole=[x.material() for x in batched.projection_answers]
    assert first['raw_selected_full_case_n']==reverse['raw_selected_full_case_n']==whole['raw_selected_full_case_n']==1
    assert zero['state']=='ZERO_WITHIN_RESOLVED_FULL_CASES'
    assert first['source_current_check']=='BOUND_GUARD_PRE_POST__NOT_SOURCE_ISSUANCE'
    assert first['interpretation_current_check']=='INTERPRETATION_CURRENT_UNVERIFIED'
    assert first['population_variance_or_causal_estimate'] is None
    print('projection batch 4 answers, unchanged selected blobs',base.blobs_read,batched.blobs_read)

def test_wrong_query_and_original_path_not_promoted(product):
    path,opts,joint,unary,_,_=product
    q=S04Projection((1,),{0:'1'})
    for kwargs in ({'projections':((unary.ref,q),)}, {'projections':((joint.ref,{'not':'typed'}),)}, {'projections':((joint.ref,q),),'original_delivery_current':lambda *_:True}):
        with pytest.raises(ValueError):read_country_s04_selected(path,**opts,requests=((joint.ref,None),),**kwargs)
    with pytest.raises(ValueError):read_country_s04_selected(path,**opts,requests=((joint.ref,None),),projections=((joint.ref,S04Projection((0,),{0:'1'})),))

def test_mid_projection_revocation_refuses_entire_result(product):
    path,opts,joint,_,_,record=product
    q=S04Projection((1,),{0:'1'});old=S04GeneralJointWorkspace.query
    n=[]
    def revoke(self,request):
        result=old(self,request);n.append(result.ref)
        opts['resolver'].record=replace(record,currentness='REVOKED')
        return result
    with patch.object(S04GeneralJointWorkspace,'query',revoke):
        with pytest.raises(ValueError):
            read_country_s04_selected(path,**opts,requests=((joint.ref,None),),projections=((joint.ref,q),(joint.ref,q)))
    assert len(n)==1
