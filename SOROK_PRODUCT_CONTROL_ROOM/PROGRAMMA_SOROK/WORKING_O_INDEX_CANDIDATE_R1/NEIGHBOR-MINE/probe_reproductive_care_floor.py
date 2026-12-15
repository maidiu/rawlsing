"""Documentary observation only: exact pinned sourcefree local execution, no organism modifications.
Fictional 300-day aggregate envelope with same 8h wage + 4h care claims.
"""
import json,tempfile,sys,hashlib
from pathlib import Path
b=Path(__file__).resolve().parent
from neighbor_mine import blob,require
lock=json.loads((b/'actual_source_lock.json').read_text());require(lock['cut']=='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac','R87_CUT')
for x in lock['files']:
    if x['role']=='IMPLEMENTATION_PYTHON':
        raw=(b/'actual_source'/x['path']).read_bytes();require(blob(raw)==x['blob'] and len(raw)==x['bytes'],'R87_PIN:'+x['path'])
sys.path.insert(0,str(b/'actual_source/SEAM/ORACLE/UM_SOROK_ORGANISM_R3'))
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider

def arm(db,order):
    def cb(task,p):
        if task=='actor_attempt':return {'task':task,'action':'WAIT'}
        if task=='development':return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise AssertionError(task)
    rt=ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
    try:
        m=adult('mother','Mother','workshop');m['body']['rest']=.4
        m['projects']=[{'id':'wage','object':'subsistence','means':['WORK'],'status':'active','priority':.5},{'id':'care','object':'care','means':['CARE'],'addressed_party_ref':'nadia','status':'active','priority':.5}]
        n=newborn('nadia','Nadia','workshop');n['body']['comfort']=.2
        w=blank_world();rt.ledger.initialize(w,[m,n]);ps={}
        for tag,k,h in [('w','QUALIFIED_WAGE_LABOR',8),('c','QUALIFIED_REPRODUCTIVE_CARE',4)]:
            src=rt.register_historical_routine_source({'kind':k,'actor':'mother','location':'workshop','start_clock':0,'end_clock':300,'max_hours_per_active_day':h,'description':'Fictional aggregate '+tag})
            ps[tag]={'kind':k,'actor':'mother','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.}
            if tag=='c':ps[tag]['recipient']='nadia'
        period=rt.background(300,[ps[k] for k in order])['period'];w=rt.ledger.world()[1];a=rt.snapshot('mother');child=rt.snapshot('nadia')
        row=w['wage_labor_periods'][0];care=w.get('reproductive_labor_periods',[])
        return {'order':order,'rest':a['body']['rest'],'age_days':a['age_days'],'hours':period['actor_time_claims'],'paid':row['actual_paid_model'],'arrears':row['wage_arrears'],'wage_rest_before':row['worker_rest_before_modeled_work'],'wage_rest_after':row['worker_rest_after_modeled_work'],'wage_rest_cost':row['worker_rest_expenditure_model'],'care_rows':care,'child_comfort':child['body']['comfort'],'child_memories':child['memories'],'verified_chain':rt.verify()['valid']}
    finally:rt.close()
with tempfile.TemporaryDirectory() as tmp:
    a,b1,c=[arm(Path(tmp)/(s+'.sqlite'),s) for s in ['w','wc','cw']]
    assert all(x['verified_chain'] for x in (a,b1,c))
    assert a['rest']==.007 and b1['rest']==.02 and c['rest']==0.,(a,b1,c)
    assert b1['hours']==c['hours'] and a['paid']==b1['paid']==c['paid'] and a['arrears']==b1['arrears']==c['arrears']
    assert b1['care_rows'][0]['giver_rest_expenditure_model']==.12 and b1['rest']>a['rest']
    receipt={'status':'OBSERVED_LOCAL_SOURCEFREE_ADVERSE__UNMODIFIED_R87','cut':lock['cut'],'tree':lock['tree'],'source_lock_sha256':hashlib.sha256((b/'actual_source_lock.json').read_bytes()).hexdigest(),'arms':[a,b1,c],'finding':'Same authored care+work claims with order reversed produce distinct rest; adding care after work increases rest .007 -> .02 while care receipt reports .12 expenditure. Not scientific calibration or whole organism failure; exact modeled arithmetic and receipt discrepancy. No repair attempted.','scope':'Actual public background commits and ledger verification. No live LLM, native science, whole runtime parity or competence. No actual organism edits.'}
    print(json.dumps(receipt,indent=2))
