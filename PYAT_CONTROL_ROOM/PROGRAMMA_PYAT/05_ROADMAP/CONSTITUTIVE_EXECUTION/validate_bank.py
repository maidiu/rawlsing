#!/usr/bin/env python3
"""Check this founding bank only. NOT a native source resolver, runtime test, review or authority grant."""
import copy, hashlib, json, sys
from pathlib import Path, PurePosixPath
from jsonschema import Draft202012Validator, ValidationError
ROOT=Path(__file__).resolve().parent
C=ROOT/'CONTRACTS'
def read(n): return json.loads((C/n).read_text())
def must(x,msg):
    if not x: raise ValueError(msg)
def check(plan,status):
    must(plan['status']==status['status']=='PROPOSED_NOT_DISPATCHED','launch promotion')
    r=plan['roles']; a=plan['authority']
    must(set(r)==set('ABCD'),'role identity')
    must([k for k,v in r.items() if v['common_candidate_write']]==['A'],'one common writer')
    must(a['common_writer']=='A' and a['independent_reviewer']=='B','writer/reviewer')
    must(all(not v['native_g4_write'] and not v['protected_write'] and v['lease']=='UNESTABLISHED' for v in r.values()),'native authority promotion')
    must({k for k,v in r.items() if v['tenure']=='finite'}=={'C','D'},'finite role exit')
    must(all(a[k] is False for k in ('new_product_master','runtime_execution_granted','paid_calls_granted','automatic_dispatch','global_gate')),'authority or global gate')
    must(set(plan['views'])=={'INTENT','STATE','BUILD','FRONTIER','IMPACT','RECEIVE'},'view set')
    must(all(not m['gate_on_unrelated_work'] and set(m['primary'])<=set(r) for m in plan['movements']),'movement authority')
    must(all(set(l['roles'])<=set(r) and l['anchors'] for l in plan['initial_labs'].values()),'lab anchors')
    must(set(status['roles'])==set(r) and all(v['state']=='NOT_DISPATCHED' and v['frontier_locator'] is None and v['receipt_locator'] is None for v in status['roles'].values()),'dispatch promotion')
    must(status['selected_release'] is None and status['candidate_locator'] is None and status['source_owner_lease'] is None,'invented current selection')
    must(status['native_receiving']=='NOT_ESTABLISHED' and status['no_product_task_selection'] is True and status['holds'],'native receipt or missing holds')
    must(plan['founding_exit']['whole_PYAT_complete_implied'] is False,'product closure')
    must(all(plan['founding_exit'][k] is True for k in ('actual_builder_used','actual_eligible_work','native_receipt_at_claimed_scope','changed_cold_view','independent_important_claims_exercised')),'weak exit')
    prompt=(ROOT/'NEW_CHAT_PROMPTS.md').read_text()
    for k,v in r.items():
        f=ROOT/v['evergreen']; must(f.is_file(),'missing role file'); text=f.read_text()
        must(f'BECOME PYAT CEI-{k}' in text and 'HQ_CURRENTNESS_HOLD' in text and 'TO YOU: ACTION' in text and 'MY STATE:' in text and 'CURRENT_PROGRESS' in text and '#1445' in text and 'SHAMAYIM GOVERNS' in text,'role contract text')
        must(v['evergreen'] in prompt and f'BECOME PYAT CEI-{k}' in prompt,'prompt mismatch')
    return True

def manifest_check(m, check_files=True):
    Draft202012Validator(read('RELEASE_MANIFEST.schema.json')).validate(m)
    seen=set()
    for row in m['members']:
        s=row['path']; pp=PurePosixPath(s)
        must(not pp.is_absolute() and '..' not in pp.parts and s not in seen and s!='MANIFEST.json','unsafe or duplicate member')
        seen.add(s)
        if check_files:
            data=(ROOT/s).read_bytes(); must(len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],'member mismatch '+s)
    if check_files:
        actual={x.relative_to(ROOT).as_posix() for x in ROOT.rglob('*') if x.is_file() and x.name!='MANIFEST.json' and '__pycache__' not in x.parts}
        must(seen==actual,'membership mismatch')

def main():
    plan,status=read('LAUNCH_CONTRACT.json'),read('BOOTSTRAP_STATUS.json'); check(plan,status)
    schema=Draft202012Validator(read('RETURN_ENVELOPE.schema.json')); ex=read('EXAMPLE_RETURN.json'); schema.validate(ex)
    mutants=[]
    for label,fn in [('second writer',lambda a,b:a['roles']['B'].update(common_candidate_write=True)),('protected grant',lambda a,b:a['roles']['A'].update(protected_write=True)),('new master',lambda a,b:a['authority'].update(new_product_master=True)),('runtime grant',lambda a,b:a['authority'].update(runtime_execution_granted=True)),('paid calls',lambda a,b:a['authority'].update(paid_calls_granted=True)),('dispatch',lambda a,b:b['roles']['C'].update(state='ACTIVE')),('candidate selection',lambda a,b:b.update(selected_release='invented')),('missing hold',lambda a,b:b.update(holds=[])),('weak exit',lambda a,b:a['founding_exit'].update(actual_eligible_work=False)),('global gate',lambda a,b:a['movements'][0].update(gate_on_unrelated_work=True)),('perpetuate C',lambda a,b:a['roles']['C'].update(tenure='continuing'))]:
        a,b=copy.deepcopy(plan),copy.deepcopy(status);fn(a,b)
        try: check(a,b)
        except ValueError: mutants.append(label)
        else: raise RuntimeError('accepted hostile plan: '+label)
    for label,fn in [('proposal promoted',lambda x:x.update(disposition='PROTECTED_RECEIVED')),('invented grant',lambda x:x['authority'].update(new_grant=True)),('delta without expected old',lambda x:x.update(native_change_proposed=True,proposed_delta='overwrite')),('fake executed',lambda x:x['execution'].update(status='EXECUTED_AT_SHA')),('contradictory evidence grade',lambda x:x.update(evidence_grade='EXECUTED_AT_SHA'))]:
        z=copy.deepcopy(ex);fn(z)
        try: schema.validate(z)
        except ValidationError: mutants.append(label)
        else: raise RuntimeError('accepted hostile return: '+label)
    mpath=ROOT/'MANIFEST.json'
    if mpath.exists():
        m=json.loads(mpath.read_text());manifest_check(m)
        for label,fn in [('member hash corrupt',lambda x:x['members'][0].update(sha256='0'*64)),('fake selection',lambda x:x.update(release_kind='COMPETENTLY_SELECTED')),('duplicate member',lambda x:x['members'].append(copy.deepcopy(x['members'][0]))),('path traversal',lambda x:x['members'][0].update(path='../bad'))]:
            z=copy.deepcopy(m);fn(z)
            try: manifest_check(z)
            except (ValidationError,ValueError,FileNotFoundError): mutants.append(label)
            else: raise RuntimeError('accepted hostile manifest: '+label)
    print('PASS: launch contract, role/frontdoor links, example return and '+('exact manifest members' if mpath.exists() else 'pre-manifest documentary checks'))
    print(f'PASS: {len(mutants)} deliberately invalid documentary mutations refused: '+', '.join(mutants))
    print('LIMIT: no deployed CEI, runtime/native execution, current source verification, independent review or protected receiving established.')
if __name__=='__main__': main()
