"""SORACLE R19 — work, subsistence and employer power co-develop.

A sourcefree enterprise has an objectively situated controller and actual
wage capacity. A publicly inspected employment relation must be accepted by
the worker before a governed WORK can earn wages; an employer delegate can
fund a temporary exclusion, but cannot forge that worker's acceptance.
Actual wages can be transferred into a finite independently funded relief
pool. None of these states is an actor's entire psyche or a theory of class.
"""
from .types import GRADE,stable_id,copy,digest
from math import isfinite

ACCEPT="ACCEPT_WORK_TERMS"
SUSPEND="SUSPEND_WAGE_WORK"
RESIGN="WITHDRAW_FROM_WAGE_WORK"
CONTRIBUTE="CONTRIBUTE_WAGE_RELIEF"
DRAW="DRAW_WAGE_RELIEF"
SERVICE_COST=1.0
RELIEF_UNIT=.25
SUSPENSION_TICKS=4
ARREARS_POLICY="SOURCEFREE_PROPORTIONAL_ARREARS_FROM_ACTUAL_SALE_R1"
CONTRIBUTION_POLICY="SOURCEFREE_EXACT_TRAINED_ACTIVITY_WAGE_R1"


def _money(value,what):
    from .world import _cash_amount
    return _cash_amount(value,"R19_INVALID_"+what)


def _transfer(world,payer,receiver,amount,kind,source,intention):
    from .world import _exact_material_delta
    frm=_money(world.get("accounts",{}).get(payer,0),"PAYER_ACCOUNT")
    to=_money(world.get("accounts",{}).get(receiver,0),"RECEIVER_ACCOUNT")
    if frm<amount:
        return None
    after_p=_exact_material_delta(frm,-amount,"R19_TRANSFER_PAYER")
    after_r=_exact_material_delta(to,amount,"R19_TRANSFER_RECEIVER")
    world["accounts"][payer]=after_p
    world["accounts"][receiver]=after_r
    ref=stable_id("sourcefree_labor_account_transfer",{
        "payer":payer,"receiver":receiver,"clock":world["clock"]+1,
        "amount":amount,"kind":kind})
    world.setdefault("material_claims",[]).append({
        "clock":world["clock"]+1,"kind":kind,
        "payer":payer,"recipient":receiver,
        "amount":amount,"source_ref":source,
        "actor_selection_source":intention,
        "no_unobserved_motive_or_other_consent":True})
    return ref


# H14: a source-qualified institution may provide fewer recurring paid hours
# than the worker's own historical work course would otherwise claim. This is
# a world-side condition, NOT a worker's duty, intention, consent or knowledge.
AGGREGATE_CAPACITY_POLICY="SOURCEFREE_DATED_RECURRING_WORK_CAPACITY_R1"


def _capacity_windows(windows, workers, *, registered_at):
    if type(windows) is not list or not 1<=len(windows)<=128:
        raise ValueError("WORK_CAPACITY_INVALID_WINDOWS")
    seen=set();by_worker={}
    for row in windows:
        if (type(row) is not dict or set(row)!={"worker","source_ref","effective_from",
                "effective_until","max_hours_per_active_day"}):
            raise ValueError("WORK_CAPACITY_INVALID_WINDOW")
        worker=row["worker"];source=row["source_ref"];start=row["effective_from"]
        end=row["effective_until"];hours=row["max_hours_per_active_day"]
        if (type(worker) is not str or worker not in workers or
                type(source) is not str or not source.strip() or source in seen or
                type(start) is not int or type(end) is not int or
                start<registered_at or end<=start or end-start>3650 or
                type(hours) not in (int,float) or not isfinite(hours) or not 0<=hours<=16):
            raise ValueError("WORK_CAPACITY_UNQUALIFIED_WINDOW")
        seen.add(source);by_worker.setdefault(worker,[]).append(row)
    for rows in by_worker.values():
        rows.sort(key=lambda x:x["effective_from"])
        if any(a["effective_until"]>b["effective_from"] for a,b in zip(rows,rows[1:])):
            raise ValueError("WORK_CAPACITY_OVERLAPPING_WINDOWS")
    return sorted(copy(windows),key=lambda x:(x["worker"],x["effective_from"]))


def _make_work_capacity(spec,regime_ref,site,controller,workers,clock):
    if "aggregate_work_capacity_windows" not in spec:return None
    rows=_capacity_windows(spec["aggregate_work_capacity_windows"],workers,registered_at=clock)
    basis={"policy":AGGREGATE_CAPACITY_POLICY,"regime_ref":regime_ref,
           "location":site,"controller":controller,"institution_source_ref":spec["source_ref"],
           "registered_at_clock":clock,"windows":rows}
    return {"id":stable_id("aggregate_work_capacity",basis),"basis_sha256":digest(basis),"basis":basis}


def _qualified_work_capacity(world,site):
    regime=_regime(world,site)
    prior=next((x["aggregate_work_capacity"] for x in reversed(world.get("wage_labor_periods",[]))
                if x.get("site")==site and x.get("aggregate_work_capacity")),None)
    if not regime:
        if prior:raise ValueError("WORK_CAPACITY_MISSING_HISTORICAL_POLICY")
        return None
    record=regime.get("aggregate_work_capacity")
    ref=regime.get("aggregate_work_capacity_ref")
    if record is None and ref is None:
        # Do not silently discard an already operative independently sourced
        # restriction after it has produced a wage history.
        if prior:
            raise ValueError("WORK_CAPACITY_MISSING_HISTORICAL_POLICY")
        return None
    if type(record) is not dict or set(record)!={"id","basis_sha256","basis"}:
        raise ValueError("WORK_CAPACITY_POLICY_MISMATCH")
    from .world import _effective_material_controller
    controller,error=_effective_material_controller(world,site,world["sites"][site])
    if error or controller!=regime["controller"]:
        raise ValueError("WORK_CAPACITY_CONTROLLER_MISMATCH")
    b=record["basis"]
    if (type(b) is not dict or set(b)!={"policy","regime_ref","location","controller",
            "institution_source_ref","registered_at_clock","windows"} or
            b.get("policy")!=AGGREGATE_CAPACITY_POLICY or b.get("regime_ref")!=regime["id"] or
            b.get("location")!=site or b.get("controller")!=regime["controller"] or
            b.get("institution_source_ref")!=regime["source_ref"] or
            type(b.get("registered_at_clock")) is not int or not 0<=b["registered_at_clock"]<=world["clock"]):
        raise ValueError("WORK_CAPACITY_POLICY_MISMATCH")
    rows=_capacity_windows(b["windows"],regime["eligible_workers"],registered_at=b["registered_at_clock"])
    if (rows!=b["windows"] or record["id"]!=ref or ref!=stable_id("aggregate_work_capacity",b)
            or record["basis_sha256"]!=digest(b)
            or (prior is not None and (prior.get("policy_ref")!=ref or
                        prior.get("policy_sha256")!=record["basis_sha256"]))):
        raise ValueError("WORK_CAPACITY_POLICY_MISMATCH")
    return record


def recurring_work_capacity(world,worker,site,clock=None):
    """Objective aggregate availability only. A micro WORK attempt is not
    a day of recurring labor; even a zero recurring ceiling is not itself
    a ban on a particular situated act under the ordinary work contract.
    """
    policy=_qualified_work_capacity(world,site)
    if not policy:return None
    at=world["clock"] if clock is None else clock
    for row in policy["basis"]["windows"]:
        if row["worker"]==worker and row["effective_from"]<=at<row["effective_until"]:
            return {"policy_ref":policy["id"],"policy_sha256":policy["basis_sha256"],
                    "window_ref":stable_id("aggregate_work_capacity_window",{"policy":policy["id"],"window":row}),
                    **copy(row),"not_a_worker_duty_or_personal_knowledge":True}
    return None


def recurring_work_capacity_boundaries(world,worker,site,start,end):
    policy=_qualified_work_capacity(world,site)
    if not policy:return []
    return sorted({t for row in policy["basis"]["windows"] if row["worker"]==worker
                   for t in (row["effective_from"],row["effective_until"]) if start<t<=end})


