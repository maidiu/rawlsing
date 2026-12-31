"""B126: continuing semantically originated inquiry through incumbent Study.

The model proposes accounts and finite falsifiers; only owner evidence and
the existing compatible-law solver determine empirical dispositions.
"""
from collections import defaultdict
from fractions import Fraction as F
import json
import z3
from mastra.families import Held, separate_each
from mastra.custody import LocalState
from B134_SEMANTIC_ACQUISITION import acquire_one
import B138_SEMANTIC_SOLICITATION as solicitation
import B130_RIVAL_GEOMETRY as geometry
import B132_RESEARCH_PORTFOLIO as portfolio
import B144_CONCEPTUAL_ABSTRACTION as concepts
import B146_CONCEPTUAL_INQUIRY as concept_work
from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
from B125_SEMANTIC_ORIGINATION import (
    read_cut, originate, compile_rivals, decode_proposal, digest, freeze, encode)


def _selector(event, focus):
    ix = tuple(focus.index(a) for a in event["axes"])
    allowed = frozenset(map(tuple,event["cells"]))
    return lambda row: tuple(row[i] for i in ix) in allowed


def _prepare(rivals, focus):
    compiled, groups = [], []
    for rival in rivals:
        group = []
        for claim in rival["claims"]:
            group.append(len(compiled))
            compiled.append((_selector(claim["event"],focus),
                             _selector(claim["given"],focus),
                             F(claim["lo"]),F(claim["hi"]),claim["min_n"]))
        groups.append(tuple(group))
    return tuple(compiled), tuple(groups)


def _counts(table, prepared):
    return tuple((sum(n for row,n in table.items() if g(row)),
                  sum(n for row,n in table.items() if g(row) and e(row)))
                 for e,g,_,_,_ in prepared)


def _concrete(table, prepared, groups):
    counts = _counts(table,prepared)
    individual = tuple(0 if n < minimum else
                       2 if lo*n <= k <= hi*n else 1
                       for (n,k),(_,_,lo,hi,minimum) in zip(counts,prepared))
    joint = tuple(1 if any(individual[i]==1 for i in g) else
                  2 if all(individual[i]==2 for i in g) else 0 for g in groups)
    return individual, joint, counts


def _symbolic(table, prepared, groups):
    counts = _counts(table,prepared)
    individual = tuple(z3.If(n<minimum,0,z3.If(
        z3.And(k*lo.denominator>=n*lo.numerator,
               k*hi.denominator<=n*hi.numerator),2,1))
        for (n,k),(_,_,lo,hi,minimum) in zip(counts,prepared))
    joint = tuple(z3.If(z3.Or(*(individual[i]==1 for i in g)),1,
                       z3.If(z3.And(*(individual[i]==2 for i in g)),2,0))
                  for g in groups)
    # Joint discriminator must identify every individual and rival decision,
    # not merely each rival's cheapest separate request.
    vector = (*individual,*joint)
    code = sum(v*3**i for i,v in enumerate(vector))
    return (*vector,code)


_LABELS = {0:"INSUFFICIENT_SUPPORT",1:"PREDICTION_CONTRADICTED",
           2:"PREDICTION_SURVIVES"}


