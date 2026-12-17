"""Actual C117/C115 owner regression; generated retained fixture, no provider."""
from copy import deepcopy
import json
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C117_COMPOUND_FORMATION_INQUIRY import _compile_formations,formation_signature
from test_C120_FORMATION_LIFECYCLE import fixture

def test_new_relation_vocabulary_is_not_a_new_physical_case_by_itself():
    p,f,a=fixture()
    a['relations'][0]['kind']='unanticipated reciprocal memory practice'
    b=deepcopy(a);b['relations'][0]['kind']='another cultural interpretation'
    compiled={'rivals':[{'id':'r1','name':'one'},{'id':'r2','name':'two'}]}
    rows=lambda x:{'formations':[dict(name='one',edit=a),dict(name='two',edit=x)]}
    assert len(_compile_formations(p,rows(b),compiled,normalized=False,frozen=False)[0])==2
    with pytest.raises(DiscoveryHold,match='semantic relabeling'):
        _compile_formations(p,rows(b),compiled,normalized=False,frozen=False,open_relations=True)
    b['claims']['shared-care']['alternatives']=[]
    legacy,forms,edges=_compile_formations(p,rows(b),compiled,normalized=False,frozen=False,open_relations=True)
    assert len(legacy)==2 and not forms and not edges
    assert json.loads(legacy[0][2].packet)['relations'][0]['kind']==a['relations'][0]['kind']
    assert json.loads(legacy[1][2].packet)['relations'][0]['kind']==b['relations'][0]['kind']

def test_new_relation_signature_does_not_erase_real_operational_difference():
    _,_,a=fixture();b=deepcopy(a)
    a['relations'][0]['kind']='water stewardship'
    b['relations'][0]['kind']='memory stewardship'
    assert formation_signature(a,open_relations=True)==formation_signature(b,open_relations=True)
    b['additions'][0]['uses']['hours']=0
    assert formation_signature(a,open_relations=True)!=formation_signature(b,open_relations=True)
