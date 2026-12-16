"""Exact B135 helper with controlled incumbent boundary doubles, not Study."""
import sys,types,json,copy
class Held(Exception):pass
class Study:
    def __init__(self):self.cut='a';self.basis='basis';self.pins={'p'};self.reads=0

def read_cut(s):
    s.reads+=1
    return dict(cut=s.cut,basis=s.basis,pins=s.pins)
def validate(h):
    for i,r in enumerate(h):
        if r['parent']!=(None if i==0 else h[i-1]['id']) or r.get('corrupt'):raise Held('changed inquiry')
    return h[-1]['id']
def reopen(s,r,c):
    if r['basis']!=c['basis'] or not set(r['pins'])<=c['pins']:raise Held('historical grounds changed')
    if r.get('change_cut'):s.cut='other'
    return r['active'],r['signals']
for n,attrs in [('mastra',{}),('mastra.families',{'Held':Held}),
                ('B125_SEMANTIC_ORIGINATION',{'read_cut':read_cut,'encode':lambda x:json.dumps(x,sort_keys=True)}),
                ('B126_SEMANTIC_CONTINUATION',{'_validate_history':validate,'_reopen':reopen})]:
    m=types.ModuleType(n);m.__dict__.update(attrs);sys.modules[n]=m
from B135_FROZEN_RESEARCH import reopen as read
base=dict(id='record',parent=None,basis='basis',pins=['p'],active=[{'name':'one'},{'name':'two'}],signals=[{'id':'signal','scope':['x']}])
s=Study();h=[copy.deepcopy(base)];o,p=read(s,h,expected_cut='a')
assert o['record_id']=='record' and p['rivals']==base['active'] and s.reads==2
h[0]['active'][0]['name']='mutation';h[0]['signals'][0]['scope'].append('y')
assert p['rivals']==base['active'] and o['signals']==base['signals']
s=Study();s.cut='new';s.pins.add('new');o,p=read(s,[base],expected_cut='new')
assert o['cut']=='new' and o['record_id']=='record'
checks=3
for mutate,expected in [
    (lambda s,h: h.clear(),'bounded'),
    (lambda s,h: h.append(dict(base,parent='wrong')),'changed inquiry'),
    (lambda s,h: h[0].update(corrupt=True),'changed inquiry'),
    (lambda s,h: setattr(s,'cut','b'),'changed scientific'),
    (lambda s,h: setattr(s,'basis','foreign'),'historical grounds'),
    (lambda s,h: s.pins.clear(),'historical grounds'),
    (lambda s,h: h[0].update(active=[]),'plural'),
    (lambda s,h: h[0].update(active=[{}]),'plural'),
    (lambda s,h: h[0].update(signals=[]),'plural'),
    (lambda s,h: h[0].update(signals=[{}]*33),'plural'),
    (lambda s,h: h[0].update(change_cut=True),'during reopening')]:
    s=Study();h=[copy.deepcopy(base)];mutate(s,h)
    try:read(s,h,expected_cut='a')
    except Held as e:assert expected in str(e),(expected,e)
    else:raise AssertionError(expected)
    checks+=1
print(f'{checks} controlled reopening checks PASS')
