"""Controlled qualified rows; no native history or formation execution."""
import importlib.util,hashlib,json,sys
from pathlib import Path

def need(v,msg):
    if not v:raise ValueError(msg)
def load(path,sha):
    b=Path(path).read_bytes();need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha,'SOURCE')
    s=importlib.util.spec_from_file_location('reader_'+sha,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def row(c,meaning=None,extra=False):
    config=[{'form_ref':'f1','origin_digest':'o1','situated_role':'DIRECT'},{'form_ref':'f2','origin_digest':'o2','situated_role':'DIRECT'}]
    if meaning is not None:config[0]['meaning_digest']=meaning
    sources=[{'family':'COACTIVATION','receipt_ref':'r'+str(c),'receipt_digest':'d'+str(c),'configuration':config}]
    if extra:sources.append({'family':'PRESSURE','receipt_ref':'p'+str(c),'receipt_digest':'pd'+str(c),'configuration':[{'orientation_ref':'x'}]})
    return {'actor':'a','event_ref':'e'+str(c),'experience_ref':'x'+str(c),'episode_ref':'ep'+str(c),'episode_digest':'ed'+str(c),'clock':c,'location':'home','operation':'REST','perceived_company':[],'sources':sources}

def run(m,prior_meaning,current_meaning,extra=False):
    prior=[row(c,prior_meaning) for c in (1,5,9)]
    q=m.recurrent_context(prior+[row(10,current_meaning,extra)],'a','e10',10)
    need(len(q)==1,'ONE_HYPOTHESIS')
    return [q[0]['current_matches'],q[0].get('current_comparison_status'),q[0]['sampled_prior_support_count']]

def main():
    c=load(sys.argv[1],'a004e3a387b081e9fe98362f17b116f76dc95044');m=load(sys.argv[2],'9a9512f403fb46e3069193257dc2aac5f226ea0d')
    cases={'legacy_equal':(None,None,False),'new_equal':('m1','m1',False),'meaning_changed':('m1','m2',False),'coverage_only':(None,'m1',False),'family_coverage_only':(None,None,True)}
    out={k:{'C':run(c,*v),'M1':run(m,*v)} for k,v in cases.items()}
    for k,v in [('legacy_equal',True),('new_equal',True),('meaning_changed',False),('coverage_only',False)]:
        need(out[k]['C'][0] is v and out[k]['M1'][0] is v,k)
    need(out['family_coverage_only']['C'][0] is None and out['family_coverage_only']['M1'][0] is False,'FAMILY_COVERAGE_REGRESSION')
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
