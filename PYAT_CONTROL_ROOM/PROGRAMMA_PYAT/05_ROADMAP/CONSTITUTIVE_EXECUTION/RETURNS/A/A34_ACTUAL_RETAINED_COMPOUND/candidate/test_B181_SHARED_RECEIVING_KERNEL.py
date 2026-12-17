"""Controlled owner-boundary court for the exact B181 B178 postimage."""
from dataclasses import dataclass,replace
from types import ModuleType,SimpleNamespace
import importlib,sys,json,hashlib
import pytest


@pytest.fixture
def owner(monkeypatch):
    def module(name,**attrs):
        m=ModuleType(name);m.__dict__.update(attrs);monkeypatch.setitem(sys.modules,name,m);return m
    def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
    def digest(v):return hashlib.sha256(canonical(v).encode()).hexdigest()
    class Hold(ValueError):pass
    class BridgeHold(ValueError):pass
    @dataclass(frozen=True)
    class Alignment:
        plan:str
        results:tuple
        warrant:str
    @dataclass(frozen=True)
    class TemporalPlan:
        predecessor:object
        design:object
        candidates:tuple
        identity:str
    @dataclass(frozen=True)
    class CommonPlan(TemporalPlan):pass
    @dataclass(frozen=True)
    class TrajectoryPlan(TemporalPlan):pass
    calls=[]
    def check(kind,error):
        def verify(plan,fabric,*,admitted):
            calls.append(kind)
            if plan not in admitted or fabric!='baseline':raise error('controlled replay rejected')
            return plan
        return verify
    def probe(q,f,admitted):
        if q not in admitted:raise Hold('missing inquiry')
        return f
    module('UNIVERSAL_EVIDENCE_INTERFACE',canonical=canonical,digest=digest)
    module('B155_OBSERVATION_SCIENCE',ScienceHold=Hold,_text=lambda v:type(v) is str and bool(v.strip()))
    module('B162_STRUCTURAL_ABDUCTION',_probe=probe)
    module('B165_STRUCTURAL_EXPERIENCE',Alignment=Alignment,_GRADES={'SUPPORTED_ONLY':(True,False),'COUNTERSUPPORTED_ONLY':(False,True),'CONFLICTED':(True,True),'UNRESOLVED':(False,False)})
    module('B177_TEMPORAL_INTERVENTIONS',Result=TemporalPlan,verify=check('temporal',Hold))
    module('B180_COMMON_STRUCTURAL_INTERVENTIONS',Result=CommonPlan,verify=check('common',BridgeHold),BridgeHold=BridgeHold)
    module('B179_COMMON_STRUCTURAL_BRIDGE',BridgeHold=BridgeHold)
    module('B183_COMMON_TRAJECTORY_INTERVENTIONS',Result=TrajectoryPlan,verify=check('trajectory',BridgeHold))
    name='B178_TEMPORAL_EXPERIMENT_RECEIVING';monkeypatch.delitem(sys.modules,name,raising=False)
    m=importlib.import_module(name)
    def make(kind):
        cls={'temporal':TemporalPlan,'common':CommonPlan,'trajectory':TrajectoryPlan}[kind]
        pred=SimpleNamespace(**{('probe_labels' if kind=='temporal' else 'labels'):(('p','UNRESOLVED'),)})
        c=tuple(canonical(dict(name=n,baseline_compatible=1,paired_predictions=[[[['p',False]],[['p',v]],1,[]]])) for n,v in [('a',True),('b',False)])
        return cls(pred,SimpleNamespace(interventions=('action',)),c,kind)
    def frame(plan,enact,out,tag):
        f={'snapshot':tag,'concepts':(('en',enact),('out',out))};q='inquiry '+tag
        e=m.Enactment(0,'en','qualified');o=m.Outcome('p','out','qualified')
        r=m.Receipt(plan.identity,q,tag,digest(f),(e,),(o,),'aligned unit')
        return f,(q,e,o,r),r
    return m,make,frame,calls,Hold,Alignment


@pytest.mark.parametrize('kind',['common','temporal','trajectory'])
def test_dispatch_and_enactment(owner,kind):
    m,make,frame,calls,Hold,_=owner;p=make(kind);f,ad,r=frame(p,'SUPPORTED_ONLY','SUPPORTED_ONLY','1')
    a=m.receive(p,'baseline',r,f,baseline_admitted=(p,),admitted=ad)
    assert a.surviving==('a',) and kind.upper() in a.grade
    assert m.verify(a,p,'baseline',f,baseline_admitted=(p,),admitted=ad)==a
    assert calls==[kind,kind]
    for label in ('CONFLICTED','UNRESOLVED','COUNTERSUPPORTED_ONLY'):
        f,ad,r=frame(p,label,'SUPPORTED_ONLY',label)
        assert m.receive(p,'baseline',r,f,baseline_admitted=(p,),admitted=ad).surviving==('a','b')
    with pytest.raises(Hold):m.receive(p,'baseline',r,f,baseline_admitted=(),admitted=ad)
    with pytest.raises(Hold):m.receive(p,'baseline',r,f,baseline_admitted=(p,),admitted=ad[:-1])


def test_common_retained_conflict_and_owner_replay(owner):
    m,make,frame,calls,Hold,Alignment=owner;p=make('common');rs=[];fs=[]
    for i,(e,o) in enumerate((('SUPPORTED_ONLY','SUPPORTED_ONLY'),('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY'),('COUNTERSUPPORTED_ONLY','SUPPORTED_ONLY'))):
        f,ad,r=frame(p,e,o,str(i));fs.append((f,ad));rs.append(m.receive(p,'baseline',r,f,baseline_admitted=(p,),admitted=ad))
    rs=tuple(rs);fs=tuple(fs);a=tuple(Alignment(p.identity,tuple(r.identity for r in rs[:i]),'same unit') for i in (1,2,3))
    h=(m.consolidate(p,'baseline',rs[:1],fs[:1],a[0],baseline_admitted=(p,),admitted=a),)
    h=m.extend(h,p,'baseline',rs[:2],fs[:2],a[1],baseline_admitted=(p,),admitted=a)
    assert h[-1].readings[0][1]=='CONFLICTED' and h[-1].surviving==('a','b')
    h=m.extend(h,p,'baseline',rs,fs,a[2],baseline_admitted=(p,),admitted=a)
    assert h[-1].enacted[0][1]=='CONFLICTED' and h[-1].status=='ENACTMENT_NOT_EXCLUSIVELY_SUPPORTED'
    assert m.replay(h,p,'baseline',rs,fs,baseline_admitted=(p,),admitted=a)==h[-1]
    with pytest.raises(Hold):m.replay(h,p,'baseline',rs,fs,baseline_admitted=(),admitted=a)
    with pytest.raises(Hold):m._plan_kind(SimpleNamespace(**p.__dict__))
