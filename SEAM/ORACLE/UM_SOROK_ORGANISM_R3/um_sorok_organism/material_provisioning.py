"""SORACLE R16 — materially constrained reproduction, not care without food.

A historically qualified caregiver may devote real time and available food to
a recipient. Their labor, the objective stock and the dependent body are three
separate things. Requested nourishment never silently becomes delivered
nourishment; shortage never silently becomes evidence of bad motives.

A provider/source authorizes *only a fictional compressed fixture*, not the
unobserved consent, skill, intent or knowledge of every day. The explicit
sourcefree world provisioning policy divides simultaneous scarce claims
proportionally; it is not a universal culture, rationing justice law or
human-care priority. It is replaced by qualified material institutions later.
"""
from decimal import Decimal, ROUND_DOWN, ROUND_UP
from math import isfinite
from .types import stable_id, copy, GRADE
from .food_access_struggle import can_draw_shared_food,shared_food_permission_boundaries

UNIT = Decimal("0.00001")
PROVISION_KIND="QUALIFIED_MATERIAL_FEEDING"
SELF_MEAL_KIND="QUALIFIED_SELF_MEAL"
PURCHASE_KIND="QUALIFIED_FOOD_PURCHASE"
STOCK_KIND="QUALIFIED_CONTROLLERLESS_STOCK_PRODUCTION"
STOCK_POLICY="SOURCEFREE_FINITE_CONTROLLERLESS_STOCK_R1"
ORIGINS=frozenset(("SHARED_SITE_FOOD","GIVER_HELD_FOOD","MUTUAL_AID_FOOD"))
CAP=Decimal("1000000")


def _quantity(value, label, *, positive=False):
    if (type(value) not in (int,float) or not isfinite(value)
            or value<0 or (positive and value==0)):
        raise ValueError("PROVISION_INVALID_"+label)
    d=Decimal(str(value))
    if d>CAP or d!=d.quantize(UNIT):
        raise ValueError("PROVISION_INVALID_"+label)
    return d


def _available(world, origin, giver, location):
    if origin=="GIVER_HELD_FOOD":
        return _quantity(world.get("holdings",{}).get(
            giver,{}).get("food",0),"HELD_FOOD")
    site=world["sites"][location]
    if origin=="MUTUAL_AID_FOOD":
        return _quantity(site.get("mutual_aid_food",0),"MUTUAL_AID_FOOD")
    if not site.get("shared_household_food",False):
        raise ValueError("PROVISION_SITE_HAS_NO_SHARED_FOOD_GRANT")
    if site.get("provisioning_rule")!="PROPORTIONAL_DECLARED_CLAIMS_R1":
        raise ValueError("PROVISION_UNKNOWN_MATERIAL_ALLOCATION_RULE")
    return _quantity(site.get("food",0),"SHARED_FOOD")


def commons_draw_available(world,location,*,self_meal):
    """Available amount, not a promise or inferred personal understanding."""
    from .material_conjunction import commons_reserve_model
    pool=_quantity(world['sites'][location].get('mutual_aid_food',0),'INDEPENDENT_COMMONS_FOOD')
    model=commons_reserve_model(world,location)
    if self_meal and model is not None:
        return max(Decimal(0),pool-_quantity(model['reserved_units'],'COMMONS_RESERVE',positive=True))
    return pool


def qualify_feeding(world,actors,process,start,days):
    """Qualify source-verified, site-local child provisioning BEFORE any write."""
    self_meal=process.get("kind")==SELF_MEAL_KIND
    if process.get("kind") not in (PROVISION_KIND,SELF_MEAL_KIND):
        raise ValueError("PROVISION_INVALID_KIND")
    giver=process.get("actor");recipient=giver if self_meal else process.get("recipient")
    from .routine_sources import ADULT_TRIAL_CLASS,adult_trial_envelope_matches
    grade=(process.get("source_registry_confirmation") or {}).get("source_grade")
    trial=grade==ADULT_TRIAL_CLASS and adult_trial_envelope_matches(world,process)
    if self_meal and (process.get("recipient") is not None or
            (grade!="SOURCEFREE_ACTOR_LIVED_ROUTINE_PROPOSAL" and not trial)):
        raise ValueError("SELF_MEAL_REQUIRES_ACTOR_LOCAL_SOURCE")
    loc=process.get("location");origin=process.get("supply_origin")
    if (type(giver) is not str or type(recipient) is not str or
            (giver==recipient)!=self_meal or giver not in actors or
            recipient not in actors):
        raise ValueError("PROVISION_UNREGISTERED_GIVER_OR_RECIPIENT")
    if (loc not in world.get("sites",{}) or
            world.get("positions",{}).get(giver)!=loc or
            world.get("positions",{}).get(recipient)!=loc or
            actors[giver].get("location")!=loc or
            actors[recipient].get("location")!=loc):
        raise ValueError("PROVISION_NOT_COLOCATED")
    # Only an exact independently elected adult trial may reproduce a
    # project-free own meal. The source, allocator and stock gates remain.
    project_free_meal=(self_meal and trial and process.get('routine_project_ref') is None
                       and actors[giver].get('role')=='adult'
                       and (process.get('ordinary_own_course_election_basis') or {}).get('operation')=='EAT')
    if not project_free_meal and not any(p.get("status","active")=="active" and
               ("EAT" if self_meal else "CARE") in p.get("means",[]) and
               (self_meal or p.get("addressed_party_ref") in (None,recipient))
               for p in actors[giver].get("projects",[])):
        raise ValueError("PROVISION_NO_HISTORICAL_SELF_MEAL_COURSE" if self_meal else "PROVISION_NO_HISTORICAL_CARE_COURSE")
    if self_meal and origin=="SHARED_SITE_FOOD" and loc!="home":
        raise ValueError("SELF_MEAL_SHARED_SITE_NOT_AUTHORIZED")
    if origin not in ORIGINS:
        raise ValueError("PROVISION_NO_OWNED_OR_SHARED_FOOD_ORIGIN")
    daily=_quantity(process.get("food_units_per_active_day"),
                    "DAILY_FOOD_REQUEST",positive=True)
    exposure=process.get("provisional_exposure_fraction")
    if (type(exposure) not in (float,int) or not isfinite(exposure)
            or not 0<=exposure<=1):
        raise ValueError("PROVISION_BAD_EXPOSURE_FRACTION")
    requested=(daily*Decimal(str(exposure))*Decimal(days)).quantize(UNIT)
    if requested<=0:
        raise ValueError("PROVISION_ZERO_REQUEST")
    _available(world,origin,giver,loc)
    if origin=='MUTUAL_AID_FOOD':commons_draw_available(world,loc,self_meal=self_meal)
    if origin=="SHARED_SITE_FOOD" and shared_food_permission_boundaries(world,giver,loc,start,start+days-1):
        raise ValueError("PROVISION_SPLIT_AT_EFFECTIVE_FOOD_PERMISSION_CHANGE")
    key=stable_id("provisioning_claim",{
        "giver":giver,"recipient":recipient,
        "source":process["source_ref"],"location":loc,
        "origin":origin,"start":start,"days":days})
    policy=(process.get('source_registry_confirmation') or {}).get('feeding_policy')
    from .dependent_care import managed_care_permission
    permitted,grant=(True,None) if self_meal else managed_care_permission(world,giver,recipient,loc,start)
    if not permitted:raise ValueError('MANAGED_DEPENDENT_CARE_NOT_AUTHORIZED')
    return {
        **({'managed_dependent_care_grant_ref':grant} if grant else {}),
        **({'feeding_policy':policy} if policy else {}),
        "id":key,"giver":giver,"recipient":recipient,"location":loc,
        "origin":origin,"source_ref":process["source_ref"],
        "requested_units":str(requested),
        "modeled_labor_hours":round(process["hours_per_active_day"]*exposure*days,5),
        "time_claimed_from":"R13_FINITE_ACTOR_TIME",
        "not_witnessed_day_by_day":True,
        **({"self_meal":True,"individual_meal_choices_not_established":True}
           if self_meal else {"caregiver_willingness_each_day":"NOT_ESTABLISHED"}),
        "grade":GRADE}


def _allocate(pool, claims):
    """A declared objective fixture rule, invariant under input order.

    At five decimal places, residual goes to the lowest stable claim ID.
    The residual rule is transparent, not human merit or caregiving priority.
    """
    claims=sorted(claims,key=lambda c:c["id"])
    requests=[Decimal(c["requested_units"]) for c in claims]
    total=sum(requests,Decimal(0))
    actual=min(pool,total)
    if not claims or total<=0:return []
    amounts=[(actual*r/total).quantize(UNIT,rounding=ROUND_DOWN)
             for r in requests]
    remaining=int((actual-sum(amounts,Decimal(0)))/UNIT)
    if remaining<0 or remaining>len(claims):
        raise ValueError("PROVISION_ROUNDING_ERROR")
    # Zero and already satisfied claims cannot take the rounding residue.
    for i in range(len(claims)):
        if not remaining:break
        if amounts[i]+UNIT<=requests[i]:
            amounts[i]+=UNIT
            remaining-=1
    if remaining:raise ValueError("PROVISION_RESIDUAL_EXCEEDS_REQUEST")
    if sum(amounts,Decimal(0))!=actual:
        raise ValueError("PROVISION_NONCONSERVATION")
    return list(zip(claims,amounts))


def _allocate_commons_with_reserve(pool,claims,model):
    """One simultaneous allocation, not fictitious chronological meals.

    First distribute the bounded reserve across qualified other-feeding
    claims, then divide remaining surplus across all still-unmet claims.
    Unused reserve remains in the pool; it is not reassigned to self meals.
    """
    if model is None:return _allocate(pool,claims)
    reserve=min(pool,_quantity(model['reserved_units'],'COMMONS_RESERVE',positive=True))
    first={c['id']:v for c,v in _allocate(reserve,[c for c in claims if not c.get('self_meal')])}
    remainder=[{**c,'requested_units':str(Decimal(c['requested_units'])-first.get(c['id'],Decimal(0)))} for c in claims]
    second={c['id']:v for c,v in _allocate(pool-reserve,remainder)}
    out=[(c,first.get(c['id'],Decimal(0))+second.get(c['id'],Decimal(0))) for c in sorted(claims,key=lambda c:c['id'])]
    if (sum((v for c,v in out),Decimal(0))>pool or any(v>Decimal(c['requested_units']) for c,v in out)
            or sum((v for c,v in out if c.get('self_meal')),Decimal(0))>pool-reserve):
        raise ValueError('COMMONS_RESERVE_NONCONSERVATION')
    return out


def plan_supplemental_feeding(world,actors,allocation):
    """A bounded opt-in material arrangement, not automatic emancipation.

    Only a separately qualified own-food EAT course with an exclusive held
    stock pool can offset this one authored supplementary FEED course. The
    child must actually consume the planned units at settlement. No inference
    of future ability, perceived obligation, or another's unobserved choice.
    Reserve the full time envelope; released effort cannot finance any other
    same-period activity. Ordinary care and non-opt-in feeding are untouched.
    """
    from .routine_sources import SUPPLEMENTAL_FEEDING_POLICY
    start=allocation['start_clock'];days=allocation['days']
    processes=[p for p in allocation['qualified'] if p['kind'] in (PROVISION_KIND,SELF_MEAL_KIND)]
    if not any((p.get('source_registry_confirmation') or {}).get('feeding_policy') for p in processes):return {}
    claims=[qualify_feeding(world,actors,p,start,days) for p in processes]
    if len({c['id'] for c in claims})!=len(claims):raise ValueError('PROVISION_DUPLICATE_SOURCE_CLAIM')
    plan={};seen=set()
    for claim in sorted(claims,key=lambda c:c['id']):
        if not claim.get('feeding_policy'):continue
        r=claim['recipient'];ref=claim['source_ref'];loc=claim['location']
        if (claim['feeding_policy']!=SUPPLEMENTAL_FEEDING_POLICY or r in seen or ref in plan):
            raise ValueError('SUPPLEMENTAL_FEEDING_AMBIGUOUS_COURSE')
        seen.add(r)
        own=[c for c in claims if c['recipient']==r and c['location']==loc and c.get('self_meal') and c['origin']=='GIVER_HELD_FOOD']
        pool=[c for c in claims if c['origin']=='GIVER_HELD_FOOD' and c['giver']==r]
        # With multiple or competing own-pool claims, do not assume a priority
        # over others. Retain the full supplementary course conservatively.
        own_delivery=Decimal(0);own_refs=[];reason='NO_EXCLUSIVE_QUALIFIED_OWN_FOOD_COURSE'
        if len(own)==len(pool)==1:
            meal=own[0]
            own_delivery=min(_available(world,meal['origin'],r,loc),Decimal(meal['requested_units']))
            own_refs=[meal['id']];reason='EXCLUSIVE_QUALIFIED_OWN_FOOD_COURSE'
        requested=Decimal(claim['requested_units']);offset=min(requested,own_delivery)
        residual=requested-offset
        hours=Decimal(str(claim['modeled_labor_hours']))
        residual_hours=(hours*residual/requested).quantize(UNIT,rounding=ROUND_UP)
        row={'feeding_policy':SUPPLEMENTAL_FEEDING_POLICY,'source_ref':ref,
             'giver':claim['giver'],'recipient':r,'claim_ref':claim['id'],
             'own_meal_claim_refs':own_refs,'qualified_own_food_delivery_units':float(own_delivery),
             'original_requested_food_units':float(requested),'substituted_own_food_units':float(offset),
             'supplemental_requested_food_units':float(residual),
             'reserved_feeding_hours':float(hours),'modeled_supplemental_hours':float(residual_hours),
             'released_effort_hours_not_reallocated':float(hours-residual_hours),
             'qualification':reason,'no_consent_or_further_time_use_inferred':True}
        plan[ref]=row
    return plan


def settle_provisioning(world, actors, allocation, *, supplemental=None):
    """World-owned scarce stocks settle before actor developmental inference.

    All pools and IDs validated before mutation. The caller uses its existing
    transactional ledger, so any subsequent failure cannot commit half a day.
    """
    start=allocation["start_clock"];days=allocation["days"]
    procs=[p for p in allocation["qualified"]
           if p.get("kind") in (PROVISION_KIND,SELF_MEAL_KIND)]
    claims=[qualify_feeding(world,actors,p,start,days) for p in procs]
    current_plan=plan_supplemental_feeding(world,actors,allocation)
    if supplemental is not None and supplemental!=current_plan:
        raise ValueError('SUPPLEMENTAL_FEEDING_INTERVENING_WORLD_CHANGE')
    supplemental=current_plan
    for claim in claims:
        plan=supplemental.get(claim['source_ref'])
        if plan:
            if claim['id']!=plan['claim_ref']:raise ValueError('SUPPLEMENTAL_FEEDING_CLAIM_MISMATCH')
            claim['requested_units']=str(Decimal(str(plan['supplemental_requested_food_units'])))
            claim['modeled_labor_hours']=plan['modeled_supplemental_hours']
    if len({c["id"] for c in claims})!=len(claims):
        raise ValueError("PROVISION_DUPLICATE_SOURCE_CLAIM")
    pools={}
    for claim in claims:
        key=(claim["origin"],
             claim["giver"] if claim["origin"]=="GIVER_HELD_FOOD"
             else claim["location"])
        pools.setdefault(key,[]).append(claim)
    outcomes=[];changes=[]
    # Plan nutrition across *all* competing sources before any mutation.
    # Two carers cannot each independently raise the same child's body
    # toward one and then sum their isolated gains beyond physiology.
    projected_nutrition={
        aid:_quantity(actor["body"]["nutrition"],"RECIPIENT_NUTRITION")
        for aid,actor in actors.items()}
    for key,items in sorted(pools.items()):
        origin,holder=key
        loc=items[0]["location"]
        pool=_available(world,origin,items[0]["giver"],loc)
        if pool>CAP:
            raise ValueError("PROVISION_POOL_EXCEEDS_CAP")
        # A pantry controller can withhold *accessible* stock without
        # deleting its physical existence. Distinct eligible and restricted
        # claims may coexist against the same site. Only entitled requests
        # compete for the accessible portion; denied claims consume nothing.
        eligible_claims=[
            claim for claim in items if
            origin in ("GIVER_HELD_FOOD","MUTUAL_AID_FOOD") or
            can_draw_shared_food(world,claim["giver"],loc)]
        from .material_conjunction import commons_reserve_model
        reserve_model=commons_reserve_model(world,loc) if origin=='MUTUAL_AID_FOOD' else None
        alloc=_allocate_commons_with_reserve(pool,eligible_claims,reserve_model)
        unrestricted={c['id']:v for c,v in _allocate(pool,eligible_claims)} if reserve_model else {}
        allowed_amounts={claim["id"]:amount for claim,amount in alloc}
        delivered=sum(allowed_amounts.values(),Decimal(0))
        changes.append((key,pool-delivered))
        for claim in sorted(items,key=lambda x:x["id"]):
            amount=allowed_amounts.get(claim["id"],Decimal(0))
            denied=(origin=="SHARED_SITE_FOOD" and
                    not can_draw_shared_food(world,claim["giver"],loc))
            requested=Decimal(claim["requested_units"])
            shortage=requested-amount
            reserve_difference=max(Decimal(0),unrestricted.get(claim['id'],amount)-amount)
            # Provisional physiology: max 0.02 body nutrition per unit. It
            # does NOT certify a diet or infer hunger satisfaction from hours.
            recipient=claim["recipient"]
            nominal=min(Decimal("0.50"),amount*Decimal("0.02")).quantize(UNIT)
            outcomes.append({
                "id":stable_id("material_feeding_period",{
                    "claim":claim["id"],"delivery":str(amount),
                    "start":start,"days":days}),
                "claim_ref":claim["id"],
                "source_ref":claim["source_ref"],
                **({'managed_dependent_care_grant_ref':claim['managed_dependent_care_grant_ref']} if claim.get('managed_dependent_care_grant_ref') else {}),
                "giver":claim["giver"],"recipient":claim["recipient"],
                "location":claim["location"],"origin":origin,
                "start_clock":start,"end_clock":start+days,
                "requested_food_units":float(requested),
                "consumed_food_units":float(amount),
                "uncovered_food_units":float(shortage),
                "uncovered_due_to_institutional_rights_units":(
                    float(requested) if denied else 0.0),
                "uncovered_due_to_material_shortage_units":(
                    0.0 if denied else float(shortage-reserve_difference)),
                **({'commons_reserve_basis':copy(reserve_model),
                    'uncovered_due_to_reserved_allocation_units':float(reserve_difference),
                    'comparison_to_unrestricted_proportional_rule_not_lived_loss':True} if reserve_model else {}),
                "physical_stock_was_present_but_inaccessible":(
                    bool(denied and pool>0)),
                "modeled_labor_hours":claim["modeled_labor_hours"],
                "nominal_recipient_nutrition_gain_model":float(nominal),
                "actual_recipient_nutrition_gain":0.0,
                "nutrition_allocation_policy":"PROPORTIONAL_SIMULTANEOUS_BODILY_CAPACITY_R1",
                **({'supplemental_feeding_basis':copy(supplemental[claim['source_ref']])}
                   if claim['source_ref'] in supplemental else {}),
                "material_status":(
                    "OWN_PROVISION_COVERED_SUPPLEMENT" if requested==0 and claim['source_ref'] in supplemental else
                    "INSTITUTIONAL_RIGHTS_DENIED" if denied else
                    "UNPROVISIONED_RESERVED_ALLOCATION" if amount==0 and reserve_difference>0 else
                    "FULLY_PROVISIONED" if shortage==0 else
                    "PARTIALLY_PROVISIONED" if amount>0 else
                    "UNPROVISIONED_NO_AVAILABLE_FOOD"),
                **({"self_meal":True,"own_reproduction_time":"ACCOUNTED_IN_FINITE_TIME"}
                   if claim.get("self_meal") else
                   {"caregiver_effort":"ACCOUNTED_IN_FINITE_TIME",
                    "failure_is_not_evidence_of_caregiver_unwillingness":True}),
                "no_individually_witnessed_meals":True,
                "no_actor_causal_comprehension_inferred":True,
                "policy":"PROPORTIONAL_DECLARED_CLAIMS_R1",
                "grade":"SOURCEFREE_QUALIFIED_MATERIAL_PROVISIONING"})
    # Verify actual material delivery, not just the standing EAT source,
    # before any world/body change. Qualified plan must survive settlement.
    for plan in supplemental.values():
        own=[r for r in outcomes if r['claim_ref'] in plan['own_meal_claim_refs']]
        if (len(own)!=len(plan['own_meal_claim_refs']) or
                any(not r.get('self_meal') or r['recipient']!=plan['recipient'] for r in own) or
                sum((Decimal(str(r['consumed_food_units'])) for r in own),Decimal(0))!=Decimal(str(plan['qualified_own_food_delivery_units']))):
            raise ValueError('SUPPLEMENTAL_FEEDING_ACTUAL_OWN_DELIVERY_MISMATCH')
        receipt=next(r for r in outcomes if r['claim_ref']==plan['claim_ref'])
        receipt['supplemental_feeding_basis']['actual_own_meal_period_refs']=[r['id'] for r in own]
    # An unordered aggregate period provides no evidence that the first
    # iterated source fed first. Allocate limited bodily headroom among
    # simultaneous modeled effects, separately from physical food delivery.
    by_recipient={}
    for row in outcomes:
        by_recipient.setdefault(row["recipient"],[]).append(row)
    for recipient,rows in by_recipient.items():
        claims=[{"id":x["id"],"requested_units":str(x["nominal_recipient_nutrition_gain_model"])}
                for x in rows]
        gains={q["id"]:v for q,v in _allocate(Decimal(1)-projected_nutrition[recipient],claims)}
        for row in rows:
            row["actual_recipient_nutrition_gain"]=float(gains.get(row["id"],Decimal(0)))
        projected_nutrition[recipient]+=sum(gains.values(),Decimal(0))
    # Validate the entire settlement first, then apply exact material
    # conservation and nutrition as one transaction.
    for key,nextstock in changes:
        origin,holder=key
        if origin=="GIVER_HELD_FOOD":
            old=world.setdefault("holdings",{}).setdefault(
                holder,{}).get("food",0)
        elif origin=="MUTUAL_AID_FOOD":
            old=world["sites"][holder].get("mutual_aid_food",0)
        else:
            old=world["sites"][holder]["food"]
        _quantity(old,"FOOD_BEFORE_SETTLEMENT")
        _quantity(float(nextstock),"FOOD_AFTER_SETTLEMENT")
    for recipient,final in projected_nutrition.items():
        _quantity(float(final),"RECIPIENT_AFTER_SETTLEMENT")
    for key,nextstock in changes:
        origin,holder=key
        if origin=="GIVER_HELD_FOOD":
            world["holdings"][holder]["food"]=float(nextstock)
        elif origin=="MUTUAL_AID_FOOD":
            world["sites"][holder]["mutual_aid_food"]=float(nextstock)
        else:
            world["sites"][holder]["food"]=float(nextstock)
    for recipient,final in projected_nutrition.items():
        actors[recipient]["body"]["nutrition"]=float(final)
    # Same stock competition and nutrition capacity, distinct historical
    # meaning: self-reproduction must never fabricate a caregiver relation.
    world.setdefault("material_provisioning_periods",[]).extend(
        row for row in outcomes if not row.get("self_meal"))
    from .co_regulation_history import conserve_received_period_provision
    for row in outcomes:
        if row.get("self_meal"):
            world.setdefault("material_self_meal_periods",[]).append(row)
        else:
            conserve_received_period_provision(actors[row["recipient"]],row)
    return outcomes


