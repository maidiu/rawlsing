from dataclasses import replace
from pathlib import Path
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe,canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralEvidenceBinding
from C196_RETAINED_ADDITIVE_CONTRAST import Measure,Partition,Contrast,compare


def setup():
    data=json.loads((Path(__file__).parent/'C196_WRIGHT_REPORTED_EXERCISE.json').read_text())
    src=Source('published study','1985; Verso 2023',data['source'],data['source_sha256'],'supplied document, reported only; no native seal')
    obs=[];partitions=[];ad=[]
    for i,row in enumerate(data['records']):
        entity=Entity('author-defined sample',row['case']);context={'denominator':'working labour force','classification':'Wright Ch6 exploitation-centred, nationally specific credential operationalization'}
        ms=[]
        for k in ('supervisors','nonexpert_supervisors'):
            o=observe(k,entity,row[k],src,data['locator'],context=context,at='chapter 6 reported sample',unit=data['unit'],mode='REPORTED');obs.append(o)
            b=StructuralEvidenceBinding(f'{i}:{k}',entity,k,o.at,o.context,o.unit,('REPORTED',));m=Measure(b,tuple(data['radius']),data['radius_warrant']);ad.extend((b,m));ms.append(m)
        p=Partition(row['case'],ms[0],(ms[1],),'other supervisors',data['partition_warrant']);partitions.append(p);ad.append(p)
    f=EvidenceFabric.empty().admit(Bundle('manual exact reported extraction',src,tuple(obs)))
    q=Contrast(f.snapshot_digest,*partitions,'conditional comparison, not causal or measurement-equivalence claim')
    return f,q,(*ad,f,q),obs


def test_reported_wright_point_contrast_and_rounding_bounds():
    f,q,a,_=setup();x=compare(f,q,admitted=a)
    assert x['left']['residual_point']==(37,10) and x['right']['residual_point']==(19,5)
    assert x['left']['residual_bounds']==((18,5),(19,5))
    assert x['right']['residual_bounds']==((37,10),(39,10))
    assert x['difference']=={'point':(-1,10),'bounds':((-3,10),(1,10))}
    assert x['equality']=='COMPATIBLE_WITH_DECLARED_BOUNDS' and x['common_residual']==((37,10),(19,5))
    assert all(o.mode=='REPORTED' for r in x['projection'].resolutions for _,o in r.retained_records)
    assert x['actual_history'] is x['probability'] is x['selected'] is None


def test_exact_point_vs_rounding_rival_restriction():
    f,q,a,_=setup();ps=[];add=[]
    for p in (q.left,q.right):
        t=replace(p.total,radius=(0,1));cs=tuple(replace(m,radius=(0,1)) for m in p.components)
        p=replace(p,total=t,components=cs);add.extend((t,*cs,p));ps.append(p)
    v=replace(q,left=ps[0],right=ps[1]);x=compare(f,v,admitted=(*a,*add,v))
    assert x['equality']=='INCOMPATIBLE_WITH_DECLARED_BOUNDS' and x['necessary_order']=='RIGHT_GREATER'


def test_missing_or_conflicting_source_never_becomes_zero():
    f,q,a,obs=setup();s=obs[0].source
    for status,value in (('DENIED',17.4),('ASSERTED',18),('MISSING',None)):
        o=observe(obs[0].predicate,obs[0].subject,value,s,'generated challenge',context=obs[0].context,at=obs[0].at,unit=obs[0].unit,mode='REPORTED',status=status)
        ff=(EvidenceFabric.empty().admit(Bundle('generated missing exercise',s,(o,*obs[1:]))) if status=='MISSING' else f.admit(Bundle('generated conflict exercise',s,(o,))))
        v=replace(q,snapshot=ff.snapshot_digest);x=compare(ff,v,admitted=(*a,ff,v))
        assert x['state']=='HELD_OR_INCOMPATIBLE_LOCAL_PARTITION' and x['difference'] is None


def test_independent_partition_and_unit_scope_required():
    f,q,a,_=setup()
    with pytest.raises(ValueError,match='unadmitted or invalid additive partition'):compare(f,q,admitted=tuple(x for x in a if x!=q.left))
    b=replace(q.left.components[0].binding,unit='counts');m=replace(q.left.components[0],binding=b);p=replace(q.left,components=(m,));v=replace(q,left=p)
    with pytest.raises(ValueError,match='same subject'):compare(f,v,admitted=(*a,b,m,p,v))
    with pytest.raises(ValueError,match='stale'):compare(f.revoke(f.active[0]),q,admitted=(*a,f.revoke(f.active[0])))