def adjudicate(study, rivals, *, authorized_offers=(), cell_budget=8192,
               timeout_ms=2000, max_focus=10, offer_cap=12, pair_budget=8,
               allow_qualified_higher_limits=False):
    """Test predictions against one actual retained joint or all compatible laws.

    Rival survival is not causal identification, representativeness, material
    access, or truth of its narrative. Counts from feasible solver examples
    never enter the observed evidence field.
    """
    cut = read_cut(study)
    if not rivals:
        return dict(cut=cut["cut"],grade="NO_PROPOSAL",rivals=[],request=None)
    focus_cap = 32 if allow_qualified_higher_limits is True else 16
    if (type(allow_qualified_higher_limits) is not bool
            or any(type(v) is not int or v<1 for v in
                   (cell_budget,timeout_ms,max_focus,offer_cap)) or max_focus>focus_cap):
        raise ValueError("bounded adjudication required")
    focus = tuple(a for a in study.refs if any(
        a in c["event"]["axes"]+c["given"]["axes"] for r in rivals
        for c in r["claims"]))
    if len(focus)>max_focus:
        raise Held("semantic focus budget exceeded")
    study._roles(focus)
    prepared, groups = _prepare(rivals,focus)
    pairs, remaining_pairs = geometry.pair_scope(len(rivals),pair_budget)
    pair_coverage=dict(visited=len(pairs),remaining=remaining_pairs)
    offers = tuple(map(tuple,authorized_offers))
    if len(offers)>offer_cap or len(set(offers))!=len(offers):
        raise ValueError("distinct bounded authorized offers required")
    for q in offers:
        if not q:
            raise ValueError("empty offered scope")
        study._roles(q)
    def result(status, indices, *, actual_counts=None):
        return [dict(id=r["id"],status=status[len(prepared)+j],
            claims=[dict(status=status[i],**(
                {} if actual_counts is None else
                dict(denominator=actual_counts[i][0],numerator=actual_counts[i][1])))
                for i in g]) for j,(r,g) in enumerate(zip(rivals,indices))]

    panel = next((p for p in study.panels if set(focus)<=set(p)),None)
    if panel is not None:
        pin, rows = study._scientific_panel(panel)
        ix = tuple(panel.index(a) for a in focus)
        table = defaultdict(int)
        for row,n in rows:
            table[tuple(row[i] for i in ix)] += n
        individual, joint, counts = _concrete(table,prepared,groups)
        status = tuple(_LABELS[v] for v in (*individual,*joint))
        output = dict(cut=cut["cut"],grade="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY",
            focus=list(focus),observed_pin=freeze(pin),observed_n=sum(table.values()),
            rivals=result(status,groups,actual_counts=counts),request=None,
            rival_comparisons=geometry.observed(rivals,joint,pairs),pair_coverage=pair_coverage)
    else:
        # Offers outside the measured focus are not silently used as evidence.
        # Include a full-focus scientific nomination even without authorization.
        eligible = [q for q in offers if set(q)<=set(focus)
                    and not any(set(q)<=set(p) for p in study.panels)]
        excluded = [list(q) for q in offers if q not in eligible]
        search = tuple(dict.fromkeys((*eligible,focus)))
        def decisions(table):
            base=_symbolic(table,prepared,groups)
            joint=base[len(prepared):-1]
            return (*base,*geometry.symbolic(joint,pairs,z3))
        all_proofs = separate_each(cut["domains"],cut["basis"],cut["bounds"],focus,
            decisions,search,cell_budget=cell_budget,timeout_ms=timeout_ms)
        base_n=len(prepared)+len(groups)+1
        if len(all_proofs)!=base_n+10*len(pairs):
            raise Held("incomplete scientific decisions")
        proofs=all_proofs[:base_n]
        pair_proofs=all_proofs[base_n:]
        try:
            comparisons=geometry.decode(rivals,pairs,pair_proofs,
                lambda table:_concrete(table,prepared,groups)[1],eligible)
        except ValueError as e:
            raise Held("inconsistent rival geometry: "+str(e)) from e
        labels=[]
        for i,proof in enumerate(proofs[:-1]):
            if proof.selected == ():
                if proof.conflict:
                    raise Held("invariant decision has conflicting witness")
                individual,joint,_ = _concrete(proof.example,prepared,groups)
                labels.append(_LABELS[(*individual,*joint)[i]])
            else:
                labels.append("UNRESOLVED_COMPATIBLE_LAWS")
        whole=proofs[-1]
        selected=geometry.select_pair(comparisons,eligible)
        if selected is None:
            selected=next((q for q in (whole.selected,
                      *(p.selected for p in proofs[:-1])) if q and q in eligible),None)
        output=dict(cut=cut["cut"],grade="COMPATIBLE_FINITE_LAW_NOT_OBSERVATION",
            focus=list(focus),rivals=result(labels,groups),
            proof=freeze(proofs),pair_proof=freeze(pair_proofs),
            rival_comparisons=comparisons,pair_coverage=pair_coverage,
            nomination=None if whole.selected is None
                else list(whole.selected),excluded_offers=excluded,
            request=None if selected is None else list(selected))
    if read_cut(study)["cut"]!=cut["cut"]:
        raise Held("scientific evidence changed during adjudication")
    return output


