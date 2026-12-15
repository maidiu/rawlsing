"""R2 candidate: receive existing held navigation into the same native graph.
No organism engineering, causal edge, grade, selected pointer or human authority.
First execution requires explicit authenticated base tuple; no base inferred.
"""
import hashlib,json,sys,shutil,copy
from pathlib import Path
ADMIN='PROPOSAL:NAHAG:R2:RUH_DUNYA'
DEST='CO-B:B-CO-R149.03'
MT='RUH_VERSIONED_NAVIGATION_NOT_CAUSAL'
GRADE='PROVISIONAL_ORGANIZATION_PROPOSAL'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(p):
    b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def write(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def ref(m):return 'PROPOSAL:RUH:'+m
def tid(i):return 'TRANSFORMATION:R87:'+i
def member_id(m,i):return ref(m+':MEM:'+tid(i))
def edge_id(x,t,y):return ref('EDGE:'+x+':'+t+':'+y)
def part(i,v,role):return {'id':i,'expected_version':v,'role':role,'binding_mode':'CURRENT_EXACT_PIN'}
def main(base,plan_path,out,expected_manifest,expected_db,expected_plan_blob):
    need(not out.exists() and fs(base/'MANIFEST.json')==expected_manifest and fs(base/'neighbor_mine.sqlite')==expected_db,'EXACT_BASE')
    need(blob(plan_path)==expected_plan_blob,'PLAN_BLOB')
    plan=json.loads(plan_path.read_bytes());rows=plan['rows'];groups0=plan['original_counts'];zero=plan['zero_original_groups'];edges=plan['affected_existing_hypotheses']
    need(plan['schema']=='RUH_NATIVE_R2_NAVIGATION_DELTA_CANDIDATE_V1' and len(rows)==len({(x['movement'],x['transformation']) for x in rows})==28,'PLAN')
    need(len(groups0)==24 and sum(groups0.values())==49 and set(zero)=={m for m,n in groups0.items() if n==0} and len(zero)==3 and len(edges)==len({tuple(e) for e in edges})==4,'PLAN_CENSUS')
    need(sum(x['source']=='R56_PROPOSED' for x in rows)==18 and sum(x['source']=='R58_PROPOSED' for x in rows)==10,'PROPOSAL_CENSUS')
    m=json.loads((base/'MANIFEST.json').read_bytes())
    need(m.get('ruh_native_r1') and not m.get('ruh_native_r2'),'SOURCE_REVISION')
    for n,v in m['payloads'].items():
        from pathlib import PurePosixPath
        q=PurePosixPath(n);need(not q.is_absolute() and '..' not in q.parts and '\\' not in n,'PATH')
        f=base/n;need(f.is_file() and f.stat().st_size==v['bytes'] and fs(f)==v['sha256'],'BASE_PAYLOAD:'+n)
    need(blob(base/'RUH_NATIVE_SOURCE.tsv')==plan['parent_source_blob'],'R1_SOURCE')
    sys.path.insert(0,str(base))
    from neighbor_mine import conn,dump
    from neighbor_mine_org import current,prepare_delta,apply_disposable_delta,opportunity,groups,query,participant_bindings
    from neighbor_mine_physical import table_digest
    out.mkdir()
    for n in ['MANIFEST.json']+sorted(m['payloads']):
        (out/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(base/n,out/n)
    c=conn(out/'neighbor_mine.sqlite',False)
    heads=dict(c.execute('select * from org_head'));objects=set(c.execute('select * from org_object'));versions=set(c.execute('select * from org_version_nm'));parts=set(c.execute('select * from org_participant'));meta=dict(c.execute('select * from meta'))
    cas={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')}
    tabs={n:table_digest(c,n) for n, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')}
    need(len(tabs)==14,'SOURCE_TABLES')
    admin=current(c,ADMIN,True);dest=current(c,DEST,True);need(admin['provenance'][0]['existing_receiving_record']==DEST and dest['kind'].startswith('source_'),'ADMIN')
    before={};trans={}
    for mid,n in groups0.items():
        g=current(c,ref(mid),True);o=opportunity(c,ref(mid),None,30,0)
        need(g['kind']=='group' and g['grade']==GRADE and o['member_count_at_scope']==n,'GROUP_PREIMAGE:'+mid)
        need(all(x['disposition']=='EXACT_HISTORICAL_BINDING_STILL_CURRENT' for x in o['members']),'EXISTING_BINDING_HELD:'+mid)
        before[mid]=g
    for x in rows:
        mid=x['movement'];i=tid(x['transformation']);v=current(c,i,True)
        need(mid in before and v['kind']=='transformation' and member_id(mid,x['transformation']) not in heads,'ROUTE_PREIMAGE:'+i)
        need(not any(z['member']['id']==i for z in opportunity(c,ref(mid),None,30,0)['members']),'ROUTE_DUPLICATE:'+i)
        trans[i]=v
    all_edges={i for i,v in heads.items() if i.startswith('PROPOSAL:RUH:EDGE:')}
    need(len(all_edges)==31,'HYPOTHESIS_COUNT')
    edge_pre={}
    for i in sorted(all_edges):
        v=current(c,i,True);need(v['relation_type']=='RUH_STRATEGIC_HYPOTHESIS' and not v['payload']['hard_dependency'],'HYPOTHESIS_SCOPE')
        pp=list(c.execute('select endpoint_id,endpoint_version,role from org_participant where version=? order by ordinal',(v['version'],)))
        need(len(pp)==2 and all(heads[e]==pin for e,pin,_ in pp),'EDGE_PIN')
        if any(e in {ref(z) for z in zero} for e,_,_ in pp):edge_pre[i]=(v,pp)
    need(set(edge_pre)=={edge_id(*e) for e in edges},'EDGE_PREIMAGE')
    c.execute('begin');records=[];new_group={}
    def receive(i,kind,typ,payload,pp,basis,old=None):
        p={'identity':i,'kind':kind,'expected_version':old,'relation_type':typ,'grade':GRADE,'payload':payload,'basis_versions':list(dict.fromkeys(basis+[admin['version']])), 'ancestor_versions':list(dict.fromkeys(([old] if old else [])+[admin['version']])),'existing_receiving_record':DEST,'expected_receiving_version':dest['version'],'base_manifest_sha256':expected_manifest,'participants':pp}
        d=prepare_delta(c,p);c.execute('savepoint preview')
        need(apply_disposable_delta(c,d,expected_base_manifest_sha256=expected_manifest)=='APPENDED','APPLY')
        need(apply_disposable_delta(c,d,expected_base_manifest_sha256=expected_manifest)=='ALREADY_APPLIED','REPEAT')
        for f in (lambda:prepare_delta(c,p),lambda:apply_disposable_delta(c,d,expected_base_manifest_sha256='0'*64)):
            try:f()
            except ValueError:pass
            else:raise ValueError('REFUSAL')
        c.execute('rollback to preview');c.execute('release preview')
        q=c.execute('select version from org_head where object_id=?',(i,)).fetchone()
        need((q[0] if q else None)==old,'ROLLBACK')
        need(apply_disposable_delta(c,d,expected_base_manifest_sha256=expected_manifest)=='APPENDED','REAPPLY')
        v=d['version_row'][0];records.append({'id':i,'before':old,'after':v,'kind':kind});return v
    for mid in sorted(zero):
        g=before[mid];payload=copy.deepcopy(g['payload']);need(payload['route_status'].startswith('NO_ORIGINAL_NATIVE_ANCHOR'),'GROUP_STATUS')
        payload['route_status']='NO_ORIGINAL_NATIVE_ANCHOR; later exact documentary navigation received in R2, not new power or authority'
        payload['navigation_delta']={'plan_blob':expected_plan_blob,'revision':'RUH_NATIVE_R2','original_status_preserved_in':g['version']}
        new_group[mid]=receive(ref(mid),'group',g['relation_type'],payload,[],[g['version']]+[trans[tid(x['transformation'])]['version'] for x in rows if x['movement']==mid],g['version'])
    # Only the three groups whose previous payload explicitly said all later routes
    # were held need new versions. They had no original membership occurrences.
    for i,(v,pp) in sorted(edge_pre.items()):
        bindings=[part(e,dict(c.execute('select * from org_head'))[e],role) for e,_,role in pp]
        payload=copy.deepcopy(v['payload']);payload['navigation_rebinding']={'revision':'RUH_NATIVE_R2','prior_edge':v['version'],'causal_meaning':'NO_CHANGE'}
        receive(i,'relation',v['relation_type'],payload,bindings,[v['version']]+[x['expected_version'] for x in bindings],v['version'])
    for x in rows:
        mid=x['movement'];i=tid(x['transformation']);v=trans[i]['version'];gv=new_group.get(mid,before[mid]['version'])
        payload={'source':{'projection_blob':plan['projection_blob'],'proposal_family':x['source'],'navigation_delta_plan_blob':expected_plan_blob},'bound_current_at_receiving':v,'scope':x['scope'],'navigation_not_causal':True,'human_authority':'NO_CHANGE' if mid=='RUH-23' else 'NOT_APPLICABLE'}
        receive(member_id(mid,x['transformation']),'membership',MT,payload,[part(ref(mid),gv,'group'),part(i,v,'member')],[v,gv])
    nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));nh=dict(c.execute('select * from org_head'));no=set(c.execute('select * from org_object'))
    changed={x['id'] for x in records if x['before'] is not None}
    need(len(records)==35 and len(no)-len(objects)==28 and len(nv)-len(versions)==35 and len(np)-len(parts)==64,'DELTA_CENSUS')
    need(objects<=no and versions<=nv and parts<=np and all(nh[i]==v for i,v in heads.items() if i not in changed) and changed==set(edge_pre)|{ref(x) for x in zero},'OLD_ROWS')
    need(all(cas[t]<=set(c.execute('select * from '+t)) for t in cas) and all(table_digest(c,t)==d for t,d in tabs.items()),'SOURCE_CONSERVATION')
    need(c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
    receipt={'state':'RUH_NATIVE_R2_ACTUAL_NAVIGATION_CANDIDATE_NOT_SELECTED','base_manifest':expected_manifest,'base_db':expected_db,'plan_blob':expected_plan_blob,'counts':{'movements':24,'strategic_hypotheses':31,'memberships':77,'new_memberships':28,'group_successors':3,'hypothesis_pin_successors':4,'new_objects':28,'new_versions':35,'new_participants':64,'objects':len(no),'versions':len(nv),'participants':len(np),'source_tables':14,'grade_promotions':0,'hard_dependencies':0},'records':records,'scope':'Existing 28 proposals now exact documentary navigation, no functional or causal admission. All original 49 membership occurrences and 31 strategic semantic hypotheses conserved. R1 source immutable; R2 delta is part of same native graph. No human trial/permission, no protected or selection change.'}
    c.execute('insert into meta values (?,?)',('ruh_native_r2',dump(receipt)));need(all(dict(c.execute('select * from meta'))[k]==v for k,v in meta.items()),'META_CONSERVATION');c.commit();c.close()
    write(out/'RUH_NATIVE_R2_RECEIPT.json',receipt);shutil.copyfile(plan_path,out/'RUH_NATIVE_R2_DELTA.json');shutil.copyfile(__file__,out/'apply_ruh_r2.py')
    om=json.loads((out/'ORG_MANIFEST.json').read_bytes());om['counts'].update(objects=len(no),versions=len(nv),participants=len(np));om['ruh_native_r2']={'plan_blob':expected_plan_blob,'counts':receipt['counts']};write(out/'ORG_MANIFEST.json',om)
    m['ruh_native_r2']={'plan_blob':expected_plan_blob,'receipt_sha256':fs(out/'RUH_NATIVE_R2_RECEIPT.json'),'scope':'Navigation only; R1 immutable predecessor; selection unchanged.'}
    for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','RUH_NATIVE_R2_RECEIPT.json','RUH_NATIVE_R2_DELTA.json','apply_ruh_r2.py']:m['payloads'][n]={'bytes':(out/n).stat().st_size,'sha256':fs(out/n)}
    old_manifest=json.loads((base/'MANIFEST.json').read_bytes());need(all(m['payloads'][n]==v for n,v in old_manifest['payloads'].items() if n not in ('neighbor_mine.sqlite','ORG_MANIFEST.json')),'PAYLOAD_CONSERVATION');write(out/'MANIFEST.json',m)
    manifest=fs(out/'MANIFEST.json');db=fs(out/'neighbor_mine.sqlite');cold=conn(out/'neighbor_mine.sqlite')
    for mid,n in groups0.items():
        o=opportunity(cold,ref(mid),None,30,0);want=n+sum(x['movement']==mid for x in rows)
        need(o['member_count_at_scope']==want and o['membership_judgment_count_at_scope']==want and all(z['disposition']=='EXACT_HISTORICAL_BINDING_STILL_CURRENT' for z in o['members']),'COLD_FORWARD:'+mid)
    for x in rows:need(ref(x['movement']) in groups(cold,tid(x['transformation'])),'COLD_REVERSE')
    for i in sorted(all_edges):
        v=current(cold,i,True);need(not v['payload']['hard_dependency'] and all(x['disposition']=='EXACT_PIN_CURRENT' for x in participant_bindings(cold,v['version'])),'COLD_EDGE')
    cold.close()
    for mid in zero:
        q=query(out,'frontier',focus=ref(mid),expected=manifest,limit=30);need(q['deferred_mulch'][0]['group']['id']==ref(mid),'FRONTIER')
    for x in rows:
        q=query(out,'impact',tid(x['transformation']),expected=manifest,limit=30)
        need(ref(x['movement']) in [z['group']['id'] for z in q['deferred_mulch']],'IMPACT')
    try:query(out,'build',ref('RUH-01'),expected='0'*64)
    except ValueError:pass
    else:raise ValueError('WRONG_MANIFEST')
    need(fs(out/'neighbor_mine.sqlite')==db and fs(base/'MANIFEST.json')==expected_manifest and fs(base/'neighbor_mine.sqlite')==expected_db,'READ_MUTATION')
    print(json.dumps({'manifest':manifest,'db':db,'receipt':fs(out/'RUH_NATIVE_R2_RECEIPT.json'),'counts':receipt['counts'],'payloads':len(m['payloads'])},sort_keys=True))
if __name__=='__main__':
    base,plan,out=map(Path,sys.argv[1:4]);main(base,plan,out,*sys.argv[4:7])