def qualify_period_purchase(world,actors,process,start,days):
    """Exact actor-local market course; never an invented seller."""
    from .world import _effective_material_controller,_cash_amount
    a=process.get("actor");loc=process.get("location")
    from .routine_sources import ADULT_TRIAL_CLASS,adult_trial_envelope_matches
    grade=(process.get("source_registry_confirmation") or {}).get("source_grade")
    trial=grade==ADULT_TRIAL_CLASS and adult_trial_envelope_matches(world,process)
    if (process.get("kind")!=PURCHASE_KIND
            or (grade!="SOURCEFREE_ACTOR_LIVED_ROUTINE_PROPOSAL" and not trial)
            or a not in actors or world.get("positions",{}).get(a)!=loc
            or actors[a].get("location")!=loc or loc not in world["sites"]
            or process.get("supply_origin")!="SITE_MARKET_PURCHASE"):
        raise ValueError("PURCHASE_PERIOD_UNQUALIFIED_COURSE")
    site=world["sites"][loc]
    seller,error=_effective_material_controller(world,loc,site)
    if error or seller is None or seller==a or seller!=process.get("market_seller"):
        raise ValueError("PURCHASE_PERIOD_UNQUALIFIED_SELLER")
    if not any(p.get("id")==process.get("routine_project_ref") and
               p.get("status","active")=="active" and "BUY_FOOD" in p.get("means",[])
               for p in actors[a].get("projects",[])):
        raise ValueError("PURCHASE_PERIOD_NO_OWN_PROJECT")
    price=Decimal(str(_cash_amount(site.get("food_price",1.),"PURCHASE_PERIOD_PRICE")))
    _cash_amount(world["accounts"].get(a,0),"PURCHASE_PERIOD_BUYER_CASH")
    _cash_amount(world["accounts"].get(seller,0),"PURCHASE_PERIOD_SELLER_CASH")
    _quantity(site.get("food",0),"PURCHASE_PERIOD_STOCK")
    _quantity(world.get("holdings",{}).get(a,{}).get("food",0),"PURCHASE_PERIOD_HOLDINGS")
    daily=_quantity(process.get("food_units_per_active_day"),"PURCHASE_DAILY_FOOD",positive=True)
    qty=(daily*Decimal(str(process["provisional_exposure_fraction"]))*Decimal(days)).quantize(UNIT)
    if qty<=0:raise ValueError("PURCHASE_PERIOD_ZERO_REQUEST")
    return {"id":stable_id("aggregate_purchase_claim",{"source":process["source_ref"],"start":start,"days":days}),
            "source_ref":process["source_ref"],"buyer":a,"seller":seller,"location":loc,
            "price":price,"requested":qty,"modeled_hours":round(process["hours_per_active_day"]*
                process["provisional_exposure_fraction"]*days,5)}


def settle_period_purchases(world,actors,allocation,opening_cash,*,reserve=None):
    """End-of-interval replenishment, not a fictional daily economy.

    Prior wage/provisioning settlements cannot finance retroactive purchases:
    use at most opening cash AND cash still held, and remaining physical stock.
    New food cannot retroactively provision this interval. Simultaneous
    affordable demand uses the existing proportional stock allocator.
    """
    from .world import _cash_amount,_exact_material_delta
    start=allocation["start_clock"];days=allocation["days"]
    claims=[qualify_period_purchase(world,actors,p,start,days)
            for p in allocation["qualified"] if p["kind"]==PURCHASE_KIND]
    if not claims:return []
    if len({q["buyer"] for q in claims})!=len(claims):
        raise ValueError("PURCHASE_PERIOD_COMPETING_BUYER_COURSES")
    pools={};affordable={};released_budgets={};ordinary_budgets={}
    contingent_refs={p['source_ref'] for p in allocation['qualified'] if p['kind']==PURCHASE_KIND and p.get('contingent_on_guardian_release')}
    ordinary_refs={p['source_ref'] for p in allocation['qualified'] if p['kind']==PURCHASE_KIND and p.get('ordinary_own_course_option_ref')}
    for q in claims:
        a=q["buyer"];cash=Decimal(str(min(
            _cash_amount(opening_cash.get(a,0),"PURCHASE_OPENING_CASH"),
            _cash_amount(world["accounts"].get(a,0),"PURCHASE_SETTLEMENT_CASH"))))
        cap=q["requested"] if not q["price"] else min(q["requested"],(cash/q["price"]).quantize(UNIT,rounding=ROUND_DOWN))
        affordable[q["id"]]=cap
        if q['source_ref'] in contingent_refs|ordinary_refs:
            budgets=released_budgets if q['source_ref'] in contingent_refs else ordinary_budgets
            budgets[q['id']]={'opening_cash':_cash_amount(opening_cash.get(a,0),'PURCHASE_OPENING_CASH'),
                'cash_before_purchase_settlement':_cash_amount(world['accounts'].get(a,0),'PURCHASE_SETTLEMENT_CASH'),
                'eligible_cash':float(cash)}
        pools.setdefault(q["location"],[]).append({"id":q["id"],"requested_units":str(cap)})
    transfers={};stocks={};holdings={};out=[]
    for loc,requests in sorted(pools.items()):
        pool=_quantity(world["sites"][loc].get("food",0),"PURCHASE_PERIOD_STOCK")
        amounts={q["id"]:v for q,v in _allocate(pool,requests)}
        stocks[loc]=pool-sum(amounts.values(),Decimal(0))
        for q in sorted((x for x in claims if x["location"]==loc),key=lambda x:x["id"]):
            amount=amounts.get(q["id"],Decimal(0))
            paid=(amount*q["price"]).quantize(UNIT,rounding=ROUND_UP)
            buyer=q["buyer"];seller=q["seller"]
            transfers[buyer]=transfers.get(buyer,Decimal(0))-paid
            transfers[seller]=transfers.get(seller,Decimal(0))+paid
            holdings[buyer]=_quantity(world.get("holdings",{}).get(buyer,{}).get("food",0),"PURCHASE_HOLDINGS")+amount
            out.append({"id":q["id"],"source_ref":q["source_ref"],"buyer":buyer,"seller":seller,
                "location":loc,"start_clock":start,"end_clock":start+days,
                "requested_food_units":float(q["requested"]),"affordable_food_units":float(affordable[q["id"]]),
                "purchased_food_units":float(amount),"actual_paid_model":float(paid),
                "uncovered_due_to_cash_units":float(q["requested"]-affordable[q["id"]]),
                "uncovered_due_to_stock_units":float(affordable[q["id"]]-amount),
                "unit_price_model":float(q["price"]),"modeled_hours":q["modeled_hours"],
                **({"released_time_purchase_basis":{**released_budgets[q["id"]],"remaining_stock_before_pool":float(pool)}} if q["id"] in released_budgets else {}),
                **({"ordinary_own_purchase_basis":{**ordinary_budgets[q["id"]],"remaining_stock_before_pool":float(pool)}} if q["id"] in ordinary_budgets else {}),
                "policy":"OPENING_CASH_REMAINING_STOCK_END_BOUNDARY_R1",
                "not_available_for_same_period_provisioning":True,
                "not_individually_witnessed_purchase_events":True,"grade":GRADE})
    cash_after={a:_exact_material_delta(_cash_amount(world["accounts"].get(a,0),"PURCHASE_ACCOUNT"),float(v),"PURCHASE_ACCOUNT_DELTA")
                for a,v in transfers.items()}
    for v in stocks.values():_quantity(float(v),"PURCHASE_FINAL_STOCK")
    for v in holdings.values():_quantity(float(v),"PURCHASE_FINAL_HOLDINGS")
    if sum(transfers.values(),Decimal(0))!=0:raise ValueError("PURCHASE_CASH_NONCONSERVATION")
    for a,v in cash_after.items():world["accounts"][a]=v
    for loc,v in stocks.items():world["sites"][loc]["food"]=float(v)
    for a,v in holdings.items():world.setdefault("holdings",{}).setdefault(a,{})["food"]=float(v)
    for row in out:
        body=actors[row["buyer"]]["body"];before=body["rest"]
        if reserve is None:
            body["rest"]=min(before,round(max(0.,before-row["modeled_hours"]*.00012),5))
            row["own_rest_expenditure_model"]=round(before-body["rest"],5)
        else:
            from .period_reserve import claim_key
            proc=next(p for p in allocation['qualified'] if p['kind']==PURCHASE_KIND
                      and p['actor']==row['buyer'] and p['source_ref']==row['source_ref'])
            claim=reserve['claims'][claim_key(proc)]
            row.update(own_rest_expenditure_model=claim['realized_rest_expenditure_model'],
                       simultaneous_reserve_claim_ref=claim['id'])
    world.setdefault("material_purchase_periods",[]).extend(out)
    # Reuse the same world-owned revenue disposition. Purchase budgets were
    # already fixed from opening cash: the resulting wage payment cannot buy
    # food retroactively in this historical interval.
    from .labor_dependency import settle_arrears_from_sale,ARREARS_POLICY
    for row in sorted(out,key=lambda x:x["id"]):
        regime=world.get("work_regimes",{}).get(row["location"],{})
        if row["seller"]==regime.get("controller") and regime.get("arrears_repayment_policy")==ARREARS_POLICY:
            settle_arrears_from_sale(world,purchase_period_ref=row["id"])
    return out


def visitor_held_food_available(world, giver, location):
    """A human may offer only existing held stock, not another's pantry."""
    person=world.get("neighbor_users",{}).get(giver,{})
    return (person.get("present") is True
            and person.get("location")==location
            and giver not in world.get("positions",{})
            and _quantity(world.get("holdings",{}).get(giver,{}).get(
                "food",0),"VISITOR_HELD_FOOD")>=1)


def current_feeding_sources(world,giver,location,*,self_meal=False):
    """Existing eligible sources, not another person's private stock or a promise.

    A sourcefree local practical power is not a claim of subjective
    recognition of the controller, entitlement under native law, or future
    availability. No stock amount is returned to semantic policy.
    """
    if world.get("positions",{}).get(giver)!=location:
        return []
    site=world.get("sites",{}).get(location)
    if site is None:return []
    out=[]
    if _quantity(world.get("holdings",{}).get(giver,{}).get("food",0),
                 "GIVER_HELD_FOOD")>=1:
        out.append("GIVER_HELD_FOOD")
    if commons_draw_available(world,location,self_meal=self_meal)>=1:
        out.append("MUTUAL_AID_FOOD")
    if (site.get("shared_household_food") is True
            and site.get("provisioning_rule")=="PROPORTIONAL_DECLARED_CLAIMS_R1"
            and can_draw_shared_food(world,giver,location)
            and _quantity(site.get("food",0),"HOUSEHOLD_FOOD")>=1):
        out.append("SHARED_SITE_FOOD")
    return out


def offer_feeding_source_alternatives(world,access,option):
    """Refine existing addressed FEED alternatives, never create a new end.

    Keep legacy action-only and previously issued option IDs unchanged. A
    selected source is a different materially consequential means, even when
    the same FEED operation and recipient are held fixed.
    """
    if option.get("action")!="FEED" or "FEED" not in access.affordances:
        return []
    sources=current_feeding_sources(world,access.actor,access.location)
    if len(sources)<2:return []
    peers={c.get("source_actor") for c in access.cues
           if c.get("kind")=="coactor_present"}
    out=[]
    for base in option.get("practical_alternatives",[]):
        target=base.get("world_request",{}).get("addressed_party_ref")
        if target not in peers or target==access.actor:continue
        for source in sources:
            row=copy(base)
            row.update(option_id=stable_id("feeding_source_option",{
                "base":base["option_id"],"actor":access.actor,
                "clock":access.world_clock,"recipient":target,"source":source}),
                grounds_status="PRESENT_FEEDING_SOURCE_ALTERNATIVE",
                source_base_option_ref=base["option_id"],
                source_base_grounds_status=base.get("grounds_status"),
                selected_feeding_source=source,
                no_future_availability_or_recipient_appraisal_inferred=True)
            out.append(row)
    return out


def offer_self_meal_source_alternatives(world,access,option):
    """Self-reproduction can compete with other lives for the same food.

    Refine the existing unaddressed EAT choice; no new appetite, consent,
    project or assumption of ownership. Reuse R37's qualified stock reader.
    Only multiple real sources warrant a new alternative, preserving legacy
    default IDs and avoiding unnecessary semantic expansion.
    """
    if option.get("action")!="EAT":return []
    sources=[s for s in current_feeding_sources(world,access.actor,access.location,self_meal=True)
             if s!="SHARED_SITE_FOOD" or access.location=="home"]
    if len(sources)<2:return []
    out=[]
    for base in option.get("practical_alternatives",[]):
        request=base.get("world_request",{})
        if (request.get("operation")!="EAT" or request.get("addressed_party_ref") is not None
                or request.get("material_object_ref") is not None):continue
        for source in sources:
            row=copy(base)
            row.update(option_id=stable_id("self_meal_source",{
                "base":base["option_id"],"actor":access.actor,"clock":access.world_clock,
                "source":source}),
                grounds_status="PRESENT_SELF_MEAL_SOURCE_ALTERNATIVE",
                source_base_option_ref=base["option_id"],
                source_base_grounds_status=base.get("grounds_status"),
                selected_self_meal_source=source,
                no_other_person_stock_or_future_availability_inferred=True)
            out.append(row)
    return out


def settle_selected_self_meal(world,actor,location,source,selection_source):
    """Debit precisely the chosen source, never fall through to another.

    The existing EAT body owner applies nourishment only on actual success.
    Return an objective audit receipt; no spectator is entitled to the
    source's balance or the actor's motive. No separate material store.
    """
    if (selection_source!="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE"
            or type(source) is not str or source not in ORIGINS
            or (source=="SHARED_SITE_FOOD" and location!="home")
            or source not in current_feeding_sources(world,actor,location,self_meal=True)):
        return "BLOCKED","SELECTED_SELF_MEAL_SOURCE_UNAVAILABLE",None
    before=_available(world,source,actor,location)
    after=before-Decimal(1)
    if source=="GIVER_HELD_FOOD":
        world["holdings"][actor]["food"]=float(after)
        outcome="ATE_OWNED_FOOD"
    elif source=="MUTUAL_AID_FOOD":
        world["sites"][location]["mutual_aid_food"]=float(after)
        outcome="ATE_INDEPENDENT_FOOD_COMMONS"
    else:
        world["sites"][location]["food"]=float(after)
        outcome="ATE_SHARED_HOUSEHOLD_FOOD"
    receipt={"id":stable_id("selected_self_meal",{"world":world["id"],
        "actor":actor,"clock":world["clock"]+1,"location":location,"source":source}),
        "actor":actor,"clock":world["clock"]+1,"location":location,
        "food_source":source,"pool_holder":actor if source=="GIVER_HELD_FOOD" else location,
        "pool_before":float(before),"pool_after":float(after),"consumed_units":1,
        "other_person_need_or_actor_intention_not_inferred":True,"grade":GRADE}
    if source=="MUTUAL_AID_FOOD":
        from .material_conjunction import commons_reserve_model
        model=commons_reserve_model(world,location)
        if model is not None:receipt["objective_commons_reserve_basis"]=model
    return "PERFORMED",outcome,receipt


