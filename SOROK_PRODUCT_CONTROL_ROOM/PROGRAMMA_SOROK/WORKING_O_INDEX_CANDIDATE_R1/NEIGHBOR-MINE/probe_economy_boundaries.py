"""New controlled sourcefree local courts; no provider call, spend or production authority."""
import json, tempfile,sys
from pathlib import Path
from neighbor_mine import blob,sha,require
B=Path(__file__).resolve().parent; lock=json.loads((B/'actual_source_lock.json').read_text())
for x in lock['files']:
 raw=(B/'actual_source'/x['path']).read_bytes();require(blob(raw)==x['blob'] and len(raw)==x['bytes'],'PROBE_SOURCE:'+x['path'])
sys.path.insert(0,str(B/'actual_source/SEAM/ORACLE/UM_SOROK_ORGANISM_R3'))
from um_sorok_organism.types import canonical,copy
from um_sorok_organism.live_psychological_llm import _compile_exact_aliases,_expand_exact_aliases,_compile_structured_fields,_expand_structured_fields,_semantic_packet_profile,ExplicitJSONLLMProvider
from um_sorok_organism.inference_lab import WorkloadCapture,ExactTapeProvider,LiveBudget,BudgetStop
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.storage import Conflict
out={};cut=lock['cut']
def refused(fn,expected):
 try:fn()
 except (ValueError,RuntimeError,Conflict) as e:
  require(expected in str(e),'WRONG_REFUSAL:'+str(e));return str(e)
 raise ValueError('UNEXPECTED_ACCEPT:'+expected)
long={'id':'local','object':'fictional'*80};opt=[{'practical_alternatives':[long],'possible_end_trials':[]}];p={'options':opt,'situated':{'candidate_actions':copy(opt),'accessible_cues':[long]},'accessible':{'cues':[copy(long)]},'practical_options':[copy(long)],'possible_end_trials':[]};before=canonical(p)
a,aliases=_compile_exact_aliases('actor_attempt',p);s,structured=_compile_structured_fields('actor_attempt',a);# options may be omitted by alias, so independently exercise structured on full packet
s,structured=_compile_structured_fields('actor_attempt',p)
require(canonical(_expand_exact_aliases('actor_attempt',a,aliases))==before and canonical(_expand_structured_fields('actor_attempt',s,structured))==before and canonical(p)==before,'EXACT_TRANSPORT_INVERSE')
q=copy(p);q['accessible']['cues'][0]['id']='other';_,bad_aliases=_compile_exact_aliases('actor_attempt',q);require('accessible.cues' not in bad_aliases,'DIVERGENT_ACCESS_ALIAS')
q=copy(p);q['practical_options'][0]['id']='other';_,bad_struct=_compile_structured_fields('actor_attempt',q);require('practical_options' not in bad_struct,'DIVERGENT_OPTION_ALIAS')
out['transport']={'exact_aliases':aliases,'structured_fields':structured,'full_bytes':len(before.encode()),'alias_wire_packet_bytes':len(canonical(a).encode()),'structured_wire_packet_bytes':len(canonical(s).encode()),'wrong_alias':refused(lambda:_expand_exact_aliases('actor_attempt',a,{'options':'accessible.cues'}),'INVALID_SAME_CALL_ALIAS_PATH'),'different_values_not_folded':True,'input_unchanged':True,'scope':'Direct compiler/inverse, not provider tokenization or semantic equivalence.'}
profile=_semantic_packet_profile('actor_attempt',p);require('local' not in canonical(profile) and 'fictional' not in canonical(profile),'PROFILE_PRIVATE_CONTENT');out['profile']=profile
out['consent_guard']=refused(lambda:ExplicitJSONLLMProvider(endpoint='https://example.invalid/v1/chat/completions',model='fixture',api_key='fictional',transport=lambda x:None),'REMOTE_ACTOR_PSYCHOLOGICAL_DISCLOSURE_NEEDS_EXPLICIT_OPT_IN')
class Mock:
 grade='FIXTURE'
 def propose(self,task,packet):packet['changed']=True;return {'task':task,'action':'WAIT'}