def _guarded_callback(study, callback, value):
    """Local graph custody, not a sandbox for arbitrary Python or external spend."""
    snapshot=LocalState(study)
    try:
        answer=callback(value)
        if not snapshot.unchanged():
            raise Held("semantic callback mutated incumbent Study custody")
        return answer
    except BaseException:
        snapshot.restore()
        raise


def _plain(x):
    return json.loads(encode(x))


def _validate_history(history):
    parent=None
    for record in history:
        if type(record) is not dict:
            raise ValueError("invalid inquiry history")
        if record.get("parent")!=parent:
            raise Held("broken inquiry lineage")
        body={k:v for k,v in record.items() if k!="id"}
        if record.get("id")!=digest(body):
            raise Held("changed inquiry record")
        parent=record["id"]
    return parent


def _reopen(study, previous, cut):
    if previous is None:
        return [],[]
    if previous["basis"]!=digest(cut["basis"]) or any(
        cut["meanings"].get(a)!=pin for a,pin in previous["meanings"].items()):
        raise Held("historical study meaning or basis changed; explicit transfer required")
    live={digest(p) for p in cut["pins"]}
    if "source_pin_ids" not in previous:
        raise Held("legacy inquiry checkpoint requires explicit migration")
    if not set(previous["source_pin_ids"])<=live:
        raise Held("historical retained scientific pin no longer present")
    raw=[{k:r[k] for k in ("name","account","grounds","claims","unmeasured")}
         for r in previous["active"]]
    signals=previous["active_signals"]
    reopened=compile_rivals(dict(rivals=raw,reason="Reopen historical rivals"),
        cut["domains"],signals)["rivals"]
    if reopened!=previous["active"]:
        raise Held("historical rival binding changed")
    return reopened,signals


def _retested_signal(cut, rivals, assessment):
    signal=dict(kind="RETESTED_RIVAL_FAMILY",scope=assessment["focus"],
        family=portfolio.family(rivals),rivals=[
            dict(id=r["id"],name=r["name"],account=r["account"],
                 assessment=a) for r,a in zip(rivals,assessment["rivals"])],
        comparisons=assessment.get("rival_comparisons",[]),
        grade=assessment["grade"])
    signal["id"]=digest((cut["cut"],signal))
    return signal


def _bank_record(cut,*,parent,authorized_offers,evaluation_options,research,reopened,
                 held_reopenings,chosen,origins,solicitation_record,compiled,model_receipt,
                 active,active_signals,reassessment,assessment,operational_revision,
                 contextual_transfer=None):
    """Same immutable inquiry record for ordinary and context-transferred roots."""
    body=dict(parent=parent,cut=cut["cut"],basis=digest(cut["basis"]),
        offered_scopes=authorized_offers,evaluation_options=evaluation_options,
        research_portfolio={k:v for k,v in research.items() if k!="selected"},
        reopened_investigations=reopened,held_reopenings=held_reopenings,
        inquiry_selection=chosen,
        meanings=cut["meanings"],source_pins=freeze(cut["pins"]),
        source_pin_ids=[digest(p) for p in cut["pins"]],
        origin=origins,solicitation=solicitation_record,proposal=compiled,model_receipt=model_receipt,
        active=active,active_signals=active_signals,
        retrospective=reassessment,assessment=assessment,
        operational_revision=operational_revision,
        grade="SEMANTIC_CONJECTURE_PLUS_SOURCE_QUALIFIED_EMPIRICAL_TEST")
    if contextual_transfer is not None:body["contextual_transfer"]=contextual_transfer
    body=_plain(body)
    return dict(body,id=digest(body))


