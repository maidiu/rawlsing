"""Source-specific CO effective adapters over the existing organization graph.
Native ordered operations, source projections, and original record versions stay distinct.
No new permanent constitutive identity, semantic adjudication, or actual causal grant.
"""
import collections,copy,json
from pathlib import Path
from neighbor_mine import read,require,dump
A='CO-A'; B='CO-B'; AG='ORDERED_CO_A_NATIVE_REPLAY_AUTHOR_SCOPE'; BG='ORDERED_CO_B_AUXILIARY_REPLAY_AUTHOR_SCOPE'
clone=copy.deepcopy

def unique(xs,v):
    if v not in xs:xs.append(clone(v))
def refkey(ref):return ref['path'].rsplit('/',1)[-1]+':'+str(ref['ordinal'])
def named_before(obj,prior,label):
    for k,v in prior.items():require(obj.get(k)==v,'CO_EXPECTED_BEFORE:'+label+':'+k)
def records(c,ns,raw,roles,types=()):return raw(c,ns,list(roles),list(types))
def seq(c,bundle,ns,raw):
    lock=read(bundle/'r2_source_locks.json');paths=lock['ordered_amendments'][ns];rows=records(c,ns,raw,['ORDERED_AMENDMENT','NATIVE_EFFECTIVE_PROJECTION'])
    result=[]
    for path in paths:
        rr=[(ref,x) for ref,x in rows if ref['path']==path];require(bool(rr),'CO_ORDERED_SOURCE_MISSING:'+path);result.append((path,rr))
    return result,rows

