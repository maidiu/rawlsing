#!/usr/bin/env python3
"""NAHAG: exact-source, read-only compositional view, not a new native authority."""
import argparse,collections,json,pathlib,sqlite3
from build_composition import build,need,H,BASE,pin,parts

def verified(view,db,owner):
    expected=build(db,owner)
    need(view==expected,'VIEW_NOT_EXACT_RECONSTRUCTION')
    return expected

def query(view,start,direction='both',depth=2,types=None,qualifications=None):
    nodes={**view['nodes'],**view['native'],**view['owner_sources']}
    need(start in nodes,'UNKNOWN_NODE:'+start);need(direction in ('up','down','both'),'BAD_DIRECTION');need(0<=depth<=4,'BOUND_DEPTH')
    types=set(types or ());qualifications=set(qualifications or ())
    all_types={e['type'] for e in view['edges']};all_quals={e['qualification'] for e in view['edges']}
    need(types<=all_types,'UNKNOWN_EDGE_TYPE');need(qualifications<=all_quals,'UNKNOWN_QUALIFICATION')
    seen={start:0};routes={start:[]};edges=[];frontier=collections.deque([start]);edge_seen=set()
    while frontier:
        i=frontier.popleft()
        if seen[i]>=depth:continue
        for e in view['edges']:
            if types and e['type'] not in types or qualifications and e['qualification'] not in qualifications:continue
            # 'down' means recorded edge direction, not universal causal direction.
            targets=[]
            if direction in ('down','both') and e['from']==i:targets.append((e['to'],'forward'))
            if direction in ('up','both') and e['to']==i:targets.append((e['from'],'reverse'))
            for target,orientation in targets:
                k=(e['from'],e['to'],e['type'])
                if k not in edge_seen:edges.append(e);edge_seen.add(k)
                if target not in seen:
                    seen[target]=seen[i]+1;routes[target]=routes[i]+[{'edge':e,'traversal':orientation}];frontier.append(target)
    return {'scope':'Discovery, not causal proof; each edge retains its qualification; reverse traversal does not reverse causality.','start':start,'nodes':[{'id':i,'distance':d,'record':nodes[i],'path':routes[i]} for i,d in seen.items()],'edges':edges}

def main():
    p=argparse.ArgumentParser();p.add_argument('view',type=pathlib.Path);p.add_argument('db',type=pathlib.Path);p.add_argument('owner_zip',type=pathlib.Path);p.add_argument('start');p.add_argument('--direction',choices=['up','down','both'],default='both');p.add_argument('--depth',type=int,default=2);p.add_argument('--type',action='append');p.add_argument('--qualification',action='append');a=p.parse_args()
    v=verified(json.loads(a.view.read_text()),a.db,a.owner_zip);print(json.dumps(query(v,a.start,a.direction,a.depth,a.type,a.qualification),indent=2,ensure_ascii=False))
if __name__=='__main__':main()