c=WorkloadCapture(source_head=cut,fixture='nm_economy_local',sourcefree_fixture_attested=True);p={'actor':{'id':'a'},'options':['WAIT']};v=c.invoke(Mock(),'actor_attempt',p);doc=c.document();t=ExactTapeProvider(doc,source_head=cut,original_grade='FIXTURE')
wrong=refused(lambda:t.propose('actor_attempt',{'actor':{'id':'b'},'options':['WAIT']}),'LAB_TAPE_CONTEXT_MISMATCH');require(t.index==0 and 'changed' not in p and 'changed' not in doc['payload']['rows'][0]['packet'],'TAPE_ATOMICITY')
require(t.propose('actor_attempt',p)==v,'TAPE_RESTORE');t.finish();out['tape']={'wrong_actor':wrong,'exact_replay':True,'input_snapshot_unchanged':True,'scope':'Local test capture; not runtime continuation equivalence or actual live model.'}
with tempfile.TemporaryDirectory() as td:
 j=Path(td)/'budget.json';b=LiveBudget(journal=j,max_calls=2,max_wire_bytes=1000,input_token_ceiling=10,completion_token_limit=5,input_nanos_per_token=2,output_nanos_per_token=3,max_budget_nanos=70,sourcefree_live_authorized=True);b.begin({'model':'fixture'});b.settle({'input_tokens':3,'output_tokens':2});b.begin({'model':'fixture'});fail=refused(lambda:b.settle({'input_tokens':11,'output_tokens':1}),'LAB_USAGE_UNKNOWN_OR_ABOVE_DECLARED_CEILING');again=refused(lambda:b.begin({'model':'fixture'}),'LAB_LIVE_STOPPED');out['budget']={'snapshot':b.snapshot(),'usage_rejection':fail,'retry_refused':again,'journal_events':[json.loads(x)['event'] for x in Path(str(j)+'.jsonl').read_text().splitlines()],'scope':'Fictional declared budget state machine only, no HTTP or billing.'}
with tempfile.TemporaryDirectory() as td:
 db=Path(td)/'life.sqlite';rt=ConstitutiveRuntime(str(db));rt.initialize();aid='nadia';a=rt.ledger.actor(aid);raw=rt.ledger.conn.execute('select body from actors where id=?',(aid,)).fetchone()[0];old_events=rt.ledger.events();old_world=rt.ledger.world('w1');edited=json.loads(raw);edited['uncommitted_fixture_flag']=True;rt.ledger.conn.execute('update actors set body=? where id=?',(canonical(edited),aid));err=refused(lambda:rt.step(aid,requested_action='WAIT'),'UNCOMMITTED');require(rt.ledger.events()==old_events and rt.ledger.world('w1')==old_world,'LEDGER_FAILED_STEP_MUTATED');rt.ledger.conn.execute('update actors set body=? where id=?',(raw,aid));require(rt.verify()['valid'],'LEDGER_RESTORE');result=rt.step(aid,requested_action='WAIT');require(rt.verify()['valid'],'LEDGER_STEP_CHAIN');rt.close();cold=ConstitutiveRuntime(str(db));require(cold.verify()['valid'],'LEDGER_COLD');cold.close();out['ledger']={'uncommitted_edit_refused':err,'events_and_world_unchanged':True,'restore_valid':True,'subsequent_wait':result['status'],'cold_chain_valid':True,'scope':'Actual local owner runtime sourcefree requested WAIT; no proof arbitrary historical forgery impossible, protected/source authority or branch common-root compatibility.'}
(B/'economy_boundary_probe_receipt.json').write_text(json.dumps({'cut':cut,'locked_sources':len(lock['files']),'results':out},indent=2)+'\n');print(json.dumps(out,indent=2))
