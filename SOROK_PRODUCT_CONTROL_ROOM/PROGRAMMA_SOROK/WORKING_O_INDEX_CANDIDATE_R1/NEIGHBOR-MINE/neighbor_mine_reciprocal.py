"""Bounded reciprocal intake: existing graph, exact historical B proposal custody,
canonical required/actual relations and separate independent judgments. No schema.
"""
import json,os,zipfile
from pathlib import Path
from neighbor_mine import require,sha,blob,GIT_ROOT
from neighbor_mine_org import digest
from neighbor_mine_cic_delta import reconstruct_literal

# Canonical relation crosswalk: these are overlapping subjects, not evidence equivalence.
MAP={
 'B09': {'financed_exclusion':'WAGE:financed_suspension','settled_wage_to_relief':'WAGE:funded_relief','compressed_paid_wage':'WAGE:coarse_to_relief','unfinished_work_to_relief_option':'WAGE:unfinished_work','recurrent_work_formation':'WAGE:recurrent_work_orientation','relief_to_reconstitution':'WAGE:relief_reconstitution'},
 'B10': {'aggregate_wage_body_to_care':'REPRO:rest_to_other_care','qualified_care_period_to_bodily_history':'REPRO:aggregate_care_receipt','workload_plural_child_address':'REPRO:workload_to_address','enacted_provisioning_to_project_means':'REPRO:provisioning_purpose','whole_actor_time_gate':'REPRO:time_budget_and_joint_claims','mixed_aggregate_cost_order_RED':'REPRO:care_cost_floor_adverse'}}
T_MAP={'B09:join_livelihood_circuit':'WAGE:material_terms_and_household','B09:compression_burden':'WAGE:coarse_micro_continuity','B10:repair_mixed_cost_conservation':'REPRO:care_cost_floor_correction','B10:offscreen_labor_to_visitor_encounter':'OTHER:offscreen_work_enables_later_encounter'}

def read_archive(bundle,entry):
    p=Path(os.environ.get('NM_'+entry['id']+'_EVIDENCE',str(bundle.parent/'intake'/entry['name'])))
    require(p.is_file() and sha(p.read_bytes())==entry['sha256'],'RECIPROCAL_B_ARCHIVE_HASH:'+entry['id'])
    with zipfile.ZipFile(p) as z:
        names=z.namelist();require(len(names)==len(set(names)) and all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in names) and z.testzip() is None,'RECIPROCAL_ARCHIVE_SAFETY')
        raw=z.read(entry['manifest']);require(sha(raw)==entry['manifest_sha256'],'RECIPROCAL_B_MANIFEST')
        m=json.loads(raw);m=m.get('payloads',m)
        # Original B09/B10 formats may contain metadata; external archive hash still authenticates all bytes.
        for n,v in m.items():
            if isinstance(v,dict) and 'sha256' in v:
                r=z.read(n);require(sha(r)==v['sha256'] and ('bytes' not in v or len(r)==v['bytes']),'RECIPROCAL_B_PAYLOAD:'+n)
        raw=z.read(entry['delta']);require(sha(raw)==entry['delta_sha256'],'RECIPROCAL_B_DELTA')
        return json.loads(raw)