def perform_one_actual_feeding(world,actors,giver,recipient,location,
                               actor_selection_source='UNKNOWN_NOT_ISSUED',
                               *, qualified_human_offer_ref=None, selected_food_source=None):
    """One independently authored, actual FEED transfers a full food unit.

    No infant duty or assumed caregiver motive. This operation belongs to
    the world action resolver, not to the simulated child's self-understanding.
    """
    human_offer=(qualified_human_offer_ref is not None)
    if human_offer and (type(qualified_human_offer_ref) is not str
            or not qualified_human_offer_ref or giver in actors
            or not visitor_held_food_available(world,giver,location)):
        return {"status":"BLOCKED","outcome":"NO_QUALIFIED_HUMAN_HELD_FOOD",
                "material_feeding_ref":None}
    if (recipient not in actors or giver==recipient
            or location not in world.get("sites",{})
            or (not human_offer and (giver not in actors
                or world.get("positions",{}).get(giver)!=location
                or actors[giver].get("location")!=location))
            or world.get("positions",{}).get(recipient)!=location
            or actors[recipient].get("location")!=location):
        return {"status":"BLOCKED","outcome":"RECIPIENT_NOT_PRESENT",
                "material_feeding_ref":None}
    from .dependent_care import managed_care_permission
    permission,grant=(True,None) if human_offer else managed_care_permission(world,giver,recipient,location)
    if not permission:
        return {'status':'BLOCKED','outcome':'MANAGED_DEPENDENT_CARE_NOT_AUTHORIZED','material_feeding_ref':None}
    from .material_conjunction import evaluate_material_conjunction
    gate=evaluate_material_conjunction(world,giver,location,'FEED',recipient_ref=recipient)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):
        return {"status":"BLOCKED","outcome":"FEED_GATE_NOT_ALLOWED","material_feeding_ref":None}
    held=_quantity(world.get("holdings",{}).get(
        giver,{}).get("food",0),"GIVER_HELD_FOOD")
    if selected_food_source is not None:
        if (human_offer or actor_selection_source!=
                "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE"
                or type(selected_food_source) is not str
                or selected_food_source not in ORIGINS
                or selected_food_source not in current_feeding_sources(world,giver,location)):
            return {"status":"BLOCKED","outcome":"SELECTED_FEEDING_SOURCE_UNAVAILABLE",
                    "material_feeding_ref":None}
        origin=selected_food_source
        next_food=_available(world,origin,giver,location)-Decimal(1)
    elif held>=1:
        origin="GIVER_HELD_FOOD"
        next_food=held-Decimal(1)
    elif human_offer:
        return {"status":"BLOCKED","outcome":"NO_QUALIFIED_HUMAN_HELD_FOOD",
                "material_feeding_ref":None}
    else:
        # A collectively built store is not the controller's original pantry
        # and does not inherit that pantry's unilateral title.
        commons=commons_draw_available(world,location,self_meal=False)
        if commons>=1:
            origin="MUTUAL_AID_FOOD"
            next_food=commons-Decimal(1)
        else:
            if not world["sites"][location].get("shared_household_food",False):
                return {"status":"BLOCKED",
                        "outcome":"NO_AUTHORIZED_FEEDING_STOCK",
                        "material_feeding_ref":None}
            if not can_draw_shared_food(world,giver,location):
                return {"status":"BLOCKED",
                        "outcome":"HOUSEHOLD_FOOD_ACCESS_RESTRICTED",
                        "material_feeding_ref":None}
            site_food=_quantity(world["sites"][location].get("food",0),
                                "HOUSEHOLD_FOOD")
            if site_food<1:
                return {"status":"BLOCKED",
                        "outcome":"NO_MATERIAL_FOOD_TO_GIVE",
                        "material_feeding_ref":None}
            if world["sites"][location].get("provisioning_rule")!=(
                    "PROPORTIONAL_DECLARED_CLAIMS_R1"):
                raise ValueError("FEED_UNQUALIFIED_SHARED_MATERIAL_RULE")
            origin="SHARED_SITE_FOOD"
            next_food=site_food-Decimal(1)
    body=actors[recipient]["body"]
    nutrition=_quantity(body.get("nutrition"),"RECIPIENT_NUTRITION")
    proposed=min(Decimal(1),nutrition+Decimal("0.12"))
    after=proposed.quantize(UNIT)
    identity=stable_id("independently_performed_feeding",{
        "world":world["id"],"clock":world["clock"]+1,
        "giver":giver,"recipient":recipient,"origin":origin})
    # Material effect and bodily result computed before either source changes.
    if origin=="GIVER_HELD_FOOD":
        world.setdefault("holdings",{}).setdefault(giver,{})[
            "food"]=float(next_food)
    elif origin=="MUTUAL_AID_FOOD":
        world["sites"][location]["mutual_aid_food"]=float(next_food)
    else:
        world["sites"][location]["food"]=float(next_food)
    body["nutrition"]=float(after)
    receipt={
        "id":identity,"clock":world["clock"]+1,
        "giver":giver,"recipient":recipient,"site":location,
        "food_source":origin,"food_consumed":1,
        "nutrition_before":float(nutrition),
        "nutrition_after":float(after),
        "nutrition_effect":float(after-nutrition),
        "actor_selection_source":actor_selection_source,
        "actor_independently_selected_this_attempt":(
            actor_selection_source==
            "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE"),
        "external_action_not_actor_motive":(
            actor_selection_source=="INJECTED_NOT_NATIVE_ACTOR_CHOICE"),
        "co_presence_not_future_consent":True,
        "caregiver_intent_or_love":"NOT_INFERRED",
        "not_compressed_fiction":True,
        "grade":GRADE}
    if grant:receipt["managed_dependent_care_grant_ref"]=grant
    if any(r.get("target_recipient_ref")==recipient for r in gate.get("evaluations",[])):
        receipt["objective_particular_recipient_gate_readset"]=copy(gate["readset"])
    if origin=="MUTUAL_AID_FOOD":
        from .material_conjunction import commons_reserve_model
        model=commons_reserve_model(world,location)
        if model is not None:receipt["objective_commons_reserve_basis"]=model
    if selected_food_source is not None:
        receipt.update(explicit_actor_selected_food_source=selected_food_source,
                       food_pool_holder=(giver if origin=="GIVER_HELD_FOOD" else location),
                       food_pool_before=float(next_food+Decimal(1)),
                       food_pool_after=float(next_food),
                       no_counterfactual_lost_wage_or_motive_inferred=True)
    if human_offer:
        receipt.update(human_authored_offer_ref=qualified_human_offer_ref,
                       actor_independently_selected_this_attempt=False,
                       human_authored_offer_not_actor_selection=True,
                       recipient_independently_accepted=True)
    world.setdefault("material_feeding_events",[]).append(receipt)
    world.setdefault("social_reproductive_labor",[]).append({
        "id":identity+":labor","giver":giver,"recipient":recipient,
        "site":location,"clock":world["clock"]+1,
        "work_kind":"DIRECT_MATERIAL_FEEDING",
        "material_feed_ref":identity,
        "caregiver_bodily_cost":("HUMAN_BODILY_COST_NOT_MODELED"
                              if human_offer else "PHYSICAL_ACTION_FEED"),
        "grade":GRADE})
    return {"status":"PERFORMED","outcome":"MATERIAL_FOOD_GIVEN",
            "material_feeding_ref":identity}


# A finite institutional food-production model. Generic material stock is an
# explicitly authored input to this particular process, not food or money.
# The same contract governs detailed labor and aggregate labor. It never
# supplies worker consent, title, an extra wage, a personally lived event or
# a nutritional benefit merely because output exists.
FOOD_PRODUCTION_POLICY = 'SOURCEFREE_FINITE_STOCK_TO_FOOD_R1'
PROSPECTIVE_FOOD_PRODUCTION_POLICY='SOURCEFREE_PROSPECTIVE_STOCK_TO_FOOD_R1'
RECOVERY_PRODUCTION_POLICY = 'SOURCEFREE_FINITE_STOCK_TO_RECOVERY_R1'


def food_production_contract(world, location):
    from .world import _effective_material_controller
    from .types import digest
    site=world['sites'][location]
    model=site.get('food_production')
    histories=[r['food_production'] for r in world.get('material_claims',[])
               if r.get('site')==location and 'food_production' in r]
    histories += [r['food_production'] for r in world.get('wage_labor_periods',[])
                  if r.get('site')==location and 'food_production' in r]
    posted=[q for q in world.get('posted_food_production_sources',[]) if q.get('location')==location]
    if model is None:
        if histories or posted:raise ValueError('FOOD_PRODUCTION_CHARTER_MISSING')
        return None
    controller,error=_effective_material_controller(world,location,site)
    fields={'id','source_ref','controller','policy','effective_from','units_per_work_beat','units_per_work_hour'}
    if (type(model) is not dict or set(model)!=fields or error or not controller
            or controller!=model.get('controller') or model.get('policy')!=FOOD_PRODUCTION_POLICY
            or any(type(model.get(k)) is not str or not model[k] for k in ('id','source_ref'))
            or type(model.get('effective_from')) is not int or model['effective_from']<0
            or site.get('earned_material_use') is not None):
        raise ValueError('FOOD_PRODUCTION_INVALID_CHARTER')
    for key in ('units_per_work_beat','units_per_work_hour'):
        if _quantity(model[key],key,positive=True)>Decimal(16):
            raise ValueError('FOOD_PRODUCTION_RATE_OUT_OF_BOUNDS')
    if any(row.get('charter_digest')!=digest(model) for row in histories):
        raise ValueError('FOOD_PRODUCTION_CHARTER_DIVERGENCE')
    if posted:
        if len(posted)!=1:raise ValueError('FOOD_PRODUCTION_MULTIPLE_POSTED_SOURCES')
        q,=posted;spec=q.get('spec')
        if (type(spec) is not dict or set(spec)!={'policy','source_ref','at_world_clock','location','contract'}
                or spec['policy']!=PROSPECTIVE_FOOD_PRODUCTION_POLICY or spec['location']!=location
                or spec['contract']!=model or spec['source_ref']!=model['source_ref']
                or type(spec['at_world_clock']) is not int
                or not 0<=spec['at_world_clock']<=min(world['clock'],model['effective_from'])
                or model['effective_from']>spec['at_world_clock']+3650
                or q.get('spec_digest')!=digest(spec) or q.get('contract_digest')!=digest(model)
                or q.get('id')!=stable_id('posted_food_production',{k:v for k,v in q.items() if k!='id'})
                or q.get('no_inventory_or_work_or_wage_right_inferred') is not True):
            raise ValueError('FOOD_PRODUCTION_POSTED_SOURCE_DIVERGENCE')
    return model


def post_sourcefree_food_production(world,spec):
    """Current-cut entrance to the incumbent controlled food conversion.

    Installs only explicit future/current production terms. Existing
    controller, wage authority, food price, stock and food are unchanged.
    No retroactive work, seller creation or input/output replenishment.
    """
    from .types import digest
    fields={'policy','source_ref','at_world_clock','location','contract'}
    if type(spec) is not dict or set(spec)!=fields or spec['policy']!=PROSPECTIVE_FOOD_PRODUCTION_POLICY:
        raise ValueError('FOOD_PRODUCTION_INVALID_POSTING')
    loc=spec['location'];start=spec['at_world_clock'];source=spec['source_ref'];contract=spec['contract']
    if (type(loc) is not str or loc not in world['sites'] or type(start) is not int
            or type(source) is not str or not source.strip() or len(source)>160
            or type(contract) is not dict or contract.get('source_ref')!=source
            or type(contract.get('effective_from')) is not int or not 0<=start<=contract['effective_from']<=start+3650):
        raise ValueError('FOOD_PRODUCTION_INVALID_POSTING_TERMS')
    basis={'location':loc,'spec':copy(spec),'spec_digest':digest(spec),'contract_digest':digest(contract),
           'no_inventory_or_work_or_wage_right_inferred':True,'grade':GRADE}
    row={**basis,'id':stable_id('posted_food_production',basis)}
    prior=[q for q in world.get('posted_food_production_sources',[]) if q.get('location')==loc
           or (q.get('spec') or {}).get('source_ref')==source]
    if prior:
        if prior!=[row] or food_production_contract(world,loc)!=contract:raise ValueError('FOOD_PRODUCTION_CONFLICTING_REPLAY')
        return {'status':'ALREADY_POSTED','source':copy(row)}
    if start!=world['clock']:raise ValueError('FOOD_PRODUCTION_NOT_CURRENT_CUT')
    site=world['sites'][loc]
    if (material_conversion_contract(world,loc) is not None or controllerless_stock_contract(world,loc) is not None
            or 'food_production' in site or 'recovery_production' in site):
        raise ValueError('FOOD_PRODUCTION_EXISTING_CONVERSION')
    _quantity(site.get('stock',0),'POSTED_FOOD_OPENING_STOCK')
    _quantity(site.get('food',0),'POSTED_FOOD_OPENING_FOOD')
    staged={**world,'sites':{**world['sites'],loc:{**site,'food_production':copy(contract)}},
            'posted_food_production_sources':copy(world.get('posted_food_production_sources',[]))+[row]}
    if material_conversion_contract(staged,loc)!=contract:raise ValueError('FOOD_PRODUCTION_POSTING_UNQUALIFIED')
    world['sites'][loc]['food_production']=copy(contract)
    world.setdefault('posted_food_production_sources',[]).append(row)
    return {'status':'POSTED_SOURCEFREE','source':copy(row)}


def recovery_production_contract(world,location):
    from .world import _effective_material_controller
    from .types import digest
    from .bodily_vulnerability import contracts
    site=world['sites'][location];model=site.get('recovery_production')
    histories=[r['recovery_production'] for table in ('material_claims','wage_labor_periods')
               for r in world.get(table,[]) if r.get('site')==location and 'recovery_production' in r]
    if model is None:
        if histories:raise ValueError('RECOVERY_PRODUCTION_CHARTER_MISSING')
        return None
    controller,error=_effective_material_controller(world,location,site)
    fields={'id','source_ref','controller','policy','effective_from','units_per_work_beat','units_per_work_hour'}
    if (type(model) is not dict or set(model)!=fields or error or not controller
            or controller!=model.get('controller') or model.get('policy')!=RECOVERY_PRODUCTION_POLICY
            or any(type(model.get(k)) is not str or not model[k] for k in ('id','source_ref'))
            or type(model.get('effective_from')) is not int or model['effective_from']<0
            or site.get('earned_material_use') is not None or site.get('food_production') is not None
            or location not in contracts(world)[1]):raise ValueError('RECOVERY_PRODUCTION_INVALID_CHARTER')
    for key in ('units_per_work_beat','units_per_work_hour'):
        if _quantity(model[key],key,positive=True)>Decimal(16):raise ValueError('RECOVERY_PRODUCTION_RATE_OUT_OF_BOUNDS')
    if any(row.get('charter_digest')!=digest(model) for row in histories):raise ValueError('RECOVERY_PRODUCTION_CHARTER_DIVERGENCE')
    return model


def material_conversion_contract(world,location):
    # One actual input pool and one product per work charter, no double credit.
    food=food_production_contract(world,location);recovery=recovery_production_contract(world,location)
    return food or recovery


def food_production_boundaries(world,start,end):
    out=[]
    for loc in sorted(world['sites']):
        model=material_conversion_contract(world,loc)
        if model and start<model['effective_from']<=end:
            out.append((model['effective_from'],model['id']))
    return sorted(out)


def _food_production_rows(world, location, model, claims, *, aggregate):
    from .types import digest
    from .world import _exact_material_delta
    site=world['sites'][location]
    stock=_quantity(site.get('stock',0),'PRODUCTION_OPENING_INPUTS')
    recovery=model['policy']==RECOVERY_PRODUCTION_POLICY
    kind='recovery' if recovery else 'food';commodity='recovery_stock' if recovery else 'food'
    food=_quantity(site.get(commodity,0),'PRODUCTION_OPENING_OUTPUT')
    if len({r['id'] for r in claims})!=len(claims):raise ValueError('FOOD_PRODUCTION_DUPLICATE_LABOR')
    assigned={r['id']:v for r,v in _allocate(stock,claims)}
    total=sum(assigned.values(),Decimal(0))
    after_stock=_exact_material_delta(float(stock),-float(total),'FOOD_PRODUCTION_INPUT_DEBIT')
    after_food=_exact_material_delta(float(food),float(total),'FOOD_PRODUCTION_OUTPUT_CREDIT')
    _quantity(after_stock,'PRODUCTION_FINAL_INPUTS');_quantity(after_food,'PRODUCTION_FINAL_FOOD')
    rows={}
    for claim in sorted(claims,key=lambda r:r['id']):
        requested=Decimal(claim['requested_units']);actual=assigned.get(claim['id'],Decimal(0))
        rows[claim['id']]={'id':stable_id(kind+'_production',{'labor':claim['id'],'charter':digest(model)}),
            'labor_ref':claim['id'],'charter_ref':model['id'],'charter_digest':digest(model),
            'controller':model['controller'],'site':location,'worker':claim['worker'],
            'requested_'+kind+'_units':float(requested),'stock_input_consumed':float(actual),
            kind+'_output_units':float(actual),'input_shortfall_units':float(requested-actual),
            'opening_site_stock':float(stock),'closing_site_stock':after_stock,
            'opening_site_'+commodity:float(food),'closing_site_'+commodity:after_food,
            'simultaneous_labor_claims':len(claims),'output_not_worker_title_or_nutrition':True,
            'aggregate_not_individual_work_events':aggregate,'grade':GRADE}
    return {'site':location,'stock_before':float(stock),commodity+'_before':float(food),
            'stock_after':after_stock,commodity+'_after':after_food,'rows':rows,
            **({'output_commodity':commodity} if recovery else {})}


def plan_detailed_food_production(world,location,worker):
    model=material_conversion_contract(world,location)
    if model is None or world['clock']<model['effective_from']:return None
    if model['controller']==worker:raise ValueError('FOOD_PRODUCTION_REQUIRES_INDEPENDENT_EMPLOYER')
    labor=stable_id('detailed_recovery_work' if model['policy']==RECOVERY_PRODUCTION_POLICY else 'detailed_food_work',{'world':world['id'],'clock':world['clock']+1,'worker':worker,'site':location})
    return _food_production_rows(world,location,model,[{'id':labor,'worker':worker,
        'requested_units':str(_quantity(model['units_per_work_beat'],'BEAT_RATE',positive=True))}],aggregate=False)


def commit_food_production(world,plan):
    site=world['sites'][plan['site']]
    commodity=plan.get('output_commodity','food')
    if commodity not in ('food','recovery_stock') or site.get('stock',0)!=plan['stock_before'] or site.get(commodity,0)!=plan[commodity+'_before']:
        raise ValueError('FOOD_PRODUCTION_INTERVENING_INVENTORY_WRITE')
    site['stock']=plan['stock_after'];site[commodity]=plan[commodity+'_after']
    return plan['rows']


def settle_period_food_production(world, wages, allocation):
    """One simultaneous settlement after purchases/provisioning. Current
    output cannot feed or finance that same unobserved period retroactively.
    Labor and wage claims already settled; a shortage does not erase them.
    """
    start=allocation['start_clock'];end=start+allocation['days']
    if world['clock']!=start:raise ValueError('FOOD_PRODUCTION_WRONG_PERIOD')
    if any(start<t<end for t,_ in food_production_boundaries(world,start,end)):
        raise ValueError('FOOD_PRODUCTION_SPLIT_AT_CHARTER_ACTIVATION')
    pools={};by_ref={};models={}
    for w in wages:
        if w.get('contribution_operation')=='SING':continue
        loc=w['site'];model=material_conversion_contract(world,loc)
        if model is None or start<model['effective_from']:continue
        if (w['start_clock'],w['end_clock'],w['controller'])!=(start,end,model['controller']):
            raise ValueError('FOOD_PRODUCTION_LABOR_SCOPE_MISMATCH')
        matches=[p for p in allocation['qualified'] if p['kind']=='QUALIFIED_WAGE_LABOR'
                 and p['source_ref']==w['source_ref'] and p['actor']==w['worker'] and p['location']==loc]
        if len(matches)!=1 or w['id'] in by_ref:raise ValueError('FOOD_PRODUCTION_NO_UNIQUE_LABOR')
        p=matches[0]
        hours=Decimal(str(p['hours_per_active_day']))*Decimal(str(p['provisional_exposure_fraction']))*Decimal(allocation['days'])
        if model['policy']==RECOVERY_PRODUCTION_POLICY:hours=Decimal(str(w['modeled_labor_hours']))
        quantity=(hours*Decimal(str(model['units_per_work_hour']))).quantize(UNIT,rounding=ROUND_DOWN)
        _quantity(float(quantity),'PERIOD_OUTPUT_CAPACITY')
        pools.setdefault(loc,[]).append({'id':w['id'],'worker':w['worker'],'requested_units':str(quantity)})
        by_ref[w['id']]=w;models[loc]=model
    plans=[_food_production_rows(world,loc,models[loc],claims,aggregate=True) for loc,claims in sorted(pools.items())]
    refs=[]
    for plan in plans:
        for ref,row in commit_food_production(world,plan).items():
            if plan.get('output_commodity')=='recovery_stock':
                by_ref[ref]['recovery_production']=row
                by_ref[ref]['physical_goods_output']='QUALIFIED_END_BOUNDARY_RECOVERY_CONVERSION'
            else:
                by_ref[ref]['food_production']=row
                by_ref[ref]['physical_goods_output']='QUALIFIED_END_BOUNDARY_FOOD_CONVERSION'
                refs.append(row['id'])
    return refs


