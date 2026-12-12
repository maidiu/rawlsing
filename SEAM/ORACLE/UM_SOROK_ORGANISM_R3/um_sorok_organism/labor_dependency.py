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
TITLE_ARREARS_POLICY="SOURCEFREE_ARREARS_FROM_OWN_PRODUCED_TITLE_SALE_R1"
SUPPLY_ARREARS_POLICY="SOURCEFREE_ARREARS_FROM_SETTLED_SUPPLY_BOUNDARY_R1"
SERVICE_WAGE_FORMAT_R2="OWN_SERVICE_WAGE_AND_CONTRACT_CONDITION_R2"
SERVICE_WAGE_FORMAT_R3="OWN_SERVICE_WAGE_AND_CONTRIBUTION_LINES_R3"
SERVICE_WAGE_LINE_LIMIT=8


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
    title_repayment=spec.get("title_sale_arrears_policy")
    if "title_sale_arrears_policy" in spec and (
            title_repayment!=TITLE_ARREARS_POLICY or repayment!=ARREARS_POLICY):
        raise ValueError("R19_UNQUALIFIED_TITLE_ARREARS_POLICY")
    supply_repayment=spec.get("institutional_supply_arrears_policy")
    if "institutional_supply_arrears_policy" in spec and (
            supply_repayment!=SUPPLY_ARREARS_POLICY or repayment!=ARREARS_POLICY):
        raise ValueError("R19_UNQUALIFIED_SUPPLY_ARREARS_POLICY")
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
    contribution=spec.get("remunerated_operation")
    if contribution is not None:
        # Opt-in only; paid expressive contribution does not turn all
        # singing into work, or all work into cultural participation.
        from .material_provisioning import material_conversion_contract
        if (contribution!="SING" or spec.get("contribution_policy")!=CONTRIBUTION_POLICY
                or repayment is not None or "aggregate_work_capacity_windows" in spec
                or material_conversion_contract(world,site) is not None):
            raise ValueError("R19_UNQUALIFIED_REMUNERATED_CONTRIBUTION")
    elif "contribution_policy" in spec:raise ValueError("R19_MISSING_REMUNERATED_OPERATION")
    if contribution is not None and any(k in spec for k in
            ("service_program_ref","service_program_refs","service_wage_statement_format",
             "title_sale_arrears_policy","institutional_supply_arrears_policy")):
        raise ValueError("R19_DISTINCT_REMUNERATION_REGIMES_REQUIRED")
    ref=stable_id("fictional_work_regime",{
        "site":site,"controller":controller,"source":spec["source_ref"],
        **({"remunerated_operation":contribution,"contribution_policy":CONTRIBUTION_POLICY} if contribution else {})})
    service=spec.get("service_program_ref")
    portfolio=spec.get("service_program_refs")
    if "service_program_refs" in spec and (service is not None or type(portfolio) is not list
            or not 2<=len(portfolio)<=8 or any(type(q) is not str or not q for q in portfolio)
            or len(set(portfolio))!=len(portfolio)):
        raise ValueError("R19_UNQUALIFIED_SERVICE_PORTFOLIO")
    service_refs=sorted(portfolio) if portfolio is not None else ([service] if service is not None else [])
    statement_format=spec.get("service_wage_statement_format",SERVICE_WAGE_FORMAT_R2)
    if ("service_wage_statement_format" in spec and
            (not service_refs or repayment!=ARREARS_POLICY or
             statement_format not in (SERVICE_WAGE_FORMAT_R2,SERVICE_WAGE_FORMAT_R3))):
        raise ValueError("R19_UNQUALIFIED_SERVICE_WAGE_STATEMENT_FORMAT")
    if portfolio is not None and (repayment!=ARREARS_POLICY or statement_format!=SERVICE_WAGE_FORMAT_R3):
        raise ValueError("R19_SERVICE_PORTFOLIO_REQUIRES_CONTRIBUTION_LINES")
    programs={}
    if service_refs:
        from .ordinary_occasions import charters,DROP_IN_POLICIES
        ps=charters(world)
        for pid in service_refs:
            program=ps.get(pid) if type(pid) is str else None
            if (program is None or program["policy"] not in DROP_IN_POLICIES
                    or program["site"]!=site or program["activity"] not in ("SING","PRACTICE")
                    or program.get("paid_service_terms")!={"work_regime_ref":ref,"wage_due":wage}
                    or "aggregate_work_capacity_windows" in spec):
                raise ValueError("R19_UNQUALIFIED_ORDINARY_SERVICE_CONTRACT")
            programs[pid]={"operation":program["activity"],"terms_digest":digest(program["paid_service_terms"])}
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
        **({"service_program_ref":service,"service_operation":programs[service]["operation"],
            "service_terms_digest":programs[service]["terms_digest"],
            "service_wage_statement_format":statement_format} if service is not None else {}),
        **({"service_programs":programs,"service_wage_statement_format":statement_format}
           if portfolio is not None else {}),
        **({"aggregate_work_capacity_ref":capacity["id"],
            "aggregate_work_capacity":capacity} if capacity else {}),
        "enforcement_service_ref":enforcement,
        "relief_pool_ref":relief,
        "relief_policy":"EXPLICIT_SOURCEFREE_TEMPORARY_SUSPENSION_SUPPORT",
        **({"arrears_repayment_policy":repayment} if repayment is not None else {}),
        **({"title_sale_arrears_policy":title_repayment} if title_repayment is not None else {}),
        **({"institutional_supply_arrears_policy":supply_repayment} if supply_repayment is not None else {}),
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
        **({"public_terms":["wage_work","contract_terms","employer_controls_output","remunerated_contribution:"+contribution.lower()],
            "public_text":"This institution offers payment per independently selected, qualified singing contribution. Other singing is unpaid practice. Specific worker acceptance is required. Workers may be suspended."}
           if contribution else {}),
        **({"public_terms":["wage_work","contract_terms","contracted_ordinary_service"],
            "public_text":"Contracted "+", ".join(programs[pid]["operation"]+" in "+pid for pid in service_refs)+
                "; wage "+format(wage,".5f")+" for each actually performed contracted occasion. Separate worker acceptance required."}
           if service_refs else {}),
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