def extend_b(bundle,g,lockfile="reciprocal_b_lock.json",prior_intake=None):
    locks=json.loads((bundle/lockfile).read_text());counts={};mapping=[]
    for entry in locks:
        bn=entry['id'];d=read_archive(bundle,entry);rows=d['rows'];kinds=dict(rows['org_object']);members={}
        require(d['actual_cut']=='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac','RECIPROCAL_ACTUAL_CUT')
        # Only an already-authenticated exact-native-statement reuse from the
        # preceding derivation may bridge an original before pin. No arbitrary remap.
        prior_map={}
        for i,v,target,tv,reason in (prior_intake or {}).get('mapping',[]):
            if reason=='EXACT_NATIVE_STATEMENT_REUSE' and d['expected_before_versions'].get(i)==v and g.head.get(target)==tv:
                require(g.objects.get(target)=='required_relation','RECIPROCAL_PRIOR_REUSE_KIND:'+i)
                prior_map[i]=(v,target,tv)
        require(all(g.head.get(i)==v or (i in prior_map and prior_map[i][0]==v) for i,v in d['expected_before_versions'].items()),'RECIPROCAL_EXPECTED_BEFORE:'+bn)
        require(len(kinds)==len(rows['org_version'])==len(rows['org_head']),'RECIPROCAL_ROW_COUNT')
        for v,*row in rows['org_participant']:members.setdefault(v,[]).append(row)
        original_heads=dict(rows['org_head']);canon={i:x[1] for i,x in prior_map.items()};judgments={};ct={'original_objects':len(kinds),'exact':0,'rebased_comparisons':0,'overlap_judgments':0,'required_reused':0,'new_required':0,'new_actual':0,'new_transformations':0,'other_new':0,'pins':len(d['expected_before_versions'])}
        # Validate immutable proposal hashes and exact original endpoint pins before any interpretation.
        for v,i,prior,typ,grade,payload,prov in rows['org_version']:
            pp=sorted(members.get(v,[]));parts=[tuple(x[1:]) for x in pp]
            require(prior is None and original_heads[i]==v and digest([i,kinds[i],prior,typ,grade,json.loads(payload),json.loads(prov),parts])==v,'RECIPROCAL_ORIGINAL_VERSION:'+i)
            for _,ep,ev,native,role,bgrade in pp:
                require(ep==native and bgrade=='EXACT_PROJECTED_VERSION' and (original_heads.get(ep) or g.head.get(ep) or (prior_map[ep][0] if ep in prior_map else None))==ev,'RECIPROCAL_ORIGINAL_ENDPOINT:'+i+':'+native)
        for v,i,prior,typ,grade,payload,prov in rows['org_version']:
            require(i not in g.objects,'RECIPROCAL_COLLISION:'+i);obj=json.loads(payload);refs=json.loads(prov);pp=sorted(members.get(v,[]));k=kinds[i]
            src={'archive_sha256':entry['sha256'],'archive_name':entry['name'],'delta_sha256':entry['delta_sha256'],'original_id':i,'original_version':v,'review_cut':entry['review_cut'],'review_blob':entry['review_blob'],'qualification':'Original proposal immutable in detached evidence archive; remapped current projection preserves independent scope.'}
            if any(ep in prior_map for _,ep,ev,native,role,bgrade in pp):
                src['prior_exact_native_reuse']=[{'original_id':ep,'original_version':prior_map[ep][0],'canonical_id':prior_map[ep][1],'canonical_version':prior_map[ep][2]} for _,ep,ev,native,role,bgrade in pp if ep in prior_map]
            parts=[(canon.get(ep,ep),role,True) for _,ep,ev,native,role,bgrade in pp]
            if bn in MAP and i.startswith('ACTUAL-REL:R87:'):
                target='ACTUAL-REL:R87:'+MAP[bn][i.rsplit(':',1)[1]]
                require(target in g.head,'RECIPROCAL_TARGET:'+target)
                jid='JUDGMENT:RECEIVED:'+i;g.add(jid,'judgment',{'original_id':i,'original_version':v,'original_kind':k,'original_relation_type':typ,'original_grade':grade,'independent_finding':obj,'common_relation':target,'qualification':'Overlapping actual relation, distinct independent evidence; not equality of execution scope.'},grade,refs+[src],'independent_evidence_on_common_relation',[(target,'common_relation',True)]+parts)
                canon[i]=target;judgments[i]=jid;ct['overlap_judgments']+=1;mapping.append([i,v,jid,g.head[jid],target]);continue
            if k=='required_relation':
                leaf=obj.get('native_constituent')
                if leaf is None:
                    # B15 preserves native identity in its exact pinned constituent endpoint.
                    leaves=[ep for _,ep,ev,native,role,bgrade in pp if role=='specified_constituent']
                    require(len(leaves)==1 and g.objects.get(leaves[0])=='source_constituent','RECIPROCAL_REQUIRED_LEAF_PIN:'+i)
                    leaf=leaves[0]
                    q=json.loads(next(x for x in g.versions if x[0]==g.head[leaf])[5]);require(q.get('statement',q.get('proposition',q.get('requirement')))==obj['native_statement'],'RECIPROCAL_REQUIRED_NATIVE_STATEMENT:'+i)
                matches=[j for j,kind in g.objects.items() if kind=='required_relation' and j.endswith(':'+leaf)]
                require(len(matches)<=1,'RECIPROCAL_REQUIRED_AMBIGUITY:'+leaf)
                if matches:
                    target=matches[0];priorrow=next(x for x in g.versions if x[0]==g.head[target]);q=json.loads(priorrow[5]);require(q['native_statement']==obj['native_statement'],'RECIPROCAL_REQUIRED_MEANING_DIVERGENCE:'+leaf)
                    canon[i]=target;ct['required_reused']+=1;mapping.append([i,v,target,g.head[target],'EXACT_NATIVE_STATEMENT_REUSE']);continue
                ct['new_required']+=1
            if i.startswith('TRANSFORMATION:R87:') and i.split(':',2)[2] in T_MAP:
                target='TRANSFORMATION:R87:'+T_MAP[i.split(':',2)[2]];require(target in g.head,'RECIPROCAL_TRANSFORM_TARGET')
                jid='JUDGMENT:RECEIVED:'+i;g.add(jid,'judgment',{'original_id':i,'original_version':v,'independent_residual':obj,'common_transformation':target,'qualification':'Related existing owner residual; original independent scope retained, not asserted identical.'},grade,refs+[src],'independent_residual_on_common_transformation',[(target,'common_transformation',True)]+parts)
                canon[i]=target;judgments[i]=jid;ct['overlap_judgments']+=1;mapping.append([i,v,jid,g.head[jid],target]);continue
            # For rebased comparisons retain original object identity and exact independent grade;
            # retain the original endpoint witness as a judgment alongside canonical relation.
            for _,ep,ev,native,role,bgrade in pp:
                if ep in judgments:parts.append((judgments[ep],'independent_original_evidence',True))
            require(all(j in g.head for j,_,_ in parts),'RECIPROCAL_REBASED_ENDPOINT:'+i)
            unchanged=all(ep==canon.get(ep,ep) and g.head.get(ep)==ev for _,ep,ev,native,role,bgrade in pp) and len(parts)==len(pp)
            got=g.add(i,k,obj,grade,refs if unchanged else refs+[src],typ,parts)
            if unchanged:require(got==v,'RECIPROCAL_EXACT_RECONSTRUCTION:'+i);ct['exact']+=1
            if i.startswith('CORRESPONDENCE:') and not unchanged:ct['rebased_comparisons']+=1
            if i.startswith('ACTUAL-REL:'):ct['new_actual']+=1
            elif k=='transformation':ct['new_transformations']+=1
            elif k not in ('required_relation','comparison') and not i.startswith('CORRESPONDENCE:'):ct['other_new']+=1
            canon[i]=i;mapping.append([i,v,i,got,'EXACT' if unchanged else 'REBASED'])
        if prior_map:ct['prior_reused_pins']=[[i,*x] for i,x in sorted(prior_map.items())]
        counts[bn]=ct
    return {'counts':counts,'mapping':mapping,'scope':'Exact original versions and source evidence detached; canonical relation reuse, independent judgment materialization, no new independent or protected receiving.'}