def register_work_regime(world,actors,spec):
    """Sourcefree institution is a precondition, not contracted employment."""
    if type(spec) is not dict or spec.get("grade")!=(
            "EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO"):
        raise ValueError("R19_WORK_REGIME_UNQUALIFIED")
    repayment=spec.get("arrears_repayment_policy")
    if repayment is not None and repayment!=ARREARS_POLICY:
        raise ValueError("R19_UNQUALIFIED_ARREARS_REPAYMENT_POLICY")
    site=spec.get("site")
    if type(site) is not str or site not in world.get("sites",{}):
        raise ValueError("R19_WORK_UNKNOWN_SITE")
    from .world import _effective_material_controller
    controller,error=_effective_material_controller(
        world,site,world["sites"][site])
    if error or not controller or controller!=spec.get("controller"):
        raise ValueError("R19_WORK_UNQUALIFIED_EXISTING_CONTROLLER")
    workers=spec.get("eligible_workers")
    delegates=spec.get("delegates")
    if (type(workers) is not list or not workers or
            type(delegates) is not list or not delegates or
            len(workers)!=len(set(workers)) or
            len(delegates)!=len(set(delegates)) or
            any(type(a) is not str or a not in actors
                for a in workers+delegates)):
        raise ValueError("R19_WORK_INVALID_ACTOR_ROSTERS")
    if type(spec.get("source_ref")) is not str or not spec["source_ref"]:
        raise ValueError("R19_WORK_NO_SOURCE_REF")
    if site in world.get("work_regimes",{}):
        raise ValueError("R19_WORK_REGIME_DUPLICATE")
    # A distinct governed wage contract cannot inherit an authored schedule
    # of changing uncontracted payment terms as if the worker accepted it.
    # Future governed succession requires an explicit separate contract path.
    from .institutional_lifecycle import charters
    if 'opening_wage' in charters(world).get(site,{}):
        raise ValueError("R19_WORK_REGIME_CHANGING_WAGE_REQUIRES_CONTRACT_SUCCESSION")
    # Sourcefree world controller must itself be an existing payer/producer
    # institution, not a selected actor's invented self-representation.
    _money(world["accounts"].get(controller,0),"ENTERPRISE_ACCOUNT")
    wage=_money(world["institutions"][controller].get("wage",0),
                "CONTRACTED_WAGE")
    if wage<=0:
        raise ValueError("R19_WORK_UNPAID_CONTRACT_CANNOT_PASS_AS_WAGE")
    contribution=spec.get("remunerated_operation")
    if contribution is not None:
        # Opt-in only; paid expressive contribution does not turn all
        # singing into work, or all work into cultural participation.
        from .material_provisioning import material_conversion_contract
        if (contribution!="SING" or spec.get("contribution_policy")!=CONTRIBUTION_POLICY
                or "aggregate_work_capacity_windows" in spec
                or material_conversion_contract(world,site) is not None):
            raise ValueError("R19_UNQUALIFIED_REMUNERATED_CONTRIBUTION")
    elif "contribution_policy" in spec:raise ValueError("R19_MISSING_REMUNERATED_OPERATION")
    ref=stable_id("fictional_work_regime",{
        "site":site,"controller":controller,"source":spec["source_ref"],
        **({"remunerated_operation":contribution,"contribution_policy":CONTRIBUTION_POLICY} if contribution else {})})
    capacity=_make_work_capacity(spec,ref,site,controller,workers,world["clock"])
    notice=stable_id("posted_wage_terms",{"regime":ref})
    enforcement=stable_id("labor_enforcement_service",{"regime":ref})
    relief=stable_id("independent_worker_relief_pool",{"regime":ref})
    for key in (enforcement,relief):
        if key in world.get("accounts",{}) or key in world.get("institutions",{}):
            raise ValueError("R19_ACCOUNT_IDENTITY_COLLISION")
    world.setdefault("institutions",{})[enforcement]={
        "kind":"DECLARED_LABOR_DISCIPLINE_SERVICE",
        "regime_ref":ref,
        "human_enforcement_labor_not_automatically_generated":True,
        "grade":GRADE}
    world["accounts"][enforcement]=0.0
    world["accounts"][relief]=0.0
    world.setdefault("work_regimes",{})[site]={
        "id":ref,"site":site,"controller":controller,
        "eligible_workers":sorted(workers),
        "authorized_delegates":sorted(delegates),
        "terms_notice_ref":notice,
        "wage":wage,
        "source_ref":spec["source_ref"],
        **({"remunerated_operation":contribution,"contribution_policy":CONTRIBUTION_POLICY} if contribution else {}),
        "contracts":{},
        "suspensions":[],
        **({"aggregate_work_capacity_ref":capacity["id"],
            "aggregate_work_capacity":capacity} if capacity else {}),
        "enforcement_service_ref":enforcement,
        "relief_pool_ref":relief,
        "relief_policy":"EXPLICIT_SOURCEFREE_TEMPORARY_SUSPENSION_SUPPORT",
        **({"arrears_repayment_policy":repayment} if repayment is not None else {}),
        "employer_ownership_not_the_delegates_personality":True,
        "not_yet_any_worker_consented":True,
        "grade":GRADE}
    world.setdefault("public_notices",[]).append({
        "id":notice,"public":True,"location":site,
        "effective_from":world["clock"],"effective_until":None,
        "public_terms":["wage_work","contract_terms","employer_controls_output"]+
                       (["remunerated_contribution:"+contribution.lower()] if contribution else []),
        "public_text":("This institution offers payment per independently selected, qualified singing contribution. "
                       "Other singing is unpaid practice. Specific worker acceptance is required. Workers may be suspended." if contribution else
                       "This worksite offers wage work under a specified controller. Actual employment requires a separate worker acceptance. Workers may be suspended."),
        "origin_rule_ref":ref,
        "posted_terms_not_signed_consent":True,"grade":GRADE})
    # A public sign offers an inquiry, not the worker's private balance.
    # No new action or administrative actor is manufactured.
    if repayment is not None:
        desk=stable_id("posted_private_wage_inquiry",{"regime":ref})
        world["work_regimes"][site]["wage_inquiry_notice_ref"]=desk
        world["public_notices"].append({
            "id":desk,"public":True,"location":site,
            "effective_from":world["clock"],"effective_until":None,
            "public_terms":["wage_inquiry","private_statement_available"],
            "public_text":"Workers may inspect their own outstanding and repaid wages here.",
            "origin_rule_ref":ref,"grade":GRADE})
    return {"regime_ref":ref,"terms_notice_ref":notice,
            **({"aggregate_work_capacity_ref":capacity["id"]} if capacity else {}),
            **({"wage_inquiry_notice_ref":desk} if repayment is not None else {}),
            "enforcement_service_ref":enforcement,
            "relief_pool_ref":relief}


def _regime(world,site):
    regime=world.get("work_regimes",{}).get(site)
    if regime is None:return None
    if (type(regime) is not dict or regime.get("site")!=site
            or regime.get("controller") not in world.get("institutions",{})):
        raise ValueError("R19_INCONSISTENT_WORK_RELATION")
    return regime


def _was_inspected(actor,ref,clock):
    return any(x.get("public_notice_ref")==ref
               and type(x.get("inspected_at_clock")) is int
               and x["inspected_at_clock"]<=clock
               for x in actor.get("notice_exposures",[]))


def work_permission(world,who,site,*,operation="WORK"):
    regime=_regime(world,site)
    if regime is None:return "NO_ADDITIONAL_CONTRACT_REGIME"
    if regime.get("remunerated_operation","WORK")!=operation:return "WORK_OPERATION_NOT_CONTRACTED"
    contract=regime["contracts"].get(who)
    if (who not in regime["eligible_workers"] or
            not contract or contract.get("status")!="ACTIVE"):
        return "NO_ACCEPTED_WAGE_CONTRACT"
    now=world["clock"]
    if any(x.get("worker")==who and
           type(x.get("start_clock")) is int and
           type(x.get("through_clock")) is int and
           x["start_clock"]<=now<=x["through_clock"]
           for x in regime["suspensions"]):
        return "EMPLOYER_SANCTION_PREVENTS_PAID_WORK"
    return "QUALIFIED_WORK_CONTRACT_ACTIVE"


# H264: fresh actual obstruction producer, not recovered POD83 bytes.
WORK_OBSTRUCTION_REASONS=frozenset(('NO_ACCEPTED_WAGE_CONTRACT',
    'EMPLOYER_SANCTION_PREVENTS_PAID_WORK','WORK_OPERATION_NOT_CONTRACTED'))

def work_obstruction_opening(world,who,site,reason):
    """Called only in the native, bodily-eligible WORK permission denial branch.
    Aggregate recurring capacity is not a micro-act ban. Snapshot the narrow
    historical permission basis before clock advance or later acceptance.
    """
    regime=_regime(world,site)
    if (regime is None or reason not in WORK_OBSTRUCTION_REASONS or
            work_permission(world,who,site)!=reason or world['positions'].get(who)!=site):
        raise ValueError('WORK_OBSTRUCTION_NOT_ACTUAL_PERMISSION_DENIAL')
    now=world['clock']
    return {'actor':who,'site':site,'opening_clock':now,'regime_ref':regime['id'],
            'controller':regime['controller'],'terms_notice_ref':regime['terms_notice_ref'],
            'remunerated_operation':regime.get('remunerated_operation','WORK'),
            'eligible_worker':who in regime['eligible_workers'],
            'contract_at_opening':copy(regime['contracts'].get(who)),
            'active_suspensions':[copy(s) for s in regime['suspensions']
                if s.get('worker')==who and type(s.get('start_clock')) is int
                and type(s.get('through_clock')) is int and s['start_clock']<=now<=s['through_clock']],
            'reason_analyst_only':reason}


def _work_obstruction_reason(opening):
    # Use the same permission precedence as actual WORK, without substituting
    # later contract state. Source identity and occurrence checked separately.
    if opening['remunerated_operation']!='WORK':return 'WORK_OPERATION_NOT_CONTRACTED'
    contract=opening['contract_at_opening']
    if not opening['eligible_worker'] or not contract or contract.get('status')!='ACTIVE':
        return 'NO_ACCEPTED_WAGE_CONTRACT'
    if opening['active_suspensions']:return 'EMPLOYER_SANCTION_PREVENTS_PAID_WORK'
    return None