def _service_suspensions_at(world,regime,who,opening):
    """An actual independently financed employer restriction, not a psychic breach.

    A historical paid-service receipt is judged at its own opening. A
    later sanction cannot invalidate an earlier actual contribution.
    """
    rows=[]
    for q in regime["suspensions"]:
        if q.get("worker")!=who:continue
        start=q.get("start_clock");end=q.get("through_clock")
        if type(start) is not int or type(end) is not int:
            raise ValueError("R19_SERVICE_SANCTION_INVALID_CLOCK")
        if not start<=opening<=end:continue
        delegate=q.get("delegate");controller=regime["controller"]
        provider=regime["enforcement_service_ref"]
        ref=stable_id("work_suspension",{"worker":who,"regime":regime["id"],"clock":start})
        transfer=stable_id("sourcefree_labor_account_transfer",{"payer":controller,"receiver":provider,
                    "clock":start,"amount":SERVICE_COST,"kind":"FINANCED_EMPLOYER_LABOR_SANCTION"})
        claims=[x for x in world["material_claims"] if x.get("clock")==start
                and x.get("kind")=="FINANCED_EMPLOYER_LABOR_SANCTION"
                and x.get("payer")==controller and x.get("recipient")==provider
                and x.get("amount")==SERVICE_COST and x.get("source_ref")==regime["id"]
                and x.get("actor_selection_source")==q.get("actor_selection_source")]
        events=[e for e in world["public_history"] if e.get("clock")==start and e.get("actor")==delegate
                and e.get("action")==SUSPEND and e.get("target")==who and e.get("status")=="PERFORMED"
                and e.get("institutional_policy_ref")==ref]
        if (q.get("id")!=ref or q.get("clock")!=start or end!=start+SUSPENSION_TICKS-1
                or q.get("controller")!=controller or q.get("service_payment_ref")!=transfer
                or delegate==who or delegate not in regime["authorized_delegates"]
                or q.get("worker_assent_not_assumed") is not True or q.get("grade")!=GRADE
                or len(claims)!=1 or len(events)!=1 or any(x["id"]==ref for x in rows)):
            raise ValueError("R19_SERVICE_SANCTION_SOURCE_DIVERGENCE")
        rows.append(q)
    return rows


def service_program_records(regime):
    """Explicitly registered particular paid programs, never generic action rights."""
    if "service_programs" in regime:
        ps=regime["service_programs"]
        if (regime.get("service_program_ref") is not None or type(ps) is not dict
                or not 2<=len(ps)<=8 or any(type(k) is not str or not k or type(v) is not dict
                    or set(v)!={"operation","terms_digest"} or v["operation"] not in ("SING","PRACTICE")
                    or type(v["terms_digest"]) is not str for k,v in ps.items())):
            raise ValueError("R19_INVALID_REGISTERED_SERVICE_PORTFOLIO")
        return ps
    pid=regime.get("service_program_ref")
    return {pid:{"operation":regime["service_operation"],"terms_digest":regime["service_terms_digest"]}} if pid else {}


def _service_portfolio_binding(regime):
    return {"service_program_set_digest":digest(service_program_records(regime))} if "service_programs" in regime else {}


def _accepted_contract_ref(regime,who,clock):
    return stable_id("accepted_wage_contract",{"actor":who,"site":regime["site"],
        "clock":clock,"source":regime["id"],**_service_portfolio_binding(regime)})