def step(study, proposer, *, history=(), scan_budget=24, max_signals=12,
         authorized_offers=(), cell_budget=8192, timeout_ms=2000,
         bridge_budget=8, pair_budget=8, higher_budget=8, max_joint_order=4,
         face_cap=64, reopen_budget=2, portfolio_cap=8,
         max_targets=2, max_context=1, max_focus=10,
         allow_qualified_higher_limits=False):
    """One origin→abduction→falsification→revision step. Caller banks record.

    The explicitly supplied semantic callback receives JSON, not Study or
    an issuer. It may be an LLM, a human, or a deterministic test double.
    No provider invocation, spending or private-data egress is implied.
    """
    if type(max_signals) is not int or not 1<=max_signals<=32:
        raise ValueError("bounded semantic context")
    if len(history)>128:
        raise Held("history window requires explicit continuation compaction")
    parent=_validate_history(history)
    authorized_offers=tuple(map(tuple,authorized_offers))
    cut=read_cut(study)
    evaluation_options=digest((cell_budget,timeout_ms,pair_budget))
    previous=history[-1] if history else None
    old,old_signals=_reopen(study,previous,cut)
    if old:
        reassessment=adjudicate(study,old,authorized_offers=authorized_offers,
                               cell_budget=cell_budget,timeout_ms=timeout_ms,
                               max_focus=max_focus,pair_budget=pair_budget,
                               allow_qualified_higher_limits=allow_qualified_higher_limits)
    else:
        reassessment=None
    current=dict(panels=[dict(id=digest(p),axes=list(p[0])) for p in cut["pins"]],
                 offers=authorized_offers,evaluation_options=evaluation_options,
                 domains=cut["domains"],cell_budget=cell_budget)
    retest_context=digest((evaluation_options,authorized_offers))
    preferred=solicitation.preferred_families(history,cut,min(cell_budget,4096),retest_context)
    blocked=solicitation.blocked_families(history,cut,min(cell_budget,4096),retest_context)
    research=portfolio.planning(history,current,exclude=portfolio.family(old) if old else None,
                                budget=reopen_budget,summary_cap=portfolio_cap,preferred=preferred,blocked=blocked)
    reopened=[];held_reopenings=[];retested=[]
    if reassessment is not None:
        signal=concepts.annotate(_retested_signal(cut,old,reassessment),
            study,cut,history,old,max_cells=min(cell_budget,4096))
        reassessment=concept_work.qualify(reassessment,signal.get("conceptual_diagnostics",()),current)
        retested.append(signal)
    for selected in research["selected"]:
        origin=selected["origin"]
        try:
            prior,_=_reopen(study,origin,cut)
            exact=adjudicate(study,prior,authorized_offers=authorized_offers,
                cell_budget=cell_budget,timeout_ms=timeout_ms,max_focus=max_focus,
                pair_budget=pair_budget,allow_qualified_higher_limits=allow_qualified_higher_limits)
        except Held as e:
            held_reopenings.append(dict(family=selected["family"],
                origin_record_id=origin["id"],reason=str(e)))
            continue
        signal=concepts.annotate(_retested_signal(cut,prior,exact),
            study,cut,history,prior,max_cells=min(cell_budget,4096))
        exact=concept_work.qualify(exact,signal.get("conceptual_diagnostics",()),current)
        reopened.append(dict(family=selected["family"],origin_record_id=origin["id"],
                             reason=selected["reason"],assessment=exact))
        retested.append(signal)
    cursors=previous["origin"]["cursors"] if previous else None
    # Drain already discovered opportunities before expanding the cursor frontier.
    # A zero-budget scan retains exact cursor identity and does not lose unvisited work.
    deferred=solicitation.ready_discovery(history,cut,min(cell_budget,4096))
    origins=originate(study,budget=0 if deferred else scan_budget,
                      max_targets=max_targets,max_context=max_context,
                      max_cells=min(cell_budget,4096),cursors=cursors,
                      bridge_budget=0 if deferred else bridge_budget,
                      higher_budget=0 if deferred else higher_budget,
                      max_joint_order=max_joint_order,face_cap=face_cap,
                      allow_qualified_higher_limits=allow_qualified_higher_limits)
    signals,solicitation_record=solicitation.choose(study,cut,history,origins["signals"],
        retested,limit=max_signals,max_cells=min(cell_budget,4096),scan_deferred=deferred,
        retest_context=retest_context,failed_families=tuple(r['family'] for r in held_reopenings))
    payload=dict(task="Originate or revise genuinely different relational accounts. "
        "These are measured descriptions, not causal or population warrants. "
        "UNOBSERVED_BRIDGE margins are separately observed, never a joint or a correlation. "
        "UNOBSERVED_HIGHER_ORDER_JOINT has all proper faces retained, not a full joint; "
        "higher-order effects are hypotheses until exact discrimination or observation. "
        "Use exact response strings; preserve unmeasured mechanisms as conjectures. "
        "Propose at least two operationally different rivals or explicitly none.",
        roles={a:dict(meaning=study.meanings[a].meaning,
             edition=study.meanings[a].edition,ancestry=freeze(study.meanings[a].ancestry),
             states=list(cut["domains"][a])) for a in cut["domains"]},
        configurations=signals,previous_rivals=old,
        conceptual_construction_contract=concepts.CONTRACT,
        historical_research=research["summary"],
        reopened_investigations=[dict(family=r["family"],origin_record_id=r["origin_record_id"],
            reason=r["reason"],assessment={k:v for k,v in r["assessment"].items()
                if k not in ("proof","pair_proof")}) for r in reopened],
        held_reopenings=held_reopenings,
        historical_evidence_grade="PREVIOUS_PROPOSALS_RETESTED_NOT_AUTHENTICATED_PAST_OBSERVATIONS",
        previous_dispositions=None if reassessment is None else reassessment["rivals"],
        previous_rival_comparisons=None if reassessment is None else reassessment["rival_comparisons"],
        scientific_revision_instruction="If rival survival is equivalent on the compatible family, "
            "propose genuinely new measurable consequences rather than merely renamed accounts. "
            "Co-survival or joint contradiction is not proof of either explanation.",
        output_contract={"reason":"why these investigations matter or none",
          "rivals":[{"name":"short name","account":"relational mechanism conjecture",
            "grounds":["configuration id"],"unmeasured":["unobserved mechanism"],
            "claims":[{"event":{"axes":["role"],"cells":[["exact state"]]},
              "given":{"axes":[],"cells":[[]]},"lo":"1/2","hi":"1","min_n":1}]}]})
    model_receipt=None
    if not signals:
        compiled=dict(rivals=[],reason="No qualifying configuration in bounded scan")
    else:
        prompt=encode(payload)
        proposed=_guarded_callback(study,proposer,prompt)
        model_receipt=receipt_for(proposer,prompt,proposed)
        compiled=compile_rivals(decode_proposal(proposed),cut["domains"],signals)
    if compiled.get("concepts"):
        compiled["conceptual_diagnostics"]=concepts.diagnose(study,cut,compiled["concepts"],
            max_cells=min(cell_budget,4096))
    if read_cut(study)["cut"]!=cut["cut"]:
        raise Held("model callback invalidated retained empirical grounds")
    active=compiled["rivals"] or old
    active_signals=signals if compiled["rivals"] else old_signals
    if compiled["rivals"]:
        assessment=adjudicate(study,active,authorized_offers=authorized_offers,
                             cell_budget=cell_budget,timeout_ms=timeout_ms,
                             max_focus=max_focus,pair_budget=pair_budget,
                             allow_qualified_higher_limits=allow_qualified_higher_limits)
        assessment=concept_work.qualify(assessment,compiled.get("conceptual_diagnostics",()),current)
    else:
        assessment=reassessment or adjudicate(study,[])
    if read_cut(study)["cut"]!=cut["cut"]:
        raise Held("changed final inquiry grounds")
    retro=portfolio.retrospective_row(previous,reassessment,cut["cut"])
    chosen=portfolio.selection(assessment,reopened,retrospective=retro)
    return _bank_record(cut,parent=parent,authorized_offers=authorized_offers,
        evaluation_options=evaluation_options,research=research,reopened=reopened,
        held_reopenings=held_reopenings,chosen=chosen,origins=origins,
        solicitation_record=solicitation_record,compiled=compiled,model_receipt=model_receipt,
        active=active,active_signals=active_signals,reassessment=reassessment,assessment=assessment,
        operational_revision=sorted(r["operational_signature"] for r in old)
            !=sorted(r["operational_signature"] for r in active))


