"""Independent controlled source-seam challenge at exact A93 code.

Not a native retained runtime replay. With --candidate, verify the four
whole-file Git blobs and extract the exact exercised functions; --fragments
accepts only the separately verified exact slices of those files. No source
issuance or mutation of incumbent repository files occurs.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from dataclasses import dataclass,replace
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType,SimpleNamespace as NS
from unittest.mock import patch

CUT='983c283f3a2f37ff8a35ba208463c2b97f53366f'
SOURCES=(('c102.py','C102_COHORT_DISTRIBUTION.py','e8f4778b2f815ace6ecadb0f75586d2cdb385ff8','e54b1718be53f0eb4ef89921580d158a23f942b7'),
         ('rivals.py','mastra/rivals.py','aa5be59f1f8cf488310228c6ce5e5c115ca3cb48','a6989c5c8d35decef64e78ef7c2aae77e83dc4e1'),
         ('inquiry.py','mastra/inquiry.py','2b379ddb54418034f4a2287268eb7acd46320a5c','c024b686ed9b9f898bb7b612b368542b82a740c5'),
         ('native_csv.py','native_priority_readers.py','286013cdcf52f6e38692e3fee2bb549a56f612d9','cdfaa47d1a003be85c6f2768e67c8f388d21e9dd'))


def git_blob(raw): return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def source_fragments(root,fragment_mode):
    out={}
    for name,path,whole,part in SOURCES:
        raw=(root/(name if fragment_mode else path)).read_bytes()
        if git_blob(raw)!=(part if fragment_mode else whole): raise ValueError('source identity differs: '+path)
        s=raw.decode('utf-8')
        if not fragment_mode:
            if name=='c102.py': s=s[s.index('@dataclass(frozen=True)'):s.index('def _inquiry')]+s[s.index('def _same_inquiry'):]
            elif name=='rivals.py': s=s[s.index('def _receive('):]
            elif name=='inquiry.py': s=s[s.index('@dataclass(frozen=True)\nclass Panel'):s.index('@dataclass(frozen=True)\nclass Question')]+s[s.index('class Study:'):s.index('    def _comparison')]+s[s.index('    def propose('):s.index('    def _live(')]
            else: s=s[s.index('_CSV_LINK_KEYS ='):s.index('class NativePack')]
        if git_blob(s.encode())!=part: raise ValueError('source slice identity differs: '+path)
        out[name]=s
    return out


class Held(Exception): pass
class DiscoveryHold(Exception): pass


@dataclass(frozen=True)
class Offer:
    focus: tuple
    request: tuple
    warrant: str


@dataclass(frozen=True)
class Receipt:
    prior: object
    offer: object
    state: str
    snapshot: object
    panel_ref: object
    product_root: object
    fresh: int


@dataclass(frozen=True)
class Snapshot:
    basis: object
    axes: tuple
    bounds: tuple


def capture(study):
    # Controlled evidence-owner boundary: mirrors capture's material identity
    # dependence, deliberately excludes scores (actual Study.evidence does too).
    return Snapshot(study.basis_ref,('X','Y','P'),tuple((k,p.receipt.ref) for k,p in study.panels.items()))


def module(name,**values):
    m=ModuleType(name); m.__dict__.update(values); return m


def fixture(src,patched=False):
    scope=dict(dataclass=dataclass,F=F,combinations=combinations,product=product,Held=Held)
    good=NS(best=NS(predictors=(0,)),gain=F(1,4)); poison=NS(best=NS(predictors=()),gain=F(999))
    scope['forecast']=lambda *args,**kw:good
    exec(src['inquiry.py'],scope); Study,Panel=scope['Study'],scope['Panel']
    meanings={k:NS(meaning=k,ancestry=(k,),edition='test',contrast='same') for k in 'XYP'}
    owner=Study(object(),'basis',{k:k for k in 'XYP'},meanings,('X',))
    def read(axes): return dict(answer=NS(ref='new-answer'),components=tuple((k,k) for k in axes),selected_product_root='new-root')
    # Exact Study.learn/propose execute against controlled retained read and
    # question-construction seams; no native evidence or solver invoked.
    owner._read=read
    owner.project=lambda request:dict(answer=read(request)['answer'] if owner.acquired else None,route='NO_SINGLE_RETAINED_JOINT_TEST')
    owner._question=lambda pair,grounds,threshold:NS(axes=owner.positions+pair)
    for k in ('Y','P'): owner.panels[('X',k)]=Panel(('X',k),NS(ref='old-'+k),{k:good},(('X','X'),(k,k)),'old-root-'+k)
    c=dict(dataclass=dataclass)
    source=src['c102.py']
    if patched:
        old='and current.selected is None and current.probability is None)'
        new='and current.selected is None and current.probability is None\n            and expected.selected is None and expected.probability is None)'
        assert source.count(old)==1; source=source.replace(old,new)
    exec(source,c); q=NS(prepared=NS(intent=NS(snapshot=capture(owner))))
    request=c['Request'](q,'position','fixture warrant'); offer=Offer(('Y','P'),('X','Y','P'),'fixture warrant')
    law=c['LawSupport'](((1,),),((1,),),(('schedule',),)); current=c['Reading'](request,'material',('label',),(law,),((('Y','P'),),),None,1,'COMPLETE_BOUNDED_COHORT_DISTRIBUTION')
    c['read']=lambda *args,**kw:current
    rv={'Held':Held}; exec(src['rivals.py'],rv)
    mods={'mastra.inquiry':module('mastra.inquiry',Study=Study),'mastra.rivals':module('mastra.rivals',_receive=rv['_receive']),
          'C67_MATERIAL_DISCOVERY':module('C67_MATERIAL_DISCOVERY',DiscoveryHold=DiscoveryHold),
          'C80_COMMON_COHORT_CONTRAST':module('C80_COMMON_COHORT_CONTRAST',AcquisitionOffer=Offer,AcquisitionReceipt=Receipt),
          'C35_TARGET_FAMILY':module('C35_TARGET_FAMILY',capture=capture)}
    return owner,current,offer,c,mods,poison


def acquisition_cases(src):
    results={}
    for patched in (False,True):
        accepted=0; refused=0; calls=0
        for fields in (dict(selected='fabricated'),dict(probability=F(1,2)),dict(selected='fabricated',probability=F(1,2))):
            for jobs in (0,1):
                o,prior,offer,c,mods,_=fixture(src,patched); forged=replace(prior,**fields); issued=[]
                def issuer(axes): issued.append(axes); return object()
                with patch.dict(sys.modules,mods):
                    try: r=c['receive_offer'](o,prior.request,forged,offer,admitted=(prior.request,forged,offer),issuer=issuer,jobs=jobs)
                    except DiscoveryHold: refused+=1; assert patched and not issued and o.calls==0
                    else: accepted+=1; assert not patched and r.prior is forged and len(issued)==jobs
                calls+=len(issued)
        results['selection_patch' if patched else 'selection_original']=dict(accepted=accepted,refused=refused,issuer_calls=calls)
    # Valid and retained/no-job controls after the two-field predicate repair.
    for retained,jobs in ((False,0),(False,1),(True,0)):
        o,p,a,c,m,_=fixture(src,True)
        if retained:o.acquired.append(object())
        with patch.dict(sys.modules,m): r=c['receive_offer'](o,p.request,p,a,admitted=(p.request,p,a),issuer=lambda _:object(),jobs=jobs)
        assert r.state==('RETAINED_CONSEQUENCE_EVIDENCE' if retained or jobs else 'NO_ISSUER_OR_BUDGET') and r.fresh==jobs
    results['selection_patch_valid_controls']=3
    # New consequence: a shallow panel snapshot cannot detect in-place score
    # mutation, and the numerical cache is not a guarded field at all.
    o,p,a,c,m,poison=fixture(src); before=tuple(q.axes for q in o.propose())
    def mutator(_):
        o.panels[('X','Y')].scores.clear()
        o.numerical[('new-answer',1,32)]=poison
        return object()
    with patch.dict(sys.modules,m): r=c['receive_offer'](o,p.request,p,a,admitted=(p.request,p,a),issuer=mutator,jobs=1)
    assert r.state=='RETAINED_CONSEQUENCE_EVIDENCE' and o.panels[a.request].scores['Y'] is poison
    after=tuple(q.axes for q in o.propose()); assert before==(('X','Y','P'),) and after==()
    results['issuer_score_mutation']=dict(receipt=r.state,proposals_before=before,proposals_after=after,forged_gain=str(o.panels[a.request].scores['Y'].gain))
    # A post-dispatch custody refusal is not rollback. This is distinct from
    # legitimate external spend, which cannot be undone by Python rollback.
    o,p,a,c,m,_=fixture(src)
    def change_ref(_): o.refs['Y']='changed'; return object()
    with patch.dict(sys.modules,m):
        try:c['receive_offer'](o,p.request,p,a,admitted=(p.request,p,a),issuer=change_ref,jobs=1)
        except DiscoveryHold as e: assert 'custody' in str(e)
        else:raise AssertionError('expected custody refusal')
    assert o.refs['Y']=='changed' and a.request in o.panels and len(o.acquired)==1 and o.calls==1
    results['refused_dirty_local_state']=dict(ref=o.refs['Y'],fresh_panel=True,products=len(o.acquired),calls=o.calls)
    o,p,a,c,m,_=fixture(src)
    def fail(_):o.refs['Y']='changed';raise RuntimeError('controlled issuer exception')
    with patch.dict(sys.modules,m):
        try:c['receive_offer'](o,p.request,p,a,admitted=(p.request,p,a),issuer=fail,jobs=1)
        except RuntimeError:pass
        else:raise AssertionError('expected issuer failure')
    assert o.refs['Y']=='changed' and o.calls==0 and not o.acquired
    results['issuer_exception_dirty_state']=True
    return results


def csv_cases(src):
    import pandas as pd
    g=dict(csv=csv,re=re,pd=pd);exec(src['native_csv.py'],g);read=g['_read_native_csv']
    with TemporaryDirectory() as folder:
        path=Path(folder)/'generated.csv'
        path.write_text('gwid,gwgroupid,tekid,payload,value\n9007199254740993,NA,001,"line one\nline two",1\n,0002,-3,second,NA\n',encoding='utf-8')
        d=read(path); assert tuple(d.gwid)==(9007199254740993,None) and tuple(d.gwgroupid)==('NA','0002') and tuple(d.tekid)==('001',-3)
        assert d.payload.tolist()==['line one\nline two','second'] and pd.isna(d.value.iloc[1])
        real=pd.read_csv
        # Deliberate parser seam adversary, NOT a claim that real pandas does
        # reverse records. Both header and count/index checks remain satisfied.
        with patch.object(pd,'read_csv',lambda *a,**k:real(*a,**k).iloc[::-1].reset_index(drop=True)):
            swapped=read(path)
        assert tuple(swapped.gwid)==tuple(d.gwid) and swapped.payload.tolist()==d.payload.tolist()[::-1]
        rejected=0
        for data in ('gwid,payload\n1\n','gwid,payload\n1,x,y\n','gwid,payload\n1,x\x00y\n'):
            path.write_text(data,encoding='utf-8')
            try:read(path)
            except ValueError:rejected+=1
            else:raise AssertionError('invalid shape accepted')
        assert rejected==3
    return dict(pandas=pd.__version__,positive='large integer, literal NA, blanks, multiline, nonkey NA conserved',ragged_nul_refusals=rejected,shifted_parser_payload_accepted=True,grade='CONTROLLED_PARSER_DIVERGENCE_NOT_OBSERVED_PANDAS_BUG')


def run(root,fragment_mode):
    src=source_fragments(root,fragment_mode)
    return dict(cut=CUT,exact_fragments=True,mode='controlled source seams, no retained runtime',acquisition=acquisition_cases(src),csv=csv_cases(src))


if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--candidate',type=Path);g.add_argument('--fragments',type=Path);a=p.parse_args()
    print(json.dumps(run(a.candidate or a.fragments,a.fragments is not None),indent=2,default=str))