def work_permission(world,who,site,*,operation=None,service_program_ref=None):
    """Keep trained personal contribution and particular service authority disjoint.

    Omitted operation retains the legacy WORK caller or, with an explicit
    service ref, that program's registered operation. Explicit mismatched
    operation cannot borrow either family's contract.
    """
    regime=_regime(world,site)
    if regime is None:return "NO_ADDITIONAL_CONTRACT_REGIME"
    programs=service_program_records(regime)
    trained=regime.get("remunerated_operation")
    if trained is not None and programs:
        raise ValueError("R19_DISTINCT_REMUNERATION_REGIMES_REQUIRED")
    if not programs:
        if service_program_ref is not None:return "CONTRACT_REQUIRES_EXACT_SERVICE_OCCASION"
        if (operation if operation is not None else "WORK")!=(trained or "WORK"):
            return "WORK_OPERATION_NOT_CONTRACTED"
    contract=regime["contracts"].get(who)
    if (who not in regime["eligible_workers"] or
            not contract or contract.get("status")!="ACTIVE"):
        return "NO_ACCEPTED_WAGE_CONTRACT"
    now=world["clock"]
    suspended=(_service_suspensions_at(world,regime,who,now) if programs
               else [x for x in regime["suspensions"] if x.get("worker")==who
                   and type(x.get("start_clock")) is int and type(x.get("through_clock")) is int
                   and x["start_clock"]<=now<=x["through_clock"]])
    if suspended:return "EMPLOYER_SANCTION_PREVENTS_PAID_WORK"
    if programs:
        if service_program_ref not in programs:return "CONTRACT_REQUIRES_EXACT_SERVICE_OCCASION"
        if operation is not None and operation!=programs[service_program_ref]["operation"]:
            return "WORK_OPERATION_NOT_CONTRACTED"
    return "QUALIFIED_WORK_CONTRACT_ACTIVE"


def _service_regime(world,program):
    regime=_regime(world,program["site"]);terms=program.get("paid_service_terms")
    if (regime is None or terms is None
            or terms!={"work_regime_ref":regime["id"],"wage_due":regime["wage"]}
            or service_program_records(regime).get(program["id"])!={"operation":program["activity"],"terms_digest":digest(terms)}):
        return None
    return regime


def _received_service_terms(world,actor,regime):
    programs=service_program_records(regime)
    if not programs:return True
    from .ordinary_occasions import charters,drop_in_publication,occasion_terms,_own_notice_terms
    ps=charters(world)
    for pid in programs:
        p=ps.get(pid)
        if p is None or _service_regime(world,p)!=regime:return False
        notice=drop_in_publication(world,p,world["clock"])
        if notice is None or not _own_notice_terms(world,actor,notice,occasion_terms(p),require_public_at_receipt=True):return False
    return True