def _work_obstruction_occurrence(world,actor,site,clock,sign_ref):
    events=[e for e in world.get('public_history',[]) if e.get('clock')==clock
            and e.get('actor')==actor and e.get('action')=='WORK']
    cues=[c for c in world.get('cues',[]) if c.get('id')==sign_ref]
    if len(events)!=1 or len(cues)!=1:return None
    e,c=events[0],cues[0]
    if (e.get('status')!='BLOCKED' or e.get('outcome')!='ATTEMPT_NOT_COMPLETED'
            or e.get('primary_occurrence_cue_ref')!=sign_ref or e.get('material_claim_ref') is not None
            or c.get('clock')!=clock or c.get('location')!=site or c.get('source_actor')!=actor
            or c.get('kind')!='performed_work' or c.get('description')!='ATTEMPT_NOT_COMPLETED'
            or c.get('modality')!='visual' or c.get('private_to') is not None):return None
    return e,c


def _qualified_work_obstruction_opening(world,regime,o):
    """Historical issuer and actual authorization ancestry, not current contract.
    
    A mutable contract dictionary by itself is not evidence of an actual
    acceptance. A suspension row by itself is not evidence of an independently
    financed act. Missing earlier native source withholds this new grade; it
    need not undo the lawful present refusal in legacy/direct fixtures.
    """
    actor=o['actor'];site=o['site'];at=o['opening_clock'];ref=regime['id']
    public=world.get('public_history',[])
    accepts=[e for e in public if e.get('actor')==actor and e.get('action')==ACCEPT
        and e.get('status')=='PERFORMED' and type(e.get('clock')) is int and e['clock']<=at
        and e.get('institutional_policy_ref')==stable_id('accepted_wage_contract',{
            'actor':actor,'site':site,'clock':e['clock'],'source':ref})]
    contract=o['contract_at_opening']
    if contract is None:
        if accepts:return False
    else:
        accepted=contract['accepted_at_clock']
        if (type(accepted) is not int or contract['id']!=stable_id('accepted_wage_contract',{
                'actor':actor,'site':site,'clock':accepted,'source':ref})
                or len([e for e in accepts if e['clock']==accepted])!=1
                or max(e['clock'] for e in accepts)!=accepted):return False
        withdrawals=[e for e in public if e.get('actor')==actor and e.get('action')==RESIGN
            and e.get('status')=='PERFORMED' and accepted<e.get('clock',-1)<=at]
        # An actual withdrawal is site-qualified via the primary occurrence.
        withdrawals=[e for e in withdrawals if len([c for c in world.get('cues',[])
            if c.get('id')==e.get('primary_occurrence_cue_ref') and c.get('location')==site
            and c.get('source_actor')==actor and c.get('clock')==e['clock']])==1]
        if contract['status']=='ACTIVE':
            if withdrawals:return False
        elif contract['status']=='WORKER_WITHDREW':
            if len(withdrawals)!=1 or withdrawals[0]['clock']!=contract.get('end_clock'):return False
        else:return False
    active=[s for s in regime['suspensions'] if s.get('worker')==actor
        and type(s.get('start_clock')) is int and type(s.get('through_clock')) is int
        and s['start_clock']<=at<=s['through_clock']]
    if o['active_suspensions']!=active:return False
    for s in active:
        clock=s['clock'];delegate=s['delegate'];provider=regime['enforcement_service_ref']
        if (s['id']!=stable_id('work_suspension',{'worker':actor,'regime':ref,'clock':clock})
                or s['start_clock']!=clock or s['through_clock']!=clock+SUSPENSION_TICKS-1
                or delegate==actor or delegate not in regime['authorized_delegates']
                or s['controller']!=regime['controller']):return False
        events=[e for e in public if e.get('clock')==clock and e.get('actor')==delegate
            and e.get('action')==SUSPEND and e.get('target')==actor
            and e.get('status')=='PERFORMED' and e.get('institutional_policy_ref')==s['id']]
        if len(events)!=1:return False
        claims=[q for q in world.get('material_claims',[]) if q.get('clock')==clock
            and q.get('kind')=='FINANCED_EMPLOYER_LABOR_SANCTION' and q.get('source_ref')==ref
            and q.get('payer')==regime['controller'] and q.get('recipient')==provider
            and q.get('amount')==SERVICE_COST and q.get('actor_selection_source')==s['actor_selection_source']]
        if len(claims)!=1 or s['service_payment_ref']!=stable_id('sourcefree_labor_account_transfer',{
            'payer':regime['controller'],'receiver':provider,'clock':clock,'amount':SERVICE_COST,
            'kind':'FINANCED_EMPLOYER_LABOR_SANCTION'}):return False
    return True


def retain_work_obstruction(world,opening,summary,sign):
    """Persist only the actual native denial; never add cause to public signs."""
    actor=opening['actor'];site=opening['site'];clock=world['clock']
    if (clock!=opening['opening_clock']+1 or summary.get('actor')!=actor
            or summary.get('clock')!=clock or summary.get('action')!='WORK'
            or summary.get('status')!='BLOCKED' or summary.get('outcome')!=opening['reason_analyst_only']):
        raise ValueError('WORK_OBSTRUCTION_SETTLEMENT_DIVERGENCE')
    occurrence=_work_obstruction_occurrence(world,actor,site,clock,sign['id'])
    if occurrence is None:raise ValueError('WORK_OBSTRUCTION_NO_ACTUAL_PRIMARY_SIGN')
    e,c=occurrence
    basis={'opening':copy(opening),'actor':actor,'site':site,'clock':clock,
           'sign_ref':sign['id'],'public_event_digest':digest(e),'primary_sign_digest':digest(c),
           'not_actor_knowledge_or_motive_or_future_income':True,'grade':GRADE}
    row={'id':stable_id('actual_work_obstruction',basis),**basis}
    regime=_regime(world,site)
    try:
        qualified=_qualified_work_obstruction_opening(world,regime,opening)
    except (KeyError,TypeError,ValueError,AttributeError):
        qualified=False
    if not qualified:return None
    rows=regime.setdefault('work_obstructions',[])
    if any(q.get('actor')==actor and q.get('clock')==clock for q in rows):
        raise ValueError('WORK_OBSTRUCTION_DUPLICATE')
    rows.append(row)
    if qualified_work_obstruction(world,actor,site,clock,sign['id'])!=row:
        raise ValueError('WORK_OBSTRUCTION_SOURCE_DIVERGENCE')
    return row


def qualified_work_obstruction(world,actor,site,clock,sign_ref):
    """Analyst-only standing reader for POD83's existing consumer ABI.
    Does not determine actual personal perception, prior paid work, purpose,
    or reconstitution. Those remain the actor-local consumer's responsibility.
    An internally rehashed arbitrary world dictionary is not authenticated
    history: the committed world ledger remains the authority boundary.
    """
    try:
        if type(clock) is not int or not 1<=clock<=world['clock']:return None
        regime=_regime(world,site)
        if regime is None:return None
        rows=[q for q in regime.get('work_obstructions',[]) if q.get('actor')==actor and q.get('clock')==clock]
        if len(rows)!=1:return None
        row=rows[0];o=row['opening']
        if (row['site']!=site or row['sign_ref']!=sign_ref
                or row['id']!=stable_id('actual_work_obstruction',{k:v for k,v in row.items() if k!='id'})
                or o['actor']!=actor or o['site']!=site or o['opening_clock']!=clock-1
                or o['regime_ref']!=regime['id'] or o['controller']!=regime['controller']
                or o['terms_notice_ref']!=regime['terms_notice_ref']
                or o['remunerated_operation']!=regime.get('remunerated_operation','WORK')
                or o['eligible_worker']!=(actor in regime['eligible_workers'])
                or o['reason_analyst_only'] not in WORK_OBSTRUCTION_REASONS
                or _work_obstruction_reason(o)!=o['reason_analyst_only']
                or row['grade']!=GRADE or row['not_actor_knowledge_or_motive_or_future_income'] is not True):return None
        notices=[n for n in world.get('public_notices',[]) if n.get('id')==o['terms_notice_ref']
                 and n.get('origin_rule_ref')==regime['id'] and n.get('location')==site
                 and n.get('effective_from',clock)<=clock-1]
        if len(notices)!=1:return None
        for s in o['active_suspensions']:
            if (s.get('worker')!=actor or not s['start_clock']<=clock-1<=s['through_clock']
                    or s not in regime['suspensions']):return None
        contract=o['contract_at_opening']
        if contract is not None and (contract.get('worker')!=actor or contract.get('site')!=site
                or contract.get('controller')!=regime['controller']
                or contract.get('source_notice_ref')!=o['terms_notice_ref']
                or contract.get('accepted_at_clock',clock)>clock-1):return None
        if not _qualified_work_obstruction_opening(world,regime,o):return None
        occurrence=_work_obstruction_occurrence(world,actor,site,clock,sign_ref)
        if occurrence is None:return None
        e,c=occurrence
        if digest(e)!=row['public_event_digest'] or digest(c)!=row['primary_sign_digest']:return None
        if any(q.get('worker')==actor and q.get('site')==site and q.get('clock')==clock-1
               for q in world.get('material_claims',[])):return None
        return copy(row)
    except (KeyError,TypeError,ValueError,AttributeError):return None