def recovery_production_history(world):
    # Reconstruct actual conversion from work claims and simultaneous capacity.

    # The bodily stock reader separately conserves opening output inventory
    # across use, production and institutional supply. No new daily events.
    models={loc:m for loc in world['sites'] if (m:=recovery_production_contract(world,loc)) is not None}
    groups={};now=world['clock'];events=world.get('public_history',[])
    for index,c in enumerate(world.get('material_claims',[]),1):
        if 'worker' not in c:continue
        loc=c.get('site');m=models.get(loc);start=c.get('clock');r=c.get('recovery_production')
        if m is None or type(start) is not int or start<m['effective_from']:
            if r is not None:raise ValueError('RECOVERY_PRODUCTION_UNQUALIFIED_WORK')
            continue
        actual=[e for e in events if e.get('material_claim_ref')==index and e.get('actor')==c['worker']
                and e.get('action')=='WORK' and e.get('status')=='PERFORMED' and e.get('clock')==start+1]
        if len(actual)!=1 or c.get('controller')!=m['controller'] or c['worker']==m['controller'] or start+1>now or type(r) is not dict:
            raise ValueError('RECOVERY_PRODUCTION_ACTUAL_WORK_DIVERGENCE')
        ref=stable_id('detailed_recovery_work',{'world':world['id'],'clock':start+1,'worker':c['worker'],'site':loc})
        groups.setdefault((start+1,loc,False),[]).append(({'id':ref,'worker':c['worker'],'requested_units':str(_quantity(m['units_per_work_beat'],'BEAT_RATE',positive=True))},r))
    for c in world.get('wage_labor_periods',[]):
        loc=c.get('site');m=models.get(loc);start=c.get('start_clock');end=c.get('end_clock');r=c.get('recovery_production')
        if m is None or type(start) is not int or start<m['effective_from']:
            if r is not None:raise ValueError('RECOVERY_PRODUCTION_UNQUALIFIED_PERIOD')
            continue
        if (type(end) is not int or not start<end<=now or c.get('controller')!=m['controller']
                or c['worker']==m['controller'] or type(r) is not dict):raise ValueError('RECOVERY_PRODUCTION_PERIOD_DIVERGENCE')
        q=(_quantity(c['modeled_labor_hours'],'RECOVERY_PRODUCTION_HOURS')*Decimal(str(m['units_per_work_hour']))).quantize(UNIT,rounding=ROUND_DOWN)
        groups.setdefault((end,loc,True),[]).append(({'id':c['id'],'worker':c['worker'],'requested_units':str(q)},r))
    out={}
    for (end,loc,aggregate),rows in sorted(groups.items()):
        if (end,loc) in out:raise ValueError('RECOVERY_PRODUCTION_AMBIGUOUS_BOUNDARY')
        first=rows[0][1];opening=first.get('opening_site_recovery_stock');inputs=first.get('opening_site_stock')
        staged={**world,'sites':{**world['sites'],loc:{**world['sites'][loc],'stock':inputs,'recovery_stock':opening}}}
        expected=_food_production_rows(staged,loc,models[loc],[c for c,_ in rows],aggregate=aggregate)
        if any(expected['rows'].get(c['id'])!=r for c,r in rows):raise ValueError('RECOVERY_PRODUCTION_ALLOCATION_DIVERGENCE')
        out[(end,loc)]={'opening':opening,'closing':expected['recovery_stock_after']}
    return out


# Sourcefree external institutional commitments, not invented daily actors.
# These contracts are objective premises admitted into the existing world.
# Finite inventories, money, distinct legal controllers and actual clock
# boundaries settle the deliveries. No new scheduler or separate writer.
SUPPLY_POLICY='SOURCEFREE_FINITE_INSTITUTIONAL_SUPPLY_R1'
SUPPLY_GRANT_POLICY='SOURCEFREE_FINITE_CONTROLLERLESS_INPUT_GRANT_R1'
SUPPLY_POOL_RELEASE_POLICY='SOURCEFREE_FINITE_CONTROLLERLESS_OUTPUT_ALLOTMENT_R1'
SUPPLY_POOL_TRANSFER_POLICY='SOURCEFREE_FINITE_CONTROLLERLESS_POOL_TRANSFER_R1'
SUPPLY_SHARED_FOOD_ALLOTMENT_POLICY='SOURCEFREE_FINITE_SHARED_FOOD_ALLOTMENT_R1'

# The same simultaneous supply owner governs each noncash relation.
_NONCASH_SUPPLY_FIELDS={
    SUPPLY_GRANT_POLICY:('grant_delivery_claim_units','grant_output_commodity','no_cash_or_buyer','stock_production_input'),
    SUPPLY_POOL_RELEASE_POLICY:('pool_allotment_claim_units','pool_allotment_output_commodity','no_cash_or_supplier_owner','stock'),
    SUPPLY_POOL_TRANSFER_POLICY:('pool_transfer_claim_units','pool_transfer_output_commodity','no_cash_or_either_pool_owner','stock_production_input'),
    SUPPLY_SHARED_FOOD_ALLOTMENT_POLICY:('food_allotment_claim_units','food_allotment_output_commodity','no_cash_or_household_title','food'),
}
_POOL_TRANSFER_BALANCE_FIELDS=frozenset(('pool_transfer_recipient_opening_input','pool_transfer_recipient_closing_input'))
_NONCASH_RECEIPT_FIELDS=frozenset(k for q in _NONCASH_SUPPLY_FIELDS.values() for k in q[:3])|_POOL_TRANSFER_BALANCE_FIELDS

def _supply_destination_commodity(c):
    fields=_NONCASH_SUPPLY_FIELDS.get(c['policy'])
    return fields[3] if fields else c['commodity']



def _supply_receipt_id(world,contract,clock):
    from .types import digest
    return stable_id('institutional_supply',{'world':world['id'],'contract':digest(contract),'clock':clock})


def _supply_due(c,t):
    return c['first_due']<=t<=c['last_due'] and (t-c['first_due'])%c['interval']==0


