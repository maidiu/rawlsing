from copy import deepcopy
from itertools import product
import pytest
from B125_SEMANTIC_ORIGINATION import compile_rivals,digest
from B147_FROZEN_CONCEPTS import recompile,active_packet
from mastra.families import Held
from test_C157_CONCEPTUAL_FORMATION_CONTEXT import packet,DOMAINS,SIGNALS

@pytest.mark.parametrize('order',list(product((False,True),repeat=2)))
def test_same_context_reference_order(order):
    raw=packet()
    for r,rev in zip(raw['rivals'],order):
        if rev:r['claims'].reverse()
    compiled=compile_rivals(raw,DOMAINS,SIGNALS)
    assert recompile(compiled,DOMAINS,SIGNALS)==compiled
    assert active_packet([dict(proposal=compiled)],compiled['rivals'],DOMAINS,SIGNALS)==compiled

@pytest.mark.parametrize('fault',('claim','rival','state','duplicate','grade','definition','expanded'))
def test_refuse_forged_concept(fault):
    bad=deepcopy(compile_rivals(packet(),DOMAINS,SIGNALS));u=bad['concept_uses'][0]
    if fault=='claim':u['claims'][0]['claim']='forged'
    if fault=='rival':u['rival_id']='forged'
    if fault=='state':u['claims'][0]['given']['states']=['same']
    if fault=='duplicate':u['claims'].append(u['claims'][0])
    if fault=='grade':bad['concept_grade']='EMPIRICALLY_ESTABLISHED'
    if fault=='definition':bad['concepts'][0]['classes'][0]['cells']=[]
    if fault=='expanded':bad['rivals'][0]['claims'][0]['lo']='1/2'
    with pytest.raises((Held,ValueError)):recompile(bad,DOMAINS,SIGNALS)