def accept_work_terms(world,actors,who,site,intention):
    regime=_regime(world,site)
    if (regime is None or who not in regime["eligible_workers"]
            or world["positions"].get(who)!=site or
            not _was_inspected(actors[who],
                               regime["terms_notice_ref"],world["clock"])):
        return {"status":"BLOCKED","outcome":"WAGE_TERMS_NOT_PERSONALLY_AVAILABLE"}
    old=regime["contracts"].get(who)
    if old and old.get("status")=="ACTIVE":
        return {"status":"BLOCKED","outcome":"WAGE_CONTRACT_ALREADY_ACTIVE"}
    ref=stable_id("accepted_wage_contract",{
        "actor":who,"site":site,"clock":world["clock"]+1,
        "source":regime["id"]})
    regime["contracts"][who]={
        "id":ref,"worker":who,"site":site,
        "controller":regime["controller"],"wage_at_acceptance":regime["wage"],
        "accepted_at_clock":world["clock"]+1,
        "source_notice_ref":regime["terms_notice_ref"],
        **({"remunerated_operation":regime["remunerated_operation"]} if regime.get("remunerated_operation") else {}),
        "actor_selection_source":intention,
        "status":"ACTIVE","not_consent_to_all_future_employer_conduct":True,
        "grade":GRADE}
    return {"status":"PERFORMED",
            "outcome":"WORKER_ACCEPTED_SPECIFIC_WORK_TERMS",
            "contract_ref":ref}


def suspend_worker(world,actors,delegate,worker,site,intention):
    regime=_regime(world,site)
    if (regime is None or delegate not in regime["authorized_delegates"]
            or worker not in regime["contracts"] or
            regime["contracts"][worker].get("status")!="ACTIVE"
            or world["positions"].get(delegate)!=site
            or delegate==worker):
        return {"status":"BLOCKED","outcome":"NO_AUTHORIZED_SITUATED_LABOR_SANCTION"}
    provider=regime["enforcement_service_ref"]
    funded=_transfer(world,regime["controller"],provider,SERVICE_COST,
                     "FINANCED_EMPLOYER_LABOR_SANCTION",
                     regime["id"],intention)
    if funded is None:
        return {"status":"BLOCKED","outcome":"EMPLOYER_CANNOT_FINANCE_SANCTION"}
    ref=stable_id("work_suspension",{
        "worker":worker,"regime":regime["id"],
        "clock":world["clock"]+1})
    receipt={"id":ref,"worker":worker,"delegate":delegate,
             "controller":regime["controller"],
             "clock":world["clock"]+1,
             "start_clock":world["clock"]+1,
             "through_clock":world["clock"]+SUSPENSION_TICKS,
             "service_payment_ref":funded,
             "actor_selection_source":intention,
             "worker_assent_not_assumed":True,
             "no_moral_justification_inferred":True,
             "grade":GRADE}
    regime["suspensions"].append(receipt)
    world.setdefault("public_notices",[]).append({
        "id":stable_id("work_suspension_notice",{"suspension":ref}),
        "public":True,"location":site,
        "effective_from":world["clock"]+1,
        "effective_until":receipt["through_clock"],
        "public_terms":["employment_suspension","income_access"],
        "public_text":"The employer has temporarily restricted access "+
                      "to paid work for a specified employee.",
        "origin_rule_ref":ref,"subject_identity_not_publicly_revealed":True,
        "grade":GRADE})
    return {"status":"PERFORMED",
            "outcome":"EMPLOYER_FINANCED_WAGE_WORK_SUSPENSION",
            "suspension_ref":ref}


def withdraw_labor(world,actors,who,site,intention):
    regime=_regime(world,site)
    if (regime is None or who not in regime["contracts"] or
            regime["contracts"][who].get("status")!="ACTIVE"
            or world["positions"].get(who)!=site):
        return {"status":"BLOCKED","outcome":"NO_SITUATED_ACTIVE_WORK_TO_WITHDRAW"}
    regime["contracts"][who]["status"]="WORKER_WITHDREW"
    regime["contracts"][who]["end_clock"]=world["clock"]+1
    regime["contracts"][who]["withdrawal_selection_source"]=intention
    return {"status":"PERFORMED","outcome":"WORKER_WITHDREW_FUTURE_LABOR"}


def retain_wage_arrears(world, debt, regime):
    """Keep the original debt immutable; disbursements have their own ancestry.

    Only prospective regime-bound claims participate in the explicitly declared
    repayment policy. Older unbound arrears remain owed, not silently erased.
    """
    if regime and regime.get("arrears_repayment_policy")==ARREARS_POLICY:
        debt={**debt,"work_regime_ref":regime["id"]}
        debt["id"]=stable_id("wage_arrears_liability",debt)
    world.setdefault("wage_arrears",[]).append(debt)


def _qualified_debts(world,regime,clock):
    from decimal import Decimal
    out={}
    for debt in world.get("wage_arrears",[]):
        if debt.get("work_regime_ref")!=regime["id"]:continue
        who=debt.get("worker");ref=debt.get("id")
        if (type(ref) is not str or ref in out or ref!=stable_id(
                "wage_arrears_liability",{k:v for k,v in debt.items() if k!="id"})
                or who not in regime["contracts"] or who==regime["controller"]
                or debt.get("controller")!=regime["controller"]
                or debt.get("site")!=regime["site"]):
            raise ValueError("R19_UNQUALIFIED_ARREARS_LIABILITY")
        amount=Decimal(str(_money(debt.get("amount"),"ARREARS_AMOUNT")))
        if amount<=0:raise ValueError("R19_INVALID_ARREARS_AMOUNT")
        if "material_claim_index" in debt:
            n=debt["material_claim_index"];rows=world.get("material_claims",[])
            if type(n) is not int or not 1<=n<=len(rows):
                raise ValueError("R19_ARREARS_MICRO_SOURCE_ABSENT")
            source=rows[n-1];due_clock=debt.get("clock",-1)+1
            valid=(source.get("clock")==debt.get("clock") and source.get("wage_unpaid")==float(amount))
            if source.get("contribution_operation")=="SING":
                # A trained cultural contribution can create a wage liability
                # without becoming a physical-production claim. Reuse its
                # original independently settled and event-bound source.
                witness=historical_remunerated_contribution(world,who,n)
                valid=(valid and regime.get("remunerated_operation")=="SING"
                       and regime.get("contribution_policy")==CONTRIBUTION_POLICY
                       and witness is not None and witness["clock"]==due_clock
                       and witness["amounts"]["unpaid"]==float(amount))
            else:valid=valid and source.get("goods_produced",0)>0
        else:
            rows=[r for r in world.get("wage_labor_periods",[])
                  if r.get("id")==debt.get("aggregate_labor_ref")]
            if len(rows)!=1:raise ValueError("R19_ARREARS_PERIOD_SOURCE_ABSENT")
            source=rows[0];due_clock=debt.get("period_end_clock")
            valid=(source.get("end_clock")==due_clock and
                   source.get("grade")=="SOURCEFREE_QUALIFIED_AGGREGATE_WAGE" and
                   source.get("wage_arrears")==float(amount))
            if regime.get('remunerated_operation')=='SING' or source.get('contribution_operation') is not None:
                valid=valid and qualified_aggregate_remunerated_contribution(world,source,as_of) is not None
        due=_money(source.get("wage_due" if "material_claim_index" in debt else "wage_due_sourcefree_model"),"ORIGINAL_WAGE_DUE")
        paid=_money(source.get("wage" if "material_claim_index" in debt else "actual_paid_model"),"ORIGINAL_WAGE_PAID")
        if (Decimal(str(due))!=Decimal(str(paid))+amount or not valid or type(due_clock) is not int or due_clock<0
                or any(source.get(k)!=debt.get(k) for k in
                       ("worker","controller","site","work_regime_ref"))):
            raise ValueError("R19_ARREARS_SOURCE_MISMATCH")
        out[ref]={"debt":debt,"amount":amount,"due_clock":due_clock,"paid":Decimal(0)}
    seen=set();processed_sources=set()
    for settlement in world.get("wage_arrears_settlements",[]):
        if settlement.get("regime_ref")!=regime["id"]:continue
        ref=settlement.get("id");source_ref=settlement.get("sale_source_ref")
        if (not ref or ref in seen or not source_ref or source_ref in processed_sources
                or ref!=stable_id("sale_funded_wage_arrears_settlement",
                                 {k:v for k,v in settlement.items() if k!="id"})):
            raise ValueError("R19_ARREARS_SETTLEMENT_IDENTITY")
        sale,loc,sale_clock,revenue,actual_ref=_sale_basis(world,settlement.get("micro_claim_index"),settlement.get("purchase_period_ref"))
        if (source_ref!=actual_ref or loc!=regime["site"] or sale_clock!=settlement.get("clock")
                or sale.get("seller")!=regime["controller"] or sale.get("buyer")==regime["controller"]
                or revenue!=settlement.get("actual_sale_revenue") or settlement.get("policy")!=ARREARS_POLICY):
            raise ValueError("R19_ARREARS_SETTLEMENT_SALE_SOURCE_MISMATCH")
        seen.add(ref);processed_sources.add(source_ref)
        total=Decimal(0);liabilities=set()
        for payment in settlement.get("payments",[]):
            debt_ref=payment.get("liability_ref");row=out.get(debt_ref)
            amount=Decimal(str(_money(payment.get("paid"),"ARREARS_PAYMENT")))
            if (row is None or debt_ref in liabilities or amount<=0 or
                    payment.get("worker")!=row["debt"]["worker"] or
                    settlement["clock"]<row["due_clock"]):
                raise ValueError("R19_ARREARS_PAYMENT_SOURCE_MISMATCH")
            liabilities.add(debt_ref);row["paid"]+=amount;total+=amount
            if row["paid"]>row["amount"]:raise ValueError("R19_ARREARS_OVERPAYMENT")
        if (total!=Decimal(str(_money(settlement.get("paid_total"),"ARREARS_SETTLED_TOTAL"))) or
                total>Decimal(str(_money(settlement.get("actual_sale_revenue"),"ARREARS_SALE_REVENUE")))):
            raise ValueError("R19_ARREARS_SETTLEMENT_NONCONSERVATION")
    return out,processed_sources