def _supply_count(c,through):
    return max(0,(min(through,c['last_due'])-c['first_due'])//c['interval']+1)


STOCK_INTERRUPTION_POLICY='SOURCEFREE_FINITE_STOCK_CIRCULATION_INTERRUPTION_R1'
_INTERRUPTION_FIELDS=frozenset(('circulation_interruption_refs','circulation_withheld_units'))


def _stock_interruption_sources(world,contracts):
    """Immutable current-cut world sources, not modified supply charters."""
    from .types import digest
    rows=world.get('stock_circulation_interruptions',[])
    if type(rows) is not list or len(rows)>128:raise ValueError('STOCK_INTERRUPTION_INVALID_ESTATE')
    by_contract={};sources=set()
    for row in rows:
        if type(row) is not dict:raise ValueError('STOCK_INTERRUPTION_INVALID_SOURCE')
        spec=row.get('spec')
        if type(spec) is not dict or set(spec)!={'policy','source_ref','at_world_clock','contract_ref','first_withheld','last_withheld'}:
            raise ValueError('STOCK_INTERRUPTION_INVALID_SPEC')
        source=spec['source_ref'];start=spec['at_world_clock'];first=spec['first_withheld'];last=spec['last_withheld']
        cid=spec['contract_ref']
        if type(cid) is not str or not cid:raise ValueError('STOCK_INTERRUPTION_INVALID_CONTRACT')
        c=contracts.get(cid)
        if (spec['policy']!=STOCK_INTERRUPTION_POLICY or type(source) is not str or not source.strip() or len(source)>160
                or source in sources or any(type(t) is not int for t in (start,first,last))
                or not 0<=start<=world['clock'] or not start<first<=last
                or c is None or c['policy'] not in _NONCASH_SUPPLY_FIELDS
                or not c['first_due']<=first<=last<=c['last_due']
                or _supply_count(c,last)==_supply_count(c,first-1)):
            raise ValueError('STOCK_INTERRUPTION_UNQUALIFIED_TERMS')
        basis={'spec':copy(spec),'spec_digest':digest(spec),'contract_digest':digest(c),
               'not_actor_consent_or_stock_shortfall_or_contract_rewrite':True,'grade':GRADE}
        if row!={**basis,'id':stable_id('stock_circulation_interruption',basis)}:
            raise ValueError('STOCK_INTERRUPTION_SOURCE_DIVERGENCE')
        prior=by_contract.setdefault(cid,[])
        if any(not(last<q['spec']['first_withheld'] or first>q['spec']['last_withheld']) for q in prior):
            raise ValueError('STOCK_INTERRUPTION_OVERLAPPING_TERMS')
        prior.append(row);sources.add(source)
    return by_contract


def _stock_interruption_refs(sources,c,clock):
    return sorted(q['id'] for q in sources.get(c['id'],[])
                  if q['spec']['first_withheld']<=clock<=q['spec']['last_withheld'])


def institutional_supply_contracts(world, *, through=None):
    from .types import digest
    from .institutional_lifecycle import supply_withheld
    from .world import _effective_material_controller
    contracts=world.get('institutional_supply_contracts',[])
    history=world.get('institutional_supply_history',[])
    if not contracts and not history and not world.get('posted_stock_circulation_sources') and not world.get('stock_circulation_interruptions'):return {},{}
    if type(contracts) is not list or not 1<=len(contracts)<=64 or type(history) is not list:
        raise ValueError('SUPPLY_INVALID_CONTRACT_ESTATE')
    # Current-cut source admissions cannot be edited behind the settled
    # circulation owner. Validate only the small source estate, not actor
    # histories, on this read. Prior direct fixtures remain supported.
    for r in world.get('posted_stock_circulation_sources',[]):
        if (r.get('id')!=stable_id('prospective_stock_circulation',{k:v for k,v in r.items() if k!='id'})
                or r.get('policy')!='SOURCEFREE_PROSPECTIVE_STOCK_CIRCULATION_R1'
                or type(r.get('at_world_clock')) is not int or not 0<=r['at_world_clock']<=world['clock']
                or any(contracts.count(c)!=1 for c in r.get('contracts',[]))):
            raise ValueError('STOCK_CIRCULATION_SOURCE_DIVERGENCE')
    fields={'id','source_ref','policy','supplier_site','buyer_site','supplier','buyer','commodity',
            'first_due','last_due','interval','units_per_delivery','unit_price'}
    by_id={};counts={}
    for c in contracts:
        grant=isinstance(c,dict) and c.get('policy')==SUPPLY_GRANT_POLICY
        release=isinstance(c,dict) and c.get('policy')==SUPPLY_POOL_RELEASE_POLICY
        transfer=isinstance(c,dict) and c.get('policy')==SUPPLY_POOL_TRANSFER_POLICY
        food_allotment=isinstance(c,dict) and c.get('policy')==SUPPLY_SHARED_FOOD_ALLOTMENT_POLICY
        if (type(c) is not dict or set(c)!=fields or c.get('policy') not in (SUPPLY_POLICY,*_NONCASH_SUPPLY_FIELDS)
                or any(type(c.get(k)) is not str or not c[k] for k in ('id','source_ref','supplier_site','buyer_site'))
                or ((grant or transfer) and (c['buyer'] is not None or c['commodity']!='stock'))
                or (food_allotment and (c['buyer'] is not None or c['commodity']!='food'
                        or (c['supplier'] is not None and (type(c['supplier']) is not str or not c['supplier']))))
                or (not (grant or transfer or food_allotment) and (type(c['buyer']) is not str or not c['buyer']))
                or ((release or transfer) and (c['supplier'] is not None or c['commodity']!='stock'))
                or (not (release or transfer or food_allotment) and (type(c['supplier']) is not str or not c['supplier']))
                or c['id'] in by_id or c['supplier_site']==c['buyer_site'] or (not (transfer or food_allotment) and c['supplier']==c['buyer'])
                or c['commodity'] not in ('stock','food','protective_stock','recovery_stock')
                or any(type(c.get(k)) is not int for k in ('first_due','last_due','interval'))
                or not 1<=c['first_due']<=c['last_due'] or c['last_due']-c['first_due']>3650
                or not 1<=c['interval']<=3650):
            raise ValueError('SUPPLY_INVALID_CONTRACT')
        for role in (() if transfer or food_allotment and c['supplier'] is None else ('supplier',) if grant or food_allotment else ('buyer',) if release else ('supplier','buyer')):
            loc=c[role+'_site'];owner=c[role]
            if loc not in world['sites'] or owner not in world['institutions']:
                raise ValueError('SUPPLY_MISSING_INDEPENDENT_INSTITUTION')
            controller,error=_effective_material_controller(world,loc,world['sites'][loc])
            if error or controller!=owner:raise ValueError('SUPPLY_CONTROLLER_UNQUALIFIED')
        amount=_quantity(c['units_per_delivery'],'SUPPLY_DELIVERY_UNITS',positive=True)
        price=_quantity(c['unit_price'],'SUPPLY_UNIT_PRICE',positive=not (grant or release or transfer or food_allotment))
        if food_allotment:
            origin=world['sites'].get(c['supplier_site']);destination=world['sites'].get(c['buyer_site'])
            if price!=0 or origin is None or destination is None:
                raise ValueError('SUPPLY_FOOD_ALLOTMENT_INVALID_POOLS')
            issuer,error=_effective_material_controller(world,c['supplier_site'],origin)
            recipient,error2=_effective_material_controller(world,c['buyer_site'],destination)
            if (error or error2 or issuer!=c['supplier'] or recipient is not None
                    or destination.get('shared_household_food') is not True
                    or destination.get('provisioning_rule')!='PROPORTIONAL_DECLARED_CLAIMS_R1'):
                raise ValueError('SUPPLY_FOOD_ALLOTMENT_UNQUALIFIED_EXISTING_ACCESS')
            _quantity(origin.get('food'),'SUPPLY_FOOD_ALLOTMENT_SOURCE')
            _quantity(destination.get('food'),'SUPPLY_FOOD_ALLOTMENT_DESTINATION')
        if grant or release or transfer:
            for loc in ([c['supplier_site'],c['buyer_site']] if transfer else [c['buyer_site' if grant else 'supplier_site']]):
                if price!=0 or loc not in world['sites']:raise ValueError('SUPPLY_NONCASH_INVALID_POOL')
                controller,error=_effective_material_controller(world,loc,world['sites'][loc])
                if error or controller is not None or controllerless_stock_contract(world,loc) is None:
                    raise ValueError('SUPPLY_NONCASH_POOL_UNQUALIFIED')
            # The actual authored allotment is a distinct material relation.
            # It does not establish that any worker owns the pool or agreed
            # to its appropriation, or that the recipient owes a wage.

        _quantity(float((amount*price).quantize(UNIT,rounding=ROUND_UP)),'SUPPLY_REQUEST_COST')
        by_id[c['id']]=c;counts[c['id']]=0
    interruptions=_stock_interruption_sources(world,by_id)
    seen={};by_boundary={}
    for row in history:
        if type(row) is not dict:raise ValueError('SUPPLY_INVALID_HISTORY')
        c=by_id.get(row.get('contract_ref'));t=row.get('clock')
        if (c is None or type(t) is not int or t>world['clock'] or not _supply_due(c,t)
                or row.get('contract_digest')!=digest(c) or row.get('id')!=_supply_receipt_id(world,c,t)
                or (c['id'],t) in seen or any(row.get(k)!=c[k] for k in ('supplier','buyer','supplier_site','buyer_site','commodity'))):
            raise ValueError('SUPPLY_HISTORY_SOURCE_DIVERGENCE')
        request=_quantity(row.get('requested_units'),'SUPPLY_HISTORY_REQUEST')
        if c['policy'] in _NONCASH_SUPPLY_FIELDS:
            claim_field,commodity_field,qualifier,destination=_NONCASH_SUPPLY_FIELDS[c['policy']]
            other_fields=_NONCASH_RECEIPT_FIELDS-{claim_field,commodity_field,qualifier}
            if c['policy']==SUPPLY_POOL_TRANSFER_POLICY:
                other_fields=other_fields-_POOL_TRANSFER_BALANCE_FIELDS
                present=_POOL_TRANSFER_BALANCE_FIELDS&row.keys()
                if present and present!=_POOL_TRANSFER_BALANCE_FIELDS:
                    raise ValueError('POOL_TRANSFER_PARTIAL_BALANCE')
                for k in present:_quantity(row[k],'POOL_TRANSFER_RECIPIENT_BALANCE')
            delivered=_quantity(row.get('delivered_units'),'SUPPLY_HISTORY_DELIVERED')
            claim=_quantity(row.get(claim_field),'SUPPLY_NONCASH_CLAIM')
            opening=_quantity(row.get('supplier_opening_stock'),'SUPPLY_HISTORY_OPENING')
            withheld=supply_withheld(world,c,t)
            interrupted=_stock_interruption_refs(interruptions,c,t)
            if (request!=Decimal(str(c['units_per_delivery'])) or claim!=(Decimal(0) if withheld or interrupted else request)
                    or (interrupted and (row.get('circulation_interruption_refs')!=interrupted or row.get('circulation_withheld_units')!=float(request)))
                    or (not interrupted and any(k in row for k in _INTERRUPTION_FIELDS))
                    or delivered>min(claim,opening) or row.get('paid')!=0
                    or row.get(commodity_field)!=destination or row.get(qualifier) is not True
                    or any(k in row for k in other_fields)
                    or row.get('stock_shortfall_units')!=float(claim-delivered)
                    or any(k in row for k in ('buyer_opening_cash','cash_claim_budget','affordable_units','cash_shortfall_units'))
                    or (withheld and (row.get('lifecycle_transition_refs')!=withheld or row.get('lifecycle_withheld_units')!=float(request)))
                    or (not withheld and ('lifecycle_transition_refs' in row or 'lifecycle_withheld_units' in row))):
                raise ValueError('SUPPLY_GRANT_HISTORY_NONCONSERVATION')
            counts[c['id']]+=int(through is None or t<=through);seen[(c['id'],t)]=row
            by_boundary.setdefault(t,[]).append(row)
            continue
        if any(k in row for k in _NONCASH_RECEIPT_FIELDS|_INTERRUPTION_FIELDS):raise ValueError('SUPPLY_PAID_NONCASH_MIX')
        budget=_quantity(row.get('cash_claim_budget'),'SUPPLY_HISTORY_CASH')
        affordable=_quantity(row.get('affordable_units'),'SUPPLY_HISTORY_AFFORDABILITY')
        delivered=_quantity(row.get('delivered_units'),'SUPPLY_HISTORY_DELIVERED')
        paid=_quantity(row.get('paid'),'SUPPLY_HISTORY_PAYMENT')
        price=Decimal(str(c['unit_price']))
        withheld=supply_withheld(world,c,t)
        if withheld:
            if (request!=Decimal(str(c['units_per_delivery'])) or any(v!=0 for v in (budget,affordable,delivered,paid))
                    or row.get('cash_shortfall_units')!=0 or row.get('stock_shortfall_units')!=0
                    or row.get('lifecycle_withheld_units')!=float(request)
                    or row.get('lifecycle_transition_refs')!=withheld):raise ValueError('SUPPLY_LIFECYCLE_WITHHOLDING_DIVERGENCE')
        elif (request!=Decimal(str(c['units_per_delivery'])) or not delivered<=affordable<=request
                or budget>(request*price).quantize(UNIT,rounding=ROUND_UP)
                or affordable!=min(request,(budget/price).quantize(UNIT,rounding=ROUND_DOWN))
                or paid!=(delivered*price).quantize(UNIT,rounding=ROUND_UP) or paid>budget
                or row.get('cash_shortfall_units')!=float(request-affordable)
                or row.get('stock_shortfall_units')!=float(affordable-delivered)
                or 'lifecycle_transition_refs' in row or 'lifecycle_withheld_units' in row):
            raise ValueError('SUPPLY_HISTORY_NONCONSERVATION')
        counts[c['id']]+=int(through is None or t<=through);seen[(c['id'],t)]=row
        by_boundary.setdefault(t,[]).append(row)
    # Recheck the actual simultaneous resource allocation from the retained
    # opening quantities, not a receipt's uncorroborated delivered scalar.
    for t,rows in by_boundary.items():
        if len(rows)!=sum(_supply_due(c,t) for c in contracts):
            raise ValueError('SUPPLY_HISTORY_INCOMPLETE_BOUNDARY')
        # New transfers retain the actual destination's input balance. An
        # older explicit transfer without both fields conserves its delivery
        # but cannot support a later composition claim. No partial or mixed
        # balance receipts at one destination and boundary.
        transfer_groups={}
        for row in rows:
            if by_id[row['contract_ref']]['policy']==SUPPLY_POOL_TRANSFER_POLICY:
                transfer_groups.setdefault(row['buyer_site'],[]).append(row)
        for loc,group in transfer_groups.items():
            qualified=[q for q in group if _POOL_TRANSFER_BALANCE_FIELDS<=q.keys()]
            if not qualified:continue
            if len(qualified)!=len(group):raise ValueError('POOL_TRANSFER_MIXED_BALANCES')
            opening=_quantity(group[0]['pool_transfer_recipient_opening_input'],'POOL_TRANSFER_OPENING_INPUT')
            total=sum((_quantity(q['delivered_units'],'POOL_TRANSFER_INCOMING')
                for q in rows if q['buyer_site']==loc and
                _supply_destination_commodity(by_id[q['contract_ref']])=='stock_production_input'),Decimal(0))
            if any(_quantity(q['pool_transfer_recipient_opening_input'],'POOL_TRANSFER_OPENING_INPUT')!=opening
                    or _quantity(q['pool_transfer_recipient_closing_input'],'POOL_TRANSFER_CLOSING_INPUT')!=opening+total
                    for q in group):raise ValueError('POOL_TRANSFER_BALANCE_NONCONSERVATION')
        buyer_groups={};seller_groups={}
        for row in rows:
            if row.get('lifecycle_transition_refs') or row.get('circulation_interruption_refs'):continue
            if by_id[row['contract_ref']]['policy']==SUPPLY_POLICY:buyer_groups.setdefault(row['buyer'],[]).append(row)
            seller_groups.setdefault((row['supplier_site'],row['commodity']),[]).append(row)
        for groups,opening,requested,actual in ((buyer_groups,'buyer_opening_cash',None,'cash_claim_budget'),
                (seller_groups,'supplier_opening_stock','affordable_units','delivered_units')):
            for group in groups.values():
                pool=_quantity(group[0].get(opening),'SUPPLY_HISTORY_OPENING')
                if any(x.get(opening)!=float(pool) for x in group):raise ValueError('SUPPLY_HISTORY_OPENING_DIVERGENCE')
                demands=[]
                for x in group:
                    c=by_id[x['contract_ref']]
                    units=(Decimal(str(c['units_per_delivery']))*Decimal(str(c['unit_price']))).quantize(UNIT,rounding=ROUND_UP) if requested is None else Decimal(str(x[_NONCASH_SUPPLY_FIELDS[c['policy']][0]] if c['policy'] in _NONCASH_SUPPLY_FIELDS else x[requested]))
                    demands.append({'id':c['id'],'requested_units':str(units)})
                plan={q['id']:float(v) for q,v in _allocate(pool,demands)}
                if any(x[actual]!=plan.get(x['contract_ref'],0.) for x in group):
                    raise ValueError('SUPPLY_HISTORY_ALLOCATION_DIVERGENCE')
    bound=world['clock'] if through is None else through
    if any(counts[c['id']]!=_supply_count(c,bound) for c in contracts):
        raise ValueError('SUPPLY_MISSED_OR_FABRICATED_BOUNDARY')
    return by_id,seen


def next_institutional_supply_boundary(world,horizon):
    by_id,_=institutional_supply_contracts(world);clock=world['clock'];end=clock+horizon
    dates=[]
    for c in by_id.values():
        n=max(0,(clock-c['first_due'])//c['interval']+1)
        t=c['first_due']+n*c['interval']
        if clock<t<=min(end,c['last_due']):dates.append((t,c['id']))
    if not dates:return None
    t=min(d[0] for d in dates)
    return {'at':t,'kind':'INSTITUTIONAL_SUPPLY_BOUNDARY','actor':None,
            'source_ref':sorted(ref for at,ref in dates if at==t)[0],
            'contract_refs':sorted(ref for at,ref in dates if at==t),
            'not_actor_consent_or_observed_transport':True,'grade':GRADE}


def settle_institutional_supply(world):
    """Simultaneous delivery at the actual current clock, using opening
    balances and inventories. No recursive purchasing power or same-boundary
    resale. This is a world-owned preauthorized institutional obligation,
    not a claim of observed workers, transportation or personal assent.
    Idempotent at the same boundary; a missing earlier boundary is refused.
    """
    from .types import digest
    from .institutional_lifecycle import supply_withheld
    from .world import _cash_amount,_exact_material_delta
    clock=world['clock'];by_id,seen=institutional_supply_contracts(world,through=clock-1)
    due=[c for c in by_id.values() if _supply_due(c,clock)]
    if not due:return []
    prior=[seen[(c['id'],clock)] for c in due if (c['id'],clock) in seen]
    if prior:
        if len(prior)!=len(due):raise ValueError('SUPPLY_PARTIAL_BOUNDARY_REPLAY')
        return prior
    interruptions=_stock_interruption_sources(world,by_id)
    cash={};stock={};claims={};buyers={};suppliers={}
    for c in due:
        noncash=c['policy']!=SUPPLY_POLICY
        for role in ('buyer','supplier'):
            owner=c[role];loc=c[role+'_site'];commodity=_supply_destination_commodity(c) if role=='buyer' else c['commodity'];k=(loc,commodity)
            if not noncash:cash[owner]=Decimal(str(_cash_amount(world['accounts'].get(owner,0),'SUPPLY_ACCOUNT')))
            stock[k]=_quantity(world['sites'][loc].get(commodity,0),'SUPPLY_INVENTORY')
        cid=c['id'];amount=Decimal(str(c['units_per_delivery']));price=Decimal(str(c['unit_price']))
        cost=(amount*price).quantize(UNIT,rounding=ROUND_UP)
        refs=supply_withheld(world,c,clock);interrupts=_stock_interruption_refs(interruptions,c,clock)
        claims[cid]={'contract':c,'request':amount,'price':price,'cost':cost,
                     'lifecycle_transition_refs':refs,'circulation_interruption_refs':interrupts}
        if refs or interrupts:claims[cid].update(budget=Decimal(0),affordable=Decimal(0),delivered=Decimal(0))
        elif noncash:
            claims[cid].update(budget=Decimal(0),affordable=amount)
            suppliers.setdefault((c['supplier_site'],c['commodity']),[]).append({'id':cid,'requested_units':str(amount)})
        else:buyers.setdefault(c['buyer'],[]).append({'id':cid,'requested_units':str(cost)})
    for buyer,rows in sorted(buyers.items()):
        budgets={q['id']:v for q,v in _allocate(cash[buyer],rows)}
        for q in rows:
            cid=q['id'];cl=claims[cid];c=cl['contract'];budget=budgets.get(cid,Decimal(0))
            affordable=min(cl['request'],(budget/cl['price']).quantize(UNIT,rounding=ROUND_DOWN))
            cl.update(budget=budget,affordable=affordable)
            suppliers.setdefault((c['supplier_site'],c['commodity']),[]).append({'id':cid,'requested_units':str(affordable)})
    for key,rows in sorted(suppliers.items()):
        amounts={q['id']:v for q,v in _allocate(stock[key],rows)}
        for q in rows:claims[q['id']]['delivered']=amounts.get(q['id'],Decimal(0))
    deltas_cash={k:Decimal(0) for k in cash};deltas_stock={k:Decimal(0) for k in stock};receipts=[]
    for cid,cl in sorted(claims.items()):
        c=cl['contract'];n=cl['delivered'];paid=(n*cl['price']).quantize(UNIT,rounding=ROUND_UP)
        if paid>cl['budget']:raise ValueError('SUPPLY_PAYMENT_EXCEEDS_OPENING_BUDGET')
        fields=_NONCASH_SUPPLY_FIELDS.get(c['policy'])
        sk=(c['supplier_site'],c['commodity']);bk=(c['buyer_site'],_supply_destination_commodity(c))
        if c['policy']==SUPPLY_POLICY:deltas_cash[c['buyer']]-=paid;deltas_cash[c['supplier']]+=paid
        deltas_stock[sk]-=n;deltas_stock[bk]+=n
        receipts.append({'id':_supply_receipt_id(world,c,clock),'clock':clock,'contract_ref':cid,
            'contract_digest':digest(c),**{k:c[k] for k in ('supplier','buyer','supplier_site','buyer_site','commodity')},
            'requested_units':float(cl['request']),'delivered_units':float(n),'paid':float(paid),
            **({fields[0]:float(cl['affordable']),fields[1]:fields[3],fields[2]:True} if fields else {
                'cash_claim_budget':float(cl['budget']),'affordable_units':float(cl['affordable']),
                'cash_shortfall_units':0. if cl['lifecycle_transition_refs'] else float(cl['request']-cl['affordable']),
                'buyer_opening_cash':float(cash[c['buyer']])}),
            'stock_shortfall_units':float(cl['affordable']-n),
            **({'lifecycle_withheld_units':float(cl['request']),'lifecycle_transition_refs':cl['lifecycle_transition_refs']} if cl['lifecycle_transition_refs'] else {}),
            **({'circulation_withheld_units':float(cl['request']),'circulation_interruption_refs':cl['circulation_interruption_refs']} if cl['circulation_interruption_refs'] else {}),
            'supplier_opening_stock':float(stock[sk]),
            'not_same_boundary_resale_or_financing':True,'not_observed_transport_or_personal_consent':True,'grade':GRADE})
    if sum(deltas_cash.values(),Decimal(0))!=0 or sum(v for (loc,k),v in deltas_stock.items() if k in ('stock','stock_production_input'))!=0 or any(sum(v for (loc,k),v in deltas_stock.items() if k==commodity)!=0 for commodity in ('food','protective_stock','recovery_stock')):
        raise ValueError('SUPPLY_NONCONSERVATION')
    final_cash={k:_exact_material_delta(float(cash[k]),float(v),'SUPPLY_CASH_DELTA') for k,v in deltas_cash.items()}
    final_stock={k:_exact_material_delta(float(stock[k]),float(v),'SUPPLY_INVENTORY_DELTA') for k,v in deltas_stock.items()}
    for v in final_stock.values():_quantity(v,'SUPPLY_FINAL_INVENTORY')
    for row in receipts:
        if claims[row['contract_ref']]['contract']['policy']==SUPPLY_POOL_TRANSFER_POLICY:
            key=(row['buyer_site'],'stock_production_input')
            row.update(pool_transfer_recipient_opening_input=float(stock[key]),
                       pool_transfer_recipient_closing_input=final_stock[key])
    for k,v in final_cash.items():world['accounts'][k]=v
    for (loc,commodity),v in final_stock.items():world['sites'][loc][commodity]=v
    world.setdefault('institutional_supply_history',[]).extend(receipts)
    # The ledger transaction remains the only authoritative writer.
    institutional_supply_contracts(world)
    return receipts


def controllerless_stock_contract(world,location):
    """A world-owned fictional material conversion, not an hours estimate
    extracted from a micro-act. One unit of independent feedstock becomes
    one unit of output; distinct modeled hourly and detailed-act rates.
    Missing contract leaves legacy detailed WORK alone, but never licenses
    compressed stock production. No implicit material replenishment.
    """
    site=world['sites'][location];c=site.get('controllerless_stock_production')
    if c is None:
        if ('stock_production_input' in site or any(r.get('location')==location for field in
                ('posted_stock_means_sources','originary_controllerless_stock_sources') for r in world.get(field,[]))):
            raise ValueError('STOCK_INPUT_OR_SOURCE_WITHOUT_CONTRACT')
        return None
    if (type(c) is not dict or set(c)!={'policy','source_ref','stock_units_per_hour','stock_units_per_detailed_act'}
            or c['policy']!=STOCK_POLICY or type(c['source_ref']) is not str or not c['source_ref']):
        raise ValueError('STOCK_INVALID_CONTRACT')
    for key in ('stock_units_per_hour','stock_units_per_detailed_act'):
        _quantity(c[key],key,positive=True)
    _quantity(site.get('stock_production_input'),'STOCK_INPUT')
    _quantity(site.get('stock'),'STOCK_OUTPUT')
    # These are immutable source locators, not a second inventory. Older
    # explicit fixture contracts need no invented provenance record.
    from .types import digest
    posted=[r for r in world.get('posted_stock_means_sources',[]) if r.get('location')==location]
    origins=[r for r in world.get('originary_controllerless_stock_sources',[]) if r.get('location')==location]
    if len(posted)+len(origins)>1:raise ValueError('STOCK_CONTRACT_MULTIPLE_SOURCE_OWNERS')
    if posted:
        r=posted[0];spec=r.get('spec')
        if (type(spec) is not dict or r.get('spec_digest')!=digest(spec)
                or spec.get('contract')!=c or spec.get('location')!=location
                or type(r.get('at_world_clock')) is not int or not 0<=r['at_world_clock']<=world['clock']
                or spec.get('at_world_clock')!=r['at_world_clock']
                or r.get('no_opening_feedstock_or_actor_experience') is not True
                or any(world.get('institutional_supply_contracts',[]).count(g)!=1 for g in spec['input_grants'])):
            raise ValueError('STOCK_POSTED_SOURCE_DIVERGENCE')
    if origins:
        r=origins[0]
        if (r.get('id')!=stable_id('originary_controllerless_stock',{k:v for k,v in r.items() if k!='id'})
                or r.get('contract')!=c or r.get('contract_digest')!=digest(c)
                or (world.get('originary_material_setting') and
                    r.get('origin_spec_digest')!=world['originary_material_setting']['source_digest'])):
            raise ValueError('STOCK_ORIGINARY_SOURCE_DIVERGENCE')
    return c


def post_sourcefree_stock_means(world,spec):
    """Present explicit world premise; never a retrospective production claim.

    A conversion contract starts with ZERO feedstock. Independently controlled
    future grants can then use the existing finite supply settlement owner.
    This is neither an actor election nor a declaration of material abundance.
    """
    from .world import _effective_material_controller
    from .types import digest
    if (type(spec) is not dict or set(spec)!={'at_world_clock','location','contract','input_grants'}
            or type(spec['at_world_clock']) is not int
            or type(spec['location']) is not str or spec['location'] not in world['sites']
            or type(spec['contract']) is not dict or type(spec['input_grants']) is not list
            or len(spec['input_grants'])>16):
        raise ValueError('STOCK_MEANS_INVALID_SPEC')
    location=spec['location'];site=world['sites'][location];ref=digest(spec)
    prior=world.get('posted_stock_means_sources',[])
    if any(q.get('spec_digest')==ref for q in prior):
        matches=[q for q in prior if q.get('spec_digest')==ref]
        if len(matches)!=1 or matches[0].get('spec')!=spec or matches[0].get('location')!=location:
            raise ValueError('STOCK_MEANS_CONFLICTING_REPLAY')
        controllerless_stock_contract(world,location)
        institutional_supply_contracts(world)
        return {'status':'ALREADY_POSTED','spec_digest':ref,'location':location}
    if spec['at_world_clock']!=world['clock']:
        raise ValueError('STOCK_MEANS_NOT_PRESENT_CLOCK')
    controller,error=_effective_material_controller(world,location,site)
    if error or controller is not None or material_conversion_contract(world,location) is not None:
        raise ValueError('STOCK_MEANS_NOT_CONTROLLERLESS')
    if 'controllerless_stock_production' in site or 'stock_production_input' in site:
        raise ValueError('STOCK_MEANS_ALREADY_ESTABLISHED')
    # Validate all premises against a staged world before installing anything.
    staged=copy(world);s=staged['sites'][location]
    s['controllerless_stock_production']=copy(spec['contract'])
    s['stock_production_input']=0.
    controllerless_stock_contract(staged,location)
    for grant in spec['input_grants']:
        if (type(grant) is not dict or grant.get('policy')!=SUPPLY_GRANT_POLICY
                or grant.get('buyer_site')!=location or type(grant.get('first_due')) is not int
                or grant['first_due']<=world['clock']):
            raise ValueError('STOCK_MEANS_GRANT_NOT_FUTURE')
    if spec['input_grants']:
        staged.setdefault('institutional_supply_contracts',[]).extend(copy(spec['input_grants']))
    institutional_supply_contracts(staged)
    staged.setdefault('posted_stock_means_sources',[]).append({'spec_digest':ref,
        'at_world_clock':world['clock'],'location':location,'spec':copy(spec),
        'no_opening_feedstock_or_actor_experience':True})
    world.clear();world.update(staged)
    return {'status':'POSTED_SOURCEFREE','spec_digest':ref,'location':location,
            'opening_feedstock':0.,'future_grant_count':len(spec['input_grants'])}

def controllerless_stock_opening(world,actor,location):
    from .world import _effective_material_controller
    from .institutional_lifecycle import entry_allowed
    from .labor_dependency import work_permission
    from .residential_tenure import residence_entry_allowed
    site=world['sites'][location]
    controller,error=_effective_material_controller(world,location,site)
    if (error or controller is not None or world.get('positions',{}).get(actor)!=location
            or not entry_allowed(world,location) or not residence_entry_allowed(world,actor,location)
            or (site['access']!='public' and actor not in site.get('admitted',[]))
            or work_permission(world,actor,location)!='NO_ADDITIONAL_CONTRACT_REGIME'):return None
    c=controllerless_stock_contract(world,location)
    if c is None or material_conversion_contract(world,location) is not None:return None
    return c


def _stock_group(world,location,c,claims,start,end,mode):
    from .world import _exact_material_delta
    from .types import digest
    site=world['sites'][location]
    opening=_quantity(site['stock_production_input'],'STOCK_INPUT')
    stock=_quantity(site['stock'],'STOCK_OUTPUT')
    if len({q['id'] for q in claims})!=len(claims):raise ValueError('STOCK_DUPLICATE_CLAIM')
    amounts={q['id']:v for q,v in _allocate(opening,claims)}
    rows=[{**q,'stock_units_produced':float(amounts.get(q['id'],Decimal(0))),
           'input_units_consumed':float(amounts.get(q['id'],Decimal(0)))} for q in sorted(claims,key=lambda x:x['id'])]
    total=sum(amounts.values(),Decimal(0))
    after=_exact_material_delta(float(stock),total,'STOCK_OUTPUT_DELTA')
    remaining=_exact_material_delta(float(opening),-total,'STOCK_INPUT_DELTA')
    _quantity(after,'STOCK_OUTPUT_CLOSING')
    basis={'site':location,'start_clock':start,'end_clock':end,'mode':mode,
           'contract':copy(c),'contract_digest':digest(c),'opening_input':float(opening),
           'closing_input':remaining,'opening_stock':float(stock),'closing_stock':after,
           'claims':rows,'no_wage_or_actor_title_or_daily_chronology':True,'grade':GRADE}
    basis['id']=stable_id('controllerless_stock_group',basis)
    return basis


def settle_controllerless_detailed_stock(world,actor,location):
    """Optional explicit conversion in the existing detailed WORK owner."""
    c=controllerless_stock_opening(world,actor,location)
    if c is None:return None
    start=world['clock']
    claim={'id':stable_id('controllerless_stock_detailed',{'world':world['id'],'actor':actor,'site':location,'clock':start}),
           'actor':actor,'requested_units':str(_quantity(c['stock_units_per_detailed_act'],'DETAILED_STOCK_RATE',positive=True))}
    row=_stock_group(world,location,c,[claim],start,start+1,'DETAILED_ACT')
    if row['claims'][0]['stock_units_produced']<=0:return None
    world['sites'][location].update(stock=row['closing_stock'],stock_production_input=row['closing_input'])
    world.setdefault('controllerless_stock_history',[]).append(row)
    return row


def controllerless_stock_source_matches(world,proc,start,end):
    """Distinct exact adult trial and acquired own routine source grades."""
    from .routine_sources import ADULT_TRIAL_CLASS,LIVED_CLASS,adult_trial_envelope_matches
    from .types import digest
    try:
        src=world['routine_source_registry'][proc['source_ref']]
        grade=src['evidence_class']
        if (proc['kind']!=STOCK_KIND or src['kind']!=STOCK_KIND or src['actor']!=proc['actor']
                or src['location']!=proc['location'] or src['operation']!='WORK'
                or not src['from_clock']<=start<end<=src['through_clock']
                or (proc.get('source_registry_confirmation') or {}).get('source_grade')!=grade):return False
        if grade==ADULT_TRIAL_CLASS:
            if not adult_trial_envelope_matches(world,proc):return False
            anchor=src['adult_trial_option']['adult_trial_basis']
            if anchor['kind']!='ONE_ACTUAL_OWN_EXERCISE_NOT_RECURRENT_ROUTINE':return False
            anchors=[anchor]
        elif grade==LIVED_CLASS:
            original=src['process'];anchors=src['controllerless_work_anchors']
            if (len(anchors)!=3 or [x['event_ref'] for x in anchors]!=src['basis_event_refs']
                    or len({x['event_ref'] for x in anchors})!=3 or anchors[-1]['clock']!=src['from_clock']
                    or any(proc.get(k)!=v for k,v in original.items() if k not in ('hours_per_active_day','provisional_exposure_fraction'))):return False
            revs=[q for q in src.get('revisions',[]) if q['clock']<=start]
            dose=revs[-1]['effective_dose'] if revs else original
            if ((revs and dose['state']!='ACTIVE') or proc.get('routine_revision_ref')!=(revs[-1]['id'] if revs else None)
                    or (proc['hours_per_active_day'],proc['provisional_exposure_fraction'])!=(dose['hours_per_active_day'],dose['provisional_exposure_fraction'])):return False
        else:return False
        for anchor in anchors:
            if anchor['clock']>start:return False
            rows=[q for q in world.get('public_history',[]) if q.get('actor')==proc['actor'] and q.get('clock')==anchor['clock']
                  and q.get('action')=='WORK' and q.get('status')=='PERFORMED' and q.get('outcome')=='MATERIAL_STOCK_PRODUCED'
                  and digest(q)==anchor['public_event_digest']]
            if len(rows)!=1:return False
        return True
    except (KeyError,TypeError,ValueError,AttributeError):return False


def settle_controllerless_stock_period(world,actors,allocation,reserve):
    """Existing period allocator owns hours and simultaneous bodily reserve.
    All site claims share opening input; no one receives a first mover's
    advantage or spends stock produced in this unordered interval.
    """
    from .period_reserve import claim_key
    from .types import digest
    from .routine_sources import ADULT_TRIAL_CLASS,adult_trial_envelope_matches
    start=allocation['start_clock'];end=start+allocation['days'];groups={}
    for p in allocation['qualified']:
        if p['kind']!=STOCK_KIND:continue
        if not controllerless_stock_source_matches(world,p,start,end):
            raise ValueError('STOCK_PERIOD_UNQUALIFIED_TRIAL_OR_LIVED_SOURCE')
        aid=p['actor'];site=p['location'];c=controllerless_stock_opening(world,aid,site)
        if c is None or c!=p['controllerless_stock_contract_basis']:
            raise ValueError('STOCK_PERIOD_OPENING_DIVERGENCE')
        key=claim_key(p);body=reserve['claims'][key]
        hours=Decimal(str(body['modeled_hours']))
        covered=hours*Decimal(str(body['reserve_coverage']))
        requested=(covered*_quantity(c['stock_units_per_hour'],'STOCK_HOURLY_RATE',positive=True)).quantize(UNIT,rounding=ROUND_DOWN)
        groups.setdefault(site,[]).append({'id':key,'actor':aid,'source_ref':p['source_ref'],
            'process_digest':digest(p),'modeled_hours':float(hours),
            'reserve_coverage':body['reserve_coverage'],'requested_units':str(requested)})
    planned=[_stock_group(world,site,controllerless_stock_contract(world,site),rows,start,end,'AGGREGATE_PERIOD')
             for site,rows in sorted(groups.items())]
    out=[]
    for group in planned:
        world['sites'][group['site']].update(stock=group['closing_stock'],stock_production_input=group['closing_input'])
        world.setdefault('controllerless_stock_history',[]).append(group)
        for q in group['claims']:
            row={'worker':q['actor'],'site':group['site'],'source_ref':q['source_ref'],
                 'start_clock':start,'end_clock':end,'group_ref':group['id'],'claim_ref':q['id'],
                 'modeled_labor_hours':q['modeled_hours'],'stock_units_produced':q['stock_units_produced'],
                 'requested_stock_units':float(Decimal(q['requested_units'])),
                 'no_wage_or_title_or_detailed_occurrence':True,'grade':GRADE}
            row['id']=stable_id('controllerless_stock_period',row)
            out.append(row)
    world.setdefault('controllerless_stock_periods',[]).extend(out) if out else None
    return out


def actual_controllerless_stock_period(world,period_ref,source_ref):
    """Exact independently settled result, not an actor-facing explanation.
    Requalify the original period, source, reserve, pooled allocation and
    output/input conservation; never infer success from a work label.
    """
    from .types import digest
    from .period_reserve import claim_key
    from .routine_sources import adult_trial_envelope_matches
    def one(rows):return rows[0] if len(rows)==1 else None
    p=one([q for q in world.get('historical_periods',[]) if q['id']==period_ref])
    if p is None:return None
    alloc=one([q for q in world.get('historical_time_allocations',[]) if q['id']==p['qualified_material_time_allocation_ref']])
    if alloc is None or alloc.get('controllerless_stock_period_refs',[])!=p.get('controllerless_stock_period_refs',[]):return None
    proc=one([q for q in p['processes'] if q.get('source_ref')==source_ref and q.get('kind')==STOCK_KIND])
    if proc is None or not controllerless_stock_source_matches(world,proc,p['start'],p['end']):return None
    row=one([q for q in world.get('controllerless_stock_periods',[]) if q['source_ref']==source_ref and q['id'] in p['controllerless_stock_period_refs']])
    if row is None:return None
    group=one([q for q in world.get('controllerless_stock_history',[]) if q['id']==row['group_ref']])
    if group is None:return None
    try:
        if (row['id']!=stable_id('controllerless_stock_period',{k:v for k,v in row.items() if k!='id'})
                or group['id']!=stable_id('controllerless_stock_group',{k:v for k,v in group.items() if k!='id'})
                or group['mode']!='AGGREGATE_PERIOD' or (group['start_clock'],group['end_clock'])!=(p['start'],p['end'])
                or group['contract_digest']!=digest(group['contract']) or group['contract']!=proc['controllerless_stock_contract_basis']
                or row['claim_ref']!=claim_key(proc) or row['worker']!=proc['actor'] or row['site']!=proc['location']
                or row['site']!=group['site'] or (row['start_clock'],row['end_clock'])!=(p['start'],p['end'])):return None
        claims=group['claims'];expected=[]
        if {q['source_ref'] for q in claims}!={q['source_ref'] for q in p['processes'] if q.get('kind')==STOCK_KIND and q.get('location')==group['site']}:return None
        for q in claims:
            pr=one([x for x in p['processes'] if x.get('source_ref')==q['source_ref'] and x.get('kind')==STOCK_KIND])
            b=one([x for x in alloc['simultaneous_body_reserve_claims'] if x['id']==q['id']])
            if (pr is None or b is None or not controllerless_stock_source_matches(world,pr,p['start'],p['end'])
                    or pr['location']!=group['site'] or pr['actor']!=q['actor'] or digest(pr)!=q['process_digest']
                    or claim_key(pr)!=q['id'] or pr['controllerless_stock_contract_basis']!=group['contract']
                    or b['modeled_hours']!=q['modeled_hours'] or b['reserve_coverage']!=q['reserve_coverage']):return None
            amount=(Decimal(str(q['modeled_hours']))*Decimal(str(q['reserve_coverage']))*
                    _quantity(group['contract']['stock_units_per_hour'],'STOCK_HOURLY_RATE',positive=True)).quantize(UNIT,rounding=ROUND_DOWN)
            if amount!=Decimal(q['requested_units']):return None
            expected.append({'id':q['id'],'requested_units':str(amount)})
        if len({q['id'] for q in claims})!=len(claims):return None
        pool=_quantity(group['opening_input'],'STOCK_INPUT')
        amounts={q['id']:v for q,v in _allocate(pool,expected)}
        if any(Decimal(str(q['stock_units_produced']))!=amounts.get(q['id'],Decimal(0)) or q['input_units_consumed']!=q['stock_units_produced'] for q in claims):return None
        total=sum(amounts.values(),Decimal(0))
        if (Decimal(str(group['closing_input']))!=pool-total
                or Decimal(str(group['closing_stock']))!=Decimal(str(group['opening_stock']))+total):return None
        q=one([x for x in claims if x['id']==row['claim_ref']])
        if q is None or q['actor']!=row['worker'] or q['source_ref']!=source_ref or q['stock_units_produced']!=row['stock_units_produced'] or q['modeled_hours']!=row['modeled_labor_hours']:return None
        if 'requested_stock_units' in row and Decimal(str(row['requested_stock_units']))!=Decimal(q['requested_units']):return None
        return copy(row)
    except (KeyError,TypeError,ValueError,ArithmeticError):return None


def actual_controllerless_stock_beat(world,actor,end_clock):
    """Read actual detailed production, not mere WORK or a guessed quantity.

    New events bind the exact group. Older detailed groups are conservable
    by unique actor/clock and primary visual occurrence site, without
    manufacturing an event reference in the old history.
    """
    from .types import digest
    try:
        if type(end_clock) is not int or not 1<=end_clock<=world['clock']:return None
        events=[e for e in world.get('public_history',[]) if e.get('actor')==actor
                and e.get('clock')==end_clock and e.get('action')=='WORK'
                and e.get('status')=='PERFORMED' and e.get('outcome')=='MATERIAL_STOCK_PRODUCED']
        groups=[g for g in world.get('controllerless_stock_history',[]) if g.get('mode')=='DETAILED_ACT'
                and g.get('end_clock')==end_clock and any(q.get('actor')==actor for q in g.get('claims',[]))]
        if len(events)!=1 or len(groups)!=1:return None
        e,=events;g,=groups
        if ('controllerless_stock_group_ref' in e and e['controllerless_stock_group_ref']!=g['id']):return None
        if 'controllerless_stock_group_ref' not in e:
            cues=[q for q in world.get('cues',[]) if q.get('id')==e.get('primary_occurrence_cue_ref')
                  and q.get('clock')==end_clock and q.get('source_actor')==actor and q.get('location')==g['site']]
            if len(cues)!=1:return None
        if (g['id']!=stable_id('controllerless_stock_group',{k:v for k,v in g.items() if k!='id'})
                or g['grade']!=GRADE or g['start_clock']!=end_clock-1
                or g['contract_digest']!=digest(g['contract'])
                or g['no_wage_or_actor_title_or_daily_chronology'] is not True
                or len(g['claims'])!=1):return None
        c=g['contract'];q,=g['claims'];loc=g['site']
        if loc not in world['sites']:return None
        staged={**world,'sites':{**world['sites'],loc:{**world['sites'][loc],
                'controllerless_stock_production':c,'stock_production_input':g['opening_input'],'stock':g['opening_stock']}}}
        controllerless_stock_contract(staged,loc)
        claim={'id':stable_id('controllerless_stock_detailed',{'world':world['id'],'actor':actor,'site':loc,'clock':end_clock-1}),
               'actor':actor,'requested_units':str(_quantity(c['stock_units_per_detailed_act'],'DETAILED_STOCK_RATE',positive=True))}
        if _stock_group(staged,loc,c,[claim],end_clock-1,end_clock,'DETAILED_ACT')!=g:return None
        if q['stock_units_produced']<=0:return None
        return copy(g)
    except (KeyError,TypeError,ValueError,AttributeError,ArithmeticError):return None


def _controllerless_group_at_boundary(world,location,clock):
    """A conservatively bounded actual group, not an inferred inventory lot.

    The immediate boundary is the supported scope. Earlier production may
    still matter, but intervening untracked mutations preclude this claim.
    """
    groups=[q for q in world.get('controllerless_stock_history',[])
            if q.get('site')==location and q.get('end_clock')==clock]
    if len(groups)!=1:return None
    g,=groups
    if g.get('mode')=='DETAILED_ACT':
        if len(g.get('claims',[]))!=1:return None
        return g if actual_controllerless_stock_beat(world,g['claims'][0]['actor'],clock)==g else None
    if g.get('mode')!='AGGREGATE_PERIOD':return None
    periods=[p for p in world.get('historical_periods',[]) if (p.get('start'),p.get('end'))==(g.get('start_clock'),clock)]
    if len(periods)!=1:return None
    p,=periods
    rows=[q for q in world.get('controllerless_stock_periods',[]) if q.get('group_ref')==g.get('id')]
    if not rows or len(rows)!=len(g.get('claims',[])):return None
    if any(actual_controllerless_stock_period(world,p['id'],q['source_ref'])!=q for q in rows):return None
    if {q['claim_ref'] for q in rows}!={q['id'] for q in g['claims']}:return None
    return g


def controllerless_material_use_basis(world,actor,location,operation,object_ref,units):
    """Qualified collective material enabling, without assigning stock lots.

    Since the last immediately preceding production boundary, at least
    max(0, expenditure - pre-production stock) units must come from the new
    group's output. A pooled lower/upper bound is not an allocation of the
    actual pieces, a worker title, another actor's intention or perception.
    No speculative attribution across untracked intervening periods.
    """
    if controllerless_stock_contract(world,location) is None:return None
    if operation not in ('MAKE_OBJECT','REPAIR') or units!={'MAKE_OBJECT':2,'REPAIR':1}[operation]:
        raise ValueError('STOCK_USE_OPERATION_SCOPE')
    g=_controllerless_group_at_boundary(world,location,world['clock'])
    if g is None:return None
    stock=_quantity(world['sites'][location]['stock'],'STOCK_USE_OPENING')
    if stock!=Decimal(str(g['closing_stock'])):return None
    used=_quantity(units,'STOCK_USE_UNITS',positive=True)
    if used>stock:raise ValueError('STOCK_USE_EXCEEDS_AVAILABLE')
    return _controllerless_use_from_group(g,actor,operation,object_ref,used)


def _controllerless_use_from_group(g,actor,operation,object_ref,used):
    opening=_quantity(g['opening_stock'],'STOCK_USE_PREPRODUCTION')
    closing=_quantity(g['closing_stock'],'STOCK_USE_OPENING')
    output=closing-opening
    if output<0 or used>closing:raise ValueError('STOCK_USE_UNQUALIFIED_GROUP')
    by_actor={}
    for q in g['claims']:
        aid=q['actor'];by_actor[aid]=by_actor.get(aid,Decimal(0))+_quantity(q['stock_units_produced'],'STOCK_USE_GROUP_OUTPUT')
    if sum(by_actor.values(),Decimal(0))!=output:raise ValueError('STOCK_USE_OUTPUT_NONCONSERVATION')
    row={'group_ref':g['id'],'site':g['site'],'actor':actor,'operation':operation,
         'object_ref':object_ref,'clock':g['end_clock']+1,'expenditure_units':float(used),
         'opening_stock':float(closing),'preproduction_stock':float(opening),
         'group_produced_units':float(output),
         'minimum_group_output_used':float(max(Decimal(0),used-opening)),
         'maximum_group_output_used':float(min(used,output)),
         'producer_contribution_bounds':[{'actor':aid,'minimum_output_used':float(max(Decimal(0),used-(closing-n))),
                'maximum_output_used':float(min(used,n))} for aid,n in sorted(by_actor.items())],
         'not_unit_identification_title_knowledge_or_motive':True,'grade':GRADE}
    row['id']=stable_id('controllerless_pooled_material_use',row)
    return row


def actual_controllerless_material_use(world,object_ref,clock):
    """Re-read the native object labor and actual public operation.

    This is an analytic world-side dependency, not a new sense datum or
    actor-attributed gratitude. Independent artifact title stays with the
    original artifact owner.
    """
    try:
        obj=world['material_objects'][object_ref]
        rows=[r for r in obj.get('objective_labor_history',[]) if r.get('clock')==clock and r.get('controllerless_pool_use_basis')]
        if len(rows)!=1:return None
        labor,=rows;b=labor['controllerless_pool_use_basis']
        aid=labor['actor'];op=labor['operation'];site=b['site']
        units={'MAKE_OBJECT':2,'REPAIR':1}.get(op)
        if units is None or labor['material_stock_units']!=units:return None
        events=[e for e in world.get('public_history',[]) if e.get('clock')==clock and e.get('actor')==aid
             and e.get('action')==op and e.get('status')=='PERFORMED' and e.get('worked_material_object_ref')==object_ref
             and e.get('outcome')==('MATERIAL_ARTIFACT_PRODUCED' if op=='MAKE_OBJECT' else 'MATERIAL_ARTIFACT_REPAIRED')]
        if len(events)!=1:return None
        g=_controllerless_group_at_boundary(world,site,clock-1)
        if g is None or b!=_controllerless_use_from_group(g,aid,op,object_ref,Decimal(units)):return None
        if (labor.get('site')!=site or labor.get('stock_before')!=g['closing_stock']
                or Decimal(str(labor['stock_after']))!=Decimal(str(g['closing_stock']))-units):return None
        claims=[c for c in world.get('material_claims',[]) if c.get('clock')==clock and c.get('worker')==aid
                and c.get('object_ref')==object_ref and c.get('material_used')==units and c.get('controllerless_pool_use_basis')==b]
        if len(claims)!=1:return None
        return copy(b)
    except (KeyError,ValueError,TypeError,ArithmeticError,AttributeError):return None


def actual_controllerless_pool_allotment(world,contract_ref,clock):
    """Exact actual noncash allotment, with a conservative source bound.

    If production and allotment share the end boundary, production already
    completed its earlier work interval before the supply owner settled.
    No incoming supply finances same-boundary resale; no specific piece,
    consent, motive, title or nutrition inferred. If the preceding group
    cannot be joined, actual transfer remains known, provenance unknown.
    """
    try:
        contracts,seen=institutional_supply_contracts(world)
        c=contracts.get(contract_ref);row=seen.get((contract_ref,clock))
        if c is None or c['policy']!=SUPPLY_POOL_RELEASE_POLICY or row is None:return None
        g=_controllerless_group_at_boundary(world,c['supplier_site'],clock)
        out={'settlement_ref':row['id'],'contract_ref':contract_ref,'clock':clock,
             'site':c['supplier_site'],'recipient_site':c['buyer_site'],'institution':c['buyer'],
             'delivered_units':row['delivered_units'],'paid':0.,'not_worker_consent_title_or_wage':True,'grade':GRADE}
        if g is not None and g['closing_stock']==row['supplier_opening_stock']:
            used=Decimal(str(row['delivered_units']));opening=Decimal(str(g['opening_stock']))
            produced=Decimal(str(g['closing_stock']))-opening
            out.update(group_ref=g['id'],minimum_group_output_released=float(max(Decimal(0),used-opening)),
                       maximum_group_output_released=float(min(used,produced)))
        else:out['group_provenance']='UNKNOWN_NOT_EXACT_BOUNDARY'
        return out
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):return None


PROSPECTIVE_STOCK_CIRCULATION_POLICY='SOURCEFREE_PROSPECTIVE_STOCK_CIRCULATION_R1'


def post_sourcefree_stock_circulation(world,spec):
    """Admit a future material relation at the current independent cutoff.

    Existing production and supply owners retain the actual inventory and
    schedule. Posting establishes neither a delivery nor the worker's assent.
    Never modify the terms of an already settled or future existing charter.
    """
    from .types import digest
    fields={'policy','source_ref','at_world_clock','contracts'}
    if type(spec) is not dict or set(spec)!=fields or spec['policy']!=PROSPECTIVE_STOCK_CIRCULATION_POLICY:
        raise ValueError('STOCK_CIRCULATION_INVALID_SPEC')
    source=spec['source_ref'];start=spec['at_world_clock'];now=world['clock'];contracts=spec['contracts']
    if (type(source) is not str or not source.strip() or len(source)>160 or type(start) is not int or not 0<=start<=now
            or type(contracts) is not list or not 1<=len(contracts)<=16
            or any(type(c) is not dict or c.get('policy') not in _NONCASH_SUPPLY_FIELDS
                   or type(c.get('id')) is not str or not c['id'] or type(c.get('first_due')) is not int
                   or c['first_due']<=start for c in contracts)
            or len({c['id'] for c in contracts})!=len(contracts)):
        raise ValueError('STOCK_CIRCULATION_INVALID_TERMS')
    row={'policy':PROSPECTIVE_STOCK_CIRCULATION_POLICY,'source_ref':source,'at_world_clock':start,
         'spec_digest':digest(spec),'contracts':copy(contracts),'not_delivery_or_actor_assent':True,'grade':GRADE}
    row['id']=stable_id('prospective_stock_circulation',row)
    existing=world.get('institutional_supply_contracts',[])
    prior=[r for r in world.get('posted_stock_circulation_sources',[]) if r.get('source_ref')==source]
    if prior:
        if prior!=[row] or any(existing.count(c)!=1 for c in contracts):
            raise ValueError('STOCK_CIRCULATION_CONFLICTING_REPLAY')
        institutional_supply_contracts(world)
        return {'status':'ALREADY_POSTED','source':copy(row)}
    if start!=now:raise ValueError('STOCK_CIRCULATION_NOT_CURRENT_CUT')
    if {c['id'] for c in contracts}&{c['id'] for c in existing}:raise ValueError('STOCK_CIRCULATION_EXISTING_CHARTER')
    staged={**world,'institutional_supply_contracts':copy(existing)+copy(contracts)}
    institutional_supply_contracts(staged)
    world['institutional_supply_contracts']=staged['institutional_supply_contracts']
    world.setdefault('posted_stock_circulation_sources',[]).append(row)
    return {'status':'POSTED_SOURCEFREE','source':copy(row)}


def post_sourcefree_stock_interruption(world,spec):
    """Prospectively withhold a finite noncash circulation interval.

    Does not delete the original arrangement, execute a delivery, consume
    stock, assert participant agreement, or alter the already lived past.
    The existing boundary owner will retain each withheld due receipt.
    """
    from .types import digest
    if type(spec) is not dict or set(spec)!={'policy','source_ref','at_world_clock','contract_ref','first_withheld','last_withheld'}:
        raise ValueError('STOCK_INTERRUPTION_INVALID_SPEC')
    contracts,_=institutional_supply_contracts(world)
    cid=spec['contract_ref']
    if type(cid) is not str or cid not in contracts:raise ValueError('STOCK_INTERRUPTION_INVALID_CONTRACT')
    basis={'spec':copy(spec),'spec_digest':digest(spec),'contract_digest':digest(contracts[cid]),
           'not_actor_consent_or_stock_shortfall_or_contract_rewrite':True,'grade':GRADE}
    row={**basis,'id':stable_id('stock_circulation_interruption',basis)}
    existing=world.get('stock_circulation_interruptions',[])
    prior=[q for q in existing if q['spec']['source_ref']==spec['source_ref']]
    if prior:
        if prior!=[row]:raise ValueError('STOCK_INTERRUPTION_CONFLICTING_REPLAY')
        return {'status':'ALREADY_POSTED','source':copy(row)}
    if type(spec['at_world_clock']) is not int or spec['at_world_clock']!=world['clock']:
        raise ValueError('STOCK_INTERRUPTION_NOT_CURRENT_CUT')
    staged={**world,'stock_circulation_interruptions':copy(existing)+[row]}
    institutional_supply_contracts(staged)
    world['stock_circulation_interruptions']=staged['stock_circulation_interruptions']
    return {'status':'POSTED_SOURCEFREE','source':copy(row)}


def actual_stock_circulation_interruption(world,contract_ref,clock):
    """Only a due and actually withheld delivery, not a future schedule."""
    from .types import digest
    try:
        if type(clock) is not int or not 1<=clock<=world['clock']:return None
        contracts,seen=institutional_supply_contracts(world)
        c=contracts.get(contract_ref);row=seen.get((contract_ref,clock))
        if c is None or row is None or not row.get('circulation_interruption_refs'):return None
        sources=_stock_interruption_sources(world,contracts)
        refs=_stock_interruption_refs(sources,c,clock)
        return {'contract_ref':contract_ref,'clock':clock,'supplier_site':c['supplier_site'],
                'recipient_site':c['buyer_site'],'settlement_ref':row['id'],'settlement_digest':digest(row),
                'interruption_refs':refs,'withheld_units':row['circulation_withheld_units'],
                'simultaneous_lifecycle_withholding':bool(row.get('lifecycle_transition_refs')),
                'not_material_shortage_or_actor_refusal_or_personal_knowledge':True,'grade':GRADE}
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):return None