def accept_work_terms(world,actors,who,site,intention):
    regime=_regime(world,site)
    if (regime is None or who not in regime["eligible_workers"]
            or world["positions"].get(who)!=site or
            not _was_inspected(actors[who],
                               regime["terms_notice_ref"],world["clock"]) or
            not _received_service_terms(world,actors[who],regime)):
        return {"status":"BLOCKED","outcome":"WAGE_TERMS_NOT_PERSONALLY_AVAILABLE"}
    old=regime["contracts"].get(who)
    if old and old.get("status")=="ACTIVE":
        return {"status":"BLOCKED","outcome":"WAGE_CONTRACT_ALREADY_ACTIVE"}
    ref=_accepted_contract_ref(regime,who,world["clock"]+1)
    regime["contracts"][who]={
        "id":ref,"worker":who,"site":site,
        "controller":regime["controller"],"wage_at_acceptance":regime["wage"],
        "accepted_at_clock":world["clock"]+1,
        "source_notice_ref":regime["terms_notice_ref"],
        **({"remunerated_operation":regime["remunerated_operation"]} if regime.get("remunerated_operation") else {}),
        **({"service_program_ref":regime["service_program_ref"],
            "service_terms_digest":regime["service_terms_digest"]} if regime.get("service_program_ref") else {}),
        **({"service_programs":copy(service_program_records(regime)),**_service_portfolio_binding(regime)} if "service_programs" in regime else {}),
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
    return {"status":"PERFORMED","outcome":"WORKER_WITHDREW_FUTURE_LABOR",
            **({"contract_ref":regime["contracts"][who]["id"]} if service_program_records(regime) else {})}


def plan_detailed_wage_transfer(world,worker,controller,wage):
    """Shared actual account grammar for goods and contracted services."""
    from .world import _cash_amount,_exact_material_delta
    due=_cash_amount(wage,"INVALID_WAGE")
    cash=_cash_amount(world["accounts"].get(controller,0),"INVALID_CONTROLLER_BALANCE")
    held=_cash_amount(world["accounts"].get(worker,0),"INVALID_WORKER_BALANCE")
    due=round(due,5);paid=round(min(round(cash,5),due),5);unpaid=round(max(0,due-paid),5)
    return {"due":due,"paid":paid,"unpaid":unpaid,
            "employer_after":_exact_material_delta(cash,-paid,"INVALID_EMPLOYER_TRANSFER_PRECISION"),
            "worker_after":_exact_material_delta(held,paid,"INVALID_WORKER_TRANSFER_PRECISION")}


def _service_contract_stood(world,regime,actor,contract_ref,accepted_at,opening):
    if (type(accepted_at) is not int or not 0<=accepted_at<=opening
            or contract_ref!=_accepted_contract_ref(regime,actor,accepted_at)):return False
    accepted=[e for e in world["public_history"] if e.get("actor")==actor
        and e.get("action")==ACCEPT and e.get("status")=="PERFORMED"
        and e.get("clock")==accepted_at and e.get("institutional_policy_ref")==contract_ref]
    if len(accepted)!=1:return False
    if any(e.get("actor")==actor and e.get("action")==RESIGN and e.get("status")=="PERFORMED"
            and e.get("institutional_policy_ref")==contract_ref and accepted_at<e.get("clock",-1)<=opening
            for e in world["public_history"]):return False
    return not _service_suspensions_at(world,regime,actor,opening)


def qualify_compensated_service(world,program,actor):
    """No wage for an invitation, generic singing, or a blocked contract."""
    from .world import _effective_material_controller
    regime=_service_regime(world,program);site=program["site"]
    if regime is None or world["positions"].get(actor)!=site:return None
    if work_permission(world,actor,site,service_program_ref=program["id"])!="QUALIFIED_WORK_CONTRACT_ACTIVE":return None
    controller,error=_effective_material_controller(world,site,world["sites"][site])
    if error or controller!=regime["controller"] or controller==actor:return None
    contract=regime["contracts"][actor]
    programs=service_program_records(regime)
    matching=(contract.get("service_programs")==programs
              if "service_programs" in regime else
              contract.get("service_program_ref")==program["id"] and
              contract.get("service_terms_digest")==programs[program["id"]]["terms_digest"])
    if (not matching or any(contract.get(k)!=v for k,v in _service_portfolio_binding(regime).items())
            or contract.get("wage_at_acceptance")!=regime["wage"]
            or not _service_contract_stood(world,regime,actor,contract["id"],contract["accepted_at_clock"],world["clock"])):return None
    transfer=plan_detailed_wage_transfer(world,actor,controller,regime["wage"])
    basis={"work_regime_ref":regime["id"],"contract_ref":contract["id"],
           "accepted_at_clock":contract["accepted_at_clock"],"terms_digest":programs[program["id"]]["terms_digest"],
           **_service_portfolio_binding(regime),
           "claim_index":len(world["material_claims"])+1,
           "wage_due":transfer["due"],"wage_paid":transfer["paid"],"wage_unpaid":transfer["unpaid"],
           "not_skill_approval_or_motive_inferred":True}
    return {"basis":basis,"transfer":transfer}


def _service_claim(regime,program,row,b):
    return {"clock":row["clock"]-1,"worker":row["actor"],"site":program["site"],
            "goods_produced":0,"controller":regime["controller"],"wage":b["wage_paid"],
            "wage_due":b["wage_due"],"wage_unpaid":b["wage_unpaid"],"worker_control_of_output":False,
            "work_regime_ref":regime["id"],"compensated_service_ref":row["id"],
            "service_operation":row["operation"],"service_contract_ref":b["contract_ref"],
            "no_goods_output_or_psychic_purpose_inferred":True}


def settle_compensated_service(world,program,row,qualified):
    if (qualify_compensated_service(world,program,row["actor"])!=qualified
            or row.get("paid_service_basis")!=qualified["basis"]):
        raise ValueError("R19_SERVICE_QUALIFICATION_SETTLEMENT_DIVERGENCE")
    regime=_service_regime(world,program);b=qualified["basis"];t=qualified["transfer"]
    world["accounts"][regime["controller"]]=t["employer_after"]
    world["accounts"][row["actor"]]=t["worker_after"]
    world["material_claims"].append(_service_claim(regime,program,row,b))
    if t["unpaid"]>0:
        retain_wage_arrears(world,{"clock":world["clock"],"worker":row["actor"],
            "controller":regime["controller"],"site":program["site"],"amount":t["unpaid"],
            "material_claim_index":b["claim_index"]},regime)
    return b["claim_index"]


def historical_service_basis(world,program,row):
    b=row.get("paid_service_basis");terms=program.get("paid_service_terms")
    if terms is None:
        if b is not None:raise ValueError("R19_UNEXPECTED_PAID_SERVICE")
        return None
    from decimal import Decimal
    regime=_service_regime(world,program)
    if (regime is None or type(b) is not dict or set(b)!=({"work_regime_ref","contract_ref","accepted_at_clock",
            "terms_digest","claim_index","wage_due","wage_paid","wage_unpaid","not_skill_approval_or_motive_inferred"}|set(_service_portfolio_binding(regime)))
            or b["work_regime_ref"]!=regime["id"] or b["terms_digest"]!=service_program_records(regime)[program["id"]]["terms_digest"]
            or any(b[k]!=v for k,v in _service_portfolio_binding(regime).items())
            or b["not_skill_approval_or_motive_inferred"] is not True
            or not _service_contract_stood(world,regime,row["actor"],b["contract_ref"],b["accepted_at_clock"],row["clock"]-1)):
        raise ValueError("R19_SERVICE_HISTORICAL_CONTRACT_DIVERGENCE")
    due,paid,unpaid=(_money(b[k],"SERVICE_WAGE") for k in ("wage_due","wage_paid","wage_unpaid"))
    if due!=regime["wage"] or Decimal(str(due))!=Decimal(str(paid))+Decimal(str(unpaid)):
        raise ValueError("R19_SERVICE_WAGE_NONCONSERVATION")
    n=b["claim_index"]
    if (type(n) is not int or not 1<=n<=len(world["material_claims"])
            or world["material_claims"][n-1]!=_service_claim(regime,program,row,b)):
        raise ValueError("R19_SERVICE_WAGE_CLAIM_DIVERGENCE")
    return copy(b)


def qualified_service_claim(world,regime,claim,index):
    if not service_program_records(regime) or type(claim.get("compensated_service_ref")) is not str:return False
    from .ordinary_occasions import history
    _,_,_,_,acts=history(world)
    rows=[row for performers in acts.values() for row in performers.values()
          if row["id"]==claim["compensated_service_ref"] and row["program"] in service_program_records(regime)
          and row.get("paid_service_basis",{}).get("claim_index")==index]
    return len(rows)==1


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
                   (qualified_service_claim(world,regime,source,n) if service_program_records(regime)
                    else source.get("goods_produced",0)>0) and source.get("wage_unpaid")==float(amount))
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
        sale,loc,sale_clock,revenue,actual_ref=_sale_basis(world,settlement.get("micro_claim_index"),settlement.get("purchase_period_ref"),settlement.get("supply_boundary"))
        if sale.get("kind")=="ORDINARY_TITLE_ACT" and not _title_sale_revenue_eligible(regime,sale):
            raise ValueError("R19_ARREARS_TITLE_REVENUE_NOT_QUALIFIED")
        if sale.get("kind")=="INSTITUTIONAL_SUPPLY_BOUNDARY_SALE" and not _supply_sale_revenue_eligible(regime,sale):
            raise ValueError("R19_ARREARS_SUPPLY_REVENUE_NOT_QUALIFIED")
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


