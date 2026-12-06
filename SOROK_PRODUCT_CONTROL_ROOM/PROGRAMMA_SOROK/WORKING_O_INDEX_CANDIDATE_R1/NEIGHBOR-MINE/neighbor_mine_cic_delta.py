"""Targeted exact CIC additive overlay; frozen inherited native tables stay frozen.
Source body reconstructed from base and literal field recipe, not a second archive.
"""
import json,copy
from neighbor_mine import require,blob,dump,GIT_ROOT

def round_id(r):
    return ('CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-'+r+'-20261202') if r.startswith('A') else ('CIC-G4-B-ADVERSARIAL-'+('20261201' if r=='B06' else '20261202')+'-'+r)

def reconstruct(base,part,d):
    oid,old,new,n,rows=part
    require(blob(base)==old,'CIC_DELTA_BASE_BLOB:'+oid)
    o=json.loads(base);q=copy.deepcopy(o);ids={x['id']:x for x in q['criteria']};seen=set()
    for suffix,r,joints in rows:
        i=oid+suffix;key='integrative_constitutive_realization_20261202_'+r.lower()
        require(i in ids and key not in ids[i] and (i,key) not in seen,'CIC_DELTA_ADDITIVE_IDENTITY:'+i)
        seen.add((i,key));ids[i][key]={'round':round_id(r),'joints':joints,'scope':d['scopes'][r]}
    newraw=(dump(q)+'\n').encode()
    require(len(newraw)==n and blob(newraw)==new,'CIC_DELTA_CURRENT_BLOB:'+oid+':'+blob(newraw))
    for i,key in seen:del ids[i][key]
    require((dump(q)+'\n').encode()==base,'CIC_DELTA_INVERSE:'+oid)
    return json.loads(newraw),newraw,seen