def stock_input_notice_ref(location):
    return stable_id('posted_local_stock_input',{'site':location})


def stock_input_desk(world,location):
    """An explicit opt-in observable local surface; no private account access."""
    site=world['sites'][location];ref=site.get('controllerless_stock_input_notice_ref')
    if ref is None:return None
    if ref!=stock_input_notice_ref(location) or controllerless_stock_contract(world,location) is None:
        raise ValueError('STOCK_INPUT_DESK_UNQUALIFIED')
    rows=[n for n in world.get('public_notices',[]) if n.get('id')==ref]
    if (len(rows)!=1 or rows[0].get('location')!=location or rows[0].get('public') is not True
            or rows[0].get('public_terms')!=['local_stock_input_inquiry']):
        raise ValueError('STOCK_INPUT_DESK_NOTICE_DIVERGENCE')
    sources=[q for q in world.get('posted_stock_input_sources',[]) if q.get('notice_ref')==ref]
    if sources:
        from .types import digest
        from .practical_inquiry import POSTED_STOCK_INPUT_POLICY
        n=rows[0]
        if len(sources)!=1:raise ValueError('STOCK_INPUT_DESK_SOURCE_DIVERGENCE')
        q=sources[0]
        spec={'policy':POSTED_STOCK_INPUT_POLICY,'source_ref':q.get('source_ref'),
              'at_world_clock':n.get('effective_from'),'id':ref,'location':location,
              'public_text':n.get('public_text'),'public_terms':n.get('public_terms'),
              'effective_until':n.get('effective_until')}
        if (q.get('policy')!=POSTED_STOCK_INPUT_POLICY or q.get('notice_digest')!=digest(n)
                or q.get('at_world_clock')!=n.get('effective_from')
                or q.get('spec_digest')!=digest(spec)):
            raise ValueError('STOCK_INPUT_DESK_SOURCE_DIVERGENCE')
    return rows[0]