def actual_own_service_repayment(world,who,site,settlement_ref):
    """One actor's actual disbursement from a previously earned service debt.
    
    Read the incumbent repayment history, not a promise or an employer's
    total revenue. Neither current unspent cash nor knowledge follows.
    """
    from decimal import Decimal
    regime=_regime(world,site)
    if regime is None or not service_program_records(regime):return None
    debts,_=_qualified_debts(world,regime,world["clock"])
    rows=[q for q in world.get("wage_arrears_settlements",[])
          if q.get("regime_ref")==regime["id"] and q.get("id")==settlement_ref]
    if not rows:return None
    if len(rows)!=1:raise ValueError("R19_OWN_SERVICE_REPAYMENT_AMBIGUOUS")
    row=rows[0]
    payments=[copy(p) for p in row["payments"] if p["worker"]==who
              and "material_claim_index" in debts[p["liability_ref"]]["debt"]]
    if not payments:return None
    basis={"actor_ref":who,"regime_ref":regime["id"],"employment_site":site,
           "settlement_ref":row["id"],"settlement_digest":digest(row),
           "clock":row["clock"],"sale_source_ref":row["sale_source_ref"],
           "actual_own_paid":float(sum((Decimal(str(p["paid"])) for p in payments),Decimal(0))),
           "own_payments":payments,"not_current_unspent_cash_or_earmark_or_actor_knowledge":True,
           "grade":GRADE}
    return {**basis,"id":stable_id("actual_own_service_repayment",basis)}


def _service_contract_condition_at(world,regime,who,as_of):
    """A contract condition, not present bodily capacity, offered work or motive."""
    accepts=[e for e in world["public_history"] if e.get("actor")==who
             and e.get("action")==ACCEPT and e.get("status")=="PERFORMED"
             and type(e.get("clock")) is int and e["clock"]<=as_of
             and e.get("institutional_policy_ref")==_accepted_contract_ref(regime,who,e["clock"])]
    if not accepts:return None
    latest=max(accepts,key=lambda e:e["clock"])
    ref=latest["institutional_policy_ref"]
    if sum(e["institutional_policy_ref"]==ref for e in accepts)!=1:
        raise ValueError("R19_SERVICE_CONTRACT_ACCEPTANCE_DIVERGENCE")
    withdrawals=[e for e in world["public_history"] if e.get("actor")==who
                 and e.get("action")==RESIGN and e.get("status")=="PERFORMED"
                 and e.get("institutional_policy_ref")==ref
                 and latest["clock"]<e.get("clock",-1)<=as_of]
    if len(withdrawals)>1:raise ValueError("R19_SERVICE_CONTRACT_WITHDRAWAL_DIVERGENCE")
    if withdrawals:return "WORKER_WITHDREW"
    if _service_suspensions_at(world,regime,who,as_of):return "EMPLOYER_SUSPENDED"
    return "ACTIVE_NOT_ASSURANCE_OF_OCCASION"