def extend(bundle,c,g):
    d=json.loads((bundle/'cic_delta_target.json').read_text());count=0
    require(d['base_cut']=='f1a1eaa581f612044b2351b46ebcf944929aba75','CIC_DELTA_BASE_CUT')
    # Round descriptors are locators, not full source material or adjudications.
    rr={r:(ord,b,n) for r,ord,b,n in d['rounds']}
    require(len(rr)==12 and [x[1] for x in d['rounds']]==list(range(36,48)),'CIC_DELTA_ROUND_ORDER')
    for part in d['partitions']:
        oid,old,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json'
        base=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0]
        current,raw,fields=reconstruct(base,part,d)
        for x in current['criteria']:
            fields_here=[(i,k) for i,k in fields if i==x['id']]
            if not fields_here:continue
            i='CIC:'+x['id'];before=g.head[i];refs=[{'cut':d['observed_cut'],'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':old,'qualification':'Exact additive inverse reconstructed'}]
            for suffix,r,joints in rows:
                if oid+suffix==x['id']:
                    ord,b,size=rr[r];refs.append({'cut':d['observed_cut'],'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+round_id(r)+'.json','blob':b,'ordinal':ord,'bytes':size,'joints':joints,'qualification':'Exact round descriptor and current field membership, full round body remains in repository.'})
            g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs)
            count+=1
    result={'partitions':len(d['partitions']),'criterion_revisions':count,'fields':sum(len(p[4]) for p in d['partitions']),'additional_round_locators':12,'scope':d['scope'],'observed_cut':d['observed_cut'],'manifest':d['observed_manifest']}
    if (bundle/'cic_delta_visitor.json').exists():result['visitor_extension']=extend_literal(bundle,c,g)
    return result

def reconstruct_literal(base,part,d):
    oid,old,new,n,rows=part
    require(blob(base)==old,'CIC_LITERAL_BASE_BLOB:'+oid)
    q=json.loads(base);ids={x['id']:x for x in q['criteria']};seen=set()
    for suffix,key,value in rows:
        i=oid+suffix;require(i in ids and key not in ids[i] and (i,key) not in seen,'CIC_LITERAL_ADDITIVE_IDENTITY:'+i)
        seen.add((i,key))
        before=d.get('insert_before',{}).get(i,{}).get(key)
        if before is not None:
            require(before in ids[i],'CIC_LITERAL_INSERT_ANCHOR:'+i)
            pairs=list(ids[i].items());pos=next(j for j,(k,_) in enumerate(pairs) if k==before);pairs.insert(pos,(key,value));ids[i].clear();ids[i].update(pairs)
        else:ids[i][key]=value
    raw=(dump(q)+'\n').encode();require(len(raw)==n and blob(raw)==new,'CIC_LITERAL_CURRENT_BLOB:'+oid+':'+blob(raw))
    for i,key in seen:del ids[i][key]
    require((dump(q)+'\n').encode()==base,'CIC_LITERAL_INVERSE:'+oid)
    return json.loads(raw),raw,seen

def extend_literal(bundle,c,g):
    d=json.loads((bundle/'cic_delta_visitor.json').read_text());old=json.loads((bundle/'cic_delta_target.json').read_text());require(d['base_cut']==old['base_cut'],'CIC_LITERAL_BASE_CUT')
    require(not {p[0] for p in d['partitions']}&{p[0] for p in old['partitions']},'CIC_LITERAL_DISJOINT_PARTITIONS')
    rr={r:(ord,b,n) for r,ord,b,n in d['rounds']};count=0
    for part in d['partitions']:
        oid,oldblob,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json';base=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0]
        current,raw,fields=reconstruct_literal(base,part,d)
        for x in current['criteria']:
            if not any(i==x['id'] for i,k in fields):continue
            i='CIC:'+x['id'];before=g.head[i];refs=[{'cut':d['observed_cut'],'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':oldblob,'qualification':'Exact additive inverse reconstructed'}]
            for suffix,k,value in rows:
                if oid+suffix==x['id']:
                    r=value['round'];ord,b,size=rr[r];refs.append({'cut':d['observed_cut'],'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+r+'.json','blob':b,'ordinal':ord,'bytes':size,'qualification':'Exact current field and round locator; full round body remains source-owned.'})
            g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs);count+=1
    return {'partitions':len(d['partitions']),'criterion_revisions':count,'fields':sum(len(p[4]) for p in d['partitions']),'additional_round_locators':3,'scope':d['scope'],'observed_cut':d['observed_cut'],'manifest':d['observed_manifest']}

def source_slice(bundle,oid,expected,start=0,limit=8192):
    """On-demand exact changed partition slice, not new source custody."""
    from neighbor_mine import authenticate_query,conn,sha
    import base64
    m=authenticate_query(bundle,expected);p=bundle/'cic_delta_target.json'
    require(sha(p.read_bytes())==m['payloads'][p.name]['sha256'],'CIC_DELTA_RECIPE_HASH')
    require(type(start) is int and type(limit) is int and start>=0 and 1<=limit<=8192,'CIC_DELTA_SOURCE_BOUND')
    d=json.loads(p.read_text());parts=[p for p in d['partitions'] if p[0]==oid];decoder=reconstruct
    if not parts and (bundle/'cic_delta_visitor.json').exists():
        p=bundle/'cic_delta_visitor.json';require(sha(p.read_bytes())==m['payloads'][p.name]['sha256'],'CIC_DELTA_RECIPE_HASH');d=json.loads(p.read_text());parts=[p for p in d['partitions'] if p[0]==oid];decoder=reconstruct_literal
    if (bundle/'cic_delta_reciprocal.json').exists():
        q=bundle/'cic_delta_reciprocal.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_a22.json').exists():
        q=bundle/'cic_delta_a22.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_a23.json').exists():
        q=bundle/'cic_delta_a23.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_a24.json').exists():
        q=bundle/'cic_delta_a24.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_a25.json').exists():
        q=bundle/'cic_delta_a25.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_a26.json').exists():
        q=bundle/'cic_delta_a26.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_b21.json').exists():
        q=bundle/'cic_delta_b21.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_a27.json').exists():
        q=bundle/'cic_delta_a27.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_b22.json').exists():
        q=bundle/'cic_delta_b22.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    if (bundle/'cic_delta_a28.json').exists():
        q=bundle/'cic_delta_a28.json';require(sha(q.read_bytes())==m['payloads'][q.name]['sha256'],'CIC_DELTA_RECIPE_HASH');rd=json.loads(q.read_text());rp=[x for x in rd['partitions'] if x[0]==oid]
        if rp:d,parts,decoder=rd,rp,reconstruct_literal
    require(len(parts)==1,'CIC_DELTA_NOT_IN_TARGETED_SLICE_NO_ABSENCE_CLAIM')
    c=conn(bundle/'neighbor_mine.sqlite');rel='CIC_PARTITIONS/obligations/'+oid+'.json'
    try:raw=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0]
    finally:c.close()
    _,body,_=decoder(raw,parts[0],d);require(start<=len(body),'CIC_DELTA_SOURCE_OFFSET')
    end=min(len(body),start+limit)
    return {'cut':d['observed_cut'],'path':GIT_ROOT+rel,'git_blob':parts[0][2],'bytes':len(body),'start':start,'end':end,'next':end if end<len(body) else None,'base64':base64.b64encode(body[start:end]).decode(),'scope':'EXACT_TARGETED_RECONSTRUCTION_NOT_FULL_CIC_REFRESH'}

if __name__=='__main__':
    import argparse,sys,sqlite3
    from pathlib import Path
    p=argparse.ArgumentParser();p.add_argument('bundle',type=Path);p.add_argument('obligation');p.add_argument('--expected-manifest-sha256',required=True);p.add_argument('--start',type=int,default=0);p.add_argument('--limit',type=int,default=8192);a=p.parse_args()
    try: print(dump(source_slice(a.bundle.resolve(),a.obligation,a.expected_manifest_sha256,a.start,a.limit)))
    except (ValueError,KeyError,FileNotFoundError,sqlite3.Error) as e:print('REFUSED:',e,file=sys.stderr);sys.exit(1)