def inspect_own_wage_statement(world,who,site,notice):
    """Return only actual worker-specific earned arrears and repayment.

    Public desk identity alone conveys no private facts. No account-history
    dump, inferred understanding, bank balance, or automatic experience.
    The existing INSPECT path supplies a personally accessible sign.
    """
    from decimal import Decimal
    regime=_regime(world,site)
    if not regime or notice.get("id")!=regime.get("wage_inquiry_notice_ref"):
        return None
    expected=stable_id("posted_private_wage_inquiry",{"regime":regime["id"]})
    if (notice["id"]!=expected or notice.get("origin_rule_ref")!=regime["id"]
            or regime.get("arrears_repayment_policy")!=ARREARS_POLICY
            or world.get("positions",{}).get(who)!=site):
        raise ValueError("R19_WAGE_INQUIRY_UNQUALIFIED_SOURCE")
    if who not in regime["contracts"]:
        return {"status":"BLOCKED","outcome":"NO_OWN_WAGE_RECORD_AVAILABLE"}
    debts,_=_qualified_debts(world,regime,world["clock"])
    own=[r for r in debts.values() if r["debt"]["worker"]==who
         and r["due_clock"]<=world["clock"]]
    paid=sum((r["paid"] for r in own),Decimal(0))
    due=sum((r["amount"] for r in own),Decimal(0))
    return {"status":"PERFORMED","outcome":"OWN_WAGE_STATEMENT_INSPECTED",
            "notice_ref":expected,"worker":who,"as_of_clock":world["clock"],
            "repaid_arrears":format(paid,".5f"),"outstanding_arrears":format(due-paid,".5f"),
            "unbound_legacy_liabilities_not_included":True,
            "not_current_cash_balance_or_actor_comprehension":True}


def _sale_basis(world, micro_claim_index, purchase_period_ref):
    """Read exact persisted sale identity, not a caller's declared revenue."""
    if (micro_claim_index is None)==(purchase_period_ref is None):
        raise ValueError("R19_ARREARS_EXACTLY_ONE_SALE_SOURCE")
    if micro_claim_index is not None:
        rows=world.get("material_claims",[])
        if type(micro_claim_index) is not int or not 1<=micro_claim_index<=len(rows):
            raise ValueError("R19_ARREARS_UNKNOWN_SALE")
        sale=rows[micro_claim_index-1]
        if sale.get("kind")!="FOOD_PURCHASE":
            raise ValueError("R19_ARREARS_NOT_CURRENT_ACTUAL_SALE")
        loc=sale["site"];clock=sale["clock"]+1;value=sale["price_paid"]
        source_ref=stable_id("micro_sale_receipt",{"index":micro_claim_index,"claim":sale})
    else:
        rows=[r for r in world.get("material_purchase_periods",[]) if r.get("id")==purchase_period_ref]
        if len(rows)!=1:raise ValueError("R19_ARREARS_UNKNOWN_PERIOD_SALE")
        sale=rows[0]
        if sale.get("grade")!=GRADE:
            raise ValueError("R19_ARREARS_NOT_CURRENT_ACTUAL_PERIOD_SALE")
        loc=sale["location"];clock=sale["end_clock"];value=sale["actual_paid_model"]
        source_ref=purchase_period_ref
    return sale,loc,clock,value,source_ref


def settle_arrears_from_sale(world, *, micro_claim_index=None, purchase_period_ref=None):
    """An opt-in employer's actual new revenue can fund older earned claims.

    One exact independently settled purchase is a finite budget, never an
    inferred worker action, additional labor, credit creation, or authority
    over the buyer. Existing period and micro sale receipts are the only
    entrance. Original unpaid amounts persist; repayment is additive.
    """
    from decimal import Decimal
    from .material_provisioning import _allocate
    from .world import _exact_material_delta
    sale,loc,clock,value,source_ref=_sale_basis(world,micro_claim_index,purchase_period_ref)
    if (micro_claim_index is not None and sale["clock"]!=world["clock"] or
            purchase_period_ref is not None and sale["start_clock"]!=world["clock"]):
        raise ValueError("R19_ARREARS_NOT_CURRENT_SALE")
    regime=_regime(world,loc)
    if not regime or regime.get("arrears_repayment_policy")!=ARREARS_POLICY:return None
    employer=regime["controller"]
    if sale.get("seller")!=employer or sale.get("buyer")==employer:
        raise ValueError("R19_ARREARS_SALE_CONTROLLER_MISMATCH")
    revenue=Decimal(str(_money(value,"ARREARS_SALE_REVENUE")))
    if revenue<=0:return None
    debts,used=_qualified_debts(world,regime,clock)
    if source_ref in used:raise ValueError("R19_ARREARS_SALE_ALREADY_SETTLED")
    claims=[{"id":ref,"requested_units":str(r["amount"]-r["paid"])}
            for ref,r in debts.items() if r["due_clock"]<=clock and r["paid"]<r["amount"]]
    cash=_money(world["accounts"].get(employer,0),"ARREARS_EMPLOYER_CASH")
    allocation=_allocate(min(revenue,Decimal(str(cash))),claims)
    transfers={};payments=[]
    for claim,paid in allocation:
        if not paid:continue
        who=debts[claim["id"]]["debt"]["worker"]
        if Decimal(str(float(paid)))!=paid:raise ValueError("R19_ARREARS_PAYMENT_PRECISION")
        transfers[who]=transfers.get(who,Decimal(0))+paid
        payments.append({"liability_ref":claim["id"],"worker":who,"paid":float(paid)})
    total=sum(transfers.values(),Decimal(0))
    # Validate every debit and credit before any account or receipt change.
    after={who:_exact_material_delta(_money(world["accounts"].get(who,0),"ARREARS_WORKER_CASH"),
                                    amount,"ARREARS_WORKER_DELTA") for who,amount in transfers.items()}
    if Decimal(str(float(total)))!=total:raise ValueError("R19_ARREARS_TOTAL_PRECISION")
    after[employer]=_exact_material_delta(cash,-total,"ARREARS_EMPLOYER_DELTA")
    result={"regime_ref":regime["id"],"controller":employer,"site":loc,"clock":clock,
            "sale_source_ref":source_ref,"actual_sale_revenue":float(revenue),
            **({"micro_claim_index":micro_claim_index} if micro_claim_index is not None
               else {"purchase_period_ref":purchase_period_ref}),
            "paid_total":float(total),"payments":payments,"policy":ARREARS_POLICY,
            "no_additional_labor_or_actor_knowledge_inferred":True,"grade":GRADE}
    result["id"]=stable_id("sale_funded_wage_arrears_settlement",result)
    world["accounts"].update(after)
    world.setdefault("wage_arrears_settlements",[]).append(result)
    return result


