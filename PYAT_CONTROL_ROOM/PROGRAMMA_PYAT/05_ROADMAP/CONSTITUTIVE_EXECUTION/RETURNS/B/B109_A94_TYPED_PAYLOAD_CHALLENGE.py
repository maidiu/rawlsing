"""Controlled differential check of A94's two parser outputs, not a pandas bug claim."""
import argparse,csv,hashlib,json,re
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import pandas as pd
CUT='54e4965c53292e8212855c716d4dc8fcdf51706f'
WHOLE='a9b739c448f100f460ccd57142fcab0525842210'
FRAGMENT='99ef71d7ccdf4e159fd8a97739c2d3f62c0f9ba9'
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def run(path,fragment=False):
    raw=path.read_bytes(); assert blob(raw)==(FRAGMENT if fragment else WHOLE)
    s=raw.decode();s=s if fragment else s[s.index('_CSV_LINK_KEYS ='):s.index('class NativePack')];assert blob(s.encode())==FRAGMENT
    g=dict(pd=pd,csv=csv,re=re);exec(s,g);read=g['_read_native_csv'];real=pd.read_csv
    with TemporaryDirectory() as d:
        p=Path(d)/'test.csv';p.write_text('gwid,tekid,payload,value\n9007199254740993,NA,first,1\n2,005,second,NA\n',encoding='utf-8')
        baseline=read(p);assert baseline.payload.tolist()==['first','second'];assert pd.isna(baseline.value.iloc[1])
        out={}
        for mode in ('both','lexical','typed'):
            calls=[]
            def shifted(*a,**k):
                f=real(*a,**k);phase='lexical' if k.get('na_filter') is False else 'typed';calls.append(phase)
                return f.iloc[::-1].reset_index(drop=True) if mode in (phase,'both') else f
            with patch.object(pd,'read_csv',shifted):
                try:result=read(p)
                except ValueError as e:out[mode]={'status':'REFUSED','error':str(e),'calls':calls}
                else:out[mode]={'status':'ACCEPTED','keys':result.gwid.tolist(),'payload':result.payload.tolist(),'calls':calls}
        assert out['both']['status']==out['lexical']['status']=='REFUSED'
        assert out['typed']['status']=='ACCEPTED' and out['typed']['keys']==baseline.gwid.tolist() and out['typed']['payload']==['second','first']
        return dict(cut=CUT,source=WHOLE,fragment=FRAGMENT,pandas=pd.__version__,grade='CONTROLLED_TYPED_PARSER_SEAM_NOT_REAL_PANDAS_DIVERGENCE',results=out)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',type=Path);p.add_argument('--fragment',action='store_true');a=p.parse_args();print(json.dumps(run(a.path,a.fragment),indent=2))
