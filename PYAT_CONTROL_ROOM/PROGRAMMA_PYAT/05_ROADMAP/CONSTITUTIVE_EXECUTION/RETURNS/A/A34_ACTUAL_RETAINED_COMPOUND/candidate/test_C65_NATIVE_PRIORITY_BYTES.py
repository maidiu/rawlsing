"""Generated native file formats; no original source or structural authority."""
import csv
import hashlib
from pathlib import Path
import sys
from types import SimpleNamespace
import pandas as pd
import pytest
from native_priority_readers import NativePack, FILES, JOIN_STATUS, WBL_QUESTIONS, FINDEX_MARGINS


def write_pack(root, frames):
    rows=[]
    for source,frame in frames.items():
        rel=FILES.get(source, '02_ILOSTAT/indicator/'+source[4:]+'.rds')
        path=root/rel;path.parent.mkdir(parents=True,exist_ok=True)
        if path.suffix=='.csv': frame.to_csv(path,index=False)
        elif path.suffix=='.dta': frame.to_stata(path,write_index=False,version=118)
        elif path.suffix=='.xlsx': frame.to_excel(path,index=False,startrow=3,engine='openpyxl')
        else: path.write_bytes(frame)
        raw=path.read_bytes();rows.append(dict(relative_path=rel,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
    with (root/'PACK_MANIFEST.tsv').open('w',newline='',encoding='utf-8') as out:
        w=csv.DictWriter(out,fieldnames=('relative_path','sha256','bytes'),delimiter='\t');w.writeheader();w.writerows(rows)
    return rows


def test_exact_manifest_bytes_are_parsed_despite_path_replacement(tmp_path,monkeypatch):
    path=tmp_path/FILES['EPR']; rows=write_pack(tmp_path,{'EPR':pd.DataFrame({'gwid':[1],'gwgroupid':[10],'from':[2000],'to':[2005],'status':['before']})})
    original=pd.read_csv; calls=[]
    def substitute(operand,*args,**kw):
        calls.append((Path(operand), Path(operand).read_bytes()))
        path.write_text('gwid,gwgroupid,from,to,status\n1,10,2000,2005,substituted\n')
        return original(operand,*args,**kw)
    monkeypatch.setattr(pd,'read_csv',substitute)
    pack=NativePack(tmp_path);first=pack.select('EPR',{'gwid':1},year=2002)
    assert first['rows'][0]['values']['status']=='before'
    assert first['sha256']==rows[0]['sha256'] and len(calls)==2
    assert all(p != path and not p.exists() for p, _ in calls)
    assert hashlib.sha256(calls[0][1]).hexdigest()==rows[0]['sha256']
    derivative=list(csv.reader(calls[1][1].decode().splitlines()))
    assert derivative[0][-1]=='__pyat_checked_row__'
    assert derivative[1]==['1','10','2000','2005','before','0']
    count=len(calls)
    # Existing verified snapshot is reusable at the earlier pinned release.
    assert pack.select('EPR',{'gwid':1},year=2002)==first and len(calls)==count
    # A new snapshot cannot claim the changed bytes under the old manifest.
    with pytest.raises(ValueError,match='source file differs from manifest'):
        NativePack(tmp_path).select('EPR',{'gwid':1},year=2002)


def test_retained_frame_and_native_integer_identity_are_not_mutable_or_rounded(tmp_path):
    ident=2**53+1
    write_pack(tmp_path,{'EPR':pd.DataFrame({'gwid':[1],'gwgroupid':[ident],'from':[2000],'to':[2005],'size':[0.25]})})
    pack=NativePack(tmp_path);keys={'gwid':1}
    first=pack.select('EPR',keys,year=2002)
    assert type(first['rows'][0]['values']['gwgroupid']) is int
    assert first['rows'][0]['values']['gwgroupid']==ident
    d,_,_=pack.load('EPR');d.loc[0,'size']=0.9
    keys['gwid']=9;first['rows'][0]['values']['size']=0.7
    assert first['keys']=={'gwid':1}
    again=pack.select('EPR',{'gwid':1},year=2002)
    assert again['rows'][0]['values']['size']==0.25
    # Cache snapshots do not confer writable access to retained data.
    cached=pack.cache['EPR'][0];cached.loc[0,'size']=0.8
    assert pack.select('EPR',{'gwid':1},year=2002)==again


def test_mutating_returned_frame_cannot_rewrite_pinned_evidence(tmp_path):
    write_pack(tmp_path,{'EPR':pd.DataFrame({'gwid':[1],'size':[0.25]})})
    pack=NativePack(tmp_path);d,_,_=pack.load('EPR');d.loc[0,'size']=0.9
    assert pack.select('EPR',{'gwid':1})['rows'][0]['values']['size']==0.25


def test_generated_actual_csv_stata_excel_context_preserves_independent_scopes(tmp_path):
    epr=pd.DataFrame({'gwid':[1,1],'gwgroupid':[10,10],'from':[2000,2006],'to':[2005,2010],'status':['a','b'],'size':[0.25,0.5]})
    ed=pd.DataFrame({'gwid':[1],'gwgroupid':[10],'label':['undated']})
    tek=pd.DataFrame({'gwid':[1,2],'gwgroupid':[10,20],'tekid':[5,5]})
    wbl=pd.DataFrame({'economycode':['ZZZ'],'year':[2007],'reportyr':[2008],**{k:[1] for k in WBL_QUESTIONS}})
    join=pd.DataFrame({'Country Code':['ZZZ'],'Year of survey':[2009],'Survey Data Source':['generated'],'Survey Type':['synthetic'],
        'Subsample':['all'],**{k:[0.25] for k in JOIN_STATUS},'Share of work contract':[0.5],'Share of health insurance':[0.5],
        'Share of social security':[0.5],'Average weekly working hours':[30],'Total flags in survey':[0]})
    fin=pd.DataFrame({'codewb':['ZZZ'],'year':[2010],'group':['all'],'group2':['all'],**{k:[0.25] for k in FINDEX_MARGINS}})
    write_pack(tmp_path,{'EPR':epr,'ED':ed,'TEK':tek,'WBL':wbl,'JOIN':join,'FINDEX':fin})
    pack=NativePack(tmp_path)
    args=dict(gwid=1,epr_year=2007,economy='ZZZ',wbl_year=2007,join_year=2009,subsample='all',fin_year=2010,fin_group='all',fin_group2='all')
    result=pack.context(**args)
    assert result['alignment']=='CALLER_SELECTED_KEYS_NOT_QUALIFIED_CROSSWALK'
    assert result['grade']=='PROVISIONAL_RETROSPECTIVE_CONTEXT_NOT_WORLD_FACT'
    assert result['epr']['rows'][0]['values']['status']=='b'
    assert result['formations'][0]['ed_undated']['epr_reference_year'] is None
    assert len(result['formations'][0]['tek_sets_not_contacts'][0]['rows'])==2
    assert result['join']['rows'][0]['employment_partition']['status']=='COMPLETE'
    assert result['findex']['rows'][0]['values']['year']==2010
    assert pack.context(**args)==result
    assert pack.context(**dict(args,fin_group='not-published'))['findex']['status']=='NO_MATCH'


def test_duplicate_manifest_and_projection_are_not_silently_collapsed(tmp_path):
    rows=write_pack(tmp_path,{'EPR':pd.DataFrame({'gwid':[1],'gwgroupid':[10]})})
    pack=NativePack(tmp_path)
    with pytest.raises(ValueError,match='duplicate native projection'):
        pack.select('EPR',{'gwid':1},fields=('gwid','gwid'))
    with (tmp_path/'PACK_MANIFEST.tsv').open('a') as f:
        r=rows[0];f.write(f"{r['relative_path']}\t{r['sha256']}\t{r['bytes']}\n")
    with pytest.raises(ValueError,match='duplicate native manifest path'):
        NativePack(tmp_path)


def test_rds_verified_temporary_operand_and_cleanup_controlled_decoder(tmp_path,monkeypatch):
    # Only the RDS decoder is controlled; no installed pyreadr here.
    raw=b'generated exact RDS bytes';write_pack(tmp_path,{'ILO:fixture':raw})
    original=tmp_path/'02_ILOSTAT/indicator/fixture.rds';seen=[]
    def read_r(path):
        p=Path(path);seen.append(p);original.write_bytes(b'substituted')
        assert p!=original and p.read_bytes()==raw and (p.stat().st_mode&0o777)==0o600
        return {'only':pd.DataFrame({'year':[2000],'value':[5]})}
    monkeypatch.setitem(sys.modules,'pyreadr',SimpleNamespace(read_r=read_r))
    pack=NativePack(tmp_path);result=pack.select('ILO:fixture',{'year':2000})
    assert result['rows'][0]['values']['value']==5
    assert len(seen)==1 and not seen[0].exists()