def _enabled_scan(record,options):
    """Unsearched disabled scopes remain unsearched, not executable work."""
    origin=record["origin"]
    if options.get("scan_budget",24) and any(v[2] for v in origin["coverage"]):
        return True
    if options.get("bridge_budget",8) and origin["bridge_coverage"]["remaining"]:
        return True
    if options.get("higher_budget",8) and (record["solicitation"]["scan_deferred"]
            or any(v["remaining"] for v in origin["higher_coverage"])):
        return True
    return False


def pursue(study, proposer, *, rounds, history=(), authorized_offers=(),
           issuer=None, jobs=0, checkpoint=None, **options):
    """Bounded continuing inquiry on the same Study; no new evidence owner.

    Bank each record before asking the incumbent retained-first receiver for
    a selected exact authorized scope. No acquisition after the last round.
    Returned invocation accounting and rollback remain with incumbent custody.
    """
    if (type(rounds) is not int or not 1<=rounds<=8 or type(jobs) is not int
            or jobs<0 or (jobs and issuer is None)):
        raise ValueError("explicit finite inquiry and acquisition budget")
    offers=tuple(map(tuple,authorized_offers))
    history=list(history)
    actions=[]
    stop="ROUND_LIMIT"
    for i in range(rounds):
        record=step(study,proposer,history=history,authorized_offers=offers,**options)
        history.append(record)
        if checkpoint is not None:
            _guarded_callback(study,checkpoint,encode(record))
        choice=record["inquiry_selection"]
        request=choice["request"]
        if request is None:
            # A waiting solicitation must not busy-loop on deliberately disabled
            # scans, even though their unsearched scope remains in the record.
            if (record["solicitation"]["waiting_remaining"]
                    and not record["solicitation"]["ready_remaining"]
                    and not record["operational_revision"]
                    and not _enabled_scan(record,options)
                    and not (options.get("reopen_budget",2) and record["research_portfolio"]["remaining"])):
                stop="SOLICITATION_WAITING_FOR_CHANGED_GROUNDS"
                break
            if (not record["operational_revision"] and not record["origin"]["remaining"]
                    and not record["research_portfolio"]["remaining"]
                    and not record["solicitation"]["ready_remaining"]
                    and not record["solicitation"]["scan_deferred"]):
                if record["solicitation"]["waiting_remaining"]:
                    stop="SOLICITATION_WAITING_FOR_CHANGED_GROUNDS"
                elif i+1<rounds:
                    stop="NO_NEW_DISCRIMINANT_OR_REVISION_IN_BOUNDED_SEARCH"
                break
            if i+1==rounds:
                break
            continue  # permit semantic revision without new evidence
        if i+1==rounds:
            break
        request=tuple(request)
        if request not in offers:
            raise Held("scientific nomination is not acquisition authority")
        before=read_cut(study)
        action,jobs,acquisition_stop=acquire_one(study,request,issuer,jobs,before,parent=record["id"])
        if "family" in choice:
            action["investigation"]=choice["family"]
        if choice["kind"].startswith("CONCEPT_"):
            action["conceptual_diagnostic"]=dict(concept=choice["concept"],
                definition_digest=choice["definition_digest"])
        actions.append(action)
        if acquisition_stop is not None:
            stop=acquisition_stop
            break
    return dict(history=history,actions=actions,stop=stop,remaining_jobs=jobs)



