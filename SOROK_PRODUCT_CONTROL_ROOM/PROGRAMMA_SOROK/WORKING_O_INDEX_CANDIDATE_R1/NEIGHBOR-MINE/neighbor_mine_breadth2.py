"""Continue the existing graph after the first broad tranche. Exact independent B22
correction and additive return; independent B23 parent judgments; additional author
parent judgments. No schema or runtime change. All predecessor versions conserved."""
from pathlib import Path
from collections import Counter
import json,zipfile,os
from neighbor_mine import require,sha,blob,GIT_ROOT
from neighbor_mine_org import digest
from neighbor_mine_reciprocal import extend_b,read_archive
from neighbor_mine_broad_r87 import P,STATUS,CUT,PROMPT
BASE='13c67d287a0b115bf727d986101dcf9b9283767359796b0016f1119b50a8f73e'
HEAD='27515f8e9edb836ac0edf9474b94d529b8b0c6c6'
B23='c8f0fc68d49e14b5f61abcc9e7392c52bc824a29'
B23_BLOB='e5f34271ab553e92cd9b7da736fb7c4f9c8e777f'
B23_PATH=GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/CIC-G4-B-ADVERSARIAL-20261203-B23.json'
LOCK={'id':'B22','name':'NEIGHBOR_MINE_B22_EVIDENCE.zip','sha256':'5767e7aefc7127423f2cdfed7648add6f4f9e8a23fc411ea4c20b2c3b6ec4782','manifest':'B22_MANIFEST.json','manifest_sha256':'b754dad683d022045355b016307ca3bf0ec4010055cb5a38b430c3af7a9e3479','delta':'B22_delta.json','delta_sha256':'296141624e20eadaa4c07982ad8b854a14fba839b3c385e459d2d4a1e7e859e5','review_cut':'13344e0c7ed01705005bd0f5e255b9b45b1e3283','review_blob':'f0e7878e0a8bc76cd4d0313f972bd9d10bfcce25','review_path':'B22_HISTORICAL_ACTIVITY_RELATIONAL_DIMENSIONS_AND_RECONSTITUTION.md'}
CORR='8104c2e9a59c8ba041653d791a2c40e3856c13daf9ac23a7101e3aaf49d79f10'
REF={'cut':LOCK['review_cut'],'path':GIT_ROOT+'NEIGHBOR-MINE/'+LOCK['review_path'],'blob':LOCK['review_blob'],'correction_sha256':CORR,'archive_sha256':LOCK['sha256'],'qualification':'Exact independent B22 proposed correction; source roles verified, no organism execution or semantic promotion.'}
def correction(bundle,g):
    read_archive(bundle,LOCK) # authenticates all manifested payloads
    path=Path(os.environ.get('NM_B22_EVIDENCE',str(bundle.parent/'intake'/LOCK['name'])))
    with zipfile.ZipFile(path) as z:raw=z.read('B22_endpoint_correction_proposal.json')
    require(sha(raw)==CORR,'B22_CORRECTION_DIGEST');d=json.loads(raw)
    require(d['actual_cut']==CUT and d['requires_original_B21_delta_sha256']=='f063caeee6d41deaa4f0aeea6eb61a44e3a0a622a539edefc408eaf25585d5a2','B22_CORRECTION_CUT')
    require(all(g.head.get(i)==v for i,v in d['expected_before_versions'].items()),'B22_CORRECTION_BEFORE')
    rows=d['rows'];require(not rows['org_object'] and not rows['org_head'],'B22_CORRECTION_SCOPE');members={}
    for v,*p in rows['org_participant']:members.setdefault(v,[]).append(p)
    updates={i:(old,new) for i,old,new in d['head_updates']};require(len(updates)==len(rows['org_version'])==102,'B22_CORRECTION_COUNT')
    # Verify the actual owner rather than adopt the correction based on prose.
    path='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/world.py';rt='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/runtime.py'
    lock={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']}
    for p in [path,rt]:require(blob((bundle/'actual_source'/p).read_bytes())==lock[p],'B22_OWNER_SOURCE')
    require('class IndependentWorldAuthority' in (bundle/'actual_source'/path).read_text() and 'out=_resolve_untrusted_core' in (bundle/'actual_source'/path).read_text() and 'self.authority.resolve(' in (bundle/'actual_source'/rt).read_text(),'B22_OWNER_CLASS')
    # The producer order in the original rows is topological. Preserve exact original version digests.
    for v,i,prior,t,grade,payload,prov in rows['org_version']:
        require(updates[i]==(prior,v) and g.head[i]==prior,'B22_CORRECTION_PREVIOUS:'+i)
        pp=sorted(members[v]);require([a[0] for a in pp]==list(range(len(pp))),'B22_CORRECTION_ORDINAL')
        require(digest([i,g.objects[i],prior,t,grade,json.loads(payload),json.loads(prov),[tuple(a[1:]) for a in pp]])==v,'B22_CORRECTION_VERSION:'+i)
        for _,ep,ev,native,role,bg in pp:require(ep==native and g.head.get(ep)==ev and bg=='EXACT_PROJECTED_VERSION','B22_CORRECTION_ENDPOINT:'+i+':'+native)
        require(g.add(i,g.objects[i],json.loads(payload),grade,json.loads(prov),t,[(a[1],a[4],True) for a in pp])==v,'B22_CORRECTION_REPLAY:'+i)
    # Earlier broad synthesis was made after B22's source base. Update only its affected
    # references, not its judgments; no stale current claim about the deprecated route.
    byv={v[0]:v for v in g.versions};prior_members={}
    for row in g.members:prior_members.setdefault(row[0],[]).append(row)
    repins=[]
    for i,old in list(g.head.items()):
        if not i.startswith(P):continue
        pp=sorted(prior_members.get(old,[]),key=lambda r:r[1]);changed=[(a[2],a[3],g.head[a[2]]) for a in pp if a[2] in updates and a[3]!=g.head[a[2]]]
        if not changed:continue
        v,_,_,t,grade,payload,prov=byv[old];obj=json.loads(payload);refs=json.loads(prov)
        for a in obj['actual_evidence']:
            if a['id'] in updates:a['version']=g.head[a['id']]
        obj['source_role_correction']={'qualification':'Independent B22 correction replaces deprecated wrapper binding with actual world authority/core; same bounded evidence and judgment, no expansion of artifact transfer or triadic efficacy. Prior historical references retained.','changed_endpoints':changed}
        new=g.add(i,g.objects[i],obj,grade,refs+[REF]+[{'projected_version':n,'supersedes_endpoint_pin':o} for _,o,n in changed],t,[(a[2],a[5],a[3] is not None) for a in pp]);repins.append([i,old,new])
    require(len(repins)==29,'B22_BROAD_REPIN_SCOPE')
    return {'exact_original_successors':d['head_updates'],'broad_successors':repins,'original_before_pins':314}

def extend(bundle,g):
    pins=json.loads((bundle/'breadth2_pins.json').read_text());require(pins['base_manifest']==BASE,'BREADTH2_BASE')
    for name,h in pins['inputs'].items():require(sha((bundle/name).read_bytes())==h,'BREADTH2_INPUT:'+name)
    b23rows=[]
    for line in (bundle/'b23_parent_intake.txt').read_text().splitlines():
        if line.startswith('#') or not line:continue
        i,grade,*_=line.split('|');b23rows.append('|'.join([i,pins['parent_versions'][i],grade]))
    require(blob(('\n'.join(sorted(b23rows))+'\n').encode())==pins['b23_exact_original_parent_grade_pin_blob']=='3cd9bf87588f2080692b969311b386201db97985','B23_EXACT_SOURCE_ID_GRADE_PIN')
    c=correction(bundle,g)
    b=extend_b(bundle,g,'reciprocal_b22_lock.json');require(b['counts']['B22']['exact']==175,'B22_EXACT_ALL')
    # Additional G4 judgment is a distinct original source record, not a rewrite of A.
    source={'cut':B23,'path':B23_PATH,'blob':B23_BLOB,'selector':'whole_estate_assessment.batch.records','qualification':'Independent G4-B23 source-grounded provisional parent judgment. Exact parent pin and original source locator; local concise finding/residual transcription. Not full native CIC partition replay.'}
    already={i[len(P):] for i in g.head if i.startswith(P) and g.objects.get(i[len(P):])=='source_requirement'};before=len(already);b23_ids=set();a_ids=set();counts=Counter();overlap=[];witnesses=set()
    for file,mode in [('b23_parent_intake.txt','B23'),('breadth2_parent_dispositions.txt','A')]:
        for n,line in enumerate((bundle/file).read_text().splitlines(),1):
            if not line or line.startswith('#'):continue
            i,grade,ws,residual,owner=line.split('|');require(i in g.head and g.objects[i]=='source_requirement' and g.head[i]==pins['parent_versions'][i],'BREADTH2_PARENT:'+i)
            aids=['ACTUAL-REL:R87:'+x for x in ws.split(';') if x];require(aids and all(x in g.head for x in aids),'BREADTH2_WITNESS:'+i)
            vv={v[0]:v for v in g.versions};refs=[{'projected_version':g.head[i]},{'base_manifest_sha256':BASE,'author_input':file,'line':n,'sha256':pins['inputs'][file]}];parts=[(i,'specified_requirement',True)];ev=[]
            if mode=='B23':
                require(i not in b23_ids,'B23_DUP');b23_ids.add(i);refs.append(dict(source,parent_id=i,original_parent_id=i.replace('CO-B:B-CO-R','CO-B:B-R'),original_parent_version=g.head[i]))
                if i in already:overlap.append(i)
                identity='CORRESPONDENCE:R87:G4_B23_FIRST_PASS:'+i;author='G4_B23_INDEPENDENT_PROVISIONAL_PARENT_JUDGMENT_MATERIALIZED_BY_A';scope='Independent B23 disposition with original source locator, A-local witness navigation; preserve competing A judgment. Not independent receiving of A.'
            else:
                require(i not in already|b23_ids|a_ids,'BREADTH2_ALREADY:'+i);a_ids.add(i);identity=P+i;author='AUTHOR_PROVISIONAL_BROAD_CONSTRUCTIONAL_DISPOSITION';scope='Author provisional parent judgment, no fresh execution. Original independent source/receipt grades retained.'
            for a in aids:
                v=vv[g.head[a]];ev.append({'id':a,'version':v[0],'inherited_grade':v[4]});refs.append({'projected_version':v[0]});parts.append((a,'actual_relation_witness' if grade in ('I','P') else 'adjacent_non_equivalent_source_boundary',True));witnesses.add(a)
            if grade=='M':
                path='SEAM/NEIGHBORMULCH/neighbor_runtime.py';raw=(bundle/'actual_source'/path).read_bytes();require(blob(raw)=='cf9063ca7ab501f1ccb9adf38063f873e201ed89','B23_SAY_SOURCE')
                require("{'spoken_text': cover_text if operation == 'LOOK' else text}" in raw.decode(),'B23_SAY_DIRECT_TEXT')
                for symbol in ['NeighborEncounter.contribute','sensory_evidence']:
                    a='ACTUAL:'+path+'::'+symbol;require(a in g.head,'B23_SOURCE_ENDPOINT:'+a);parts.append((a,'inspected_actual_owner_surface',True));refs.append({'cut':CUT,'path':path,'blob':blob(raw),'lines':'457–459,743–777,137–240','projected_version':g.head[a],'qualification':'Direct R87 authored SAY to sensory evidence, no intervening cultural realization in inspected call. External/other routes unqualified.'})
            require(grade in STATUS and identity not in g.head,'BREADTH2_ID');payload={'judgment':STATUS[grade],'constructional_disposition':STATUS[grade],'assessment_scope':'PARENT_NATIVE_MINIMUM_OR_BOUNDED_MISSING_POWER_FIRST_PASS','assessment_closure':'NOT_COMPLETE','effective_demand':{'native_id':i,'version':g.head[i]},'remaining_transformation':residual,'next_owner':owner,'actual_evidence':ev,'scope':scope}
            g.add(identity,'comparison',payload,author,refs,'required_actual_correspondence',parts);counts[mode+':'+grade]+=1
    require(len(b23_ids)==54 and len(overlap)==6 and len(a_ids)>0,'B23_INTAKE_SCOPE')
    return {'correction':c,'b22':b,'parent_counts':dict(counts),'prior_explicit_parents':before,'new_explicit_parents':len((b23_ids|a_ids)-already),'total_explicit_parents':len(already|b23_ids|a_ids),'remaining_without_explicit_pass':612-len(already|b23_ids|a_ids),'b23_overlap':overlap,'witnesses_reused':len(witnesses),'no_new_execution':True,'scope':'Independent B23 parent dispositions with source coordinates; no full native six-partition literal overlay. B22 exact original correction and additive archive. No completed-assessment claim.'}