def _uncommitted_paid_wage(world,regime,who,site):
    """Actual wage receipts less previously funded transfers, never salary owed.

    Money is fungible. This identifies an upper bound on historically earned
    contributable claims, not which physical coins a worker happens to own.
    An initial cash balance or future unpaid wage cannot fabricate a wage-funded
    collective resource.
    """
    from decimal import Decimal
    paid=Decimal(0)
    for i,x in enumerate(world.get("material_claims",[]),1):
        if (type(x) is not dict or x.get("worker")!=who or x.get("site")!=site
                or x.get("controller")!=regime["controller"] or type(x.get("clock")) is not int
                or x["clock"]>world["clock"] or type(x.get("wage")) not in (int,float)):continue
        if x.get("contribution_operation")=="SING":
            witness=historical_remunerated_contribution(world,who,i)
            if not witness or x.get("work_regime_ref")!=regime["id"]:
                raise ValueError("R19_UNQUALIFIED_REMUNERATED_WAGE_PROVENANCE")
        paid+=Decimal(str(_money(x["wage"],"WAGE_PROVENANCE")))
    # The existing world has actually settled coarse wages. Compression
    # must not erase materially earned capacity for independent solidarity.
    # Old rows without exact regime identity and unrelated cash stay out.
    allocations=world.get('historical_time_allocations',[])
    seen=set()
    for row in world.get('wage_labor_periods',[]):
        if (row.get('worker')!=who or row.get('site')!=site or
                row.get('controller')!=regime['controller'] or
                row.get('work_regime_ref')!=regime['id']):continue
        end=row.get('end_clock');start=row.get('start_clock')
        if type(end) is not int or type(start) is not int or not 0<=start<end:
            raise ValueError('R19_INVALID_AGGREGATE_WAGE_CLOCK')
        if end>world['clock']:continue
        ref=row.get('id');source=row.get('source_ref')
        src=world.get('routine_source_registry',{}).get(source,{})
        matches=[a for a in allocations if ref in a.get('wage_period_refs',[])]
        if (type(ref) is not str or not ref or ref in seen or
                row.get('grade')!='SOURCEFREE_QUALIFIED_AGGREGATE_WAGE' or
                len(matches)!=1 or matches[0].get('start_clock')!=start or
                matches[0].get('end_clock')!=end or
                source not in matches[0].get('source_qualified_process_refs',[]) or
                src.get('actor')!=who or src.get('location')!=site or
                src.get('kind')!='QUALIFIED_WAGE_LABOR' or
                not src.get('from_clock',end)<=start<end<=src.get('through_clock',-1)):
            raise ValueError('R19_UNQUALIFIED_AGGREGATE_WAGE_PROVENANCE')
        if (regime.get('remunerated_operation')=='SING' or row.get('contribution_operation') is not None) and not qualified_aggregate_remunerated_contribution(world,row,world['clock']):
            raise ValueError('R19_UNQUALIFIED_AGGREGATE_REMUNERATED_CONTRIBUTION')
        actual=_money(row.get('actual_paid_model'),'AGGREGATE_WAGE_PAID')
        due=_money(row.get('wage_due_sourcefree_model'),'AGGREGATE_WAGE_DUE')
        arrears=_money(row.get('wage_arrears'),'AGGREGATE_WAGE_ARREARS')
        if Decimal(str(actual))+Decimal(str(arrears))!=Decimal(str(due)):
            raise ValueError('R19_AGGREGATE_WAGE_NONCONSERVATION')
        seen.add(ref)
        paid+=Decimal(str(actual))
    if regime.get("arrears_repayment_policy")==ARREARS_POLICY:
        debts,_=_qualified_debts(world,regime,world["clock"])
        for settlement in world.get("wage_arrears_settlements",[]):
            if settlement.get("regime_ref")!=regime["id"] or settlement["clock"]>world["clock"]:continue
            paid+=sum((Decimal(str(p["paid"])) for p in settlement["payments"]
                       if p["worker"]==who),Decimal(0))
    assigned=sum((Decimal(str(_money(x["amount"],"PAST_RELIEF_TRANSFER")))
        for x in world.get("material_claims",[])
        if type(x) is dict and x.get("kind")=="ACTUAL_WAGE_FUNDED_RELIEF"
        and x.get("payer")==who and x.get("source_ref")==regime["id"]
        and type(x.get("amount")) in (int,float)),Decimal(0))
    if assigned>paid:
        raise ValueError("R19_RELIEF_EXCEEDS_PRIOR_ACTUAL_WAGES")
    from .earned_household_cash import committed_wage_attribution
    committed=committed_wage_attribution(world,regime,who)
    if assigned+committed>paid:
        raise ValueError("R19_RELIEF_AND_HOUSEHOLD_EXCEED_PRIOR_ACTUAL_WAGES")
    return float(paid-assigned-committed)


def fund_worker_relief(world,actors,who,site,intention):
    regime=_regime(world,site)
    if (regime is None or who not in regime["contracts"] or
            world["positions"].get(who)!=site):
        return {"status":"BLOCKED","outcome":"NO_SITUATED_WORKER_FOR_RELIEF"}
    if _uncommitted_paid_wage(world,regime,who,site)<RELIEF_UNIT:
        return {"status":"BLOCKED","outcome":"NO_UNCOMMITTED_PAID_WAGE_CLAIM"}
    receipt=_transfer(world,who,regime["relief_pool_ref"],RELIEF_UNIT,
                      "ACTUAL_WAGE_FUNDED_RELIEF",regime["id"],intention)
    if receipt is None:
        return {"status":"BLOCKED","outcome":"WORKER_HAS_NO_FUNDS_TO_SHARE"}
    return {"status":"PERFORMED","outcome":"WORKER_RELIEF_POOL_MATERIALLY_FUNDED",
            "relief_ref":receipt}


def draw_worker_relief(world,actors,who,site,intention):
    regime=_regime(world,site)
    if (regime is None or who not in regime["contracts"] or
            world["positions"].get(who)!=site):
        return {"status":"BLOCKED","outcome":"NO_SITUATED_WORK_RELATION_FOR_RELIEF"}
    if not any(x.get("worker")==who and
               x.get("start_clock",10**12)<=world["clock"]<=
               x.get("through_clock",-1) for x in regime["suspensions"]):
        return {"status":"BLOCKED","outcome":"NO_CURRENT_SOURCEQUALIFIED_WAGE_EXCLUSION"}
    receipt=_transfer(world,regime["relief_pool_ref"],who,RELIEF_UNIT,
                      "TEMPORARY_WORKER_RELIEF_DRAW",regime["id"],intention)
    if receipt is None:
        return {"status":"BLOCKED","outcome":"WORKER_RELIEF_POOL_EMPTY"}
    return {"status":"PERFORMED","outcome":"REAL_WAGE_RELIEF_TRANSFERRED",
            "relief_ref":receipt}


def actor_work_opportunities(world,actor,site):
    regime=_regime(world,site)
    if regime is None or world["positions"].get(actor["id"])!=site:
        return []
    who=actor["id"];out=[]
    if (who in regime["eligible_workers"]
            and work_permission(world,who,site,operation=regime.get("remunerated_operation","WORK"))=="NO_ACCEPTED_WAGE_CONTRACT"
            and _was_inspected(actor,regime["terms_notice_ref"],world["clock"])):
        out.append(ACCEPT)
    if who in regime["authorized_delegates"]:
        if any(worker!=who and c.get("status")=="ACTIVE"
               for worker,c in regime["contracts"].items()):
            out.append(SUSPEND)
    if who in regime["contracts"]:
        if regime["contracts"][who].get("status")=="ACTIVE":
            out.append(RESIGN)
        if (_money(world.get("accounts",{}).get(who,0),
                   "ACTOR_RELIEF_BALANCE")>=RELIEF_UNIT
                and _uncommitted_paid_wage(
                    world,regime,who,site)>=RELIEF_UNIT):
            out.append(CONTRIBUTE)
        if (_money(world["accounts"].get(
                regime["relief_pool_ref"],0),"RELIEF_POOL_BALANCE")>=RELIEF_UNIT
                and any(x["worker"]==who and
                        x["start_clock"]<=world["clock"]<=x["through_clock"]
                        for x in regime["suspensions"])):
            out.append(DRAW)
    return out


def situated_suspension_targets(constitution,access,option):
    """Target *persons encountered*, not unseen payroll or private beliefs.

    A target-specific operation can be selected by a semantic actor policy.
    This is only a practical possibility; the independent world checks
    actual employment and sanction budgets at settlement time.
    """
    if option.get("action")!=SUSPEND:return []
    seen=sorted({c.get("source_actor") for c in access.cues
                if c.get("kind")=="coactor_present"
                and type(c.get("source_actor")) is str
                and c.get("source_actor")!=constitution.actor})
    return [{
        "option_id":stable_id("situated_labor_sanction_alternative",{
            "actor":constitution.actor,"clock":constitution.clock,
            "other":other,"action":SUSPEND}),
        "actor":constitution.actor,
        "as_of_clock":constitution.clock,
        "operation":SUSPEND,"project_id":None,
        "grounds_status":"PRESENT_PERSON_NOT_PROOF_OF_EMPLOYMENT",
        "world_request":{"operation":SUSPEND,
                         "addressed_party_ref":other,
                         "material_object_ref":None},
        "binding_status":"ACTUALLY_COPRESENT_TARGET",
        "other_motives_and_employment_status":"NOT_INFERRED",
        "world_will_requalify_authority_at_execution":True,
        "source_grade":GRADE}
        for other in seen]


