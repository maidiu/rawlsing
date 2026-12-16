"""Real C98/C70/c6_provisions composition; controlled retained and SEAM boundaries."""
from dataclasses import dataclass, asdict, replace
from fractions import Fraction as F
from json import dumps
from types import SimpleNamespace as N
from statistics import median
from time import perf_counter
import sys
import pytest
from family_fixture import setup, module, load, Hold


@dataclass(frozen=True)
class Packet:
    values: tuple
    entrance: str
    slot: str
    threshold: int
    count: int = 2
    @property
    def ref(self): return (self.values,self.entrance,self.slot,self.threshold)
    def material(self):
        return dict(entrance=self.entrance,scenario_slot_not_actor_id=self.slot,
            min_disclosure_cell_n=self.threshold,conditioned_raw_n_if_disclosable=self.count,
            source_states_conditioning=[dict(axis=i,exact_state=v) for i,v in enumerate(self.values)],
            whole_case_state='SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON',
            hypothetical_joint_configuration=[dict(candidate_state=v) for v in self.values],
            original_selected_cell_n_if_disclosable=self.count,original_data_usable=False,
            world_or_actor_issuer=None,actor_state_transition=None)


def execute(version,n=4,scopes=2,entrance='parent',threshold=2,budget=128,packet_budget=None,change=None):
    x=setup(version,n,scopes);r=sys.modules['mastra.recipient'];c=x.count
    c.update(build=0,live_s04=0,path=0,packet=0,world=0)
    q=N(ref='query',target_refs=tuple('XWYZ'))
    first=N(execution=N(query_ref='query',source_scope_mode='sourcefree',release_refs=('release',),facts=(N(ref='fact'),)),
            knowledge=N(ref='knowledge'),receipt=N(ref='onepass'),ff01=N(ref='ff01'))
    ret=N(first_consumer=first)
    def read_s04(ref,conditioner_index):
        c['live_s04']+=1
        if c['live_s04']==2:
            if change=='revoked':raise Hold('retained revoked')
            if change=='new-consumer':ret.first_consumer=N(**vars(first))
            if change=='new-pin':ret.first_consumer.receipt=N(ref='onepass-2')
        return ret
    owner=N(read_s04=read_s04)
    old_resolve=r._resolve
    def resolve(s,f):old_resolve(s,f);return owner,q
    r._resolve=resolve
    values=(('0','0','0','0'),('0','0','1','1'))
    x.finding.receipt.material=lambda:dict(complete_output_cells=tuple(dict(output_states=v,raw_count=2) for v in values))
    old_refine=r.refine_many
    def refine(*a,**kw):
        return tuple(dict(v,empirical_state='CONDITIONAL_SOURCE_SUPPORT',source_full_case_law=((('0','0'),F(1,2)),(('1','1'),F(1,2)))) for v in old_refine(*a,**kw))
    r.refine_many=refine;r.canonical_json=lambda v:dumps(v,separators=(',',':'))
    r.DHIKRComparisonRequest=lambda **kw:kw;r.SOURCEFREE_ASSERTION='fixture'
    def build(**kw):
        c['build']+=1
        assert kw['execution'] is ret.first_consumer.execution
        return N(first_consumer=ret.first_consumer,envelope=N(material=lambda:{'min_branch_n':2}),external_pin='pin')
    def path(**kw):c['path']+=1;return tuple(kw['starting_conditions'].values())
    def assemble(**kw):
        c['packet']+=1
        return Packet(kw['path'],kw['entrance'],kw['slot'],kw['min_disclosure_cell_n'])
    def world(**kw):
        c['world']+=1;return N(step={'state':'held','cells':[]})
    r.build_empirical_field_forge_v3_handoff=build;r.run_v3_sourcefree_context_path=path;r.assemble_c6_contextual_entrance=assemble
    module('mastra.families',Held=Hold)
    module('rawlsing_next.pre553_c6_seam_contextual_entrances',ENTRY_PARENT='parent',ENTRY_NADIA='nadia',HELD_WORLD_STATE='held',as_nonissuing_world_conditioned_prefix=world)
    load('c6_provisions',f'c6_{version}.py')
    b=x.b.bind(x.study,x.finding,x.p,admitted=x.ad);x.ad.extend(x.b.bound_dependencies(b))
    e=x.b.Entrance(entrance,'slot',0,threshold,budget,packet_budget);x.ad.append(e);specs=x.b.entrances(b,e,admitted=x.ad);x.ad.extend(specs)
    try:out=x.b.read(x.study,x.finding,b,admitted=x.ad,entrance=e,c6=specs)
    except (Hold,ValueError) as err:return (type(err).__name__,str(err)),c
    # Material reads, receipt and world prefix remain per request.
    worlds=[case.provision.entrances[0][1] for _,_,reading in out.results for case in reading.cases if case.provision.entrances]
    # Within a single reading, C6 already shares packets across fields; never across separate intents.
    representative=[reading.cases[0].provision.entrances[0][1] for _,_,reading in out.results if reading.cases[0].provision.entrances]
    assert len({id(w) for w in representative})==len(representative)
    return asdict(out),c


def test_family_parity():
    for n in range(1,9):
        for scopes in (1,3):
            for e in ('parent','nadia'):
                pre,a=execute('pre',n,scopes,e);post,b=execute('post',n,scopes,e)
                assert isinstance(pre,dict) and pre==post
                assert a['build']==2*n and b['build']==1
                assert {k:v for k,v in a.items() if k!='build'}=={k:v for k,v in b.items() if k!='build'}
    print('32 complete C98/C70/C6 differential family reads, both entrances; same material, path, packet, world and live read counts')
    print('24 intents:',execute('pre',12,3)[1],execute('post',12,3)[1])


def test_adverse_and_fallback():
    for opts in ({'threshold':3},{'budget':1},{'packet_budget':1},{'entrance':'invalid'},{'change':'revoked'}):
        a,ac=execute('pre',**opts);b,bc=execute('post',**opts);assert a==b
        if opts=={'threshold':3}:assert ac['build']==bc['build']==0
        else:assert isinstance(a,tuple)
    for change in ('new-consumer','new-pin'):
        a,ac=execute('pre',change=change);b,bc=execute('post',change=change)
        assert a==b and bc['build']==2 and ac['build']==8
    # A later public invocation must build afresh.
    for _ in range(3):assert execute('post')[1]['build']==1
    print('five disclosure/budget/revocation controls, two changed-source rebuild controls, three fresh-call controls')