def inspect_stock_input(world,actor,location,notice):
    """Actual opening material quantity on a qualified observable surface."""
    from .material_objects import ordinary_actor_visual_access
    from .practical_inquiry import notices_present
    desk=stock_input_desk(world,location)
    if desk is None or notice.get('id')!=desk['id']:return None
    if desk!=notice or desk not in notices_present(world,location,world['clock']):
        raise ValueError('STOCK_INPUT_DESK_NOT_PRESENT')
    if (actor.get('location')!=location or world['positions'].get(actor['id'])!=location
            or not ordinary_actor_visual_access(world,actor,location)):
        return {'status':'BLOCKED','outcome':'LOCAL_STOCK_INPUT_NOT_ACCESSIBLE'}
    if controllerless_stock_opening(world,actor['id'],location) is None:
        return {'status':'BLOCKED','outcome':'LOCAL_STOCK_INPUT_NOT_ACCESSIBLE'}
    c=controllerless_stock_contract(world,location)
    return {'status':'PERFORMED','outcome':'LOCAL_STOCK_INPUT_INSPECTED','notice_ref':desk['id'],
            'actor':actor['id'],'location':location,'opening_clock':world['clock'],
            'available_input_units':float(_quantity(world['sites'][location]['stock_production_input'],'STOCK_INPUT')),
            'nominal_detailed_work_input_units':float(_quantity(c['stock_units_per_detailed_act'],'STOCK_WORK_RATE',positive=True)),
            'not_future_availability_title_or_causal_explanation':True}


def stock_input_description(row):
    return 'Local work input: '+str(row['available_input_units'])+' modeled units present; ordinary work use '+str(row['nominal_detailed_work_input_units'])+' units.'


def retain_stock_input_inspection(world,row,sign):
    """The actual native read survives later independent material changes."""
    from .types import digest
    if (row.get('status')!='PERFORMED' or row.get('opening_clock')!=world['clock']-1
            or sign.get('stock_input_inspection')!=row):
        raise ValueError('STOCK_INPUT_INSPECTION_SETTLEMENT_DIVERGENCE')
    record={'inspection':copy(row),'cue_ref':sign['id'],'cue_digest':digest(sign),
            'end_clock':world['clock'],'not_automatic_comprehension':True,'grade':GRADE}
    record['id']=stable_id('stock_input_inspection',record)
    rows=world.setdefault('stock_input_inspections',[])
    if any(r['cue_ref']==sign['id'] for r in rows):raise ValueError('STOCK_INPUT_INSPECTION_DUPLICATE')
    rows.append(record)


def _qualified_stock_input_occurrence(world,aid,cue,location):
    """Historical objective inspection and exact authored opening snapshot.

    Does not itself qualify personal reception or present sensory access.
    """
    from .types import digest
    from .practical_inquiry import notices_present
    try:
        t=cue['clock'];row=cue['stock_input_inspection']
        if (type(t) is not int or not 1<=t<=world['clock']
                or cue.get('private_to')!=aid or cue.get('source_actor')!=aid
                or cue.get('location')!=location
                or row.get('actor')!=aid or row.get('location')!=location or row.get('opening_clock')!=t-1
                or row.get('outcome')!='LOCAL_STOCK_INPUT_INSPECTED' or row.get('status')!='PERFORMED'
                or row.get('not_future_availability_title_or_causal_explanation') is not True
                or cue.get('description')!=stock_input_description(row)
                or cue.get('kind')!='performed_inspect' or cue.get('modality')!='visual'
                or cue.get('tags')!=['inspect','public_notice','local_stock_input_inquiry']):return False
        _quantity(row['available_input_units'],'HISTORICAL_STOCK_INPUT')
        _quantity(row['nominal_detailed_work_input_units'],'HISTORICAL_STOCK_RATE',positive=True)
        desk=stock_input_desk(world,location)
        if desk is None or desk['id']!=row['notice_ref'] or desk not in notices_present(world,location,t-1):return False
        records=[q for q in world.get('stock_input_inspections',[]) if q.get('cue_ref')==cue['id']]
        events=[q for q in world.get('public_history',[]) if q.get('actor')==aid and q.get('clock')==t
                 and q.get('action')=='INSPECT' and q.get('status')=='PERFORMED'
                 and q.get('outcome')=='LOCAL_STOCK_INPUT_INSPECTED' and q.get('primary_occurrence_cue_ref')==cue['id']
                 and q.get('inspected_public_notice_ref')==desk['id']]
        if len(records)!=1 or len(events)!=1:return False
        q,=records
        return (q.get('inspection')==row and q.get('cue_digest')==digest(cue) and q.get('end_clock')==t
                and q.get('id')==stable_id('stock_input_inspection',{k:v for k,v in q.items() if k!='id'}))
    except (KeyError,TypeError,ValueError,AttributeError):return False


def qualified_stock_input_sign(world,actor,cue,location):
    """Current visual access, not a persistent statement of now-current stock."""
    from .material_objects import ordinary_actor_visual_access
    try:
        return (cue['clock']==world['clock'] and ordinary_actor_visual_access(world,actor,location)
                and _qualified_stock_input_occurrence(world,actor['id'],cue,location))
    except (KeyError,TypeError,ValueError,AttributeError):return False


def personally_lived_stock_input_observation(world,actor,cue_ref):
    """An earlier locally received quantity, not an explanation or current fact.

    Reuse the same objective occurrence owner, then require the particular
    actor's actual own evidence path, participation and genesis episode.
    A current body/location change does not erase prior own reception.
    """
    from .types import digest
    from .ordinary_occasions import _personally_lived_occurrence
    try:
        signs=[q for q in world.get('cues',[]) if q.get('id')==cue_ref]
        if len(signs)!=1:return None
        cue,=signs;aid=actor['id'];site=cue['location']
        if not _qualified_stock_input_occurrence(world,aid,cue,site):return None
        events=[q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==cue_ref]
        if len(events)!=1:return None
        own=_personally_lived_occurrence(world,actor,events[0],'INSPECT',site)
        if own is None:return None
        record,=[q for q in world['stock_input_inspections'] if q['cue_ref']==cue_ref]
        row=cue['stock_input_inspection']
        basis={'actor':aid,'site':site,'clock':cue['clock'],'observed_opening_clock':row['opening_clock'],
               'notice_ref_as_received':row['notice_ref'],'received_cue_ref':cue_ref,
               'available_input_units_as_received':row['available_input_units'],
               'nominal_detailed_work_input_units_as_received':row['nominal_detailed_work_input_units'],
               'objective_inspection_ref_analyst_only':record['id'],
               'objective_inspection_digest_analyst_only':digest(record),**own,
               'not_current_availability_or_understanding_or_motive':True,'grade':GRADE}
        return {**basis,'id':stable_id('personally_lived_stock_input_observation',basis)}
    except (KeyError,TypeError,ValueError,AttributeError,ArithmeticError):return None


def actual_shared_food_allotment(world,contract_ref,clock):
    """Actual food delivery, not nutrition, family status or a private title."""
    from .types import digest
    try:
        if type(clock) is not int or not 1<=clock<=world['clock']:return None
        contracts,seen=institutional_supply_contracts(world)
        c=contracts.get(contract_ref);row=seen.get((contract_ref,clock))
        if c is None or c['policy']!=SUPPLY_SHARED_FOOD_ALLOTMENT_POLICY or row is None:return None
        return {'contract_ref':contract_ref,'clock':clock,'supplier_site':c['supplier_site'],'recipient_site':c['buyer_site'],
                'settlement_ref':row['id'],'settlement_digest':digest(row),'food_units_delivered':row['delivered_units'],
                'paid':0.,'not_household_relation_title_or_feeding':True,'grade':GRADE}
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):return None


def present_shared_food_opening_after_allotment(world,actor,location):
    """An independently provisioned setting can support first optional local eating.

    The actual delivery qualifies the setting, not an actor's awareness of its
    cause or the identity of present food lots. A current accessible shared
    source and bodily possibility remain necessary. No new right or meal.
    """
    from .organism import eligible
    from .material_conjunction import evaluate_material_conjunction
    from .material_objects import ordinary_actor_visual_access
    aid=actor['id']
    if (actor.get('role')!='adult' or location!='home' or actor.get('location')!=location
            or world['positions'].get(aid)!=location or not eligible(actor['body'],'EAT')[0]
            or not ordinary_actor_visual_access(world,actor,location)
            or 'SHARED_SITE_FOOD' not in current_feeding_sources(world,aid,location,self_meal=True)):
        return False
    gate=evaluate_material_conjunction(world,aid,location,'EAT')
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return False
    contracts,seen=institutional_supply_contracts(world)
    return any(contracts[cid]['policy']==SUPPLY_SHARED_FOOD_ALLOTMENT_POLICY
               and contracts[cid]['buyer_site']==location and row['delivered_units']>0
               for (cid,t),row in seen.items() if t<=world['clock'])


def feasible_shared_meal_after_allotment(world,actors,location,actor_ref,attempt_clock,contract_ref,delivery_clock,max_age):
    """Conjoin an actual unfinished meal, actual later food delivery and present feasibility.

    The public prior act does not distinguish bodily, institutional or material
    causes. No causal attribution to the delivery, appetite, assent, selected
    course or particular food lot follows. The ordinary meal owner still acts.
    """
    from .organism import eligible
    from .material_conjunction import evaluate_material_conjunction
    from .types import digest
    if (any(type(x) is not int for x in (attempt_clock,delivery_clock,max_age))
            or not 1<=max_age<=3650):raise ValueError('FOOD_REOPENING_INVALID_CHRONOLOGY')
    now=world['clock']
    if not 1<=attempt_clock<delivery_clock<=now or now-attempt_clock>max_age:return None
    a=actors.get(actor_ref)
    if (location!='home' or a is None or a.get('id')!=actor_ref or a.get('location')!=location
            or not eligible(a['body'],'EAT')[0]):return None
    events=[e for e in world.get('public_history',[]) if e.get('actor')==actor_ref
            and e.get('clock')==attempt_clock and e.get('action')=='EAT'
            and e.get('status')=='BLOCKED' and e.get('outcome')=='ATTEMPT_NOT_COMPLETED']
    if len(events)!=1:return None
    e,=events
    signs=[q for q in world.get('cues',[]) if q.get('id')==e.get('primary_occurrence_cue_ref')
            and q.get('clock')==attempt_clock and q.get('location')==location
            and q.get('source_actor')==actor_ref and q.get('kind')=='performed_eat'
            and q.get('description')=='ATTEMPT_NOT_COMPLETED']
    if len(signs)!=1:return None
    grant=actual_shared_food_allotment(world,contract_ref,delivery_clock)
    if grant is None or grant['recipient_site']!=location or grant['food_units_delivered']<=0:return None
    if 'SHARED_SITE_FOOD' not in current_feeding_sources(world,actor_ref,location,self_meal=True):return None
    gate=evaluate_material_conjunction(world,actor_ref,location,'EAT')
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    basis={'actor':actor_ref,'site':location,'clock':now,'earlier_unfinished_meal_clock':attempt_clock,
           'earlier_public_event_digest':digest(e),'earlier_sign_ref':signs[0]['id'],'earlier_sign_digest':digest(signs[0]),
           'actual_food_allotment':grant,'present_food_source':'SHARED_SITE_FOOD',
           'structural_gate_decision':gate['decision'],'structural_gate_readset':copy(gate['readset']),
           'not_prior_cause_specific_delivery_units_or_actor_motive_or_future_performance':True,'grade':GRADE}
    return {**basis,'id':stable_id('feasible_shared_meal_after_allotment',basis)}


def actual_controllerless_pool_transfer(world,contract_ref,clock):
    """Exact noncash inter-pool delivery and bounded source-output dependence.

    Both pools are independently qualified. Incoming inputs cannot become
    outgoing output at this boundary; no assigned lots, title, worker assent
    or personal awareness. Source production need not occur at this boundary.
    """
    from .types import digest
    try:
        if type(clock) is not int or not 1<=clock<=world['clock']:return None
        contracts,seen=institutional_supply_contracts(world)
        c=contracts.get(contract_ref);row=seen.get((contract_ref,clock))
        if c is None or c['policy']!=SUPPLY_POOL_TRANSFER_POLICY or row is None:return None
        result={'contract_ref':contract_ref,'settlement_ref':row['id'],'settlement_digest':digest(row),
                'clock':clock,'supplier_site':c['supplier_site'],'recipient_site':c['buyer_site'],
                'delivered_input_units':row['delivered_units'],'paid':0.,
                'not_title_wage_worker_consent_or_knowledge':True,'grade':GRADE}
        if _POOL_TRANSFER_BALANCE_FIELDS<=row.keys():
            result.update(recipient_opening_input=row['pool_transfer_recipient_opening_input'],
                          recipient_closing_input=row['pool_transfer_recipient_closing_input'])
        g=_controllerless_group_at_boundary(world,c['supplier_site'],clock)
        if g is not None and g['closing_stock']==row['supplier_opening_stock']:
            used=_quantity(row['delivered_units'],'POOL_TRANSFER_DELIVERED')
            opening=_quantity(g['opening_stock'],'POOL_TRANSFER_PREPRODUCTION')
            produced=_quantity(g['closing_stock'],'POOL_TRANSFER_OPENING')-opening
            result.update(group_ref=g['id'],minimum_group_output_transferred=float(max(Decimal(0),used-opening)),
                          maximum_group_output_transferred=float(min(used,produced)))
        else:result['group_provenance']='UNKNOWN_NOT_EXACT_BOUNDARY'
        return result
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):return None