def detailed_wage_transfer_plan(world,worker,controller):
    """Existing detailed wage arithmetic, independent of the contribution's material kind."""
    from .world import _cash_amount,_exact_material_delta
    wage=_cash_amount(world['institutions'][controller].get('wage',0),'INVALID_WAGE')
    available=_cash_amount(world['accounts'].get(controller,0),'INVALID_CONTROLLER_BALANCE')
    worker_balance=_cash_amount(world['accounts'].get(worker,0),'INVALID_WORKER_BALANCE')
    due=round(wage,5);paid=round(min(round(available,5),due),5);unpaid=round(max(0,due-paid),5)
    return due,paid,unpaid,_exact_material_delta(available,-paid,'INVALID_EMPLOYER_TRANSFER_PRECISION'),_exact_material_delta(worker_balance,paid,'INVALID_WORKER_TRANSFER_PRECISION')


def remunerated_contribution_basis(world,actor,project_ref):
    """One current institution, accepted own terms, earlier actually exercised undertaking
    and actual independently settled training. No wage permission from a project label.
    """
    from .ordinary_course_formation import ordinary_project_world_available
    from .mediated_efficacy import settled_aggregate_practice_witness
    from .world import _effective_material_controller
    from .material_provisioning import material_conversion_contract
    from .organism import eligible
    try:
        aid=actor['id'];site=world['positions'][aid];clock=world['clock'];r=_regime(world,site)
        if (not r or r.get('remunerated_operation')!='SING' or r.get('contribution_policy')!=CONTRIBUTION_POLICY
                or actor.get('role')!='adult' or actor.get('age_days',0)<18*365
                or work_permission(world,aid,site,operation='SING')!='QUALIFIED_WORK_CONTRACT_ACTIVE'
                or not eligible(actor['body'],'SING')[0] or material_conversion_contract(world,site) is not None):return None
        if r['id']!=stable_id('fictional_work_regime',{'site':site,'controller':r['controller'],'source':r['source_ref'],
                'remunerated_operation':'SING','contribution_policy':CONTRIBUTION_POLICY}):return None
        controller,err=_effective_material_controller(world,site,world['sites'][site]);c=r['contracts'][aid]
        if (err or controller!=r['controller'] or controller==aid or c.get('remunerated_operation')!='SING'
                or c.get('worker')!=aid or c.get('site')!=site or c.get('controller')!=controller
                or c.get('source_notice_ref')!=r['terms_notice_ref'] or type(c.get('accepted_at_clock')) is not int
                or c['accepted_at_clock']>clock or c['id']!=stable_id('accepted_wage_contract',{'actor':aid,'site':site,'clock':c['accepted_at_clock'],'source':r['id']})
                or not _was_inspected(actor,r['terms_notice_ref'],c['accepted_at_clock']-1)):return None
        notices=[n for n in world.get('public_notices',[]) if n.get('id')==r['terms_notice_ref'] and n.get('origin_rule_ref')==r['id']
                 and n.get('location')==site and n.get('public') is True and 'remunerated_contribution:sing' in n.get('public_terms',[])]
        if len(notices)!=1:return None
        accepted=[e for e in world.get('public_history',[]) if e.get('actor')==aid and e.get('action')==ACCEPT
                  and e.get('status')=='PERFORMED' and e.get('clock')==c['accepted_at_clock']
                  and e.get('institutional_policy_ref')==c['id']]
        if len(accepted)!=1 or c.get('actor_selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE':return None
        projects=[p for p in actor.get('projects',[]) if p.get('id')==project_ref and p.get('status')=='active' and p.get('means')==['SING']]
        if len(projects)!=1 or not ordinary_project_world_available(world,actor,projects[0],site,clock):return None
        # Bounded newest exact own practice sources. A project declaration,
        # raw aggregate dose, or training belonging to another course is insufficient.
        for q in reversed(actor.get('practice_exposures',[])[-32:]):
            if (q.get('practice_project_ref')!=project_ref or q.get('operation')!='SING' or q.get('location')!=site
                    or q.get('native_admitted_routine_anchor_ref') is None or q.get('end_clock',clock)>=clock):continue
            w=settled_aggregate_practice_witness(world,actor,q['id'])
            if w:
                b={'actor':aid,'site':site,'clock':clock,'operation':'SING','project_ref':project_ref,
                   'regime_ref':r['id'],'contract_ref':c['id'],'terms_notice_ref':r['terms_notice_ref'],
                   'practice_ref':q['id'],'practice_digest':digest(q),'dose_ref':w['dose_ref'],
                   'not_inferred_competence_love_or_future_payment':True}
                return {'id':stable_id('remunerated_contribution_basis',b),**b}
    except (KeyError,TypeError,ValueError,ArithmeticError):return None
    return None


def remunerated_contribution_alternatives(world,actor,option):
    out=[]
    for q in option.get('practical_alternatives',[]):
        if (q.get('operation')!='SING' or q.get('grounds_status')!='AVAILABLE_SINGLE_PROJECT_COURSE'
                or q.get('binding_status')!='NO_ADDRESSED_PARTY' or not q.get('project_id')
                or q.get('world_request',{}).get('material_object_ref') is not None):continue
        b=remunerated_contribution_basis(world,actor,q['project_id'])
        if b:
            out.append({**copy(q),'option_id':stable_id('remunerated_contribution_option',b),
                'grounds_status':'ACTOR_LOCAL_REMUNERATED_CONTRIBUTION','remunerated_contribution_basis':b,
                'binding_status':'EXACT_ACCEPTED_TERMS_NOT_WAGE_GUARANTEE',
                'anticipated_difference':{'feature':'Own payment under accepted contribution terms','direction':'UNKNOWN',
                    'affected_party_ref':actor['id'],'beneficiary_ref':actor['id'],
                    'sign_tags':['own_contribution_payment'],'unresolved_costs':['actual payment and later significance']},
                'singing_course_context':{'kind':'REMUNERATED_SINGING','regime_ref':b['regime_ref']}})
    return out


def settle_remunerated_contribution(world,actor,attempt):
    """After the existing bodily/material gate, settle only an exact selected contribution.
    Reuse existing wage accounts/claims/debt arithmetic, not a special music economy.
    """
    b=attempt.practical_selection.get('selected_remunerated_contribution')
    if (type(b) is not dict or attempt.action!='SING' or attempt.target is not None or attempt.object_ref is not None
            or attempt.actor!=actor['id'] or attempt.intention!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or attempt.practical_selection.get('selected_project_refs')!=[b.get('project_ref')]
            or attempt.practical_selection.get('option_id')!=stable_id('remunerated_contribution_option',b)
            or remunerated_contribution_basis(world,actor,b.get('project_ref'))!=b):
        return {'status':'BLOCKED','outcome':'REMUNERATED_CONTRIBUTION_SOURCE_UNAVAILABLE'}
    r=_regime(world,b['site']);controller=r['controller'];aid=actor['id']
    due,paid,unpaid,employer_next,worker_next=detailed_wage_transfer_plan(world,aid,controller)
    world['accounts'][controller]=employer_next;world['accounts'][aid]=worker_next
    # Not physical stock production: never let a vocal contribution satisfy
    # material-object or food-conversion WORK source readers.
    row={'clock':world['clock'],'worker':aid,'site':b['site'],'controller':controller,
         'wage':paid,'wage_due':due,'wage_unpaid':unpaid,'worker_control_of_output':False,
         'work_regime_ref':r['id'],'contribution_operation':'SING','accepted_contract_ref':b['contract_ref'],
         'economic_grade':'SOURCEFREE_EXACT_REMUNERATED_CONTRIBUTION',
         'actual_acquired_contribution_basis':copy(b)}
    world.setdefault('material_claims',[]).append(row)
    if unpaid>0:retain_wage_arrears(world,{'clock':world['clock'],'worker':aid,'controller':controller,'site':b['site'],
        'amount':unpaid,'material_claim_index':len(world['material_claims'])},r)
    return {'status':'PERFORMED','outcome':'REMUNERATED_CONTRIBUTION_PERFORMED','claim_ref':len(world['material_claims'])}


def historical_remunerated_contribution(world,worker,index,actor=None):
    """Rejoin an actual settlement to its pre-act acquired power and terms.

    This is an analytic historical read, never a current contract grant.
    If the actor is supplied, reuse the recursive practice owner rather
    than accepting a claimed dose. No current position or cash requirement.
    Old unbound settlements are not retrospectively upgraded.
    """
    from decimal import Decimal
    from .mediated_efficacy import settled_aggregate_practice_witness
    try:
        claims=world.get('material_claims',[])
        if type(index) is not int or not 1<=index<=len(claims):return None
        q=claims[index-1];b=q['actual_acquired_contribution_basis']
        clock=q['clock'];site=q['site'];controller=q['controller']
        if (q.get('worker')!=worker or q.get('contribution_operation')!='SING'
                or q.get('economic_grade')!='SOURCEFREE_EXACT_REMUNERATED_CONTRIBUTION'
                or q.get('worker_control_of_output') is not False or controller==worker
                or controller not in world['institutions'] or type(clock) is not int
                or not 0<=clock<world['clock'] or b['actor']!=worker or b['site']!=site
                or b['clock']!=clock or b['operation']!='SING'
                or b['contract_ref']!=q['accepted_contract_ref'] or b['regime_ref']!=q['work_regime_ref']
                or b['id']!=stable_id('remunerated_contribution_basis',{k:v for k,v in b.items() if k!='id'})):return None
        values={k:_money(q[k],'CONTRIBUTION_HISTORICAL_AMOUNT') for k in ('wage','wage_due','wage_unpaid')}
        if Decimal(str(values['wage']))+Decimal(str(values['wage_unpaid']))!=Decimal(str(values['wage_due'])):return None
        events=[e for e in world.get('public_history',[]) if e.get('actor')==worker
            and e.get('action')=='SING' and e.get('status')=='PERFORMED'
            and e.get('clock')==clock+1 and e.get('material_claim_ref')==index]
        accepted=[e for e in world.get('public_history',[]) if e.get('actor')==worker
            and e.get('action')==ACCEPT and e.get('status')=='PERFORMED'
            and e.get('institutional_policy_ref')==b['contract_ref'] and e.get('clock',clock+1)<=clock]
        notices=[n for n in world.get('public_notices',[]) if n.get('id')==b['terms_notice_ref']
            and n.get('origin_rule_ref')==b['regime_ref'] and n.get('location')==site
            and n.get('public') is True and 'remunerated_contribution:sing' in n.get('public_terms',[])]
        if len(events)!=1 or len(accepted)!=1 or len(notices)!=1:return None
        if b['contract_ref']!=stable_id('accepted_wage_contract',{'actor':worker,'site':site,
                'clock':accepted[0]['clock'],'source':b['regime_ref']}):return None
        ev=events[0];ref=ev.get('own_contribution_payment_cue_ref')
        signs=[s for s in world.get('cues',[]) if s.get('id')==ref]
        if len(signs)!=1:return None
        sign=signs[0];amounts={'paid':values['wage'],'due':values['wage_due'],'unpaid':values['wage_unpaid']}
        if (sign.get('kind')!='own_contribution_payment' or sign.get('private_to')!=worker
                or sign.get('source_actor')!=worker or sign.get('location')!=site
                or sign.get('modality')!='visual' or sign.get('clock')!=clock+1
                or sign.get('wage_claim_index')!=index or sign.get('own_contribution_amounts')!=amounts
                or sign.get('acquired_contribution_basis_ref')!=b['id']
                or sign.get('tags') not in (['own_contribution_payment','paid:'+str(q['wage']),'due:'+str(q['wage_due']),'unpaid:'+str(q['wage_unpaid'])],
                    ['own_contribution_payment','paid:'+str(q['wage']),'due:'+str(q['wage_due']),'unpaid:'+str(q['wage_unpaid']),'historically_bound_contribution_payment'])
                or not ev.get('primary_occurrence_cue_ref')):return None
        periods=[p for p in world.get('historical_periods',[]) if b['practice_ref'] in p.get('qualified_aggregate_practice_refs',[])]
        if len(periods)!=1:return None
        p=periods[0];doses=[d for d in p.get('supported_practice_doses',[]) if d.get('id')==b['dose_ref']
            and d.get('actual_practice_exposure_ref')==b['practice_ref'] and d.get('actor')==worker
            and d.get('operation')=='SING' and d.get('supported_hours',0)>0]
        allocations=[a for a in world.get('historical_time_allocations',[]) if a.get('id')==p.get('qualified_material_time_allocation_ref')]
        if (len(doses)!=1 or len(allocations)!=1 or p['end']>=clock
                or allocations[0].get('supported_practice_doses')!=p.get('supported_practice_doses')):return None
        if actor is not None:
            if actor['id']!=worker or not _was_inspected(actor,b['terms_notice_ref'],accepted[0]['clock']-1):return None
            receipts=[r for r in actor.get('practice_exposures',[]) if r.get('id')==b['practice_ref']]
            if len(receipts)!=1 or digest(receipts[0])!=b['practice_digest']:return None
            witness=settled_aggregate_practice_witness(world,actor,b['practice_ref'])
            if not witness or witness['dose_ref']!=b['dose_ref'] or witness['period_ref']!=p['id']:return None
        return {'claim_index':index,'claim_digest':digest(q),'worker':worker,'site':site,
            'clock':clock+1,'amounts':amounts,'practice_ref':b['practice_ref'],'dose_ref':b['dose_ref'],
            'period_ref':p['id'],'allocation_ref':allocations[0]['id'],'contract_ref':b['contract_ref'],
            'payment_sign_ref':ref,'work_sign_ref':ev['primary_occurrence_cue_ref'],
            'not_actor_causal_knowledge_or_current_contract':True}
    except (KeyError,TypeError,ValueError,ArithmeticError):return None


def qualified_remunerated_period_source(world,ref):
    """Exact declared coarse premise with a real preceding contribution.
    No new actor election, source authority or current work permission.
    """
    try:
        row=world['routine_source_registry'][ref];scope=row['remunerated_wage_source']
        a=row['actor'];site=row['location'];opening=scope['registration_basis'];prior=scope['prior_contribution']
        if (row['kind']!='QUALIFIED_WAGE_LABOR' or row['evidence_class']!='EXPLICIT_SOURCEFREE_HISTORICAL_FIXTURE'
                or row['id']!=ref or ref!=stable_id('routine_sourcefree_envelope',{'world':world['id'],'actor':a,
                    'kind':row['kind'],'location':site,'start':row['from_clock'],'end':row['through_clock'],
                    'max_hours':row['max_hours_per_active_day'],'description':row['description'],'remunerated_wage_source':scope})
                or opening['id']!=stable_id('remunerated_contribution_basis',{k:v for k,v in opening.items() if k!='id'})
                or opening['actor']!=a or opening['site']!=site or opening['operation']!='SING'
                or opening['project_ref']!=scope['project_ref'] or opening['clock']!=row['registered_at_world_clock']
                or prior['clock']>opening['clock'] or scope['not_an_actor_election_of_future_daily_work'] is not True
                or historical_remunerated_contribution(world,a,prior['claim_index'])!=prior
                or world['material_claims'][prior['claim_index']-1]['actual_acquired_contribution_basis']['project_ref']!=scope['project_ref']
                or prior['contract_ref']!=opening['contract_ref']):return None
        return copy(scope)
    except (KeyError,TypeError,ValueError,ArithmeticError):return None


def qualified_aggregate_remunerated_contribution(world,row,as_of):
    """Rejoin settled paid cultural hours to the incumbent period receipt.
    The period is not an autobiography, a new practice dose or a micro-act.
    Works at the actual due boundary before the outer historical period row
    is appended; the allocation owner has already settled and conserved it.
    """
    try:
        scope=qualified_remunerated_period_source(world,row['source_ref'])
        opening=row['remunerated_wage_opening'];start=row['start_clock'];end=row['end_clock'];a=row['worker'];site=row['site']
        source=world['routine_source_registry'][row['source_ref']]
        if (not scope or row.get('contribution_operation')!='SING' or row.get('no_individual_singing_events_or_additional_practice_dose') is not True
                or row.get('physical_goods_output')!='NOT_INFERRED_WITHOUT_MATERIAL_PRODUCTION_MODEL'
                or not source['from_clock']<=start<end<=min(as_of,source['through_clock'])
                or source['actor']!=a or source['location']!=site
                or opening['clock']!=start or opening['actor']!=a or opening['site']!=site or opening['operation']!='SING'
                or opening['project_ref']!=scope['project_ref'] or opening['contract_ref']!=scope['registration_basis']['contract_ref']
                or opening['regime_ref']!=row['work_regime_ref'] or opening['regime_ref']!=scope['registration_basis']['regime_ref']
                or opening['id']!=stable_id('remunerated_contribution_basis',{k:v for k,v in opening.items() if k!='id'})
                or row['id']!=stable_id('aggregate_wage_work',{'world':world['id'],'worker':a,'controller':row['controller'],
                    'source':row['source_ref'],'start':start,'days':end-start})):return None
        allocs=[q for q in world.get('historical_time_allocations',[]) if row['id'] in q.get('wage_period_refs',[])]
        if len(allocs)!=1:return None
        alloc=allocs[0];expected={'wage_ref':row['id'],'wage_digest':digest(row),'source_ref':row['source_ref'],
            'opening_basis_ref':opening['id'],'reserve_claim_ref':row['simultaneous_reserve_claim_ref']}
        if (alloc['start_clock']!=start or alloc['end_clock']!=end or alloc.get('source_qualified_process_refs',[]).count(row['source_ref'])!=1
                or alloc.get('remunerated_wage_period_witnesses',[]).count(expected)!=1):return None
        reserve=[q for q in alloc['simultaneous_body_reserve_claims'] if q['id']==expected['reserve_claim_ref']]
        if (len(reserve)!=1 or reserve[0]['actor']!=a or reserve[0]['source_ref']!=row['source_ref'] or reserve[0]['kind']!='QUALIFIED_WAGE_LABOR'
                or round(reserve[0]['modeled_hours'],3)!=row['modeled_labor_hours']
                or reserve[0]['realized_rest_expenditure_model']!=row['worker_rest_expenditure_model']):return None
        return expected
    except (KeyError,TypeError,ValueError,ArithmeticError):return None
