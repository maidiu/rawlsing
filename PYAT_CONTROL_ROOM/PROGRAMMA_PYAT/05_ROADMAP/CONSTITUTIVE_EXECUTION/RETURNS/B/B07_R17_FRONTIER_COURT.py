"""R17 consumer must conserve the exact R16 search, not merely per-visit hashes."""
from copy import deepcopy
from B07_R17_MATERIAL_COURT import concepts
from authored_world_handoff import formation_repertoire_offers
import pytest

def corruptions(c):
    for name,change in (
        ('drop-unexamined',lambda x:x.update(unexamined=[])),
        ('relabel-unexamined',lambda x:x['unexamined'][0].update(state='NO_SUPPORT')),
        ('drop-menu',lambda x:x.update(menu=x['menu'][:-1])),
        ('scheduler-state',lambda x:x.update(scheduler_state='EXPLORATORY_POLICY_FRONTIER_EXHAUSTED')),
        ('initial-concept',lambda x:x.update(initial_concept='other')),
        ('source-mode',lambda x:x.update(inquiry_source_mode='DYNAMIC_VERIFIED_SOURCEFREE_I03')),
        ('checkpoint-redundant-unvisited',lambda x:x['checkpoint'].update(unvisited_unit_refs=[])),
        ('search-ref',lambda x:x['search_ref'].update(content_hash='0'*64)),
    ):
        bad=deepcopy(c);change(bad);yield name,bad

def test_r17_conserves_whole_inquiry_frontier(concepts):
    partial=concepts['partial'][0]
    assert formation_repertoire_offers(partial)['unexamined']==partial['unexamined']
    accepted=[]
    for name,bad in corruptions(partial):
        try:formation_repertoire_offers(bad)
        except ValueError:continue
        accepted.append(name)
    print('unrefused inconsistent R16 outer fields:',accepted)
    assert not accepted

def test_r17_exact_partial_and_complete_producers_survive(concepts):
    for c,_ in concepts.values():
        p=formation_repertoire_offers(c)
        assert p['unexamined']==c['unexamined']
        assert p['pooled_joint'] is None
        assert len(p['offers'])>0