def extend_cic(bundle,c,g):
    d=json.loads((bundle/'cic_delta_reciprocal.json').read_text());rounds={r:(b,n) for r,b,n in d['rounds']};adv=[];fields=0
    for part in d['partitions']:
        oid,old,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json';base=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0];current,raw,seen=reconstruct_literal(base,part,d)
        for x in current['criteria']:
            if not any(i==x['id'] for i,k in seen):continue
            i='CIC:'+x['id'];before=g.head[i];oldrow=next(v for v in g.versions if v[0]==before);prev=json.loads(oldrow[5]);require(all(k in x and x[k]==val for k,val in prev.items()),'RECIPROCAL_CIC_NOT_ADDITIVE:'+i)
            if prev==x:continue
            refs=[{'cut':d['observed_cut'],'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':old,'qualification':'Exact additive inverse and previous projected fields conserved'}]
            for suffix,k,val in rows:
                if oid+suffix==x['id']:
                    r=val['round'];rb,rn=rounds[r];refs.append({'cut':d['observed_cut'],'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+r+'.json','blob':rb,'bytes':rn,'field':k,'qualification':'Native field and round locator, original grades unchanged; round body source-owned.'})
                    if k not in prev:fields+=1
            after=g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs);adv.append([i,before,after])
    return {'partitions':len(d['partitions']),'new_fields':fields,'advanced_heads':adv,'cut':d['observed_cut'],'manifest':d['observed_manifest'],'scope':d['scope']}

def extend_cic_a22(bundle,c,g):
    d=json.loads((bundle/'cic_delta_a22.json').read_text());rounds={r:(b,n) for r,b,n in d['rounds']};adv=[];fields=0
    for part in d['partitions']:
        oid,old,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json';base=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0];current,raw,seen=reconstruct_literal(base,part,d)
        for x in current['criteria']:
            if not any(i==x['id'] for i,k in seen):continue
            i='CIC:'+x['id'];before=g.head[i];prev=json.loads(next(v[5] for v in g.versions if v[0]==before));require(all(k in x and x[k]==val for k,val in prev.items()),'A22_CIC_NOT_ADDITIVE:'+i)
            if prev==x:continue
            refs=[{'cut':d['observed_cut'],'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':old,'qualification':'Exact additive reconstruction; all previous fields conserved'}]
            for suffix,k,val in rows:
                if oid+suffix==x['id']:
                    r=val.get('round','CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-A22-20261202');rb,rn=rounds[r];refs.append({'cut':d['observed_cut'],'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+r+'.json','blob':rb,'bytes':rn,'field':k,'qualification':'Exact native field and round locator; no new criterion grade or independent acceptance.'})
                    if k not in prev:fields+=1
            after=g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs);adv.append([i,before,after])
    return {'partitions':len(d['partitions']),'new_fields':fields,'advanced_heads':adv,'cut':d['observed_cut'],'manifest':d['observed_manifest'],'scope':d['scope']}

def extend_cic_a23(bundle,c,g):
    """Exact current additive partition overlay. Preserve every earlier field and version."""
    d=json.loads((bundle/'cic_delta_a23.json').read_text());rounds={r:(b,n) for r,b,n in d['rounds']};adv=[];fields=0
    require(d['observed_cut']=='efa8e12bd28bb8d476c434d25dae2664528bcbf1','A23_CUT')
    require(len(d['partitions'])==5,'A23_PARTITION_SCOPE')
    for part in d['partitions']:
        oid,old,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json'
        base=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0]
        current,raw,seen=reconstruct_literal(base,part,d)
        for x in current['criteria']:
            if not any(i==x['id'] for i,k in seen):continue
            i='CIC:'+x['id'];before=g.head[i];prev=json.loads(next(v[5] for v in g.versions if v[0]==before))
            require(all(k in x and x[k]==val for k,val in prev.items()),'A23_CIC_NOT_ADDITIVE:'+i)
            if prev==x:continue
            refs=[{'cut':d['observed_cut'],'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':old,'qualification':'Exact additive reconstruction; all previous fields conserved'}]
            for suffix,k,val in rows:
                if oid+suffix!=x['id']:continue
                r=val.get('round')
                if r is None:
                    r='CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-'+('A21' if k=='construction_realization' or '_a21' in k else 'A22' if '_a22' in k else 'A23')+'-20261202'
                rb,rn=rounds[r];refs.append({'cut':d['observed_cut'],'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+r+'.json','blob':rb,'bytes':rn,'field':k,'qualification':'Exact native field and round locator; original native judgment and bounded construction fields retained, no independent acceptance by intake.'})
                if k not in prev:fields+=1
            after=g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs);adv.append([i,before,after])
    return {'partitions':len(d['partitions']),'new_fields':fields,'advanced_heads':adv,'cut':d['observed_cut'],'manifest':d['observed_manifest'],'scope':d['scope']}