def execute_evidence_led_concept_revision(
    *,
    origin_concept,
    updated_fabric,
    entity_kind: str,
    minority_signal: dict | None = None,
    proposer_text_claim: str | None = None,
    allow_text_self_certification: bool = False,
    dependent_claim_ids: tuple = (),
    untested_frontier_ids: tuple = (),
    confirmed_null_ids: tuple = (),
    denied_probe_ids: tuple = (),
    requested_action: str | None = None,
) -> dict:
    """Order 8 / T41: Close the evidence-led concept revision and follow-up question
    synthesis loop via UNIVERSAL_CONCEPT_FORMATION without allowing proposer text or
    novelty labels to self-certify scientific meaning.
    """
    from UNIVERSAL_CONCEPT_FORMATION import evaluate_concept_lifecycle_transition

    if type(allow_text_self_certification) is not bool:
        raise Held("allow_text_self_certification must be an exact bool")
    if allow_text_self_certification:
        raise Held("PROPOSER_TEXT_CANNOT_ISSUE_EVIDENCE: generated text or ontology names cannot certify meaning")

    if proposer_text_claim is not None and type(proposer_text_claim) is not str:
        raise Held("proposer_text_claim must be str or None")
    for lbl, seq in (
        ("untested_frontier_ids", untested_frontier_ids),
        ("confirmed_null_ids", confirmed_null_ids),
        ("denied_probe_ids", denied_probe_ids),
    ):
        if (
            type(seq) is not tuple
            or any(type(x) is not str or not x or x != x.strip() for x in seq)
            or len(set(seq)) != len(seq)
        ):
            raise Held(f"{lbl} must be a tuple of distinct non-empty unpadded str IDs")

    u_set, n_set, d_set = set(untested_frontier_ids), set(confirmed_null_ids), set(denied_probe_ids)
    if (u_set & n_set) or (u_set & d_set) or (n_set & d_set):
        raise Held("untested_frontiers, confirmed_nulls, and denied_probes must remain strictly disjoint")

    decision = evaluate_concept_lifecycle_transition(
        origin_concept,
        updated_fabric,
        entity_kind,
        requested_action=requested_action,
        dependent_claim_ids=dependent_claim_ids,
    )

    followup_question = None
    if minority_signal is not None:
        if type(minority_signal) is not dict:
            raise Held("minority_signal must be a dict")
        sp_ax = minority_signal.get("split_axis")
        sp_cat = minority_signal.get("split_category")
        tg_ax = minority_signal.get("target_axis", "target")
        for m_lbl, m_val in (("split_axis", sp_ax), ("split_category", sp_cat), ("target_axis", tg_ax)):
            if type(m_val) is not str or not m_val or m_val != m_val.strip():
                raise Held(f"minority_signal[{m_lbl!r}] must be a non-empty unpadded exact str")
        followup_question = {
            "question_id": "followup:" + digest((sp_ax, sp_cat, decision.id))[:16],
            "trigger_axis": sp_ax,
            "trigger_minority_category": sp_cat,
            "target_axis": tg_ax,
            "origin_mode": "EVIDENCE_LED_MINORITY_COUNTERCASE",
            "self_certified_by_proposer": False,
        }

    downstream_choice = (
        f"ADOPT_SPLIT_SUBCONCEPTS:{','.join(c.id[:12] for c in decision.resulting_concepts)}"
        if decision.action == "SPLIT"
        else (
            f"ADOPT_REVISED_CONCEPT:{decision.resulting_concepts[0].id[:12]}"
            if decision.resulting_concepts
            else f"WITHDRAW_CONCEPT:{decision.action}"
        )
    )
    payload = {
        "decision_id": decision.id,
        "lifecycle_action": decision.action,
        "trace_status": decision.trace_status,
        "resulting_concept_ids": tuple(c.id for c in decision.resulting_concepts),
        "retired_concept_ids": decision.retired_concept_ids,
        "invalidated_claim_ids": decision.dependent_claim_ids_invalidated,
        "spawned_followup_question": followup_question,
        "downstream_choice": downstream_choice,
        "proposer_text_recorded_non_evidentiary": proposer_text_claim,
        "proposer_text_issued_meaning": False,
        "untested_frontiers": tuple(sorted(u_set)),
        "confirmed_nulls": tuple(sorted(n_set)),
        "denied_probes": tuple(sorted(d_set)),
    }
    return {**payload, "replay_digest": digest(payload)}