def co_a(bundle,c,g,raw):
    q={};caps={};cov={};val={};questions={};refs={};stats=collections.Counter();comparison=[];claim_annotations={}
    rows=records(c,A,raw,['BASE_PARTITION'],['REQUIREMENT','CAPABILITY','SOURCE_COVERAGE','VALIDATION_OBLIGATION','THEORETICAL_QUESTION'])
    for ref,x in rows:
        t=x['record_type'];i=x.get('id',x.get('source_block_id'));require(i not in refs,'CO_A_BASE_ID_DUPLICATE:'+i);refs[i]=[ref]
        store={'REQUIREMENT':q,'CAPABILITY':caps,'SOURCE_COVERAGE':cov,'VALIDATION_OBLIGATION':val,'THEORETICAL_QUESTION':questions}[t];store[i]=clone(x)
        oid=A+':'+i
        if oid not in g.objects:g.add(oid,('source_coverage' if t=='SOURCE_COVERAGE' else 'source_'+t.lower()),clone(x),'NATIVE_BASE_RECORD',[ref])
    def emit(i,store,ref,grade=AG):
        refs.setdefault(i,[]).append(ref);oid=A+':'+i;x=store[i]
        return g.add(oid,('source_coverage' if x['record_type']=='SOURCE_COVERAGE' else 'source_'+x['record_type'].lower()),clone(x),grade,list(refs[i]))
    def note(oid,ref,x,before,after):
        g.add('JUDGMENT:'+A+':'+x.get('id',refkey(ref)), 'judgment',{'native_amendment':x,'before_version':before,'after_version':after},'NATIVE_ORDERED_AMENDMENT_RECORD',[ref],'native_ordered_amendment',[(oid,'amended_source_identity',False)])
    def condition(i):
        r=q[i.split('.',1)[0]];cs=[x for x in r['constituent_conditions'] if x['id']==i];require(len(cs)==1,'CO_A_CONDITION_ID:'+i);return r,cs[0]
    def annotate(i,new,revision,ref):
        # Do not replace original source claim wording with authored reviewed proposition.
        for sid,z in cov.items():
            for cl in z['source_claims']:
                if cl.get('condition_id')!=i:continue
                key=cl['claim_id'];entry={'author_reviewed_proposition':new['requirement'],'author_reviewed_basis':new['source_basis'],'author_review_revision':revision,'source_claim_id':key,'source':ref}
                claim_annotations.setdefault(key,[]).append(entry)
    def recompute_t1(r):
        leaves=[x for x in r['constituent_conditions'] if x['condition_kind']=='ADJUDICABLE'];r['full_realization_condition_ids']=[x['id'] for x in leaves];r['minimum_circuit']['always_binding_boundary_ids']=[x['id'] for x in leaves if x['constitutive_role']=='essential boundary']
    def projection(rr,phase,apply):
        for ref,x in rr:
            i=x['id'];r=q[i];require(r.get('capability_id')==x.get('capability_id',r['capability_id']),'CO_A_PROJECTION_OWNER')
            for new in x.get('amended_conditions',[]):
                _,old=condition(new['id']);require(old==new,'CO_A_CONDITION_PROJECTION:'+phase+':'+new['id'])
            differences=[]
            for k,v in x.items():
                if k in ('id','capability_id','amended_conditions'):continue
                old=r.get(k)
                if old!=v:
                    # A08F freeze explicitly selects the exact authored read projection for full text and derived scope.
                    if apply:
                        if k=='minimum_circuit':named_before(v,{j:z for j,z in old.items() if j not in ('always_binding_boundary_ids','alternative_witnesses')},phase+':'+i)
                        elif k=='full_realization_condition_ids':require(old==v,'CO_A_LEAF_PROJECTION:'+i)
                        elif k not in ('full_specified_realization','composition_role','composition_units','adjudication_scope','conditional_design_proposals'):raise ValueError('CO_A_PROJECTION_UNEXPECTED:'+k)
                        differences.append({'field':k,'before_present':k in r,'before':clone(old),'projection':clone(v),'disposition':'AUTHOR_FREEZE_EXPLICIT_READ_PROJECTION'})
                    elif k not in r and v in (None,[]):differences.append({'field':k,'before_present':False,'projection':clone(v),'disposition':'AUTHORED_READ_DEFAULT_NOT_NATIVE_FIELD_REPLACEMENT'})
                    else:raise ValueError('CO_A_INTERMEDIATE_PROJECTION:'+phase+':'+i+':'+k+':'+str(old)[:140]+' != '+str(v)[:140])
                if apply:r[k]=clone(v)
            if apply:
                r['minimum_genuine_realization']=r['minimum_circuit']['witness'];emit(i,q,ref)
            comparison.append({'phase':phase,'requirement_id':i,'source':ref,'differences':differences})
            # Exact independently identifiable read-projection object; no unrecorded semantic merge.
            g.add('READ:'+A+':'+phase+':'+i,'native_read_projection',{'native_projection':x,'differences':differences},'NATIVE_AUTHOR_READ_PROJECTION',[ref],'native_read_projection',[(A+':'+i,'projected_identity',True)])
            stats['read_projection_records']+=1
    paths,allrows=seq(c,bundle,A,raw)
    for path,rr in paths:
        fn=path.rsplit('/',1)[-1];phase=fn.split('_')[0]
        if fn=='A08F_EFFECTIVE_CORRECTIONS.jsonl':projection(rr,phase,True);continue
        touched=set()
        for ref,x in rr:
            t=x['record_type'];before=None;after=None
            if t=='SEMANTIC_AMENDMENT':
                op=x['op'];target=x['target'];i=target.split('.',1)[0];r=q[i];before=g.head[A+':'+i]
                if op=='AMEND_CONDITION':
                    _,y=condition(target);named_before(y,x['prior'],refkey(ref));y.update(clone(x['set']));annotate(target,y,phase,ref)
                elif op=='ADD_CONDITION':
                    y=clone(x['condition']);require(y['id'] not in {z['id'] for z in r['constituent_conditions']},'CO_A_DUPLICATE_CONDITION');r['constituent_conditions'].append(y)
                    cl=clone(x['coverage_link']);sid=cl.pop('source_block_id');z=cov[sid];require(cl['requirement_id']==i and cl['condition_id']==y['id'],'CO_A_NEW_CLAIM_TARGET');require(cl['claim_id'] not in {v['claim_id'] for v in z['source_claims']},'CO_A_NEW_CLAIM_DUPLICATE');z['source_claims'].append(cl);unique(z['linked_requirement_ids'],i)
                    for a in y['source_anchors']:unique(r['source_anchors'],a)
                    emit(sid,cov,ref)
                elif op=='REPLACE_MINIMUM':
                    require(r['minimum_circuit']==x['prior'],'CO_A_MINIMUM_BEFORE:'+refkey(ref)+':'+i);r['minimum_circuit']=clone(x['set']);r['minimum_genuine_realization']=r['minimum_circuit']['witness']
                elif op=='SET_REQUIREMENT_SCOPE':named_before(r,x.get('prior',{}),refkey(ref));r.update(clone(x['set']))
                else:raise ValueError('CO_A_OP:'+op)
                touched.add(i);after=emit(i,q,ref);note(A+':'+i,ref,x,before,after);stats[t]+=1
            elif t=='FIELD_AMENDMENT':
                i=x['target_id'];r=q[i];before=g.head[A+':'+i];k=x['field'];require(r.get(k)==x['expected_before'],'CO_A_FIELD_BEFORE:'+x['id']+':'+k);r[k]=clone(x['replacement'])
                if k=='minimum_circuit':r['minimum_genuine_realization']=r[k]['witness']
                if k=='constituent_conditions':
                    for new in r[k]:
                        prev=next((z for z in x['expected_before'] if z['id']==new['id']),None)
                        if prev and (prev['requirement']!=new['requirement'] or prev['source_basis']!=new['source_basis']):annotate(new['id'],new,phase,ref)
                after=emit(i,q,ref);note(A+':'+i,ref,x,before,after);stats[t]+=1
            elif t=='SOURCE_CLAIM_AMENDMENT':
                sid=x['source_block_id'];z=cov[sid];idx=[n for n,v in enumerate(z['source_claims']) if v['claim_id']==x['claim_id']];require(len(idx)==1,'CO_A_CLAIM_ID');n=idx[0];old=z['source_claims'][n];named_before(old,x['expected_before'],refkey(ref));require(x['replacement']['claim_id']==old['claim_id'],'CO_A_CLAIM_ID_CHANGED');before=g.head[A+':'+sid];z['source_claims'][n]=clone(x['replacement']);rid=x['replacement'].get('requirement_id')
                if rid:unique(z['linked_requirement_ids'],rid)
                after=emit(sid,cov,ref);note(A+':'+sid,ref,x,before,after);stats[t]+=1
            elif t=='SOURCE_CLAIM_SPLIT':
                sid=x['source_block_id'];z=cov[sid];before=g.head[A+':'+sid];old=next(v for v in z['source_claims'] if v['claim_id']==x['predecessor_claim_id']);require(old['condition_id']==x['predecessor_condition_id'],'CO_A_SPLIT_PREDECESSOR');old['disposition']=x['predecessor_disposition']
                for v in x['source_claims']:
                    require(v['claim_id'] not in {k['claim_id'] for k in z['source_claims']},'CO_A_SPLIT_DUPLICATE');_,y=condition(v['condition_id']);require(y['condition_kind']=='ADJUDICABLE','CO_A_SPLIT_NONLEAF');z['source_claims'].append(clone(v));unique(z['linked_requirement_ids'],v['requirement_id'])
                after=emit(sid,cov,ref);note(A+':'+sid,ref,x,before,after);stats[t]+=1
            elif t=='VALIDATION_OBLIGATION':
                i=x['id'];require(i not in val,'CO_A_VALIDATION_ID');val[i]=clone(x);emit(i,val,ref)
                for anchor in x['source_anchors']:
                    sid=anchor['source_block_id'];z=cov[sid];cl={'claim_id':sid+'/'+i,'source_claim_id':x['source_claim_id'],'claim':x['proposition'],'source_anchor':anchor,'requirement_id':None,'condition_id':None,'disposition':'VALIDATION_OBLIGATION_NOT_ORGANISM_FUNCTION'};require(cl['claim_id'] not in {v['claim_id'] for v in z['source_claims']},'CO_A_VALIDATION_CLAIM_DUPLICATE');z['source_claims'].append(cl);emit(sid,cov,ref)
                stats[t]+=1
            elif t=='VALIDATION_FIELD_AMENDMENT':
                i=x.get('target_id',x.get('validation_id'));r=val[i];k=x['field'];require(r[k]==x['expected_before'],'CO_A_VALIDATION_BEFORE');before=g.head[A+':'+i];r[k]=clone(x['replacement']);after=emit(i,val,ref);note(A+':'+i,ref,x,before,after);stats[t]+=1
            elif t=='EFFECTIVE_REPLACEMENTS':
                for y in x['records']:
                    for k,v in y['fields'].items():require(q[y['id']][k]==v,'CO_A_EXACT_FIELD_PROJECTION:'+y['id']+':'+k)
                stats[t]+=1
            # Other native manifests, findings, responses and checkpoints remain in exact source rows, not operative patches.
        if phase in ('A08T1','A08T2'):
            for i in touched:recompute_t1(q[i]);emit(i,q,rr[0][0])
        if phase in ('A09D1R1','A09D2R1'):
            project=[(ref,x) for ref,x in allrows if ref['path'].endswith('/'+phase+'_EFFECTIVE_CORRECTIONS.jsonl')];require(bool(project),'CO_A_INTERMEDIATE_MISSING');projection(project,phase,False)
    # Attach reviewed claim annotations as versioned independent judgments, retaining original and explicit replacement claims.
    for sid,z in cov.items():
        annotations=[]
        for cl in z['source_claims']:annotations.extend(claim_annotations.get(cl['claim_id'],[]))
        if annotations:z['author_reviewed_claim_annotations']=annotations
        oid=A+':'+sid;g.add(oid,'source_coverage',clone(z),AG,list(refs[sid])+[a['source'] for a in annotations])
    for i,v in val.items():g.add(A+':'+i,'source_validation_obligation',clone(v),AG,list(refs[i]))
    for i,r in q.items():
        cs=r['constituent_conditions'];ids=[x['id'] for x in cs];require(len(set(ids))==len(ids),'CO_A_DUPLICATE_CONSTITUENT');leaves=[x['id'] for x in cs if x['condition_kind']=='ADJUDICABLE'];require(set(leaves)==set(r['full_realization_condition_ids']),'CO_A_FULL_LEAF_SCOPE:'+i)
        circuit=r['minimum_circuit'];minids=circuit['required_condition_ids']+circuit['always_binding_boundary_ids']+[y for x in circuit.get('alternative_witnesses',[]) for y in x['condition_ids']];require(set(minids)<=set(leaves),'CO_A_MIN_LEAF_SCOPE:'+i)
        oid=A+':'+i;g.add(oid,'source_requirement',clone(r),AG,list(refs[i]));
        for x in cs:g.add(A+':'+x['id'],'source_constituent',clone(x),AG,[{'projected_version':g.head[oid],'selector':'constituent_conditions/'+x['id']}])
        g.add('REL:'+oid+':full_scope','relation',{'native_full_scope_ids':r['full_realization_condition_ids'],'aggregate_ancestors':[x['id'] for x in cs if x['condition_kind']!='ADJUDICABLE'],'actual_realization':None},'NATIVE_FULL_SCOPE_ACTUAL_UNASSESSED',[{'projected_version':g.head[oid]}],'native_constituent_scope',[(oid,'requirement',True)]+[(A+':'+v,'full_scope_constituent',True) for v in r['full_realization_condition_ids']])
    seen_claim_ids=set()
    for sid,z in cov.items():
        for cl in z['source_claims']:
            cid=cl['claim_id'];require(cid not in seen_claim_ids,'CO_A_DUPLICATE_CLAIM:'+cid);seen_claim_ids.add(cid)
            rid=cl.get('requirement_id');cond=cl.get('condition_id')
            if rid:require(rid in q and rid in z['linked_requirement_ids'],'CO_A_CLAIM_PARENT:'+cid)
            if cond:require(rid and cond in {v['id'] for v in q[rid]['constituent_conditions']},'CO_A_CLAIM_CONDITION:'+cid)
    for i,cap in caps.items():
        member=cap['constituent_requirement_ids'];require(all(v in q for v in member),'CO_A_CAPABILITY_MEMBER');circuits=[];leaves=[]
        for v in member:
            r=q[v];m=r['minimum_circuit'];d={'requirement_id':v,'condition_ids':m['required_condition_ids'],'witness':m['witness'],'always_binding_boundary_ids':m['always_binding_boundary_ids']}
            if 'alternative_witnesses' in m:d['alternative_witnesses']=m['alternative_witnesses']
            circuits.append(d);leaves+=r['full_realization_condition_ids']
            for a in r['source_anchors']:unique(cap['source_anchors'],a)
        cap['minimum_circuits']=circuits;cap['full_realization_condition_ids']=leaves;oid=A+':'+i;g.add(oid,'source_capability',cap,AG,list(refs[i])+[{'projected_version':g.head[A+':'+v],'role':'effective_child'} for v in member]);g.add('REL:'+oid+':members','relation',{'native_members':member,'actual_realization':None},'NATIVE_SPEC_MEMBERSHIP_NOT_REALIZATION',[{'projected_version':g.head[oid]}],'native_capability_membership',[(oid,'capability',True)]+[(A+':'+v,'requirement',True) for v in member])
    stats.update({'requirements':len(q),'capabilities':len(caps),'coverage_records':len(cov),'validation_records':len(val),'theoretical_question_records':len(questions),'constituent_records':sum(len(x['constituent_conditions']) for x in q.values()),'adjudicable_leaf_refs':sum(len(x['full_realization_condition_ids']) for x in q.values()),'source_claim_records':sum(len(x['source_claims']) for x in cov.values()),'claim_annotation_events':sum(len(x) for x in claim_annotations.values())})
    require(all(stats[k]==n for k,n in {'requirements':164,'capabilities':32,'coverage_records':556,'validation_records':28,'SEMANTIC_AMENDMENT':166,'FIELD_AMENDMENT':104,'SOURCE_CLAIM_AMENDMENT':13,'SOURCE_CLAIM_SPLIT':5,'VALIDATION_OBLIGATION':3,'VALIDATION_FIELD_AMENDMENT':1,'read_projection_records':90,'constituent_records':1095,'adjudicable_leaf_refs':1051}.items()),'CO_A_EXPECTED_SCOPE:'+str(stats))
    return {**dict(stats),'read_projection_differences':[{'phase':x['phase'],'requirement_id':x['requirement_id'],'source':x['source'],'fields':[{'field':v['field'],'disposition':v['disposition'],'before_present':v['before_present']} for v in x['differences']]} for x in comparison if x['differences']],'scope':'Pinned CO-A operative replay and authored projection; no semantic or implementation acceptance.'}