def service_wage_statement_at(world,regime,who,as_of):
    """Reconstruct only the actual own service statement at its issuance cut.

    Validate the existing settlement history, then exclude later acts and
    repayments from this sign. No present employer balance or worker cash
    is reconstructed from the historical wage figures.
    """
    from decimal import Decimal
    if type(as_of) is not int or not 0<=as_of<=world["clock"]:return None
    if not service_program_records(regime) or who not in regime["contracts"]:return None
    condition=_service_contract_condition_at(world,regime,who,as_of)
    if condition is None:return None
    from .ordinary_occasions import history
    _,_,_,_,acts=history(world)
    rows=[q for performers in acts.values() for q in performers.values()
          if q["actor"]==who and q["program"] in service_program_records(regime) and q["clock"]<=as_of]
    total=lambda k:sum((Decimal(str(q["paid_service_basis"][k])) for q in rows),Decimal(0))
    earned=total("wage_due");received=total("wage_paid");unpaid=total("wage_unpaid")
    debts,_=_qualified_debts(world,regime,world["clock"])
    own={ref:q for ref,q in debts.items() if q["debt"]["worker"]==who and q["due_clock"]<=as_of}
    due=sum((q["amount"] for q in own.values()),Decimal(0))
    paid_by_ref={ref:Decimal(0) for ref in own}
    for settlement in world.get("wage_arrears_settlements",[]):
        if settlement.get("regime_ref")!=regime["id"] or settlement["clock"]>as_of:continue
        for payment in settlement["payments"]:
            if payment["liability_ref"] in own:
                paid_by_ref[payment["liability_ref"]]+=Decimal(str(payment["paid"]))
    paid=sum(paid_by_ref.values(),Decimal(0))
    if earned!=received+unpaid or unpaid!=due or not 0<=paid<=due:
        raise ValueError("R19_SERVICE_STATEMENT_NONCONSERVATION")
    fmt=regime.get("service_wage_statement_format")
    detailed={}
    if fmt==SERVICE_WAGE_FORMAT_R3:
        by_claim={}
        for ref,d in own.items():
            n=d["debt"].get("material_claim_index")
            if type(n) is not int or n in by_claim:
                raise ValueError("R19_SERVICE_LINE_LIABILITY_SOURCE")
            by_claim[n]=(d["amount"],paid_by_ref[ref])
        lines=[];used=set()
        for q in sorted(rows,key=lambda x:(x["clock"],x["id"])):
            basis=q["paid_service_basis"];n=basis["claim_index"]
            if n in used:raise ValueError("R19_SERVICE_LINE_DUPLICATE_CLAIM")
            used.add(n)
            d=Decimal(str(basis["wage_due"]));p=Decimal(str(basis["wage_paid"]))
            u=Decimal(str(basis["wage_unpaid"]))
            liability,repaid=by_claim.get(n,(Decimal(0),Decimal(0)))
            if d!=p+u or liability!=u or not 0<=repaid<=u:
                raise ValueError("R19_SERVICE_LINE_NONCONSERVATION")
            lines.append({"service_ref":q["id"],"performed_clock":q["clock"],
                          "operation":service_program_records(regime)[q["program"]]["operation"],
                          **({"program_ref":q["program"]} if "service_programs" in regime else {}),
                          "earned":format(d,".5f"),"received_at_performance":format(p,".5f"),
                          "repaid_arrears":format(repaid,".5f"),
                          "outstanding_arrears":format(u-repaid,".5f")})
        if not set(by_claim)<=used:raise ValueError("R19_SERVICE_LINE_UNMATCHED_LIABILITY")
        detailed={"recent_own_service_lines":lines[-SERVICE_WAGE_LINE_LIMIT:],
                  "omitted_earlier_service_count":max(0,len(lines)-SERVICE_WAGE_LINE_LIMIT)}
    return {"earned_service_wage":format(earned,".5f"),
            "received_service_wage_at_performance":format(received,".5f"),
            "received_service_wage_total":format(received+paid,".5f"),
            "performed_service_count":len(rows),"repaid_arrears":format(paid,".5f"),
            "outstanding_arrears":format(due-paid,".5f"),
            **({"service_contract_condition":condition}
                if fmt in (SERVICE_WAGE_FORMAT_R2,SERVICE_WAGE_FORMAT_R3) else {}),
            **detailed}


def service_wage_sign_surface(statement):
    """One shared material sign grammar for emission and historical verification."""
    tags=['inspect','public_notice','own_wage_statement',
          'repaid_arrears:'+statement['repaid_arrears'],
          'outstanding_arrears:'+statement['outstanding_arrears']]
    description=('Own wage statement: repaid arrears '+statement['repaid_arrears']+
                 '; outstanding arrears '+statement['outstanding_arrears']+'.')
    if 'earned_service_wage' in statement:
        tags += [key+':'+str(statement[key]) for key in (
            'earned_service_wage','received_service_wage_at_performance',
            'received_service_wage_total','performed_service_count')]
        description += (' Own performed services earned '+statement['earned_service_wage']+
                        '; total received '+statement['received_service_wage_total']+'.')
    if 'service_contract_condition' in statement:
        condition=statement['service_contract_condition']
        words={'WORKER_WITHDREW':'worker withdrew from the contract',
               'EMPLOYER_SUSPENDED':'employer suspended the contract',
               'ACTIVE_NOT_ASSURANCE_OF_OCCASION':'contract active, not a guarantee of available work'}
        tags.append('service_contract_condition:'+condition)
        description += ' Own contract condition: '+words[condition]+'.'
    if 'recent_own_service_lines' in statement:
        tags.extend(['own_service_line_count:'+str(len(statement['recent_own_service_lines'])),
                     'omitted_earlier_service_count:'+str(statement['omitted_earlier_service_count'])])
        description += (' Own recent contribution lines: '+str(len(statement['recent_own_service_lines']))+
                        '; earlier contributions not individually displayed: '+
                        str(statement['omitted_earlier_service_count'])+'.')
    return tags,description


