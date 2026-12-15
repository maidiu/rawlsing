"""Actual R87 owner-mediated causal witnesses, previously executed at pinned source.
Retain broad source boundary objects; each new relation qualifies a distinct executed joint.
"""
import json
from neighbor_mine import require,sha
from neighbor_mine_actual import source_id
P='R87:OWNER_WITNESS:'
CUT='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac'
def extend_owner_witness(bundle,g):
    raw=(bundle/'owner_witness_receipt.json').read_bytes();d=json.loads(raw)
    require(d['cut']==CUT and d['raw_job']==141044881532 and d['locked_sources']==85,'OWNER_WITNESS_CUT')
    lock=json.loads((bundle/'actual_source_lock.json').read_text());locked={x['path']:x['blob'] for x in lock['files']}
    require(all(locked[p]==b for p,b in d['source_pins'].items()),'OWNER_WITNESS_SOURCE_PIN')
    rel={};versions={v[0]:v for v in g.versions};refs0={'cut':CUT,'raw_job':d['raw_job'],'receipt':'owner_witness_receipt.json','sha256':sha(raw),'qualification':'Inspected exact historic remote execution and named source; not new local run, not independent acceptance.'}
    for x in d['routes']:
        i='ACTUAL-REL:'+P+x['id'];require(i not in g.head,'OWNER_WITNESS_COLLISION')
        parts=[(source_id(path,symbol),role,True) for path,symbol,role in x['participants']]+[(j,'inherited_distinct_route_or_prior_witness',True) for j in x['inherited_relations']]
        require(all(j in g.head for j,_,_ in parts),'OWNER_WITNESS_ENDPOINT:'+i)
        rr={'cut':CUT,'path':x['test_path'],'blob':x['test_blob'],'test':x['test'],'lines':x['test_lines'],'raw_job':d['raw_job']}
        rel[x['id']]=i
        g.add(i,'relation',{'operative_form':x['finding'],'actual_cut':CUT,'execution_grade':x['evidence_grade'],'observations':x['observations'],'remaining':x['residual'],'adequacy':'BOUNDED_ACTUAL_REMOTE_WITNESS_NOT_WHOLE_REALIZATION','no_parent_grade_inheritance':True},'ACTUAL_NAMED_REMOTE_EXECUTION_WITNESS',[refs0,rr]+[{'projected_version':g.head[j]} for j,_,_ in parts],'actual_owner_qualified_execution',parts)
    newreq=reuse=0;comps={};judgments={}
    for x in d['comparisons']:
        i=x['leaf'];v=g.head[i];require(v==x['expected_version'],'OWNER_WITNESS_LEAF_VERSION:'+i);q=json.loads(versions[v][5]);stmt=q.get('statement',q.get('proposition',q.get('requirement')));require(stmt==x['statement'],'OWNER_WITNESS_LEAF_MEANING:'+i)
        parent=i.rsplit('.',1)[0];existing=[j for j,k in g.objects.items() if k=='required_relation' and j.endswith(':'+i)]
        require(len(existing)<=1,'OWNER_WITNESS_REQUIRED_AMBIGUITY');req=existing[0] if existing else 'REQUIRED-REL:'+P+i
        if existing:require(json.loads(versions[g.head[req]][5])['native_statement']==stmt,'OWNER_WITNESS_REQUIRED_MEANING');reuse+=1
        else:g.add(req,'required_relation',{'native_constituent':i,'native_statement':stmt,'qualification':'Exact effective requirement; partial witness not whole realization.'},'DERIVED_EXACT_EFFECTIVE_REQUIRED_RELATION',[{'projected_version':v}],'specified_causal_relation',[(parent,'specified_parent',True),(i,'specified_native_constituent',True)]);newreq+=1
        aid=rel[x['route']];cid='CORRESPONDENCE:'+P+i;comps[i]=cid;judgments[x['grade']]=judgments.get(x['grade'],0)+1
        g.add(cid,'comparison',{'judgment':('PARTIAL_BOUNDED_NAMED_REMOTE_WITNESS' if x['grade']=='PARTIAL' else 'UNASSESSED_AT_REQUIRED_SCOPE_NEARBY_EXECUTION_ONLY'),'remaining':x['remaining'],'actual_cut':CUT,'no_parent_grade_inheritance':True},'A_SOURCE_AND_EXISTING_EXECUTION_PROPOSED_CORRESPONDENCE',[{'projected_version':g.head[j]} for j in [i,req,aid]],'required_actual_correspondence',[(i,'specified_constituent',True),(req,'required_relation',True),(aid,'bounded_actual_witness' if x['grade']=='PARTIAL' else 'adjacent_not_equivalent_witness',True)])
    for x in d['residuals']:
        ps=[(comps[j],'correspondence_basis',True) for j in x['leaves']]
        g.add('TRANSFORMATION:'+P+x['id'],'transformation',{'remaining':x['remaining'],'owner':'Existing CO/NEIGHBOR generation, live, human encounter and measurement owners; G4 receiving','receiving':'NOT_COMPETENTLY_RECEIVED','mulch_nomination':'Source-qualified construction residual; not engineering authority'},'A_OWNER_WITNESS_PROPOSED_CONSTRUCTION_RESIDUAL',[{'projected_version':g.head[j]} for j,_,_ in ps],'derived_remaining_transformation',ps)
    return {'actual_remote_execution_relations':len(rel),'new_local_execution':0,'constituent_comparisons':len(comps),'grades':judgments,'new_required':newreq,'reused_required':reuse,'transformations':len(d['residuals']),'scope':d['scope']}