def co_b(bundle,c,g,raw):
    inherited=read(bundle/'CO_B_SCOPED_EFFECTIVE_REPLAY.json')['projection'];paths,_=seq(c,bundle,B,raw)
    coverage={};aux={};refs={};stats=collections.Counter();correspondences=[];field_records={}
    for ref,x in records(c,B,raw,['BASE_PARTITION'],['SOURCE_COVERAGE']):
        i=x['id'];require(i not in coverage,'CO_B_COVERAGE_ID');coverage[i]=clone(x);refs[i]=[ref];g.add(B+':'+i,'source_coverage',clone(x),'NATIVE_BASE_COVERAGE',[ref])
    def emit(i,ref,record,kind,grade=BG):
        refs.setdefault(i,[]).append(ref);return g.add(B+':'+i,kind,clone(record),grade,list(refs[i]))
    for path,rr in paths:
        for ref,x in rr:
            t=x['record_type']
            if t in ('COMPOSITION_ADJUDICATION_ROUTE','SCOPED_CONDITION_WITNESS'):
                i=x['id'] if t=='COMPOSITION_ADJUDICATION_ROUTE' else 'WITNESS:'+x['condition_id'];require(i not in aux,'CO_B_AUX_DUPLICATE');aux[i]=clone(x);emit(i,ref,x,'source_'+t.lower());stats[t]+=1
            elif t in ('COMPOSITION_ROUTE_AMENDMENT','SCOPED_WITNESS_AMENDMENT'):
                i=x['target_id'] if t=='COMPOSITION_ROUTE_AMENDMENT' else 'WITNESS:'+x['target_id'];y=aux[i];k=x['field'];require(y[k]==x['expected_before'],'CO_B_AUX_BEFORE:'+i);old=g.head[B+':'+i];y[k]=clone(x['replacement']);new=emit(i,ref,y,g.objects[B+':'+i]);g.add('JUDGMENT:'+B+':'+refkey(ref),'judgment',{'native_amendment':x,'before_version':old,'after_version':new},'NATIVE_ORDERED_AMENDMENT_RECORD',[ref],'native_auxiliary_amendment',[(B+':'+i,'amended_source_identity',False)]);stats[t]+=1
            elif t=='FIELD_AMENDMENT':
                field_records[x['id']]=(ref,x)
                if x['target_id'] in coverage:
                    i=x['target_id'];y=coverage[i];k=x['field'];require(y[k]==x['expected_before'],'CO_B_COVERAGE_BEFORE:'+x['id']);y[k]=clone(x['replacement']);emit(i,ref,y,'source_coverage');stats['coverage_field_amendments']+=1
            elif t=='OVERLAY_SOURCE_CORRESPONDENCE':correspondences.append((ref,x))
    require(len(aux)==20 and len(correspondences)==202,'CO_B_AUX_SCOPE');require(list(aux.values())==inherited['auxiliary'],'CO_B_AUX_INHERITED_MISMATCH')
    require([{'blob':ref['blob'],'record':x} for ref,x in correspondences]==inherited['overlay_source_correspondence'],'CO_B_CORRESPONDENCE_INHERITED_MISMATCH')
    for x in inherited['source_coverage']:require(coverage[x['id']]==x['effective_record'],'CO_B_LINKED_COVERAGE_INHERITED_MISMATCH:'+x['id'])
    for i,x in coverage.items():
        oid=B+':'+i;g.add(oid,'source_coverage',clone(x),BG,list(refs[i]))
    # Preserve all original field-operation identities for correspondence endpoints; existing R075/capability judgments unchanged.
    for i,(ref,x) in field_records.items():
        oid='JUDGMENT:'+B+':'+i
        if oid not in g.objects:g.add(oid,'judgment',{'native_amendment':x},'NATIVE_ORDERED_AMENDMENT_RECORD',[ref],'native_field_replacement',[(B+':'+x['target_id'],'amended_source_identity',False)])
    for record in inherited['parents']:
        x=record['effective_parent'];i=x['id'];oid=B+':'+i;ids=[v['id'] for v in x['constituent_conditions']];require(len(set(ids))==len(ids) and set(x['full_realization_condition_ids'])<=set(ids),'CO_B_CONSTITUENT_SCOPE:'+i)
        for v in x['constituent_conditions']:g.add(B+':'+v['id'],'source_constituent',clone(v),'INHERITED_PARENT_REPLAY_AUTHOR_SCOPE',[{'projected_version':g.head[oid],'selector':'constituent_conditions/'+v['id']}])
        g.add('REL:'+oid+':full_scope','relation',{'native_full_scope_ids':x['full_realization_condition_ids'],'actual_realization':None},'NATIVE_FULL_SCOPE_ACTUAL_UNASSESSED',[{'projected_version':g.head[oid]}],'native_constituent_scope',[(oid,'requirement',True)]+[(B+':'+v,'full_scope_constituent',True) for v in x['full_realization_condition_ids']])
        stats['constituent_records']+=len(ids)
    for i,x in aux.items():
        oid=B+':'+i;parts=[(oid,'native_scope',True)]
        if x['record_type']=='COMPOSITION_ADJUDICATION_ROUTE':parts += [(A+':'+v,'A_requirement',False) for v in x['existing_A_ids']]+[(B+':'+v,'B_requirement',False) for v in x['existing_B_ids']]
        else:parts += [(B+':'+x['parent_id'],'parent_requirement',True),(B+':'+x['condition_id'],'existing_constituent',True)]
        g.add('REL:'+oid+':scope','relation',{'native_auxiliary':x,'actual_correspondence':None},'NATIVE_AUXILIARY_SCOPE_ACTUAL_UNASSESSED',[{'projected_version':g.head[oid]}],'native_auxiliary_scope',parts)
    for ref,x in correspondences:
        i='CORRESPONDENCE:'+B+':'+refkey(ref);parts=[(B+':'+x['source_block_id'],'source_coverage',False)]+[('JUDGMENT:'+B+':'+v,'amendment',True) for v in x['amendment_ids']]+[(B+':'+v,'composition_route',False) for v in x['composition_route_ids']];require(all(v in g.objects for v,_,_ in parts),'CO_B_CORRESPONDENCE_ENDPOINT')
        g.add(i,'comparison',clone(x),'NATIVE_OVERLAY_SOURCE_CORRESPONDENCE_NOT_ACTUAL_PROOF',[ref],'native_overlay_source_correspondence',parts)
    return {**dict(stats),'source_coverage_records':len(coverage),'auxiliary_records':len(aux),'overlay_source_correspondences':len(correspondences),'scope':'Independent exact replay cross-checked to inherited helper auxiliary and linked coverage; native historical correspondence not actual proof.'}
