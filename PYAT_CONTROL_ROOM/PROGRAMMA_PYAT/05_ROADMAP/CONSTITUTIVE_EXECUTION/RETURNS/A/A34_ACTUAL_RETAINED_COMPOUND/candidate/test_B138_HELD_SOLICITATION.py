"""Actual generated retained owner: deferred nominal question survives cell cap."""
import json
from B08_ECONOMY_FIXTURE import acquire
from mastra.test_cycle import study
from B125_SEMANTIC_ORIGINATION import read_cut
from B126_SEMANTIC_CONTINUATION import step,pursue

def test_actual_deferred_nominal_question_survives_budget_hold(tmp_path):
    e=acquire(tmp_path,edition_suffix='-B138')
    s=study(e);s.learn('XWYZ');prompts=[]
    def decline(raw):
        prompts.append(json.loads(raw))
        return json.dumps(dict(rivals=[],reason='No new distinct operational accounts'))
    first=step(s,decline,scan_budget=2,bridge_budget=0,higher_budget=0,max_signals=1)
    assert len(first['solicitation']['pending'])==1
    deferred=first['solicitation']['pending'][0]
    assert not deferred['signal'].get('kind')
    s.learn('XWPQ')  # incumbent, separately retained same-basis evidence; no issuance
    assert read_cut(s)['cut']!=first['cut']
    out=pursue(s,decline,history=(first,),rounds=3,scan_budget=0,bridge_budget=0,
                higher_budget=0,max_signals=1,cell_budget=1)
    assert out['stop']=='SOLICITATION_WAITING_FOR_CHANGED_GROUNDS'
    assert len(out['history'])==2 and len(prompts)==1 and out['actions']==[]
    held=out['history'][-1]['solicitation']
    assert held['pending'][0]['key']==deferred['key']
    assert held['waiting_remaining']==1 and held['attempted']==1
    assert 'concept cell bound exceeded' in held['dispositions'][0]['reason']
    repeat=pursue(s,decline,history=out['history'],rounds=3,scan_budget=0,bridge_budget=0,
                  higher_budget=0,max_signals=1,cell_budget=1)
    assert repeat['stop']=='SOLICITATION_WAITING_FOR_CHANGED_GROUNDS'
    assert repeat['history'][-1]['solicitation']['attempted']==0 and len(prompts)==1
    resumed=step(s,decline,history=repeat['history'],scan_budget=0,bridge_budget=0,
                 higher_budget=0,max_signals=1,cell_budget=8192)
    assert resumed['solicitation']['remaining']==0 and len(prompts)==2
    assert resumed['solicitation']['presented'][0]['prior_id']==deferred['signal']['id']
    assert resumed['solicitation']['presented'][0]['id']!=deferred['signal']['id']
    assert s.calls==0
    e['path'].unlink()
    assert s._scientific_panel(tuple('XWYZ'))[1]
