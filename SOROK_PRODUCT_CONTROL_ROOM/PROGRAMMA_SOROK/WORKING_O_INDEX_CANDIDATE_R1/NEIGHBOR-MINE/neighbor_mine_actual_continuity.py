"""R87 source-inspected port relations. No new runtime or provider execution."""
import json
from neighbor_mine import require,sha
from neighbor_mine_actual import CO,PKG,source_id
CUT='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac';P='R87:CONTINUITY:'
def extend_continuity(bundle,g):
    d=json.loads((bundle/'continuity_source_receipt.json').read_text());require(d['cut']==CUT and d['locked_sources']==85 and d['execution']=='SOURCE_INSPECTION_ONLY_NOT_RUN_P2_DEPENDENCIES_OUTSIDE_CUSTODY','CONTINUITY_SOURCE_SCOPE')
    locked={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']};require(all(locked[x['path']]==x['blob'] for x in d['inspected_sources']),'CONTINUITY_SOURCE_PIN')
    rel={};
    for x in d['routes']:
        i='ACTUAL-REL:'+P+x['id'];require(i not in g.head,'CONTINUITY_DUPLICATE');parts=[(source_id(path,symbol),role,True) for path,symbol,role in x['participants']];require(all(j in g.head for j,_,_ in parts),'CONTINUITY_ENDPOINT:'+i);rel[x['id']]=i
        g.add(i,'relation',{'operative_form':x['finding'],'actual_cut':CUT,'execution_grade':'SOURCE_INSPECTED_NOT_EXECUTED','adequacy':'BOUNDED_SOURCE_ROUTE_NOT_RUNTIME_WITNESS','no_parent_grade_inheritance':True},'ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY',[{'cut':CUT,'receipt':'continuity_source_receipt.json','receipt_sha256':sha((bundle/'continuity_source_receipt.json').read_bytes())}]+[{'projected_version':g.head[j]} for j,_,_ in parts],'actual_continuing_life_route_boundary',parts)
    nr=0;reuse=0;comps={};versions={v[0]:v for v in g.versions}
    for x in d['comparisons']:
        i=x['leaf'];v=g.head[i];q=json.loads(versions[v][5]);stmt=q.get('statement',q.get('proposition',q.get('requirement')));require(stmt==x['statement'],'CONTINUITY_EFFECTIVE_STATEMENT:'+i);parent=i.rsplit('.',1)[0];require(parent in g.head,'CONTINUITY_PARENT');existing=[j for j,k in g.objects.items() if k=='required_relation' and j.endswith(':'+i)];require(len(existing)<=1,'CONTINUITY_REQUIRED_AMBIGUITY');req=existing[0] if existing else 'REQUIRED-REL:'+P+i
        if existing:require(json.loads(versions[g.head[req]][5])['native_statement']==stmt,'CONTINUITY_REQUIRED_MEANING');reuse+=1
        else:g.add(req,'required_relation',{'native_constituent':i,'native_statement':stmt,'qualification':'Exact native requirement; source-route correspondence does not prove realization.'},'DERIVED_EXACT_EFFECTIVE_REQUIRED_RELATION',[{'projected_version':v}],'specified_causal_relation',[(parent,'specified_parent',True),(i,'specified_native_constituent',True)]);nr+=1
        cid='CORRESPONDENCE:'+P+i;comps[i]=cid;ids=[rel[k] for k in x['routes']];g.add(cid,'comparison',{'judgment':'UNASSESSED_RUNTIME_ADEQUACY_SOURCE_ROUTE_LOCATED','remaining':x['remaining'],'actual_cut':CUT,'no_parent_grade_inheritance':True},'A_SOURCE_INSPECTED_PROPOSED_CORRESPONDENCE',[{'projected_version':g.head[j]} for j in [i,req]+ids],'required_actual_correspondence',[(i,'specified_constituent',True),(req,'required_relation',True)]+[(j,'source_route_not_runtime_witness',True) for j in ids])
    for x in d['residuals']:
        ps=[(comps[j],'correspondence_basis',True) for j in x['leaves']];g.add('TRANSFORMATION:'+P+x['id'],'transformation',{'remaining':x['remaining'],'owner':'Existing modern generation/live/CO/NEIGHBOR owners and G4','receiving':'NOT_COMPETENTLY_RECEIVED','mulch_nomination':'Source-qualified execution and comparison residual, not engineering commission'},'A_CONTINUATION_PROPOSED_CONSTRUCTION_RESIDUAL',[{'projected_version':g.head[j]} for j,_,_ in ps],'derived_remaining_transformation',ps)
    return {'source_route_boundaries':len(rel),'actual_runtime_witnesses':0,'constituent_comparisons':len(comps),'new_required':nr,'reused_required':reuse,'transformations':len(d['residuals']),'scope':d['execution']}
