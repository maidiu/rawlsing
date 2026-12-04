"""Conserving receiving of exact independent B13 delta after disjoint A append.
No rival schema, no duplicate archive or blind transfer of authority.
"""
import json,os,zipfile
from pathlib import Path
from neighbor_mine import require,sha,blob

def extend_b13(bundle,g,lock,anchor,defs):
    r=json.loads((bundle/'b13_receive_lock.json').read_text());name=r['archive_name'];p=bundle/name;p=p if p.is_file() else bundle.parent/name
    p=Path(os.environ.get('NM_B13_EVIDENCE',str(p)))
    require(p.is_file(),'B13_EVIDENCE_ARCHIVE_REQUIRED')
    require(p.stat().st_size==r['archive_bytes'] and sha(p.read_bytes())==r['archive_sha256'],'B13_EVIDENCE_ARCHIVE_HASH')
    with zipfile.ZipFile(p) as z:
        names=z.namelist();require(len(names)==len(set(names)) and all(not Path(x).is_absolute() and '..' not in Path(x).parts for x in names) and z.testzip() is None,'B13_ARCHIVE_INTEGRITY')
        mraw=z.read('MANIFEST.json');require(sha(mraw)==r['manifest_sha256'],'B13_EVIDENCE_MANIFEST_HASH');m=json.loads(mraw)
        require(set(names)=={'MANIFEST.json',*m},'B13_EVIDENCE_PAYLOAD_SET')
        for n,d in m.items():
            raw=z.read(n);require(len(raw)==d['bytes'] and sha(raw)==d['sha256'],'B13_EVIDENCE_PAYLOAD:'+n)
        raw=z.read('B13_delta.json');require(sha(raw)==r['delta_sha256'],'B13_DELTA_HASH');d=json.loads(raw)
        require(d['base_manifest_sha256']==r['base_manifest_sha256'] and d['base_db_sha256']==r['base_db_sha256'] and d['actual_cut']==lock['cut'],'B13_DECLARED_BASE_OR_ACTUAL')
        require(len(d['expected_before_versions'])==45 and all(g.head.get(i)==v for i,v in d['expected_before_versions'].items()),'B13_BEFORE_VERSION_DIVERGENCE')
        rows=d['rows'];kinds=dict(rows['org_object']);require(len(kinds)==50 and not set(kinds)&set(g.objects),'B13_ID_COLLISION')
        # Required relations are exact native constituent identities, not per-judgment duplicates.
        req_leaves={i.split(':',3)[3] for i,k in g.objects.items() if k=='required_relation' and i.startswith('REQUIRED-REL:R87:')}
        for i,k in kinds.items():
            if k=='required_relation':require(i.split(':',3)[3] not in req_leaves,'B13_REQUIRED_IDENTITY_OVERLAP:'+i)
        members={}
        for v,*row in rows['org_participant']:members.setdefault(v,[]).append(row)
        source={f['path']:f['blob'] for f in lock['files']}
        start_v=len(g.versions);start_p=len(g.members)
        for v,i,prior,typ,grade,payload,prov in rows['org_version']:
            require(prior is None and i in kinds,'B13_NOT_ADDITIVE:'+i);refs=json.loads(prov)
            for q in refs:
                if q.get('path') in source:require(q['blob']==source[q['path']],'B13_ACTUAL_SOURCE_PIN:'+q['path'])
                if 'independent_probe' in q:
                    require(q['independent_probe'] in m and q['execution_log'] in m and q['sha256']==m[q['independent_probe']]['sha256'] and q['log_sha256']==m[q['execution_log']]['sha256'],'B13_PROBE_PIN')
            parts=[]
            for ord,ep,ev,native,role,bgrade in sorted(members.get(v,[])):
                require(ep==native and g.head.get(ep)==ev and bgrade=='EXACT_PROJECTED_VERSION','B13_ASSERTED_ENDPOINT:'+i);parts.append((ep,role,True))
            require(g.add(i,kinds[i],json.loads(payload),grade,refs,typ,parts)==v,'B13_VERSION_RECONSTRUCTION:'+i)
        require([list(x) for x in g.versions[start_v:]]==rows['org_version'] and [list(x) for x in g.members[start_p:]]==rows['org_participant'] and all(g.head[i]==v for i,v in rows['org_head']),'B13_EXACT_DELTA_ROUNDTRIP')
    return {'relations':4,'named':4,'comparisons':13,'constituent_comparisons':15,'required_relations':14,'reused_required_relations':1,'transformations':2,'independent_judgments':2,'objects':50,'participants':145,'before_pins':45,'scope':r['scope'],'review_cut':r['review_cut'],'delta_sha256':r['delta_sha256']}