def historical_service_wage_sign_matches(world,who,cue,location):
    """Verify the original personally addressed material sign, without present body assumptions."""
    t=cue.get("clock");regime=_regime(world,location)
    if (regime is None or not service_program_records(regime) or
            type(t) is not int or not 0<t<=world["clock"] or
            cue.get("kind")!="performed_inspect" or cue.get("source_actor")!=who
            or cue.get("private_to")!=who or cue.get("modality")!="visual"
            or cue.get("location")!=location):return False
    ref=regime.get("wage_inquiry_notice_ref")
    if cue.get("public_notice_ref")!=ref:return False
    matches=[e for e in world["public_history"] if e.get("actor")==who and e.get("action")=="INSPECT"
             and e.get("status")=="PERFORMED" and e.get("clock")==t
             and e.get("inspected_public_notice_ref")==ref and e.get("primary_occurrence_cue_ref")==cue.get("id")]
    if len(matches)!=1:return False
    statement=service_wage_statement_at(world,regime,who,t-1)
    if statement is None:return False
    expected={"notice_ref":ref,"worker":who,"as_of_clock":t-1,**statement}
    if cue.get("own_service_wage_statement")!=expected:return False
    tags,description=service_wage_sign_surface(statement)
    return cue.get("tags")==tags and cue.get("description")==description


def qualified_service_wage_sign(world,actor,cue,location):
    """Exact historical source AND currently qualified visual access."""
    from .material_objects import ordinary_actor_visual_access
    return (ordinary_actor_visual_access(world,actor,location)
            and actor["body"]["language"]>=.35
            and historical_service_wage_sign_matches(world,actor["id"],cue,location))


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
    service={}
    if service_program_records(regime):
        service=service_wage_statement_at(world,regime,who,world["clock"])
        if service is None:raise ValueError("R19_SERVICE_STATEMENT_NO_ACTUAL_CONTRACT")
        if service["outstanding_arrears"]!=format(due-paid,".5f"):
            raise ValueError("R19_SERVICE_STATEMENT_NONCONSERVATION")
    return {"status":"PERFORMED","outcome":"OWN_WAGE_STATEMENT_INSPECTED",
            **service,
            "notice_ref":expected,"worker":who,"as_of_clock":world["clock"],
            "repaid_arrears":format(paid,".5f"),"outstanding_arrears":format(due-paid,".5f"),
            "unbound_legacy_liabilities_not_included":True,
            "not_current_cash_balance_or_actor_comprehension":True}


def _title_sale_revenue_eligible(regime,sale):
    # Only the originating enterprise's own produced material enters this
    # explicitly opted-in disposition. A worker or buyer's subsequent resale
    # is not employer revenue, even when occurring at the same site.
    return (regime.get("title_sale_arrears_policy")==TITLE_ARREARS_POLICY
            and sale.get("seller")==regime["controller"]==sale.get("origin_owner")
            and sale.get("site")==regime["site"]==sale.get("origin_site")
            and sale.get("buyer")!=regime["controller"])


def _supply_sale_revenue_eligible(regime,sale):
    return (regime.get("institutional_supply_arrears_policy")==SUPPLY_ARREARS_POLICY
            and sale.get("seller")==regime["controller"]
            and sale.get("site")==regime["site"]
            and regime["controller"] not in sale.get("buyer_refs",[]))


