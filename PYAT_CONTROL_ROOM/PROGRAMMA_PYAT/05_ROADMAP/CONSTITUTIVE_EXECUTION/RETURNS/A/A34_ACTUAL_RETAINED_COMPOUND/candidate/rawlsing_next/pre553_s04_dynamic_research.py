"""Dynamic prepared-native I03 -> S04 -> general analytical joint workspace.

Unlike the earlier 1/10/100 author-batch adapters, this session has NO
scientific/query-count ceiling and NO preselected workload. An authorized
caller can select a query from its existing exact runtime catalog, obtain the
original evaluator's fact and a qualified S04 value, and ask an indefinite
sequence of analytical followups from that value without reopening C11.

This does not replace the original S2-C DirectEstateI03Session, mutate its
physical code, grant original survey analysis, or provide grouped reuse
between *different* I03 respondent scans. Each new native I03 query still
runs the accepted evaluator. Reuse across conditioned questions on a single
respondent-coherent S04 joint is provided by S04GeneralJointWorkspace.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable

from rawlsing_next._pre553_query_common import QueryExecutionResult
from rawlsing_next.pre553_carrier_execution import CarrierNeutralResearchExecutor
from rawlsing_next.pre553_direct_estate_i03 import DirectEstateI03Session
from rawlsing_next.pre553_empirical_objects import ExactRef, exact_ref
from rawlsing_next.pre553_empirical_query import execute_empirical_query
from rawlsing_next.pre553_s04_first_consumer import (
    S04OnePassResult, receive_s04_first_consumer,
)
from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralJointWorkspace
from rawlsing_next.pre553_s04_observed_research import (
    S04ObservationScope, receive_s04_observation_scope,
)
from rawlsing_next.pre553_interpretation_qualification import (
    S04InterpretationCurrent,
)
from rawlsing_next.pre553_source_direct_parquet_estate import VerifiedDirectEstate
from rawlsing_next.pre553_distinct_cold_s04_batch import (
    SOURCEFREE_ONLY_ASSERTION,
)


class S04DynamicResearchError(ValueError):
    """Operation would overstep original source/current/query/reader boundary."""


@dataclass(frozen=True)
class S04DynamicQuestion:
    """Runtime-catalog-selected original query, not a template invented here."""
    query_ref: ExactRef
    predicate_ref: ExactRef
    conditioner_index: int | None = None


@dataclass(frozen=True)
class S04DynamicResearchResult:
    """One executed I03 fact and its exact downstream S04-first reader."""
    original: S04OnePassResult
    joint_workspace: S04GeneralJointWorkspace
    observation_scope: S04ObservationScope | None = None


class S04DynamicResearchSession:
    """One native verified session, dynamically selected questions until close.

    Callers own their previously returned answers. No complete batch of
    results is retained in this service and no final all-or-nothing batch
    issuance is claimed. If source CURRENT is revoked, the next operation
    refuses rather than serve a cached prior authority.
    """

    def __init__(
        self,
        *,
        executor: CarrierNeutralResearchExecutor,
        sourcefree_origin_assertion: str,
        resolve_current_response_semantics_ref: Callable[[ExactRef], ExactRef] | None = None,
    ) -> None:
        if sourcefree_origin_assertion != SOURCEFREE_ONLY_ASSERTION:
            raise S04DynamicResearchError(
                "synthetic-sourcefree declaration required; ANVIL construction grants "
                "cannot issue original I03/S04 analysis rights"
            )
        if (type(executor) is not CarrierNeutralResearchExecutor
                or type(executor.repository) is not VerifiedDirectEstate
                or len(executor.release_refs) != 1):
            raise S04DynamicResearchError(
                "exact one-release verified saved C11 executor required"
            )
        if (resolve_current_response_semantics_ref is not None
                and not callable(resolve_current_response_semantics_ref)):
            raise S04DynamicResearchError(
                "version resolver must be callable or absent"
            )
        self._interpretation_resolver = resolve_current_response_semantics_ref
        self._executor = executor
        self._native: DirectEstateI03Session | None = None
        self._opened = False
        self._executed = 0
        self._retained = None
        self._retained_reads = 0

    @classmethod
    def from_retained_product(cls, *, product, sourcefree_origin_assertion: str):
        """Explicit retained-only generated-source entrance; no new I03 issuance.

        Accept only the existing fully admitted, complete sourcefree cold product.
        A menu can choose among retained queries, not execute novel native queries.
        The cold product remains owner of CURRENT and exact archive admission.
        """
        from rawlsing_next.pre553_saved_durable_delivery import (
            ColdSavedProduct, _OriginalCountryDeliveryScope,
        )
        valid_scope = (
            type(product) is ColdSavedProduct
            and product.complete
            and (
                product._record.scope == "TEST_ONLY_SOURCEFREE"
                or (
                    product._record.scope == "ORIGINAL_SOURCE_GRANTED"
                    and type(product._country_scope) is _OriginalCountryDeliveryScope
                    and product._country_scope.action == "LOCAL_RESULT_SERVE"
                )
            )
        )
        if (cls is not S04DynamicResearchSession
                or sourcefree_origin_assertion != SOURCEFREE_ONLY_ASSERTION
                or not valid_scope):
            raise S04DynamicResearchError("complete admitted retained product required")
        product._live()
        obj = cls.__new__(cls)
        obj._executor = None
        obj._native = None
        obj._opened = False
        obj._executed = 0
        obj._retained = product
        obj._retained_reads = 0
        obj._interpretation_resolver = None
        return obj

    @classmethod
    def from_selected_products(cls, *, query_sources, sourcefree_origin_assertion):
        """Explicit, lazy, separately admitted S2F query-to-root routing.

        This is a sourcefree entrance to the same dynamic session/FF consumer,
        not a new query issuer. Unvisited offers do not acquire authority or
        require physical reads. Every visited root is guarded on each ask.
        """
        from rawlsing_next.pre553_saved_durable_delivery import SelectedCountryQuestionSource
        if sourcefree_origin_assertion != SOURCEFREE_ONLY_ASSERTION:
            raise S04DynamicResearchError("synthetic-sourcefree declaration required")
        if type(query_sources) is not tuple or not query_sources:
            raise S04DynamicResearchError("explicit nonempty query/source plan required")
        routes, roots = {}, {}
        use = None
        for item in query_sources:
            if type(item) is not tuple or len(item)!=2:
                raise S04DynamicResearchError("exact query/source pair required")
            ref, source = item
            if (type(ref) is not ExactRef or type(source) is not SelectedCountryQuestionSource
                    or ref.key in routes):
                raise S04DynamicResearchError("unique exact query/source pair required")
            if use is None:
                use = (source.host,source.purpose)
            if (source.host,source.purpose)!=use:
                raise S04DynamicResearchError("same explicit research use required")
            prior = roots.setdefault(source.expected_root,source)
            if prior is not source:
                raise S04DynamicResearchError("one admitted source object per exact root required")
            routes[ref.key]=(ref,source)
        self=cls.__new__(cls)
        self._selected_routes=routes
        self._selected_readers={}
        self._selected_count=0
        self._opened=False
        self._native=None
        self._executed=0
        self._interpretation_resolver=None
        return self

    def _selected_current(self):
        for reader in self._selected_readers.values():
            reader._live()
            reader.scope.current_only()

    def _ask_selected(self, question):
        from rawlsing_next.pre553_saved_durable_delivery import _SelectedCountryQuestionReader
        if (not self._opened or type(question) is not S04DynamicQuestion
                or type(question.query_ref) is not ExactRef
                or type(question.predicate_ref) is not ExactRef
                or question.conditioner_index is not None and type(question.conditioner_index) is not int):
            raise S04DynamicResearchError("open selected session and exact query required")
        offered=self._selected_routes.get(question.query_ref.key)
        if offered is None or offered[0]!=question.query_ref:
            raise S04DynamicResearchError("query not in explicit selected plan")
        self._selected_current()
        source=offered[1]
        reader=self._selected_readers.get(source.expected_root)
        if reader is None:
            reader=_SelectedCountryQuestionReader(source)
            self._selected_readers[source.expected_root]=reader
        query=reader._question_query(question.query_ref)
        if query.ref!=question.query_ref or exact_ref(query.condition_predicate_ref)!=question.predicate_ref:
            raise S04DynamicResearchError("query/predicate identity mismatch")
        read=reader._read_s04_retained(question.query_ref,conditioner_index=question.conditioner_index)
        k=read.first_consumer.knowledge
        workspace=S04GeneralJointWorkspace(knowledge=k,expected_knowledge_ref=k.ref,
                                           current_guard=self._selected_current)
        self._selected_current()
        self._selected_count+=1
        return S04DynamicResearchResult(read.first_consumer,workspace,read.observation_scope)

    def __enter__(self) -> "S04DynamicResearchSession":
        if self._opened:
            raise S04DynamicResearchError("native research session cannot reenter")
        if hasattr(self,"_selected_routes"):
            self._selected_current()
            self._opened=True
            return self
        if self._retained is not None:
            self._retained._live()
            self._opened = True
            return self
        self._executor.repository._live()
        native = DirectEstateI03Session(self._executor.repository)
        self._native = native.__enter__()
        self._opened = True
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        if self._native is not None:
            self._native.__exit__(exc_type, exc, traceback)
            self._native = None
        self._opened = False

    def ask(self, question: S04DynamicQuestion) -> S04DynamicResearchResult:
        """Original native owner evaluation exactly once, S04 and on-demand algebra.

        A committed result is returned only after CURRENT is checked after
        the S04 consumer. There is no new source caching independent of native
        session custody; ordinary multi-query activity remains subject to
        source revocation between calls.
        """
        if hasattr(self,"_selected_routes"):
            return self._ask_selected(question)
        if not self._opened:
            raise S04DynamicResearchError("open verified saved session required")
        if (type(question) is not S04DynamicQuestion
                or type(question.query_ref) is not ExactRef
                or type(question.predicate_ref) is not ExactRef):
            raise S04DynamicResearchError("exact catalog-issued query references required")
        if self._retained is not None:
            product = self._retained
            product._live()
            read = product.read_s04(question.query_ref, conditioner_index=question.conditioner_index)
            knowledge = read.first_consumer.knowledge
            if exact_ref(knowledge.material()["predicate_ref"], "retained predicate") != question.predicate_ref:
                raise S04DynamicResearchError("retained query/predicate identity mismatch")
            workspace = S04GeneralJointWorkspace(
                knowledge=knowledge, expected_knowledge_ref=knowledge.ref,
                current_guard=product._live,
            )
            product._live()
            self._retained_reads += 1
            return S04DynamicResearchResult(
                original=read.first_consumer, joint_workspace=workspace,
                observation_scope=read.observation_scope,
            )
        if self._native is None:
            raise S04DynamicResearchError("open verified saved session required")
        repo = self._executor.repository
        repo._live()
        query = self._executor.runtime_catalog.resolve_query_exact(question.query_ref)
        predicate = self._executor.runtime_catalog.resolve_predicate_exact(question.predicate_ref)
        if exact_ref(query.condition_predicate_ref, "query predicate") != predicate.ref:
            raise S04DynamicResearchError("query/predicate identity mismatch")
        # A source's CURRENT is distinct from the CURRENT of its
        # interpretation/mapping. The exact response-semantics ref already
        # belongs to this query's issued output grain; no new fabricated
        # mapping reference is issued by the PYAT service.
        interpretation = None
        if self._interpretation_resolver is not None:
            expected = exact_ref(
                query.requested_output_grain["response_state_semantics_ref"],
                "original query response semantics",
            )
            resolver = self._interpretation_resolver
            interpretation = S04InterpretationCurrent(
                expected_response_semantics_ref=expected,
                resolve_current_response_semantics_ref=lambda: resolver(expected),
            )
            interpretation.check_current()
        actual: QueryExecutionResult = execute_empirical_query(
            repository=self._native,
            query=query,
            predicate=predicate,
            authority_registry=self._executor.runtime_catalog.authority_registry,
            release_refs=self._executor.release_refs,
        )
        repo._live()
        if interpretation is not None:
            interpretation.check_current()
        product = receive_s04_first_consumer(
            query=query,
            execution=actual,
            conditioner_index=question.conditioner_index,
        )
        repo._live()
        if interpretation is not None:
            interpretation.check_current()
        workspace = S04GeneralJointWorkspace(
            knowledge=product.knowledge,
            expected_knowledge_ref=product.knowledge.ref,
            current_guard=repo._live,
            interpretation_current=interpretation,
        )
        self._executed += 1
        observation = receive_s04_observation_scope(
            query=query, execution=actual, knowledge=product.knowledge,
        )
        # The observation receipt is upstream metadata about this one actual
        # I03 result, not source-survey frame authority or an FF relation.
        repo._live()
        if interpretation is not None:
            interpretation.check_current()
        return S04DynamicResearchResult(
            original=product, joint_workspace=workspace,
            observation_scope=observation,
        )

    def ask_many(
        self, questions: Iterable[S04DynamicQuestion],
    ) -> Iterable[S04DynamicResearchResult]:
        """Lazy dynamic sourcefree research, NO artificial 1/10/100 cap.

        Each returned answer is individually CURRENT checked; if caller
        needs atomic aggregate publication it must use a separate governed
        receiving transaction. Earlier yielded items cannot be labeled as
        whole-stream success after an exception or source revocation.
        """
        for question in questions:
            yield self.ask(question)


    def ask_bidirectional_f2(
        self,
        question: S04DynamicQuestion,
        *,
        left_axes: tuple[int, ...],
        right_axes: tuple[int, ...],
        fixed_strata: Any | None = None,
        scope_grain: str = "POOLED_WAVE",
        country_or_partition_id: str | None = None,
        design_receipt: Any | None = None,
        claim_causal_direction: bool = False,
    ):
        """Execute/read one S04 joint and derive both forward and reverse E1 conditionals (T25)."""
        from rawlsing_next.pre553_s04_general_joint_algebra import derive_bidirectional_f2_conditionals
        res = self.ask(question)
        return res, derive_bidirectional_f2_conditionals(
            res.joint_workspace,
            left_axes=left_axes,
            right_axes=right_axes,
            fixed_strata=fixed_strata,
            scope_grain=scope_grain,
            country_or_partition_id=country_or_partition_id,
            design_receipt=design_receipt,
            claim_causal_direction=claim_causal_direction,
        )

    def stats(self) -> dict[str, Any]:
        if hasattr(self,"_selected_routes"):
            any_orig = any(src.original_delivery_current is not None for _, src in self._selected_routes.values())
            return {"original_native_i03_queries_executed":0,
                    "retained_s04_reads":self._selected_count,
                    "retained_source_mode":("SELECTED_S2F_ORIGINAL_LOCAL_SERVE" if any_orig else "SELECTED_S2F_TEST_ONLY_SOURCEFREE"),
                    "inquiry_source_mode":("SELECTED_RETAINED_ORIGINAL_LOCAL_SERVE_ONLY__NO_NEW_I03" if any_orig else "SELECTED_RETAINED_SOURCEFREE_ONLY__NO_NEW_I03"),
                    "selected_sources":tuple({"root_identity":r.archive.root,
                        "selected_unit_hashes":tuple(sorted(r.verified_units)),
                        "blobs_read":r.archive.blobs_read} for r in self._selected_readers.values()),
                    "interpretation_current_check":"INTERPRETATION_CURRENT_UNVERIFIED"}
        return {
            "original_native_i03_queries_executed": self._executed,
            "sourcefree_verified_postings_sessions": 1 if self._opened and self._retained is None else 0,
            "retained_s04_reads": self._retained_reads,
            "inquiry_source_mode": (
                ("RETAINED_ORIGINAL_LOCAL_SERVE_ONLY__NO_NEW_I03"
                 if self._retained._record.scope == "ORIGINAL_SOURCE_GRANTED"
                 else "RETAINED_SOURCEFREE_ONLY__NO_NEW_I03")
                if self._retained is not None
                else "DYNAMIC_VERIFIED_SOURCEFREE_I03"
            ),
            "batch_cardinality_limit": None,
            "interpretation_current_check": (
                "BOUND_EXACT_RESPONSE_SEMANTICS_PRE_POST__CALLER_RESOLVER_NOT_ISSUER"
                if self._interpretation_resolver else
                "INTERPRETATION_CURRENT_UNVERIFIED"
            ),
            "mapping_edition_dependencies": (
                "NEEDS_C11_SOURCE_ISSUED_MAPPING_VERSION_REF_IN_QUERY_AND_FACT"
            ),
            "scientific_rank_or_original_source_authority": None,
        }

    def _check_open_live_session(self) -> None:
        if not self._opened:
            raise S04DynamicResearchError("open verified saved session required")
        if hasattr(self, "_selected_routes"):
            self._selected_current()
        elif self._retained is not None:
            self._retained._live()
        else:
            self._executor.repository._live()

    def recover_minority_branches(self, **kwargs: Any) -> Any:
        from rawlsing_next.pre553_discovery_adaptive import (
            recover_v547_v548_recursive_minority_branches,
        )
        self._check_open_live_session()
        out = recover_v547_v548_recursive_minority_branches(**kwargs)
        self._check_open_live_session()
        return out

    def derive_signatures_and_clouds(self, *, basis_query_ref: Any, **kwargs: Any) -> Any:
        from rawlsing_next.pre553_s04_dhikr_comparative import (
            derive_v549_v550_signatures_and_clouds,
        )
        self._check_open_live_session()
        if type(basis_query_ref) is not S04DynamicQuestion:
            raise S04DynamicResearchError("basis_query_ref must be an exact S04DynamicQuestion on an open session")
        ws = self.ask(basis_query_ref).joint_workspace
        out = derive_v549_v550_signatures_and_clouds(workspace=ws, **kwargs)
        self._check_open_live_session()
        return out

    def evaluate_observability_and_contradiction(
        self,
        *,
        discovery_rows: Sequence[Mapping[str, Any]],
        heldout_reference_rows: Sequence[Mapping[str, Any]],
        subgroup_frame_specs: Sequence[Mapping[str, Any]],
        target_axis: str,
        positive_target_value: str,
        inquiry_plan_kwargs: Mapping[str, Any],
        use_validation_cohort_for_hypothesis_selection: bool = False,
        treat_unavailable_as_absence: bool = False,
        self_certify_generated_hypothesis: bool = False,
        external_certifier_id: str | None = None,
    ) -> dict[str, Any]:
        """Run T69 observability, held-out comparison, and contradiction followup on an open verified session."""
        from rawlsing_next.pre553_discovery_adaptive import (
            evaluate_observability_and_heldout_discovery,
        )
        from UNIVERSAL_INQUIRY_ENGINE import (
            evaluate_reachability_and_contradiction_followup,
        )

        from collections.abc import Mapping as _RuntimeMapping
        self._check_open_live_session()
        if not isinstance(inquiry_plan_kwargs, _RuntimeMapping):
            raise S04DynamicResearchError("inquiry_plan_kwargs must be a Mapping")
        forbidden_override_keys = {
            "treat_unavailable_as_absence",
            "self_certify_generated_hypothesis",
            "external_validation_authority_id",
        }
        overlap = sorted(forbidden_override_keys.intersection(inquiry_plan_kwargs.keys()))
        if overlap:
            raise S04DynamicResearchError(f"inquiry_plan_kwargs cannot override guarded keys: {overlap}")
        obs_receipt = evaluate_observability_and_heldout_discovery(
            discovery_rows=discovery_rows,
            heldout_reference_rows=heldout_reference_rows,
            subgroup_frame_specs=subgroup_frame_specs,
            target_axis=target_axis,
            positive_target_value=positive_target_value,
            use_validation_cohort_for_hypothesis_selection=use_validation_cohort_for_hypothesis_selection,
            treat_unavailable_as_absence=treat_unavailable_as_absence,
            self_certify_generated_hypothesis=self_certify_generated_hypothesis,
            external_certifier_id=external_certifier_id,
        )
        plan = evaluate_reachability_and_contradiction_followup(
            treat_unavailable_as_absence=treat_unavailable_as_absence,
            self_certify_generated_hypothesis=self_certify_generated_hypothesis,
            external_validation_authority_id=external_certifier_id,
            **dict(inquiry_plan_kwargs),
        )
        self._check_open_live_session()
        return {
            "observability_receipt": obs_receipt,
            "contradiction_followup_plan": plan,
        }

__all__ = [
    "S04DynamicResearchError", "S04DynamicQuestion",
    "S04DynamicResearchResult", "S04DynamicResearchSession",
]
