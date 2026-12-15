"""Independent successor court: actual native service projection vs B witness."""
import json
from native_boundary import arm,receipts,check
from proposal import project_work_care_analyst_receipts
from um_sorok_organism.semantics import _semantic_private_settlement_projection
from um_sorok_organism.types import copy

def markers(x,path=()):
    if isinstance(x,dict):
        if x.get('audit_only_details_withheld') is True:yield path,x
        for k,v in x.items():yield from markers(v,path+(k,))
    elif isinstance(x,list):
        for i,v in enumerate(x):yield from markers(v,path+(i,))

def run():
    rows=[]
    for balance in (100.,.375,0.):
        captured=[]
        def hook(p):
            red=list(markers(p));full=list(receipts(p))
            if red or full:
                check(not full,'owner full receipt disclosure')
                captured.append({'task':'development' if 'actor_forms' in p else 'actor_attempt','markers':[{'path':list(path),'value':v} for path,v in red]})
            return p
        out=arm(balance,hook)
        check(out['native_qualified_after_later'],'native standing')
        check(all(not q['receipt_paths'] for q in out['later_packets'].values()),out)
        check(len(captured)==2,captured)
        check([len(q['markers']) for q in captured]==[1,2],captured)
        check(all(set(m['value'])=={'id','audit_only_details_withheld'} for q in captured for m in q['markers']),captured)
        rows.append({'life':out,'owner_markers':captured})
    # Controlled enclosure contrast, separate from actual life packets.
    receipt={'id':'r','source_ref':'s','not_actor_accessible_account_or_current_work_permission':True,'settlements':[{'settlement_kind':x,'material_claim_digest':x} for x in ('PAID','UNPAID','PAID')]}
    p={'objective_settlements':receipt,'other_evidence':{'copied_receipt':receipt},'actually_received':{'kind':'own_paid_wage','paid_amount':.25}}
    old=copy(p);owner=_semantic_private_settlement_projection(p);b=project_work_care_analyst_receipts(p)
    check(p==old,'mutated native packet')
    check(len(list(receipts(owner)))==1,'expected alternate-enclosure boundary')
    check(len(list(receipts(b)))==0,'typed independent alternative')
    check(owner['actually_received']==b['actually_received']==p['actually_received'],'genuine pay changed')
    return {'native':rows,'controlled_alternate_enclosure':{'owner_full':len(list(receipts(owner))),'B_full':len(list(receipts(b))),'owner_marker_paths':[list(path) for path,v in markers(owner)]}}

if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
