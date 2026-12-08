#!/usr/bin/env python3
"""NAHAG R2: navigate and sculpt; read-only qualified view, not native authority."""
import argparse,collections,json,pathlib
from build_composition import need
from build_r2 import build
from r1_nahag import query as full_query

def verified(view,db,owner):
    expected=build(db,owner);need(view==expected,'VIEW_NOT_EXACT_RECONSTRUCTION');return expected

def records(view):return {**view['nodes'],**view['native'],**view['owner_sources']}

def brief(view,i):
    r=records(view)[i]
    if i in view['native']:
        p=r['payload'];return {'id':i,'version':r['version'],'kind':r['kind'],'grade':r['grade'],'relation_type':r['relation_type'],'payload_sha256':r['payload_sha256'],'adequacy':p.get('functional_adequacy',p.get('adequacy')),'owner':p.get('owner'),'demonstrated_scope':p.get('demonstrated_local_scope',p.get('operative_form')),'remaining':p.get('remaining',p.get('remaining_transformation')),'receiving':p.get('receiving'),'participant_count':len(r['participants'])}
    if i in view['owner_sources']:return {'id':i,**r}
    return {'id':i,**r}

def overview(view,investigations=False):
    a=view['accession'];keys=a['principal_phenomena']+a['principal_complexes']+a['general_dialectics']
    if investigations:keys+=a['investigation_dialectics']
    return {'scope':view['scope'],'accession_note':a['note'],'native_head':view['native_head'],'owner_cut':view['owner_cut'],'navigation':[brief(view,k) for k in keys],'investigation_access':'Explicit query by investigation dialectic ID or --investigations; original memorandum in investigations/.','native_records':len(view['native']),'owner_definitions':len(view['owner_sources']),'typed_edges':len(view['edges']),'qualification_guide':view['qualification_guide']}

def query(view,start,direction='both',depth=2,types=None,qualifications=None,full=False):
    q=full_query(view,start,direction,depth,types,qualifications)
    if not full:
        for n in q['nodes']:n['record']=brief(view,n['id'])
    return q

def sculpt(view,start,depth=3):
    """Reverse discovery from a manifestation, then forward footprint from possible intervention sites.
    Traverse recorded candidate-complex relations only: shared keywords, analytical relevance,
    and shared constituents are not causal joins. Retain all edge qualifications and exact anchors.
    This does not infer a defect, prioritize work or authorize a modification.
    """
    complexes={k for k,v in view['nodes'].items() if v['kind']=='candidate_compound_view'}
    need(start in complexes,'SCULPT_REQUIRES_COMPLEX');need(1<=depth<=4,'BOUND_DEPTH')
    edges=[e for e in view['edges'] if e['from'] in complexes and e['to'] in complexes]
    def walk(s,reverse):
        routes={s:[]};q=collections.deque([s])
        while q:
            i=q.popleft()
            if len(routes[i])>=depth:continue
            for e in edges:
                if (e['to'] if reverse else e['from'])!=i:continue
                j=e['from'] if reverse else e['to']
                if j in routes:continue
                routes[j]=([e]+routes[i]) if reverse else (routes[i]+[e]);q.append(j)
        return routes
    upstream=walk(start,True);out=[]
    for i,path in upstream.items():
        if i==start:continue
        local=[e for e in view['edges'] if e['from']==i and e['type'] in ('CONSTITUENT_SOURCE_SURFACE','RECRUITS_EXISTING_TRANSFORMATION','REUSES_EXISTING_FUNCTIONAL_COMPLEX')]
        anchors=list(dict.fromkeys(a for e in path for a in e.get('anchors',[])))
        out.append({'candidate_region':brief(view,i),'path_to_manifestation':path,'path_anchors':[brief(view,a) for a in anchors], 'local_surfaces':[brief(view,e['to']) for e in local], 'other_possible_affected_regions':[{'id':k,'path':p} for k,p in walk(i,False).items() if k not in (i,start)]})
    examples=[]
    for r in view['sculpting_routes']:
        if start not in r['via']:continue
        path=[]
        for a,b in zip(r['via'],r['via'][1:]):path.extend(e for e in edges if e['from']==a and e['to']==b)
        examples.append({**r,'recorded_path':path})
    return {'scope':'Design discovery, not proven causal attribution or prescribed engineering. A reverse walk identifies possible conditions, not inverse causality. Paths retain weak and required joins. Multiple routes, cycles and unresolved alternatives can coexist. No leverage score.','manifestation':brief(view,start),'candidate_intervention_regions':out,'illustrative_routes':examples}

def main():
    p=argparse.ArgumentParser();p.add_argument('view',type=pathlib.Path);p.add_argument('db',type=pathlib.Path);p.add_argument('owner_zip',type=pathlib.Path);p.add_argument('start',nargs='?');p.add_argument('--mode',choices=['query','overview','sculpt'],default=None);p.add_argument('--direction',choices=['up','down','both'],default='both');p.add_argument('--depth',type=int,default=2);p.add_argument('--type',action='append');p.add_argument('--qualification',action='append');p.add_argument('--full',action='store_true');p.add_argument('--investigations',action='store_true');a=p.parse_args()
    v=verified(json.loads(a.view.read_text()),a.db,a.owner_zip);mode=a.mode or ('query' if a.start else 'overview')
    if mode=='overview':o=overview(v,a.investigations)
    elif mode=='sculpt':need(a.start is not None,'MISSING_START');o=sculpt(v,a.start,a.depth)
    else:need(a.start is not None,'MISSING_START');o=query(v,a.start,a.direction,a.depth,a.type,a.qualification,a.full)
    print(json.dumps(o,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
