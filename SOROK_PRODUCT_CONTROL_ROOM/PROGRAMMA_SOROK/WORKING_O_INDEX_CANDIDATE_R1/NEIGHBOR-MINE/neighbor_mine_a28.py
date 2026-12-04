"""Exact A28 documentary intake.
Native graph only: reuse existing material/communication witnesses, separate adjacent boundary from proof.
"""
import json
from neighbor_mine import require,sha,blob,GIT_ROOT
from neighbor_mine_cic_delta import reconstruct_literal
CUT='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac'
A28='4a0b8fdaef2036a0326a8f75bff9524c72a872f6'
N='SEAM/NEIGHBORMULCH/neighbor_runtime.py';O='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/'
P='R87:A28_RIGHTS_ENDINGS:';RR='ACTUAL-REL:'+P
REF={'cut':A28,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-A28-20261203.json','blob':'a831e898e70a9aaa3c5fcb245533961f54fe0262','qualification':'Existing A28 scope; no new G4 grade or accreditation'}

def extend_cic(bundle,c,g):
 d=json.loads((bundle/'cic_delta_a28.json').read_text());require(d['observed_cut']==A28,'A28_CUT');rounds={r:(b,n) for r,b,n in d['rounds']};adv=[];fields=0
 for part in d['partitions']:
  oid,old,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json';raw=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0];current,_,seen=reconstruct_literal(raw,part,d)
  for x in current['criteria']:
   if not any(i==x['id'] for i,k in seen):continue
   i='CIC:'+x['id'];before=g.head[i];prev=json.loads(next(v[5] for v in g.versions if v[0]==before));require(all(k in x and x[k]==val for k,val in prev.items()),'A28_CIC_NOT_ADDITIVE:'+i)
   if prev==x:continue
   refs=[{'cut':A28,'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':old,'qualification':'Exact additive reconstruction; all previous source fields and native grades conserved'}]
   for suffix,k,val in rows:
    if oid+suffix!=x["id"] or k in prev:continue
    r=val.get('round','CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-A23-20261202');rb,rn=rounds[r];refs.append({'cut':A28,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+r+'.json','blob':rb,'bytes':rn,'field':k,'qualification':'Exact original native field and round locator; no independent acceptance by intake.'});fields+=int(k not in prev)
   after=g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs);adv.append([i,before,after])
 return {'partitions':len(d['partitions']),'new_fields':fields,'advanced_heads':adv,'cut':A28,'manifest':d['observed_manifest'],'scope':d['scope']}