def actual_interpool_reproduction(world,contract_ref,transfer_clock,production_end_clock):
    """Conservative composition of an actual transfer and later conversion.

    The receiving group must start at the delivery boundary with the
    precisely retained post-delivery input balance. Unresolved intervening
    changes, absent old balance witnesses, and zero production do not
    qualify. This does not attribute particular material pieces or knowers.
    """
    from .types import digest
    try:
        if (type(transfer_clock) is not int or type(production_end_clock) is not int
                or not 1<=transfer_clock<production_end_clock<=world['clock']):return None
        transfer=actual_controllerless_pool_transfer(world,contract_ref,transfer_clock)
        if transfer is None or 'recipient_closing_input' not in transfer:return None
        loc=transfer['recipient_site']
        g=_controllerless_group_at_boundary(world,loc,production_end_clock)
        if g is None or g['start_clock']!=transfer_clock:return None
        opening=_quantity(g['opening_input'],'INTERPOOL_GROUP_INPUT')
        if opening!=_quantity(transfer['recipient_closing_input'],'INTERPOOL_DELIVERY_CLOSING'):return None
        contracts,rows=institutional_supply_contracts(world)
        if any(transfer_clock<t<production_end_clock and
                c['buyer_site']==loc and _supply_destination_commodity(c)=='stock_production_input'
                for (cid,t),q in rows.items() for c in (contracts[cid],)):return None
        if any(q['site']==loc and q['id']!=g['id'] and
                q['start_clock']<production_end_clock and q['end_clock']>transfer_clock
                for q in world.get('controllerless_stock_history',[])):return None
        delivered=_quantity(transfer['delivered_input_units'],'INTERPOOL_DELIVERED')
        consumed=opening-_quantity(g['closing_input'],'INTERPOOL_REMAINING')
        if not 0<consumed<=opening or delivered>opening:return None
        minimum=max(Decimal(0),consumed-(opening-delivered))
        maximum=min(consumed,delivered)
        out={'transfer_contract_ref':contract_ref,'transfer_clock':transfer_clock,
             'transfer_ref':transfer['settlement_ref'],'transfer_digest':digest(transfer),
             'supplier_site':transfer['supplier_site'],'site':loc,'clock':production_end_clock,
             'receiving_group_ref':g['id'],'receiving_group_digest':digest(g),
             'receiving_mode':g['mode'],'receiving_input_consumed':float(consumed),
             'minimum_transferred_input_consumed':float(minimum),'maximum_transferred_input_consumed':float(maximum),
             'not_specific_lots_individual_credit_actor_knowledge_or_motive':True,'grade':GRADE}
        if 'group_ref' in transfer:
            lo=_quantity(transfer['minimum_group_output_transferred'],'INTERPOOL_SOURCE_MIN')
            hi=_quantity(transfer['maximum_group_output_transferred'],'INTERPOOL_SOURCE_MAX')
            out.update(source_group_ref=transfer['group_ref'],
                       minimum_source_group_output_reconstituted=float(max(Decimal(0),minimum-(delivered-lo))),
                       maximum_source_group_output_reconstituted=float(min(maximum,hi)))
        else:out['source_group_provenance']='UNKNOWN_NOT_EXACT_BOUNDARY'
        return {**out,'id':stable_id('actual_interpool_reproduction',out)}
    except (KeyError,ValueError,TypeError,ArithmeticError,AttributeError):return None


def actual_interpool_reproduction_course(world,contract_ref,transfer_clock,through_clock):
    """Bounded historical composition across successive actual input uses.

    Preserve a particular transferred quantity as an interval in a mixed
    input pool. No individual lots or FIFO assumption. Consumption precedes
    supply at a shared end boundary. Other supplies dilute but do not erase
    prior material dependence. A gap in conservation refuses the course.
    Bounds on the particular source group are a separate nested interval.
    The result is analyst-only, not a participant's historical knowledge.
    """
    from .types import digest
    try:
        if (type(transfer_clock) is not int or type(through_clock) is not int
                or not 1<=transfer_clock<through_clock<=world['clock']
                or through_clock-transfer_clock>3650):return None
        transfer=actual_controllerless_pool_transfer(world,contract_ref,transfer_clock)
        if transfer is None or 'recipient_closing_input' not in transfer:return None
        loc=transfer['recipient_site']
        stock=_quantity(transfer['recipient_closing_input'],'INTERPOOL_COURSE_OPENING')
        delivered=_quantity(transfer['delivered_input_units'],'INTERPOOL_COURSE_DELIVERED')
        if not 0<delivered<=stock:return None
        source=None
        if 'group_ref' in transfer:
            source=(_quantity(transfer['minimum_group_output_transferred'],'INTERPOOL_COURSE_SOURCE_MIN'),
                    _quantity(transfer['maximum_group_output_transferred'],'INTERPOOL_COURSE_SOURCE_MAX'))
            if not 0<=source[0]<=source[1]<=delivered:return None
        lo=hi=delivered
        source_remaining=source
        contracts,receipts=institutional_supply_contracts(world)
        incoming={}
        for (cid,t),row in receipts.items():
            c=contracts[cid]
            if (transfer_clock<t<=through_clock and c['buyer_site']==loc
                    and _supply_destination_commodity(c)=='stock_production_input'):
                incoming.setdefault(t,[]).append(row)
        groups={}
        for g in world.get('controllerless_stock_history',[]):
            if g.get('site')!=loc:continue
            start,end=g['start_clock'],g['end_clock']
            if not transfer_clock<end<=through_clock:continue
            if not transfer_clock<=start<end or end in groups:return None
            exact=_controllerless_group_at_boundary(world,loc,end)
            if exact!=g:return None
            groups[end]=g
        if not groups or through_clock not in groups:return None
        # Require actual detailed group references and period claims to
        # survive independently of the candidate's group list. Legacy
        # unconfigured detailed work is never evidence of feedstock use.
        group_ids={g['id'] for g in groups.values()}
        for e in world.get('public_history',[]):
            if not transfer_clock<e.get('clock',-1)<=through_clock:continue
            ref=e.get('controllerless_stock_group_ref')
            if ref is None:continue
            candidates=[q for q in world.get('controllerless_stock_history',[]) if q.get('id')==ref]
            if len(candidates)!=1:return None
            if candidates[0]['site']==loc and ref not in group_ids:return None
        for q in world.get('controllerless_stock_periods',[]):
            if q.get('site')==loc and transfer_clock<q['end_clock']<=through_clock and q['group_ref'] not in group_ids:return None
        out=[];used_total=Decimal(0);last=transfer_clock
        for t in sorted(set(incoming)|set(groups)):
            g=groups.get(t)
            if g is not None:
                start=g['start_clock']
                if start<last or any(start<k<t for k in incoming):return None
                if _quantity(g['opening_input'],'INTERPOOL_COURSE_GROUP_OPENING')!=stock:return None
                after=_quantity(g['closing_input'],'INTERPOOL_COURSE_GROUP_CLOSING')
                used=stock-after
                if used<0:return None
                row={'kind':'ACTUAL_PRODUCTION','start_clock':start,'clock':t,'group_ref':g['id'],
                     'group_digest':digest(g),'mode':g['mode'],'input_consumed':float(used),
                     'minimum_transfer_input_consumed':float(max(Decimal(0),used-(stock-lo))),
                     'maximum_transfer_input_consumed':float(min(hi,used))}
                lo=max(Decimal(0),lo-used);hi=min(hi,after)
                if source_remaining is not None:
                    slo,shi=source_remaining
                    row.update(minimum_source_group_input_consumed=float(max(Decimal(0),used-(stock-slo))),
                               maximum_source_group_input_consumed=float(min(shi,used)))
                    source_remaining=(max(Decimal(0),slo-used),min(shi,after))
                stock=after;used_total+=used;last=t
                row.update(remaining_transfer_minimum=float(lo),remaining_transfer_maximum=float(hi),
                           closing_input=float(stock))
                out.append(row)
            rows=incoming.get(t,[])
            if rows:
                addition=sum((_quantity(q['delivered_units'],'INTERPOOL_COURSE_NEW_INPUT') for q in rows),Decimal(0))
                after=stock+addition
                for q in rows:
                    if _POOL_TRANSFER_BALANCE_FIELDS<=q.keys() and (
                            _quantity(q['pool_transfer_recipient_opening_input'],'INTERPOOL_COURSE_RECEIPT_OPENING')!=stock
                            or _quantity(q['pool_transfer_recipient_closing_input'],'INTERPOOL_COURSE_RECEIPT_CLOSING')!=after):return None
                out.append({'kind':'ACTUAL_INCOMING_INPUT','clock':t,'opening_input':float(stock),
                    'added_input':float(addition),'closing_input':float(after),
                    'receipt_refs':[q['id'] for q in sorted(rows,key=lambda q:q['id'])],
                    'receipt_digests':[digest(q) for q in sorted(rows,key=lambda q:q['id'])]})
                stock=after;last=t
        if used_total<=0 or not 0<=lo<=hi<=stock:return None
        if through_clock==world['clock'] and stock!=_quantity(world['sites'][loc]['stock_production_input'],'INTERPOOL_COURSE_CURRENT_CLOSING'):return None
        result={'transfer_contract_ref':contract_ref,'transfer_clock':transfer_clock,
            'transfer_ref':transfer['settlement_ref'],'transfer_digest':digest(transfer),
            'site':loc,'supplier_site':transfer['supplier_site'],'clock':through_clock,
            'course':out,'total_input_consumed':float(used_total),'closing_input':float(stock),
            'minimum_transferred_input_consumed':float(delivered-hi),
            'maximum_transferred_input_consumed':float(delivered-lo),
            'remaining_transferred_input_minimum':float(lo),'remaining_transferred_input_maximum':float(hi),
            'not_lot_identity_additive_individual_credit_or_actor_knowledge':True,'grade':GRADE}
        if source_remaining is not None:
            slo,shi=source_remaining
            # Starting source quantity itself is uncertain. These
            # cumulative bounds need not attain together with each
            # individual group's marginal bounds.
            result.update(source_group_ref=transfer['group_ref'],
                minimum_source_group_output_reconstituted=float(max(Decimal(0),source[0]-shi)),
                maximum_source_group_output_reconstituted=float(min(source[1]-slo,used_total)))
        else:result['source_group_provenance']='UNKNOWN_NOT_EXACT_BOUNDARY'
        return {**result,'id':stable_id('actual_interpool_reproduction_course',result)}
    except (KeyError,ValueError,TypeError,ArithmeticError,AttributeError):return None


def actual_controllerless_input_grant(world,contract_ref,clock):
    """A settled institutional grant into a feedstock pool, never a payment."""
    from .types import digest
    try:
        if type(clock) is not int or not 1<=clock<=world['clock']:return None
        contracts,seen=institutional_supply_contracts(world)
        c=contracts.get(contract_ref);q=seen.get((contract_ref,clock))
        if c is None or c['policy']!=SUPPLY_GRANT_POLICY or q is None:return None
        return {'contract_ref':contract_ref,'settlement_ref':q['id'],'settlement_digest':digest(q),
                'clock':clock,'supplier_site':c['supplier_site'],'recipient_site':c['buyer_site'],
                'supplier':c['supplier'],'delivered_input_units':q['delivered_units'],
                'not_worker_knowledge_or_title_or_automatic_later_work':True,'grade':GRADE}
    except (KeyError,TypeError,ValueError,ArithmeticError,AttributeError):return None


def feasible_stock_work_after_grant(world,actors,location,actor_ref,shortage_clock,grant_contract_ref,grant_clock,max_age):
    """Actual prior material obstruction, a later delivery, and now open work.

    Three facts in historical conjunction, not a claim that individual units
    of the earlier grant remain in stock or that it supplies the actor's reason.
    No time allocation, future act, motivation or perception is performed here.
    """
    from .organism import eligible
    from .material_conjunction import evaluate_material_conjunction
    from .types import digest
    if (any(type(x) is not int for x in (shortage_clock,grant_clock,max_age))
            or not 1<=max_age<=3650):
        raise ValueError('STOCK_REOPENING_INVALID_CHRONOLOGY')
    now=world['clock']
    if not 1<=shortage_clock<grant_clock<=now or now-shortage_clock>max_age:return None
    a=actors.get(actor_ref)
    if (a is None or a.get('id')!=actor_ref or a.get('location')!=location
            or not eligible(a['body'],'WORK')[0]):return None
    shortage=actual_stock_shortage(world,actor_ref,location,shortage_clock)
    grant=actual_controllerless_input_grant(world,grant_contract_ref,grant_clock)
    if grant is None:grant=actual_controllerless_pool_transfer(world,grant_contract_ref,grant_clock)
    if (shortage is None or grant is None or grant['recipient_site']!=location
            or grant['delivered_input_units']<=0):return None
    contract=controllerless_stock_opening(world,actor_ref,location)
    if contract is None:return None
    site=world['sites'][location]
    input_units=_quantity(site['stock_production_input'],'STOCK_INPUT')
    if input_units<=0:return None
    gate=evaluate_material_conjunction(world,actor_ref,location,'WORK')
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    rate=_quantity(contract['stock_units_per_detailed_act'],'DETAILED_STOCK_RATE',positive=True)
    basis={'actor':actor_ref,'site':location,'clock':now,'shortage_ref':shortage['id'],
           'shortage_digest':digest(shortage),'actual_grant':grant,'contract_digest':digest(contract),
           'opening_input_units':float(input_units),'possible_stock_units':float(min(input_units,rate)),
           'structural_gate_decision':gate['decision'],'structural_gate_readset':copy(gate['readset']),
           'not_specific_grant_units_or_actor_reason_or_future_performance':True,'grade':GRADE}
    return {**basis,'id':stable_id('feasible_stock_work_after_grant',basis)}


def stock_shortage_opening(world,actor,location):
    """Distinguish exhausted means from bodily, wage or access refusal."""
    c=controllerless_stock_opening(world,actor,location)
    if c is None or _quantity(world['sites'][location]['stock_production_input'],'STOCK_INPUT')!=0:return None
    return {'actor':actor,'location':location,'opening_clock':world['clock'],'contract':copy(c),
            'opening_input':0.,'opening_stock':world['sites'][location]['stock'],
            'reason_analyst_only':'NO_CONTROLLERLESS_WORK_INPUT_AT_ATTEMPT'}


def retain_stock_shortage(world,opening,summary,sign):
    from .types import digest
    if (summary.get('actor')!=opening['actor'] or summary.get('action')!='WORK'
            or summary.get('status')!='BLOCKED' or summary.get('outcome')!='CONTROLLERLESS_STOCK_INPUT_OR_ACCESS_UNAVAILABLE'
            or world['clock']!=opening['opening_clock']+1):
        raise ValueError('STOCK_SHORTAGE_SETTLEMENT_DIVERGENCE')
    events=[e for e in world['public_history'] if e.get('primary_occurrence_cue_ref')==sign['id']]
    if len(events)!=1:raise ValueError('STOCK_SHORTAGE_OCCURRENCE_DIVERGENCE')
    row={'opening':copy(opening),'end_clock':world['clock'],'sign_ref':sign['id'],
         'public_event_digest':digest(events[0]),'sign_digest':digest(sign),
         'not_actor_knowledge_or_wage_refusal':True,'grade':GRADE}
    row['id']=stable_id('controllerless_stock_shortage',row)
    world.setdefault('controllerless_stock_shortages',[]).append(row)


def actual_stock_shortage(world,actor,location,end_clock):
    """Analyst-only actual obstruction, never a subject's reason by inference."""
    from .types import digest
    try:
        rows=[r for r in world.get('controllerless_stock_shortages',[]) if r.get('end_clock')==end_clock
              and r.get('opening',{}).get('actor')==actor and r['opening'].get('location')==location]
        if len(rows)!=1:return None
        r,=rows;o=r['opening']
        events=[e for e in world.get('public_history',[]) if e.get('actor')==actor and e.get('clock')==end_clock
                and e.get('action')=='WORK' and e.get('status')=='BLOCKED' and e.get('outcome')=='ATTEMPT_NOT_COMPLETED'
                and e.get('primary_occurrence_cue_ref')==r['sign_ref'] and e.get('material_claim_ref') is None
                and digest(e)==r['public_event_digest']]
        cues=[q for q in world.get('cues',[]) if q.get('id')==r['sign_ref'] and q.get('clock')==end_clock
              and q.get('location')==location and q.get('source_actor')==actor and q.get('kind')=='performed_work'
              and q.get('description')=='ATTEMPT_NOT_COMPLETED' and digest(q)==r['sign_digest']]
        if (len(events)!=1 or len(cues)!=1 or o['opening_clock']!=end_clock-1
                or o['opening_input']!=0. or o['reason_analyst_only']!='NO_CONTROLLERLESS_WORK_INPUT_AT_ATTEMPT'
                or r['id']!=stable_id('controllerless_stock_shortage',{k:v for k,v in r.items() if k!='id'})
                or r['not_actor_knowledge_or_wage_refusal'] is not True
                or controllerless_stock_contract(world,location)!=o['contract']):return None
        if any(g.get('site')==location and g.get('end_clock')==end_clock and g.get('mode')=='DETAILED_ACT'
               and any(q.get('actor')==actor for q in g.get('claims',[])) for g in world.get('controllerless_stock_history',[])):return None
        return copy(r)
    except (KeyError,ValueError,TypeError,AttributeError,ArithmeticError):return None


def possible_stock_input_change_formations(world,actor,experience,event_ref):
    """Two actual own observations of one changing material relation.

    Only a current actor-elected inspection may offer this optional local
    contextual meaning. Neither quantity implies understanding, causal
    knowledge, a fixed plan, or a newly acquired operative means.
    """
    aid=actor['id'];clock=experience.get('clock');site=experience.get('location')
    if (experience.get('actor')!=aid or experience.get('own_action')!='INSPECT'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or type(clock) is not int or clock!=world['clock']
            or world['positions'].get(aid)!=site):return []
    current=[]
    for sign in experience.get('perceived_cues',[]):
        if 'stock_input_inspection' not in sign:continue
        now=personally_lived_stock_input_observation(world,actor,sign['id'])
        if now is not None and now['event_ref']==event_ref and now['experience_ref']==experience['ref']:current.append(now)
    if len(current)!=1:return []
    now,=current;notice=now['notice_ref_as_received']
    from .practical_inquiry import selected_own_local_notice_receipt
    if not selected_own_local_notice_receipt(world,actor,experience,event_ref,notice,now['episode_ref']):return []
    # Search bounded actual earlier inspection receipts, not all world stock
    # histories. The last qualified own observation at this desk controls.
    previous=[]
    for n in actor.get('notice_exposures',[])[-64:]:
        t=n.get('inspected_at_clock')
        if n.get('public_notice_ref')!=notice or type(t) is not int or not 0<t<clock:continue
        row=personally_lived_stock_input_observation(world,actor,n.get('received_cue_ref'))
        if row is not None and row['site']==site and row['clock']==t and row['experience_ref']==n.get('experience_ref') and row['event_ref']==n.get('event_ref'):
            previous.append(row)
    if not previous:return []
    previous.sort(key=lambda q:(q['clock'],q['id']))
    prior=previous[-1]
    if sum(x['clock']==prior['clock'] for x in previous)!=1:return []
    if prior['available_input_units_as_received']==now['available_input_units_as_received']:return []
    def received(q):
        return {k:q[k] for k in ('received_cue_ref','observed_opening_clock','available_input_units_as_received',
                                  'nominal_detailed_work_input_units_as_received')}
    return [{'kind':'ADD_FORM','actor':aid,'location':site,'as_of_clock':clock,
             'prior_received_input_snapshot':received(prior),'current_received_input_snapshot':received(now),
             'formation_basis':{'experience_ref':experience['ref'],'cue_refs':[now['received_cue_ref']],
                 'prior_episode_refs':[prior['episode_ref']],'source_form_refs':[],
                 'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
             'optional_formation_not_current_stock_or_cause_or_new_means':True}]
