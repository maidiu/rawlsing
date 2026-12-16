"""Exact B134 helper, controlled incumbent contracts; not actual Study."""
import sys, types
from contextlib import contextmanager
from copy import deepcopy

class Held(Exception): pass
class Study:
    def __init__(self, mode):
        self.calls=0; self.mode=mode; self.panels={}; self.basis='A'; self.meanings={'Y':'y'}

def read_cut(s):
    return dict(basis=s.basis,meanings=dict(s.meanings),pins=list(s.panels))

@contextmanager
def transaction(s):
    initial=deepcopy(vars(s))
    try: yield
    except Exception:
        calls=s.calls
        vars(s).clear();vars(s).update(initial);s.calls=calls
        raise

def receive(s,q,issuer):
    if s.mode=='pre_hold': raise Held('pre')
    if s.mode=='retained': s.panels[q]='retained'; return True,0
    if issuer is None: return False,0
    product=issuer(q);s.calls+=1
    if s.mode=='reject': raise Held('returned refused')
    if s.mode=='failed': raise RuntimeError('returned failed')
    if s.mode=='bad_accounting': s.calls+=1
    if s.mode=='wrong_fresh': return True,0
    s.panels[q]=product
    if s.mode=='bad_basis': s.basis='B'
    return True,1

for n,items in [('mastra',{}),('mastra.families',{'Held':Held}),
                ('mastra.custody',{'local_transaction':transaction}),
                ('mastra.rivals',{'_receive':receive}),
                ('B125_SEMANTIC_ORIGINATION',{'read_cut':read_cut})]:
    m=types.ModuleType(n);m.__dict__.update(items);sys.modules[n]=m
from B134_SEMANTIC_ACQUISITION import acquire_one
q=('Y','P')
checks=0
for mode,issuer,jobs,expected in [
    ('retained',None,0,('RECEIVED',0,None,0)),
    ('retained',lambda q:1,2,('RECEIVED',2,None,0)),
    ('empty',None,0,('NO_RETAINED_OR_ISSUER',0,'NO_ELIGIBLE_ACQUISITION',0)),
    ('empty',lambda q:1,1,('RECEIVED',0,None,1)),
    ('reject',lambda q:1,2,('HELD',1,'ACQUISITION_HELD',1)),
    ('failed',lambda q:1,1,('FAILED',0,'ACQUISITION_FAILED',1)),
    ('pre_hold',lambda q:1,2,('HELD',2,'ACQUISITION_HELD',0)),
    ('bad_basis',lambda q:1,1,('HELD',0,'ACQUISITION_HELD',1)),
    ('wrong_fresh',lambda q:1,1,('HELD',0,'ACQUISITION_HELD',1)),
    ('bad_accounting',lambda q:1,1,('ACCOUNTING_HELD',None,'ACQUISITION_ACCOUNTING_HELD',2)),
]:
    s=Study(mode);a,left,stop=acquire_one(s,q,issuer,jobs,read_cut(s),parent='p')
    assert (a['state'],left,stop,s.calls)==expected,(mode,a,left,stop,s.calls)
    assert a['parent']=='p' and a['scope']==list(q)
    assert (q in s.panels)==(a['state']=='RECEIVED') and s.basis=='A'
    checks+=1
for exc in (TimeoutError,Held,RuntimeError):
    def raises(q): raise exc('external unknown')
    s=Study('empty');a,left,stop=acquire_one(s,q,raises,2,read_cut(s),parent='p')
    assert (a['state'],left,stop,s.calls,a['reserved_unsettled'])==('UNSETTLED_EXTERNAL_EFFECT',1,'ACQUISITION_UNSETTLED',0,1)
    assert not s.panels;checks+=1
print(f'{checks} controlled acquisition cases PASS')
