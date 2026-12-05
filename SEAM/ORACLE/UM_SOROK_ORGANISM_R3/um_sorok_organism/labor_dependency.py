"""SORACLE R19 — work, subsistence and employer power co-develop.

A sourcefree enterprise has an objectively situated controller and actual
wage capacity. A publicly inspected employment relation must be accepted by
the worker before a governed WORK can earn wages; an employer delegate can
fund a temporary exclusion, but cannot forge that worker's acceptance.
Actual wages can be transferred into a finite independently funded relief
pool. None of these states is an actor's entire psyche or a theory of class.
"""
from .types import GRADE,stable_id

ACCEPT="ACCEPT_WORK_TERMS"
SUSPEND="SUSPEND_WAGE_WORK"
RESIGN="WITHDRAW_FROM_WAGE_WORK"
CONTRIBUTE="CONTRIBUTE_WAGE_RELIEF"
DRAW="DRAW_WAGE_RELIEF"
SERVICE_COST=1.0
RELIEF_UNIT=.25
SUSPENSION_TICKS=4
ARREARS_POLICY="SOURCEFREE_PROPORTIONAL_ARREARS_FROM_ACTUAL_SALE_R1"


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
    # Sourcefree world controller must itself be an existing payer/producer
    # institution, not a selected actor's invented self-representation.
    _money(world["accounts"].get(controller,0),"ENTERPRISE_ACCOUNT")
    wage=_money(world["institutions"][controller].get("wage",0),
                "CONTRACTED_WAGE")
    if wage<=0:
        raise ValueError("R19_WORK_UNPAID_CONTRACT_CANNOT_PASS_AS_WAGE")
    ref=stable_id("fictional_work_regime",{
        "site":site,"controller":controller,"source":spec["source_ref"]})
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
        "contracts":{},
        "suspensions":[],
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
        "public_terms":["wage_work","contract_terms","employer_controls_output"],
        "public_text":"This worksite offers wage work under a specified "+
                      "controller. Actual employment requires a separate "+
                      "worker acceptance. Workers may be suspended.",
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


def work_permission(world,who,site):
    regime=_regime(world,site)
    if regime is None:return "NO_ADDITIONAL_CONTRACT_REGIME"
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
            valid=(source.get("clock")==debt.get("clock") and
                   source.get("goods_produced",0)>0 and source.get("wage_unpaid")==float(amount))
        else:
            rows=[r for r in world.get("wage_labor_periods",[])
                  if r.get("id")==debt.get("aggregate_labor_ref")]
            if len(rows)!=1:raise ValueError("R19_ARREARS_PERIOD_SOURCE_ABSENT")
            source=rows[0];due_clock=debt.get("period_end_clock")
            valid=(source.get("end_clock")==due_clock and
                   source.get("grade")=="SOURCEFREE_QUALIFIED_AGGREGATE_WAGE" and
                   source.get("wage_arrears")==float(amount))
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
    paid=sum((Decimal(str(_money(x["wage"],"WAGE_PROVENANCE"))) for x in
        world.get("material_claims",[])
        if type(x) is dict and x.get("worker")==who
        and x.get("site")==site
        and x.get("controller")==regime["controller"]
        and type(x.get("clock")) is int and x["clock"]<=world["clock"]
        and type(x.get("wage")) in (int,float)),Decimal(0))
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
    return float(paid-assigned)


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
            and work_permission(world,who,site)=="NO_ACCEPTED_WAGE_CONTRACT"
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