def _sale_basis(world, micro_claim_index, purchase_period_ref, supply_boundary=None):
    """Read exact persisted sale identity, not a caller's declared revenue."""
    if sum(x is not None for x in (micro_claim_index,purchase_period_ref,supply_boundary))!=1:
        raise ValueError("R19_ARREARS_EXACTLY_ONE_SALE_SOURCE")
    if micro_claim_index is not None:
        rows=world.get("material_claims",[])
        if type(micro_claim_index) is not int or not 1<=micro_claim_index<=len(rows):
            raise ValueError("R19_ARREARS_UNKNOWN_SALE")
        claim=rows[micro_claim_index-1]
        source_ref=stable_id("micro_sale_receipt",{"index":micro_claim_index,"claim":claim})
        if claim.get("kind")=="FOOD_PURCHASE":
            sale=claim;loc=sale["site"];clock=sale["clock"]+1;value=sale["price_paid"]
        elif claim.get("kind")=="ORDINARY_TITLE_ACT":
            from .material_succession import ACCEPT,title_state
            from .material_objects import validate_ordinary_product
            obj=world.get("material_objects",{}).get(claim.get("object_ref"))
            row=claim.get("title_act")
            if (type(obj) is not dict or type(row) is not dict or row.get("operation")!=ACCEPT
                    or type(obj.get("ordinary_product_origin")) is not dict):
                raise ValueError("R19_ARREARS_NOT_ACTUAL_TITLE_SALE")
            validate_ordinary_product(world,obj)
            title_state(world,obj)
            matches=[q for q in obj.get("ordinary_title_history",[]) if q.get("id")==row.get("id")]
            if len(matches)!=1 or matches[0]!=row:
                raise ValueError("R19_ARREARS_TITLE_SALE_SOURCE_MISMATCH")
            origin=obj["ordinary_product_origin"]
            sale={"kind":"ORDINARY_TITLE_ACT","clock":row["clock"],"site":row["location"],
                  "seller":row["seller"],"buyer":row["buyer"],"origin_owner":origin["owner"],
                  "origin_site":origin["site"]}
            loc=sale["site"];clock=sale["clock"];value=row["price"]
        else:raise ValueError("R19_ARREARS_NOT_CURRENT_ACTUAL_SALE")
    elif supply_boundary is not None:
        from decimal import Decimal
        from .material_provisioning import institutional_supply_contracts
        if (type(supply_boundary) is not dict or set(supply_boundary)!={"site","clock"}
                or type(supply_boundary["site"]) is not str or type(supply_boundary["clock"]) is not int
                or not 1<=supply_boundary["clock"]<=world["clock"]):
            raise ValueError("R19_ARREARS_INVALID_SUPPLY_BOUNDARY")
        loc=supply_boundary["site"];clock=supply_boundary["clock"]
        _,seen=institutional_supply_contracts(world)
        rows=sorted((r for (ref,t),r in seen.items() if t==clock and r["supplier_site"]==loc),
                    key=lambda r:r["id"])
        sellers={r["supplier"] for r in rows}
        if not rows or len(sellers)!=1:
            raise ValueError("R19_ARREARS_UNKNOWN_SUPPLY_BOUNDARY")
        value=float(sum((Decimal(str(_money(r["paid"],"SUPPLY_REVENUE"))) for r in rows),Decimal(0)))
        sale={"kind":"INSTITUTIONAL_SUPPLY_BOUNDARY_SALE","site":loc,"clock":clock,
              "seller":next(iter(sellers)),"buyer_refs":sorted({r["buyer"] for r in rows})}
        source_ref=stable_id("institutional_supply_sale_boundary",{"world":world["id"],
            "site":loc,"clock":clock,"receipts":[{"ref":r["id"],"digest":digest(r)} for r in rows]})
    else:
        rows=[r for r in world.get("material_purchase_periods",[]) if r.get("id")==purchase_period_ref]
        if len(rows)!=1:raise ValueError("R19_ARREARS_UNKNOWN_PERIOD_SALE")
        sale=rows[0]
        if sale.get("grade")!=GRADE:
            raise ValueError("R19_ARREARS_NOT_CURRENT_ACTUAL_PERIOD_SALE")
        loc=sale["location"];clock=sale["end_clock"];value=sale["actual_paid_model"]
        source_ref=purchase_period_ref
    return sale,loc,clock,value,source_ref


def settle_arrears_from_sale(world, *, micro_claim_index=None, purchase_period_ref=None,supply_boundary=None):
    """An opt-in employer's actual new revenue can fund older earned claims.

    One exact independently settled purchase is a finite budget, never an
    inferred worker action, additional labor, credit creation, or authority
    over the buyer. Existing period and micro sale receipts are the only
    entrance. Original unpaid amounts persist; repayment is additive.
    """
    from decimal import Decimal
    from .material_provisioning import _allocate
    from .world import _exact_material_delta
    sale,loc,clock,value,source_ref=_sale_basis(world,micro_claim_index,purchase_period_ref,supply_boundary)
    if (micro_claim_index is not None and sale["clock"]!=world["clock"] or
            purchase_period_ref is not None and sale["start_clock"]!=world["clock"] or
            supply_boundary is not None and clock!=world["clock"]):
        raise ValueError("R19_ARREARS_NOT_CURRENT_SALE")
    regime=_regime(world,loc)
    if not regime or regime.get("arrears_repayment_policy")!=ARREARS_POLICY:return None
    employer=regime["controller"]
    if sale.get("kind")=="ORDINARY_TITLE_ACT" and not _title_sale_revenue_eligible(regime,sale):
        return None
    if sale.get("kind")=="INSTITUTIONAL_SUPPLY_BOUNDARY_SALE" and not _supply_sale_revenue_eligible(regime,sale):
        return None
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
               else {"supply_boundary":copy(supply_boundary)} if supply_boundary is not None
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
    if service_program_records(regime):
        for n,x in enumerate(world.get("material_claims",[]),1):
            if (x.get("worker")==who and x.get("site")==site and x.get("controller")==regime["controller"]
                    and "wage" in x and not qualified_service_claim(world,regime,x,n)):
                raise ValueError("R19_UNQUALIFIED_PAID_SERVICE_PROVENANCE")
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
            and work_permission(world,who,site,operation=regime.get("remunerated_operation","WORK"))=="NO_ACCEPTED_WAGE_CONTRACT"
            and _was_inspected(actor,regime["terms_notice_ref"],world["clock"])
            and _received_service_terms(world,actor,regime)):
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
    """Legacy trained and WORK tuple view of the same actual wage arithmetic."""
    q=plan_detailed_wage_transfer(world,worker,controller,world['institutions'][controller].get('wage',0))
    return q['due'],q['paid'],q['unpaid'],q['employer_after'],q['worker_after']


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
         'economic_grade':'SOURCEFREE_EXACT_REMUNERATED_CONTRIBUTION'}
    world.setdefault('material_claims',[]).append(row)
    if unpaid>0:retain_wage_arrears(world,{'clock':world['clock'],'worker':aid,'controller':controller,'site':b['site'],
        'amount':unpaid,'material_claim_index':len(world['material_claims'])},r)
    return {'status':'PERFORMED','outcome':'REMUNERATED_CONTRIBUTION_PERFORMED','claim_ref':len(world['material_claims'])}
