"""Reproduce B04's actual endpoint/identity/query/content defects on disposable exact package."""
import argparse,copy,json,sqlite3,shutil,tempfile
from pathlib import Path
from neighbor_mine import require,sha,dump
from neighbor_mine_org import GROUP,query,conn,current,prepare_delta,apply_disposable_delta,receive_preview,opportunity
p=argparse.ArgumentParser();p.add_argument('bundle',type=Path);a=p.parse_args();root=a.bundle.resolve();D=sha((root/'MANIFEST.json').read_bytes())
def refuses(fn,word):
    try:fn()
    except ValueError as e:require(word in str(e),'WRONG_RED:'+str(e));print('B04_RED_REFUSED',word)
    else:raise ValueError('B04_RED_ACCEPTED:'+word)
with tempfile.TemporaryDirectory() as td:
    db=Path(td)/'test.sqlite';shutil.copyfile(root/'neighbor_mine.sqlite',db);orig=sha(db.read_bytes());c=conn(db,False);c.execute('BEGIN')
    group=current(c,GROUP);source=current(c,'CO-B:B-CO-R075');j1=current(c,'JUDGMENT:CO-B:B-D02-P022');j2=current(c,'JUDGMENT:CO-B:B-D04-P023')
    def proposal(i,kind,payload,parts,old=None,typ=None):
        return {'base_manifest_sha256':D,'identity':'PROPOSAL:B04:'+i,'kind':kind,'expected_version':old,'relation_type':typ,'grade':'PROVISIONAL_ORGANIZATION_PROPOSAL','basis_versions':[j1['version'],j2['version'],source['version']],'ancestor_versions':[group['version']]+([old] if old else []),'existing_receiving_record':source['id'],'payload':payload,'participants':[{'id':x,'expected_version':current(c,x)['version'],'role':role} for x,role in parts]}
    def apply(d):return apply_disposable_delta(c,d,expected_base_manifest_sha256=D)
    def add(p):d=prepare_delta(c,p);require(apply(d)=='APPENDED','B04_APPEND');return d
    gp={'label':'TEST ONLY current receipt','definition':'Actual receipt vs later formation, B04 fixture','membership_types':['candidate_group_membership'],'trigger':['effective reconstruction']}
    G='PROPOSAL:B04:GROUP';H='PROPOSAL:B04:MEMBER_GROUP'
    d=receive_preview(root,proposal('GROUP','group',gp,[]),D);require(apply(d)=='APPENDED','B04_PREVIEW_APPLY');add(proposal('MEMBER_GROUP','group',dict(gp,label='TEST ONLY candidate receipt'),[]))
    old=current(c,H)['version'];grpver=current(c,G)['version']
    for key,reason in [('J1','Earlier actual subsequent-operation threshold'),('J2','Later correction: no later operation necessary')]:add(proposal(key,'membership',{'reason':reason},[(G,'group'),(H,'member')],typ='candidate_group_membership'))
    first=opportunity(c,G,None,10,0);require(first['member_count_at_scope']==1 and first['membership_judgment_count_at_scope']==2,'B04_DISTINCT_COUNT');require(len(first['members'])==2,'B04_JUDGMENT_CONSERVATION')
    add(proposal('MEMBER_GROUP','group',dict(gp,label='TEST ONLY different member definition'),[],old=old));new=current(c,H)['version'];second=opportunity(c,G,None,10,0)
    require(first['opportunity_id']!=second['opportunity_id'],'B04_STALE_RESOLUTION_ID')
    for m in second['members']:
        b=m['member_binding'];require(m['member']['version']==old and b['asserted_endpoint']['version']==old and b['current_endpoint']['version']==new and b['asserted_endpoint']['payload']['label']!=b['current_endpoint']['payload']['label'] and m['disposition']=='REVIEW_REQUIRED_NO_AUTOMATIC_REBIND','B04_MEANING_CONSERVATION')
    # Also revise the group endpoint, including its selected membership vocabulary.
    add(proposal('GROUP','group',dict(gp,membership_types=['a_different_membership_type']),[],old=grpver));third=opportunity(c,G,None,10,0)
    require(len(third['members'])==2 and third['opportunity_id']!=second['opportunity_id'] and all(m['group_binding']['asserted_endpoint']['version']==grpver and m['type_scope']=={'asserted_group_selected':True,'current_group_selected':False} for m in third['members']),'B04_GROUP_VERSION_CONSERVATION')
    print('B04_VERSIONED_BINDINGS_PASS',old,new,first['opportunity_id'],second['opportunity_id'],third['opportunity_id'])
    refuses(lambda:prepare_delta(c,proposal('MEMBER_GROUP','relation',{'label':'TEST ONLY changed kind'},[],old=new,typ='candidate_relation')),'RECEIVE_KIND_IDENTITY_CONFLICT')
    differentiated=proposal('DIFFERENT_KIND','relation',{'label':'TEST ONLY differentiated relation'},[],typ='candidate_relation');differentiated['ancestor_versions'].append(new);add(differentiated);require(current(c,H)['kind']=='group','B04_DIFFERENTIATION_ANCESTRY')
    refuses(lambda:receive_preview(root,proposal('BAD_GROUP','group',{'label':'TEST ONLY incomplete group'},[]),D),'RECEIVE_GROUP_QUERY_CONTRACT')
    tamper=receive_preview(root,proposal('TAMPER','group',gp,[]),D);tamper['version_row'][5]=dump(dict(gp,label='TEST ONLY altered after preview'));refuses(lambda:apply(tamper),'RECEIVE_DELTA_CONTENT_HASH')
    valid=receive_preview(root,proposal('VALID','group',gp,[]),D);refuses(lambda:apply_disposable_delta(c,valid,expected_base_manifest_sha256='0'*64),'RECEIVE_BASE_MISMATCH');require(apply(valid)=='APPENDED' and apply(valid)=='ALREADY_APPLIED','B04_VALID_RESTORE')
    # Historical exact pins must still be expressible, not silently rebound or refused because newer state exists.
    hist=proposal('J3','membership',{'reason':'TEST ONLY explicit historical pin'},[(G,'group'),(H,'member')],typ='candidate_group_membership')
    hist['participants'][0].update(expected_version=grpver,binding_mode='HISTORICAL_EXACT_PIN');hist['participants'][1].update(expected_version=old,binding_mode='HISTORICAL_EXACT_PIN');add(hist);fourth=opportunity(c,G,None,10,0);require(fourth['member_count_at_scope']==1 and fourth['membership_judgment_count_at_scope']==3,'B04_HISTORICAL_EXACT_PIN')
    c.rollback();c.close();require(sha(db.read_bytes())==orig,'B04_ROLLBACK')
print('B04_AUTHOR_REPAIR_COURT_PASS_NOT_INDEPENDENT_ACCEPTANCE')
