"""Saved U43 -> S2-E -> existing S2-F -> cold S04/FF01 delivery.

No source decoder, evaluator, structural issuer, or result store here.
S2-F retains actual native completed units, with a versioned zero/many-I05
envelope for query-only, multiple-discovery and partial runs. The sourcefree
rights ceiling is unchanged; no counterfeit discovery or original rights.
"""
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, field, replace
from pathlib import Path
from time import monotonic
from typing import Callable, Mapping

from rawlsing_next.pre553_batch_runner import BatchManifest, BatchUnitSpec
from rawlsing_next.pre553_empirical_objects import ExactRef, canonical_json, exact_ref
from rawlsing_next.pre553_issued_workload import (
    NativeWorkload, admit, _admit, _PreparedRoutingEnvelope, _CountryAdmissionScope,
    execute_issued_workload, _restore_receipt,
    IssuedWorkloadRecord, material,
)
from rawlsing_next.pre553_saved_c11_admission import SavedC11Admission
from rawlsing_next.pre553_durable_empirical_closure import (
    NativeEmpiricalOutput, ReleaseIdentity, PublishReceipt,
    open_empirical_closure, publish_empirical_closure, _SelectedI03Archive,
)
from rawlsing_next.pre553_route_b_production import RouteBEmpiricalObjectGraph
from rawlsing_next.pre553_s2e_exact_conservation import census_native_batch
from rawlsing_next.pre553_s04_first_consumer import receive_s04_first_consumer
from rawlsing_next.pre553_s04_observed_research import (
    receive_s04_observation_scope, compare_s04_observation_scopes,
)
from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralJointWorkspace
from rawlsing_next.pre553_s04_i05_reception import receive_s04_i05_role

SCHEMA = "PYAT_SAVED_U43_S2F_DELIVERY@1"


class SavedDeliveryError(ValueError):
    pass


def _require(ok, message):
    if not ok:
        raise SavedDeliveryError(message)


def _record(workload, resolver, host, purpose, *, prepared=None,country_scope=None):
    record = (country_scope.check() if country_scope is not None else
              admit(workload, resolver, host=host, purpose=purpose,allow_test_only=True)
              if prepared is None else _admit(workload,resolver,host=host,purpose=purpose,
                    allow_test_only=True,prepared=prepared))
    _require(record.scope == "TEST_ONLY_SOURCEFREE" or
             (record.scope == "ORIGINAL_SOURCE_GRANTED"
              and type(country_scope) is _OriginalCountryDeliveryScope),
             "S2F_ORIGINAL_RETENTION_AND_SERVING_AUTHORITY_HELD")
    return record


def _manifest(workload, release):
    return BatchManifest(tuple(
        BatchUnitSpec("QUERY", r.query_ref, (release,),
                      (r.predicate_ref, workload.decision_ref))
        for r in workload.requests
    ) + tuple(
        BatchUnitSpec("DISCOVERY", r, (release,), (workload.decision_ref,))
        for r in workload.discoveries
    ))


def _binding(record, workload, release, manifest_sha):
    return {
        "schema": SCHEMA,
        "source_sha256": record.source_sha256,
        "decision_ref": workload.decision_ref.as_dict(),
        "envelope_sha256": record.envelope_sha256,
        "scope": record.scope,
        "host": record.host,
        "purpose": record.purpose,
        "source_permission_ref": record.source_permission_ref.as_dict(),
        "scientific_permission_refs": [
            r.as_dict() for r in record.scientific_permission_refs
        ],
        "release_ref": release.as_dict(),
        "saved_manifest_sha256": manifest_sha,
        "original_u_root": record.original_u_root,
        "expected_frontier_root": record.expected_frontier_root,
    }


def _unique(objects, key=lambda x: x.ref.key):
    found = {}
    for obj in objects:
        k = key(obj)
        if k in found:
            _require(canonical_json(found[k].as_dict()) == canonical_json(obj.as_dict()),
                     "CONFLICTING_EXACT_OBJECT_PREIMAGE")
        found[k] = obj
    return tuple(found[k] for k in sorted(found))


def _graph(workload, direct, discoveries):
    cat = workload.catalog
    direct_query_refs = {r.query_ref for r in direct}
    queries = _unique((
        *(cat.resolve_query_exact(r.query_ref) for r in direct),
        *(q for d in discoveries for q in d.executed_queries),
    ))
    predicates = _unique((
        *(cat.resolve_predicate_exact(q.condition_predicate_ref)
          for q in queries if q.ref in direct_query_refs),
        *(p for d in discoveries for p in d.executed_predicates),
    ))
    facts = _unique((
        *(f for r in direct for f in r.facts),
        *(f for d in discoveries for f in d.empirical_facts),
    ))
    return RouteBEmpiricalObjectGraph(
        authority_snapshots=_unique(cat.authorities,
                                    key=lambda x: x.authority_ref.key),
        executed_predicates=predicates,
        executed_queries=queries,
        empirical_facts=facts,
        discovery_authorities=_unique(
            cat.resolve_discovery_authority_exact(d.discovery_authority_ref)
            for d in discoveries),
        discovery_receipts=_unique(r for d in discoveries for r in d.receipts),
    )


def _read_s04(query, execution, conditioner_index=None):
    first = receive_s04_first_consumer(
        query=query, execution=execution, conditioner_index=conditioner_index)
    scope = receive_s04_observation_scope(
        query=query, execution=execution, knowledge=first.knowledge)
    return ColdS04Read(first, scope)


def _s04_refs(read):
    return {
        "knowledge_ref": read.first_consumer.knowledge.ref.as_dict(),
        "observation_ref": read.observation_scope.ref.as_dict(),
        "receipt_ref": read.first_consumer.receipt.ref.as_dict(),
    }


def _s04_manifest(workload, direct):
    """Run actual incumbent S04 before publication; retain refs, not duplicate cells."""
    manifest = {}
    for ex in direct:
        query = workload.catalog.resolve_query_exact(ex.query_ref)
        if (len(ex.facts) != 1 or ex.source_scope_mode != "SINGLE_UNIVERSE"
                or ex.facts[0].measure_kind != "RAW"):
            manifest[query.ref.key] = {"status": "S04_SCOPE_NOT_APPLICABLE"}
        else:
            manifest[query.ref.key] = {
                "status": "S04_RETAINED_NATIVE_BASIS",
                **_s04_refs(_read_s04(query, ex)),
            }
    return manifest


@dataclass(frozen=True)
class SavedPublication:
    receipt: PublishReceipt
    execution_seconds: float
    publication_seconds: float
    batch_census: dict
    # Country publication supplies the native identity as an external
    # operator-retainable pin; legacy saved-estate publications unchanged.
    release_identity: ReleaseIdentity | None = None

    @property
    def complete(self) -> bool:
        return self.batch_census["complete"]


@dataclass(frozen=True)
class SavedResumePin:
    """Externally retained archive identity and original saved-estate pin.

    No inline caller-created receipt or output map is accepted on resume.
    """
    closure_path: str | Path
    expected_root: str
    expected_release_ref: ExactRef
    expected_saved_manifest_sha256: str


def execute_publish_saved(
    workload: NativeWorkload, resolver, *, host: str, purpose: str,
    saved_admission_factory: Callable[[], SavedC11Admission],
    root_dir: str | Path, consumer_binding=None,
    max_units: int | None = None, resume_from: SavedResumePin | None = None,
    checkpoint_every: int | None = None,
    checkpoint_observer: Callable[[SavedResumePin, SavedPublication], None] | None = None,
) -> SavedPublication:
    """Execute original issued units, archive exact attempts, and resume cold.

    The original Batch owner alone executes pending units; S2-E audits actual
    results and history. max_units intentionally permits a partial checkpoint.
    A completed resume pin must be served, not executed again. Sudden process
    death before publication is not a checkpoint. External pins are mandatory.
    Optional checkpoint_every/observer publishes exact attempted prefixes
    inside the *same* prepared session. The external observer owns custody of
    each returned pin; an observer failure stops execution, not a native failure.
    Execution time is cumulative native/session wall time excluding checkpoint
    publication and observer time; publication time is per retained prefix.
    """
    _require((checkpoint_every is None) == (checkpoint_observer is None),
             "CHECKPOINT_INTERVAL_AND_OBSERVER_REQUIRED_TOGETHER")
    _require(checkpoint_every is None or (
        type(checkpoint_every) is int and checkpoint_every > 0
        and callable(checkpoint_observer)), "EXACT_SAVED_CHECKPOINT_OBSERVER_REQUIRED")
    record = _record(workload, resolver, host, purpose)
    prior = None
    if resume_from is not None:
        _require(type(resume_from) is SavedResumePin, "EXACT_SAVED_RESUME_PIN_REQUIRED")
        prior = open_saved_product(
            resume_from.closure_path, expected_root=resume_from.expected_root,
            expected_release_ref=resume_from.expected_release_ref,
            expected_saved_manifest_sha256=resume_from.expected_saved_manifest_sha256,
            workload=workload, resolver=resolver, host=host, purpose=purpose,
            allow_partial=True)
        _require(not prior.complete, "WORKLOAD_ALREADY_COMPLETE_USE_COLD_PRODUCT")
    admissions = []

    def factory():
        _require(_record(workload, resolver, host, purpose) == record,
                 "CURRENT_CHANGED_BEFORE_SAVED_ADMISSION")
        _require(not admissions, "SAVED_ADMISSION_FACTORY_REENTERED")
        item = saved_admission_factory()
        _require(type(item) is SavedC11Admission, "EXACT_SAVED_ADMISSION_REQUIRED")
        _require(item.binding_receipt().runtime_catalog == workload.catalog.receipt(),
                 "SAVED_CATALOG_DIFFERS_FROM_ISSUED_WORKLOAD")
        if prior is not None:
            _require(item.release_ref == resume_from.expected_release_ref
                     and item.manifest_sha256 == resume_from.expected_saved_manifest_sha256
                     and item.replay_ref == prior._closure.release_identities[0].replay_ref,
                     "RESUME_SAVED_ESTATE_DRIFT")
        admissions.append(item)
        return item

    first_reads = dict(prior._first_reads) if prior is not None else {}
    last_root = None if prior is None else prior._closure.root_identity
    last_publication = None
    last_receipts = None
    checkpoint_overhead = 0.0
    started = monotonic()

    def publish_result(result, *, elapsed, require_complete):
        admission, = admissions
        _require(result.route_results == (), "EXPECTED_SAVED_NATIVE_RESULTS_NOT_ROUTE_B")
        _require(result.decision_ref == record.decision_ref
                 and result.envelope_sha256 == record.envelope_sha256
                 and result.source_sha256 == record.source_sha256
                 and result.scope == record.scope, "EXECUTION_ISSUER_DRIFT")
        _require(result.manifest == _manifest(workload, admission.release_ref),
                 "EXECUTION_MANIFEST_DRIFT")
        outputs = result.outputs_by_unit
        census = census_native_batch(result.manifest, result.receipts, outputs,
                                     require_complete=require_complete,
                                     runtime_catalog=workload.catalog)
        direct = tuple(outputs[u.unit_hash] for u in result.manifest.units
                       if u.job_kind == "QUERY" and u.unit_hash in outputs)
        discoveries = tuple(outputs[u.unit_hash] for u in result.manifest.units
                      if u.job_kind == "DISCOVERY" and u.unit_hash in outputs)
        # Retain exact prior S04 refs; only newly completed direct outputs need
        # first-reader execution. Cold reconstruction still verifies their identity.
        first_reads.update(_s04_manifest(workload, tuple(
            ex for ex in direct if ex.query_ref.key not in first_reads)))
        legacy = census.complete and len(discoveries) == 1
        output = NativeEmpiricalOutput(
            source_identity=_binding(record, workload, admission.release_ref,
                                     admission.manifest_sha256),
            release_identities=(ReleaseIdentity(
                release_ref=admission.release_ref, replay_ref=admission.replay_ref,
                source_artifact_ref=admission.source_ref),),
            i03_results=direct, i05_result=discoveries[0] if legacy else None,
            i05_results=() if legacy else discoveries,
            object_graph=_graph(workload, direct, discoveries),
            typed_states={
                "saved_batch_manifest": result.manifest.semantic_projection(),
                "saved_batch_receipts": [r.projection() for r in result.receipts],
                "saved_batch_census": census.as_dict(),
                "s04_first_reads": first_reads,
                **({} if legacy and last_root is None else {
                    "saved_batch_complete": census.complete,
                    "resumed_from_root": last_root,
                }),
            },
        )
        admission.check_current()
        _require(_record(workload, resolver, host, purpose) == record,
                 "CURRENT_CHANGED_BEFORE_PUBLICATION")
        publication_start = monotonic()
        receipt = publish_empirical_closure(output, root_dir,
                                            consumer_binding=consumer_binding)
        # A post-publication refusal leaves historical, non-current content in the
        # archive. It never returns a positive delivery receipt. S2-F has no
        # current pointer; this is not an atomic external revocation transaction.
        admission.check_current()
        _require(_record(workload, resolver, host, purpose) == record,
                 "CURRENT_CHANGED_DURING_PUBLICATION")
        return SavedPublication(receipt, elapsed, monotonic() - publication_start, census.as_dict())

    def checkpoint(result):
        nonlocal last_publication, last_receipts, last_root, checkpoint_overhead
        entered = monotonic()
        publication = publish_result(
            result, elapsed=entered - started - checkpoint_overhead,
            require_complete=False)
        admission, = admissions
        pin = SavedResumePin(publication.receipt.root_path,
                             publication.receipt.root_identity,
                             admission.release_ref, admission.manifest_sha256)
        # Never infer external custody from a successful filesystem write.
        # Only the caller can retain this root for a later independent resume.
        checkpoint_observer(pin, publication)
        last_publication = publication
        last_receipts = result.receipts
        last_root = pin.expected_root
        checkpoint_overhead += monotonic() - entered

    result = execute_issued_workload(
        workload, resolver, host=host, purpose=purpose, allow_test_only=True,
        saved_admission_factory=factory, reuse_prepared_saved_session=True,
        max_units=max_units, prior_receipts=() if prior is None else prior._receipts,
        prior_outputs=None if prior is None else prior._outputs,
        checkpoint_every=checkpoint_every,
        checkpoint_observer=checkpoint if checkpoint_observer is not None else None,
    )
    if last_publication is not None:
        _require(last_receipts == result.receipts, "CHECKPOINT_FINAL_HISTORY_DRIFT")
        _require(last_publication.complete == result.summary.full_coverage,
                 "CHECKPOINT_FINAL_COVERAGE_DRIFT")
        return last_publication
    return publish_result(result, elapsed=monotonic() - started,
                          require_complete=max_units is None)


@dataclass(frozen=True)
class ColdS04Read:
    first_consumer: object
    observation_scope: object


class ColdSavedProduct:
    """Request-scoped historical archive reader with a live issuer guard.

    Opens no C11 or original source. An external root pin, exact release and
    saved manifest pin are required. This is not a source/consumer rights issuer.
    """

    def __init__(self, closure, workload, resolver, host, purpose, record,
                 *, receipts, outputs, census, prepare_country_envelope=False,country_scope=None):
        self._closure = closure
        self._workload = workload
        self._resolver = resolver
        self._host = host
        self._purpose = purpose
        self._record = record
        self._receipts = receipts
        self._outputs = dict(outputs)
        self._census = census
        self._queries = {r.query_ref.key: r for r in closure.i03_results}
        self._first_reads = closure.manifest["core"]["native_result"]["typed_states"]["s04_first_reads"]
        self._cache = OrderedDict()  # bounded, request-process-local derivative cache
        self._country_scope=country_scope
        self._prepared_envelope = (
            _PreparedRoutingEnvelope.prepare(workload,record.envelope_sha256)
            if country_scope is None and prepare_country_envelope
            and record.scope=="TEST_ONLY_SOURCEFREE" else None
        )

    @property
    def complete(self) -> bool:
        return self._census.complete

    @property
    def batch_census(self):
        return self._census.as_dict()

    def _live(self):
        _require(_record(self._workload, self._resolver, self._host, self._purpose,
                         prepared=self._prepared_envelope,country_scope=self._country_scope)
                 == self._record, "CURRENT_CHANGED_DURING_COLD_SERVING")

    def read_s04(self, query_ref: ExactRef, *, conditioner_index=None):
        self._live()
        read=self._read_s04_retained(query_ref,conditioner_index=conditioner_index)
        self._live()
        return read

    def read_s04_many(self, requests):
        """Atomic finite archive reads: full admission brackets the transaction.

        Each item checks the independent current record before and after;
        no result escapes before final full admission. Only the authenticated
        archive (not the caller's projection/catalog) supplies calculations.
        Individual read_s04 retains its original admission boundary.
        """
        if type(requests) not in (tuple,list) or not requests:
            raise SavedDeliveryError("EXPLICIT_NONEMPTY_S04_BATCH_REQUIRED")
        plan=[]
        for item in requests:
            if type(item) not in (tuple,list) or len(item)!=2:
                raise SavedDeliveryError("EXACT_S04_BATCH_REQUEST_REQUIRED")
            ref=exact_ref(item[0])
            index=item[1]
            _require(index is None or type(index) is int,"EXACT_CONDITIONER_INDEX_REQUIRED")
            plan.append((ExactRef(ref.kind,ref.object_id,ref.content_hash),index))
        self._live()
        live_item=self._item_current_guard()
        results=[]
        for ref,index in plan:
            live_item()
            results.append(self._read_s04_retained(ref,conditioner_index=index))
            live_item()
        self._live()
        live_item()
        return tuple(results)

    def _item_current_guard(self):
        """Existing retained batch item check, within full admission brackets."""
        record_pin=canonical_json(material(self._record))
        decision=self._record.decision_ref
        decision=ExactRef(decision.kind,decision.object_id,decision.content_hash)
        def live_item():
            if self._country_scope is not None:
                self._country_scope.current_only()
            else:
                current=self._resolver.resolve_current(decision)
                _require(type(current) is IssuedWorkloadRecord
                         and canonical_json(material(current))==record_pin,
                         "CURRENT_CHANGED_DURING_COLD_BATCH_SERVING")
        return live_item

    def _read_s04_retained(self, query_ref: ExactRef, *, conditioner_index=None):
        ref = exact_ref(query_ref)
        execution = self._queries.get(ref.key)
        _require(execution is not None, "QUERY_NOT_IN_RETAINED_DIRECT_WORKLOAD")
        _require(conditioner_index is None or type(conditioner_index) is int,
                 "EXACT_CONDITIONER_INDEX_REQUIRED")
        expected = self._first_reads[ref.key]
        _require(expected["status"] == "S04_RETAINED_NATIVE_BASIS",
                 "S04_SCOPE_NOT_APPLICABLE")
        key = (ref.key, conditioner_index)
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        query = self._closure.query_by_ref(ref)
        read = _read_s04(query, execution, conditioner_index)
        actual = _s04_refs(read)
        fields = ("knowledge_ref", "observation_ref", "receipt_ref") if conditioner_index is None else (
            "knowledge_ref", "observation_ref")
        _require(all(canonical_json(actual[k]) == canonical_json(expected[k]) for k in fields),
                 "COLD_S04_FIRST_READ_IDENTITY_DRIFT")
        self._cache[key] = read
        if len(self._cache) > 16:
            self._cache.popitem(last=False)
        return read

    def joint_workspace(self, query_ref: ExactRef):
        """Reuse the existing S04 algebra, with live guard on later projections."""
        read = self.read_s04(query_ref)
        k = read.first_consumer.knowledge
        return S04GeneralJointWorkspace(
            knowledge=k, expected_knowledge_ref=k.ref, current_guard=self._live)

    def project_retained_questions(self, basis_query_ref: ExactRef, requests, *,
                                   additional_products=(), max_workspaces=16):
        """Route new sample-descriptive questions over one exact acquired cohort.

        Not a native I03 replacement, new query issuer, cross-fact join or
        population estimator. Only explicitly supplied complete generated-source products are
        searched; failure to cover a question is not universal absence.
        The caller explicitly selects the cohort/estimand through basis_query_ref.
        Returned projection receipts are the existing S04 algebra's products.
        """
        _require(self.complete, "COMPLETE_RETAINED_PRODUCT_REQUIRED")
        if self._record.scope == "TEST_ONLY_SOURCEFREE":
            _require(type(additional_products) is tuple
                     and all(type(p) is ColdSavedProduct and p.complete
                             and p._record.scope == "TEST_ONLY_SOURCEFREE"
                             and p._host == self._host and p._purpose == self._purpose
                             for p in additional_products),
                     "SAME_USE_COMPLETE_SOURCEFREE_RETAINED_PRODUCTS_REQUIRED")
        elif self._record.scope == "ORIGINAL_SOURCE_GRANTED":
            _require(type(self._country_scope) is _OriginalCountryDeliveryScope
                     and self._country_scope.action == "LOCAL_RESULT_SERVE"
                     and type(additional_products) is tuple
                     and all(type(p) is ColdSavedProduct and p.complete
                             and p._record.scope == "ORIGINAL_SOURCE_GRANTED"
                             and type(p._country_scope) is _OriginalCountryDeliveryScope
                             and p._country_scope.action == "LOCAL_RESULT_SERVE"
                             and p._host == self._host and p._purpose == self._purpose
                             for p in additional_products),
                     "ORIGINAL_RETAINED_PRODUCT_REQUIRES_SAME_CURRENT_SERVING_SCOPE")
        else:
            _require(False, "UNSUPPORTED_RETAINED_PRODUCT_SCOPE")
        _require(type(basis_query_ref) is ExactRef and type(requests) in (list, tuple)
                 and bool(requests), "EXACT_BASIS_AND_NONEMPTY_QUESTIONS_REQUIRED")
        products = (self,) + additional_products
        _require(len({id(p) for p in products}) == len(products),
                 "DUPLICATE_RETAINED_PRODUCT")
        _require(type(max_workspaces) is int and max_workspaces>0,
                 "POSITIVE_WORKSPACE_BUDGET_REQUIRED")
        return _project_retained_questions(self, products, basis_query_ref, requests, max_workspaces)

    def _question_query(self, ref):
        return self._closure.query_by_ref(ref)

    def _question_catalog(self):
        query_index = {q.ref.key:q for q in self._closure.object_graph.executed_queries}
        for execution in self._queries.values():
            ref = execution.query_ref
            if self._first_reads[ref.key]["status"] == "S04_RETAINED_NATIVE_BASIS":
                yield ref, query_index[ref.key]

    def _question_root(self):
        return self._closure.root_identity

    def read_i05_role(self, candidate_receipt_ref: ExactRef, query_role: str):
        self._live()
        result = receive_s04_i05_role(
            discovery=self._closure.discovery_by_receipt(candidate_receipt_ref),
            candidate_receipt_ref=candidate_receipt_ref, query_role=query_role)
        self._live()
        return result

    def adjudicate_m1(self, *, contract, family_rule_binding,
                      selected_discovery_receipt_refs, requested_scope,
                      validator_registry, additional_authority_snapshots=(),
                      prerequisite_channels=()):
        """Optional learned input: exact archive graph, explicit rule and validator.

        No RouteB execution receipt is manufactured. The native M1 composer
        accepts the existing S2-F replay view; the S2-F root itself is a
        dependency. A typed negative disposition is preserved, not promoted.
        """
        from rawlsing_next.pre553_learned_world_composition import (
            build_m1_bundle_from_m01,
        )
        from rawlsing_next.pre553_learned_empirical_adjudication import (
            adjudicate_learned_empirical,
        )
        self._live()
        bundle = build_m1_bundle_from_m01(
            self._closure.m01_replay_view(), contract=contract,
            family_rule_binding=family_rule_binding,
            selected_discovery_receipt_refs=selected_discovery_receipt_refs,
            requested_scope=requested_scope,
            additional_authority_snapshots=additional_authority_snapshots,
            prerequisite_channels=prerequisite_channels,
            additional_dependency_refs=(self._closure.exact_ref,),
        )
        disposition = adjudicate_learned_empirical(
            bundle, family_rule_binding, validator_registry=validator_registry)
        self._live()
        return bundle, disposition

    def publish_learned(self, *, ingress_contract, product_contract,
                        family_rule_binding, requested_scope, validator_registry,
                        determinants, m2_repository, lifecycle_executor,
                        root_dir, additional_authority_snapshots=(),
                        prerequisite_channels=(), require_current_selection=True):
        """Optional sourcefree learned publication through the existing S2-G owner.

        A consumer determinant is not itself permission. Require an exact
        selected discovery, matching product identity, and actual adjudication.
        Lifecycle actions and authority are supplied explicitly by their owner.
        Validate the actual retained C1 determinants before touching M2/B5.
        A selected historical checkpoint is not external CURRENT authority;
        the latter has a separate serving API below. An explicit false
        require_current_selection permits archival publication without selection.
        Cold S2-G consumption is checked before returning a delivery receipt.
        """
        from rawlsing_next.pre553_learned_world_composition import compose_learned_world
        from rawlsing_next.pre553_durable_learned_lifecycle import (
            LearnedConsumerDeterminants, publish_learned_lifecycle,
            open_learned_lifecycle, validate_learned_consumer_determinants,
        )
        self._live()
        _require(type(require_current_selection) is bool,
                 "EXPLICIT_BOOLEAN_SELECTION_REQUIREMENT")
        _require(not require_current_selection
                 or "SELECT_CURRENT" in product_contract.lifecycle_actions,
                 "LEARNED_SELECTION_REQUIRED_BY_REQUEST")
        _require(type(determinants) is LearnedConsumerDeterminants,
                 "EXACT_LEARNED_DETERMINANTS_REQUIRED")
        _require(ingress_contract.route == "M01_M1_M2_B5"
                 and product_contract.route == "M1_M2_B5",
                 "EXPLICIT_REPLAY_INGRESS_AND_M1_PRODUCT_ROUTES_REQUIRED")
        for field in ("product_family_ref", "producer_owner_ref",
                      "producer_contract_ref", "release_subject_kind",
                      "selection_scope_ref", "producer_permission_ceiling_ref",
                      "consumer_product_purpose_ref", "m1_family_rule_binding_ref"):
            _require(getattr(ingress_contract, field) == getattr(product_contract, field),
                     "LEARNED_PRODUCT_CONTRACT_DRIFT")
        _require(product_contract.m1_family_rule_binding_ref == family_rule_binding.ref
                 and determinants.s2f_root_identity == self._closure.root_identity
                 and determinants.release_ref == self._closure.release_identities[0].release_ref
                 and determinants.purpose_ref == product_contract.consumer_product_purpose_ref,
                 "LEARNED_ARCHIVE_OR_PURPOSE_BINDING_DRIFT")
        # Validate the very archive bytes the cold consumer will later open.
        # This is a retained-result read, not native execution or C11 reopening.
        verified_closure = open_empirical_closure(
            self._closure.root_path,
            expected_root=self._closure.root_identity).require_trusted()
        composition, _, _, _ = validate_learned_consumer_determinants(
            verified_closure, determinants)
        if determinants.expected_consumer_result_hash is not None:
            expected = composition.consumer_result_or_null
            _require(expected is not None and expected.result_hash ==
                     determinants.expected_consumer_result_hash,
                     "LEARNED_EXPECTED_CONSUMER_RESULT_DRIFT")
        self._live()
        bundle, disposition = self.adjudicate_m1(
            contract=ingress_contract, family_rule_binding=family_rule_binding,
            selected_discovery_receipt_refs=(determinants.discovery_receipt_ref,),
            requested_scope=requested_scope, validator_registry=validator_registry,
            additional_authority_snapshots=additional_authority_snapshots,
            prerequisite_channels=prerequisite_channels,
        )
        _require(determinants.producer_query_ref in disposition.empirical_query_spec_refs
                 and determinants.producer_predicate_ref in disposition.empirical_predicate_refs
                 and determinants.discovery_receipt_ref in disposition.discovery_result_receipt_refs,
                 "LEARNED_DETERMINANTS_NOT_IN_ADJUDICATED_EVIDENCE")
        # S2-G v1 publishes productive products only. Preserve nonproductive
        # M1 dispositions via adjudicate_m1; never create B5 events for an
        # artifact that this publisher is contractually unable to retain.
        _require(disposition.adjudication_outcome == "RULE_SATISFIED",
                 "LEARNED_NONPRODUCTIVE_M1:" + disposition.adjudication_outcome)
        self._live()
        from rawlsing_next.pre553_learned_product_release import M2Repository
        from rawlsing_next.pre553_learned_product_lifecycle import LearnedProductLifecycleExecutor
        _require(type(m2_repository) is M2Repository
                 and type(lifecycle_executor) is LearnedProductLifecycleExecutor,
                 "EXACT_LOCAL_LEARNED_OWNERS_REQUIRED")
        # Lock order M2 -> B5. Both incumbent owners hold their own write
        # transactions across composition, disk publication, cold validation
        # and final CURRENT check. A failure rolls back only local state.
        # An immutable blob/manifest already renamed on disk can survive;
        # it is historical, never a returned receipt or external selection.
        with m2_repository._mutation_transaction(), lifecycle_executor._mutation_transaction():
            self._live()
            learned = compose_learned_world(
                product_contract, m2_repository=m2_repository,
                lifecycle_executor=lifecycle_executor, m1_disposition=disposition,
            )
            _require(learned.receipt.terminal_state == "RULE_SATISFIED",
                     "LEARNED_COMPOSITION_NOT_PRODUCTIVE")
            self._live()
            receipt = publish_learned_lifecycle(
                root_dir, learned=learned, executor=lifecycle_executor,
                determinants=determinants, m1_input_bundle=bundle.as_dict(),
                m1_family_rule_binding=family_rule_binding.as_dict(),
            )
            artifact = open_learned_lifecycle(
                receipt.artifact_path, expected_root=receipt.root_identity).require_trusted()
            consumed = artifact.consume(self._closure.root_path,
                                        require_current_selection=require_current_selection)
            _require(consumed.state != "REFUSED",
                     "LEARNED_COLD_CONSUMER_REFUSED:" + str(consumed.reason_code))
            self._live()
            return receipt, consumed


    def _open_learned_for_serving(self, artifact_path, *,
                                  expected_root, expected_purpose_ref):
        """Resolve the exact archive and its purpose without minting rights."""
        from rawlsing_next.pre553_durable_learned_lifecycle import open_learned_lifecycle
        self._live()
        artifact = open_learned_lifecycle(
            artifact_path, expected_root=expected_root).require_trusted()
        _require(artifact.determinants.s2f_root_identity == self._closure.root_identity
                 and artifact.determinants.release_ref == self._closure.release_identities[0].release_ref
                 and artifact.determinants.purpose_ref == exact_ref(expected_purpose_ref),
                 "LEARNED_ARCHIVE_OR_PURPOSE_BINDING_DRIFT")
        return artifact

    def read_learned(self, artifact_path, *, expected_root, expected_purpose_ref,
                     require_current_selection=True):
        """Historical sourcefree retrieval, optionally requiring archived B5 selection.

        Neither an archived selected state nor a self-hash establishes CURRENT.
        Explicit false permits a published, unselected historical product.
        """
        _require(type(require_current_selection) is bool,
                 "EXPLICIT_BOOLEAN_SELECTION_REQUIREMENT")
        artifact = self._open_learned_for_serving(
            artifact_path, expected_root=expected_root,
            expected_purpose_ref=expected_purpose_ref)
        result = artifact.consume(self._closure.root_path,
                                  require_current_selection=require_current_selection)
        self._live()
        return result

    def read_current_learned(self, artifact_path, *, expected_root,
                             expected_purpose_ref, attestation,
                             expected_attestation_root):
        """Invoke the incumbent S2-G externally pinned CURRENT reader.

        The caller must supply a separately held attestation pin; the empirical
        workload resolver does not issue learned-product currentness.
        """
        artifact = self._open_learned_for_serving(
            artifact_path, expected_root=expected_root,
            expected_purpose_ref=expected_purpose_ref)
        result = artifact.consume_current(
            self._closure.root_path, attestation=attestation,
            expected_attestation_root=expected_attestation_root)
        self._live()
        return result

    def m1_bundle(self):
        self._live()
        result = self._closure.m1_bundle_from_declared_binding()
        self._live()
        return result


def open_saved_product(
    closure_path: str | Path, *, expected_root: str,
    expected_release_ref: ExactRef, expected_saved_manifest_sha256: str,
    workload: NativeWorkload, resolver, host: str, purpose: str,
    allow_partial: bool = False,
) -> ColdSavedProduct:
    """Reopen the existing S2-F archive and reproduce its U43/S2-E proof.

    External pin is never obtained from the archive itself. No fuzzy query
    search, default release or implicit current selection.
    """
    record = _record(workload, resolver, host, purpose)
    release = exact_ref(expected_release_ref)
    return _open_native_product(closure_path, expected_root=expected_root,
        release=release, binding=_binding(record, workload, release, expected_saved_manifest_sha256),
        workload=workload, resolver=resolver, host=host, purpose=purpose, record=record,
        allow_partial=allow_partial)


def _open_native_product(closure_path, *, expected_root, release, binding,
                         workload, resolver, host, purpose, record, allow_partial=False,
                         country_scope=None):
    """Shared existing S2-F replay/census/S04 reader; carrier binding is explicit."""
    _require(type(expected_root) is str and len(expected_root) == 64,
             "EXTERNAL_S2F_ROOT_REQUIRED")
    closure = open_empirical_closure(
        closure_path, expected_root=expected_root).require_trusted()
    closure.assert_no_current_authority()
    native = closure.manifest["core"]["native_result"]
    _require(canonical_json(native["source_identity"]) == canonical_json(binding),
        "ARCHIVE_WORKLOAD_OR_SAVED_SOURCE_BINDING_DRIFT")
    _require(len(closure.release_identities) == 1
             and closure.release_identities[0].release_ref == release
             and closure.release_identities[0].source_artifact_ref.content_hash
                 == record.source_sha256, "ARCHIVE_RELEASE_OR_SOURCE_DRIFT")
    manifest = _manifest(workload, release)
    states = native["typed_states"]
    _require(canonical_json(states["saved_batch_manifest"]) ==
             canonical_json(manifest.semantic_projection()), "ARCHIVE_BATCH_MANIFEST_DRIFT")
    if type(country_scope) is _OriginalCountryDeliveryScope:
        _require(closure.manifest["core"].get("evidence_grade")=="S2_ORIGINAL_ISSUED_SCOPE_CANDIDATE"
                 and canonical_json(states.get("forge_recipe_binding"))==canonical_json(country_scope.recipe_binding),
                 "ORIGINAL_RETAINED_RECIPE_OR_GRADE_DRIFT")
    _require(type(allow_partial) is bool, "EXPLICIT_PARTIAL_READ_REQUIRED")
    receipts = tuple(_restore_receipt(row) for row in states["saved_batch_receipts"])
    direct = {r.query_ref.key: r for r in closure.i03_results}
    discoveries = {r.discovery_authority_ref.key: r for r in closure.discovery_results}
    _require(len(direct) == len(closure.i03_results)
             and len(discoveries) == len(closure.discovery_results)
             and set(direct) <= {r.query_ref.key for r in workload.requests}
             and set(discoveries) <= {r.key for r in workload.discoveries},
             "ARCHIVE_NATIVE_OUTPUT_CENSUS_DRIFT")
    _require(set(states["s04_first_reads"]) == set(direct),
             "ARCHIVE_S04_FIRST_READ_CENSUS_DRIFT")
    # A complete S2-E transcript cannot license extra orphan graph objects.
    # Compare exact refs to the actual completed outputs and admitted catalog.
    expected_graph = _graph(workload, tuple(direct.values()), tuple(discoveries.values()))
    _require({o.ref.key for o in expected_graph.public_objects()} ==
             {o.ref.key for o in closure.object_graph.public_objects()},
             "ARCHIVE_NATIVE_GRAPH_CONTAINS_UNOWNED_OBJECTS")
    outputs = {}
    for unit in manifest.units:
        catalog = direct if unit.job_kind == "QUERY" else discoveries
        if unit.job_ref.key in catalog:
            outputs[unit.unit_hash] = catalog[unit.job_ref.key]
    actual = census_native_batch(manifest, receipts, outputs,
                                require_complete=False, runtime_catalog=workload.catalog)
    _require(actual.complete or allow_partial, "ARCHIVE_PARTIAL_EXPLICIT_OPT_IN_REQUIRED")
    _require(states.get("saved_batch_complete", True) is actual.complete,
             "ARCHIVE_COMPLETION_STATE_DRIFT")
    _require(canonical_json(actual.as_dict()) ==
             canonical_json(states["saved_batch_census"]), "ARCHIVE_S2E_CENSUS_DRIFT")
    _require(_record(workload, resolver, host, purpose,country_scope=country_scope) == record,
             "CURRENT_CHANGED_DURING_COLD_OPEN")
    return ColdSavedProduct(closure, workload, resolver, host, purpose, record,
                            receipts=receipts, outputs=outputs, census=actual,
                            prepare_country_envelope=binding.get("schema")=="PYAT_COUNTRY_U43_S2F_DELIVERY@1",
                            country_scope=country_scope)


def _country_binding(record, workload, release, receipt):
    from dataclasses import asdict
    from rawlsing_next.pre553_country_numeric_carrier import CountryReceipt
    _require(type(receipt) is CountryReceipt and receipt.source_sha256 == record.source_sha256,
             "EXTERNAL_COUNTRY_RECEIPT_SOURCE_MISMATCH")
    base = _binding(record, workload, release, receipt.sha256)
    base.pop("saved_manifest_sha256")
    return {**base, "schema":"PYAT_COUNTRY_U43_S2F_DELIVERY@1",
            "country_receipt":{k:v for k,v in asdict(receipt).items() if v is not None},
            "projection_identity":workload.projection.cache_identity}


class _OriginalCountryDeliveryScope:
    """Separate exact current use of retained results; never issues permission.

    The caller supplies an independently authenticated owner resolver for this
    binding and action. U43 is independently admitted and checked as before.
    Historical closure bytes and the I02 preparation grant confer no rights.
    """
    def __init__(self,workload,resolver,*,host,purpose,receipt,release,root_dir,
                 recipe_binding,current,action):
        _require(callable(current),"HOLD_ORIGINAL_RESULT_USE_DECISION_REQUIRED")
        _require(type(recipe_binding) is dict and set(recipe_binding)=={
                 "tranche_sha256","recipe_id","recipe_sha256"},"EXACT_FORGE_RECIPE_BINDING_REQUIRED")
        self.scope=_CountryAdmissionScope(workload,resolver,host=host,purpose=purpose,
            allow_test_only=False,expected_wave=workload.original_wave_identity)
        self.record=self.scope.record
        _require(self.record.scope=="ORIGINAL_SOURCE_GRANTED","ORIGINAL_ISSUED_WORKLOAD_REQUIRED")
        self.binding=canonical_json({
            "country":_country_binding(self.record,workload,release,receipt),
            "result_store_root":str(Path(root_dir).resolve()),
            "recipe":recipe_binding})
        self.current=current
        self.action=action
        self.recipe_binding=recipe_binding
        self.receipt=receipt
        self.release=release
        self.root_dir=Path(root_dir).resolve()
        self.current_only()

    def _use(self):
        import json
        _require(self.current(json.loads(self.binding),self.action) is True,
                 "HOLD_ORIGINAL_RESULT_USE_NOT_CURRENT")

    def current_only(self):
        record=self.scope.current_only()
        self._use()
        return record

    def check(self):
        record=self.scope.check()
        self._use()
        return record


def publish_executed_original_country(executed,workload,resolver,*,host,purpose,
        country_receipt,root_dir,recipe_binding,original_delivery_current):
    """Retain an actual already-executed R4 result in incumbent FIABC/CAS.

    No extra native execution, source decode, or C11 preparation. Original
    result retention is independently checked before any durable publication.
    """
    from rawlsing_next.pre553_country_numeric_carrier import CountryExecution
    _require(type(executed) is CountryExecution,"ACTUAL_COUNTRY_EXECUTION_REQUIRED")
    result,identity=executed.result,executed.release_identity
    scope=_OriginalCountryDeliveryScope(workload,resolver,host=host,purpose=purpose,
        receipt=country_receipt,release=identity.release_ref,root_dir=root_dir,
        recipe_binding=recipe_binding,current=original_delivery_current,action="LOCAL_RESULT_RETAIN")
    record=scope.record
    _require(identity.source_artifact_ref.content_hash==record.source_sha256
             and result.route_results==() and result.decision_ref==record.decision_ref
             and result.envelope_sha256==record.envelope_sha256
             and result.source_sha256==record.source_sha256 and result.scope==record.scope
             and result.manifest==_manifest(workload,identity.release_ref),
             "ORIGINAL_RESULT_EXECUTION_OR_RELEASE_DRIFT")
    census=result.exact_s2e_output_census(require_complete=True,runtime_catalog=workload.catalog)
    _require(census.complete and census.manifest_hash==result.manifest.manifest_hash,
             "ORIGINAL_RESULT_CENSUS_DRIFT")
    direct=tuple(result.outputs_by_unit[u.unit_hash] for u in result.manifest.units
                 if u.job_kind=="QUERY" and u.unit_hash in result.outputs_by_unit)
    discoveries=tuple(result.outputs_by_unit[u.unit_hash] for u in result.manifest.units
                      if u.job_kind=="DISCOVERY" and u.unit_hash in result.outputs_by_unit)
    first_reads=_s04_manifest(workload,direct)
    output=NativeEmpiricalOutput(
        source_identity=_country_binding(record,workload,identity.release_ref,country_receipt),
        release_identities=(identity,),i03_results=direct,i05_result=None,i05_results=discoveries,
        object_graph=_graph(workload,direct,discoveries),
        typed_states={"saved_batch_manifest":result.manifest.semantic_projection(),
            "saved_batch_receipts":[r.projection() for r in result.receipts],
            "saved_batch_census":census.as_dict(),"saved_batch_complete":True,
            "s04_first_reads":first_reads,"forge_recipe_binding":recipe_binding})
    scope.check()
    started=monotonic()
    receipt=publish_empirical_closure(output,root_dir,compact_manifest=True,
        factor_replay_risk_members=True,evidence_grade="S2_ORIGINAL_ISSUED_SCOPE_CANDIDATE")
    scope.check()
    return SavedPublication(receipt,0.0,monotonic()-started,census.as_dict(),identity)


def _original_selected_scope(workload,resolver,*,host,purpose,receipt,release,
                             closure_path,recipe_binding,current):
    path=Path(closure_path).resolve()
    _require(path.parent.name=="closures" and path.is_dir(),
             "EXACT_COUNTRY_CLOSURE_DIRECTORY_REQUIRED")
    return _OriginalCountryDeliveryScope(workload,resolver,host=host,purpose=purpose,
        receipt=receipt,release=release,root_dir=path.parent.parent,
        recipe_binding=recipe_binding,current=current,action="LOCAL_RESULT_SERVE")


@dataclass(frozen=True)
class CountryResumePin:
    """External S2-F root, exact certified release and country file pin.

    No caller-supplied receipt list, result map, or inferred latest root.
    """
    closure_path: str | Path
    expected_root: str
    expected_release_ref: ExactRef
    expected_country_sha256: str


def execute_publish_country(workload, resolver, *, host, purpose, country_path,
                            country_receipt, root_dir, consumer_binding=None,
                            max_units=None, resume_from=None,
                            checkpoint_every=None, checkpoint_observer=None,
                            factor_replay_risk_members=True,_country_session=None):
    """Country numeric -> existing U43/I03/I05/Batch -> existing S2-F.

    Partial publication and exact cold resume inherit the saved-product proof
    path. Optional checkpoint observer retains external pins while the SAME
    native country session runs. A full execution remains the default;
    bounded/incomplete publication is explicit. No new result format, source
    retention right or scientific authorization is minted.
    """
    from rawlsing_next.pre553_country_numeric_carrier import (
        _execute_country_workload, CountryReader,CountryWorkloadSession)
    _require(type(factor_replay_risk_members) is bool,"EXPLICIT_REPLAY_RISK_FACTORING_REQUIRED")
    _require(_country_session is None or type(_country_session) is CountryWorkloadSession,
             "EXACT_COUNTRY_SESSION_REQUIRED")
    _require(max_units is None or (type(max_units) is int and max_units>0),
             "POSITIVE_MAX_UNITS_REQUIRED")
    _require((checkpoint_every is None)==(checkpoint_observer is None),
             "CHECKPOINT_INTERVAL_AND_OBSERVER_REQUIRED_TOGETHER")
    _require(checkpoint_every is None or (type(checkpoint_every) is int
             and checkpoint_every>0 and callable(checkpoint_observer)),
             "EXACT_COUNTRY_CHECKPOINT_OBSERVER_REQUIRED")
    scope=_CountryAdmissionScope(workload,resolver,host=host,purpose=purpose,allow_test_only=True)
    record=scope.record
    _require(record.scope=="TEST_ONLY_SOURCEFREE","S2F_ORIGINAL_RETENTION_AND_SERVING_AUTHORITY_HELD")
    _country_binding(record,workload,workload.projection.projection_identity_ref,country_receipt)
    from dataclasses import asdict
    receipt_pin=canonical_json(asdict(country_receipt))
    prior=None
    if resume_from is not None:
        _require(type(resume_from) is CountryResumePin,"EXACT_COUNTRY_RESUME_PIN_REQUIRED")
        _require(resume_from.expected_country_sha256==country_receipt.sha256,
                 "RESUME_COUNTRY_RECEIPT_DRIFT")
        release=exact_ref(resume_from.expected_release_ref)
        prior=_open_native_product(resume_from.closure_path,
            expected_root=resume_from.expected_root,release=release,
            binding=_country_binding(record,workload,release,country_receipt),
            workload=workload,resolver=resolver,host=host,purpose=purpose,
            record=record,allow_partial=True,country_scope=scope)
        _require(not prior.complete,"WORKLOAD_ALREADY_COMPLETE_USE_COLD_PRODUCT")
    first_reads=dict(prior._first_reads) if prior is not None else {}
    last_root=None if prior is None else prior._closure.root_identity
    last_publication=None
    last_receipts=None
    checkpoint_overhead=0.0
    start=monotonic()

    def current():
        if _country_session is not None:
            _country_session._check_custody()
        scope.current_only()

    def check_receipt():
        _require(canonical_json(asdict(country_receipt))==receipt_pin,
                 "COUNTRY_RECEIPT_CHANGED_DURING_DELIVERY")

    def publish_result(executed,reader,*,elapsed,require_complete):
        check_receipt()
        result,identity=executed.result,executed.release_identity
        _require(result.route_results==() and result.decision_ref==record.decision_ref
            and result.envelope_sha256==record.envelope_sha256
            and result.source_sha256==record.source_sha256 and result.scope==record.scope,
            "COUNTRY_EXECUTION_ISSUER_DRIFT")
        _require(result.manifest==_manifest(workload,identity.release_ref),
                 "COUNTRY_BATCH_MANIFEST_DRIFT")
        if prior is not None:
            _require(identity==prior._closure.release_identities[0],
                     "RESUME_COUNTRY_RELEASE_OR_REPLAY_DRIFT")
        # Fresh proof at the consuming owner, after the carrier's final
        # currentness callbacks. No second census in the carrier on this path.
        census=result.exact_s2e_output_census(require_complete=require_complete,
                                              runtime_catalog=workload.catalog)
        _require(census.manifest_hash==result.manifest.manifest_hash
                 and (not require_complete or census.complete),
                 "COUNTRY_FINAL_CENSUS_SCOPE_DRIFT")
        direct=tuple(result.outputs_by_unit[u.unit_hash] for u in result.manifest.units
                     if u.job_kind=="QUERY" and u.unit_hash in result.outputs_by_unit)
        discoveries=tuple(result.outputs_by_unit[u.unit_hash] for u in result.manifest.units
                          if u.job_kind=="DISCOVERY" and u.unit_hash in result.outputs_by_unit)
        first_reads.update(_s04_manifest(workload,tuple(
            ex for ex in direct if ex.query_ref.key not in first_reads)))
        output=NativeEmpiricalOutput(
            source_identity=_country_binding(record,workload,identity.release_ref,country_receipt),
            release_identities=(identity,),i03_results=direct,i05_result=None,
            i05_results=discoveries,object_graph=_graph(workload,direct,discoveries),
            typed_states={"saved_batch_manifest":result.manifest.semantic_projection(),
                "saved_batch_receipts":[r.projection() for r in result.receipts],
                "saved_batch_census":census.as_dict(),"saved_batch_complete":census.complete,
                "s04_first_reads":dict(first_reads),
                **({} if last_root is None else {"resumed_from_root":last_root})})
        # Full held-file authentication at every actual publication, not
        # merely the stat alarm. Reuse the live inventory rather than reopen.
        reader.verify_full()
        current()
        _require(_record(workload,resolver,host,purpose,country_scope=scope)==record,
                 "COUNTRY_CURRENT_DECISION_CHANGED")
        published=monotonic()
        receipt=publish_empirical_closure(output,root_dir,consumer_binding=consumer_binding,
            compact_manifest=True,factor_replay_risk_members=factor_replay_risk_members)
        check_receipt()
        reader._verify()
        current()
        _require(_record(workload,resolver,host,purpose,country_scope=scope)==record,
                 "COUNTRY_CURRENT_DECISION_CHANGED")
        return SavedPublication(receipt,elapsed,monotonic()-published,census.as_dict(),identity)

    def checkpoint(executed,reader):
        nonlocal last_publication,last_receipts,last_root,checkpoint_overhead
        entered=monotonic()
        publication=publish_result(executed,reader,elapsed=entered-start-checkpoint_overhead,
                                   require_complete=False)
        pin=CountryResumePin(publication.receipt.root_path,publication.receipt.root_identity,
                             executed.release_identity.release_ref,country_receipt.sha256)
        # External observer owns pin custody. Failed observer stops the
        # existing Batch run; the file is not a silently adopted checkpoint.
        # Keep internal custody detached from the operator callback.
        # The callback can retain or reject the pin; it cannot rewrite the
        # next archive's parent or the returned cumulative census.
        from copy import deepcopy
        published_root=pin.expected_root
        from dataclasses import replace
        detached=replace(publication,
            receipt=replace(publication.receipt,rows=dict(publication.receipt.rows)),
            batch_census=deepcopy(publication.batch_census),
            release_identity=ReleaseIdentity.from_dict(publication.release_identity.as_dict()))
        checkpoint_observer(deepcopy(pin),detached)
        check_receipt()
        last_publication=publication
        last_receipts=executed.result.receipts
        last_root=published_root
        checkpoint_overhead+=monotonic()-entered

    final_publication=None
    def finalize(executed,reader):
        nonlocal final_publication
        if last_publication is None:
            final_publication=publish_result(executed,reader,elapsed=monotonic()-start,
                                             require_complete=max_units is None)
        else:
            # Independent proof after the checkpoint AND carrier callbacks.
            # A prior proof or retained receipt is not present verification.
            census=executed.result.exact_s2e_output_census(
                require_complete=max_units is None,runtime_catalog=workload.catalog)
            _require(census.as_dict()==last_publication.batch_census,
                     "CHECKPOINT_FINAL_CENSUS_DRIFT")
            _require(_record(workload,resolver,host,purpose,country_scope=scope)==record,
                     "COUNTRY_CURRENT_DECISION_CHANGED")

    executed=_execute_country_workload(workload,resolver,country_path=country_path,
        country_receipt=country_receipt,host=host,purpose=purpose,
        require_country_current=current,allow_test_only=True,_country_scope=scope,
        _max_units=max_units,_prior_product=prior,_checkpoint_every=checkpoint_every,
        _checkpoint_observer=checkpoint if checkpoint_observer is not None else None,
        _session=_country_session,_final_observer=finalize)
    check_receipt()
    if last_publication is not None:
        _require(last_receipts==executed.result.receipts,"CHECKPOINT_FINAL_HISTORY_DRIFT")
        _require(last_publication.complete==executed.result.summary.full_coverage,
                 "CHECKPOINT_FINAL_COVERAGE_DRIFT")
        return last_publication
    _require(final_publication is not None,"COUNTRY_FINAL_PUBLICATION_MISSING")
    return final_publication


@dataclass(frozen=True)
class SelectedCountryS04Reads:
    """Selected exact reads, not a statement of complete archival integrity."""
    root_identity: str
    selected_unit_hashes: tuple[str,...]
    reads: tuple[ColdS04Read,...]
    blobs_read: int
    verification_scope: str = "SELECTED_I03_S04_ONLY__NOT_FULL_ARCHIVE_AUDIT"
    projection_answers: tuple = ()


def _selected_country_binding(closure_path,*,expected_root,expected_release_ref,
                              country_receipt,workload,resolver,host,purpose,
                              original_delivery_current=None,recipe_binding=None):
    """One independently current country admission and authenticated manifest."""
    release=exact_ref(expected_release_ref)
    if original_delivery_current is None:
        scope=_CountryAdmissionScope(workload,resolver,host=host,purpose=purpose,allow_test_only=True)
    else:
        scope=_original_selected_scope(workload,resolver,host=host,purpose=purpose,
            receipt=country_receipt,release=release,closure_path=closure_path,
            recipe_binding=recipe_binding,current=original_delivery_current)
    record=_record(workload,resolver,host,purpose,country_scope=scope)
    binding=_country_binding(record,workload,release,country_receipt)
    archive=_SelectedI03Archive(closure_path,expected_root=expected_root)
    _require(canonical_json(archive.native["source_identity"])==canonical_json(binding),
             "ARCHIVE_WORKLOAD_OR_SAVED_SOURCE_BINDING_DRIFT")
    _require(len(archive.release_identities)==1 and archive.release_identities[0].release_ref==release
             and archive.release_identities[0].source_artifact_ref.content_hash==record.source_sha256,
             "ARCHIVE_RELEASE_OR_SOURCE_DRIFT")
    manifest=_manifest(workload,release)
    states=archive.native["typed_states"]
    _require(canonical_json(states["saved_batch_manifest"])==canonical_json(manifest.semantic_projection()),
             "ARCHIVE_BATCH_MANIFEST_DRIFT")
    _require(states.get("saved_batch_complete") is True,"SELECTED_COUNTRY_COMPLETE_PUBLICATION_REQUIRED")
    if type(scope) is _OriginalCountryDeliveryScope:
        _require(archive.core.get("evidence_grade")=="S2_ORIGINAL_ISSUED_SCOPE_CANDIDATE"
                 and canonical_json(states.get("forge_recipe_binding"))==canonical_json(recipe_binding),
                 "ORIGINAL_RETAINED_RECIPE_OR_GRADE_DRIFT")
    return scope,record,archive,manifest,states


def _selected_country_receipts(archive,states,selected_units,workload):
    receipts=[]
    for row in states["saved_batch_receipts"]:
        if exact_ref(row["unit_ref"]).key in selected_units:
            receipt=_restore_receipt(row)
            _require(canonical_json(row)==canonical_json(receipt.projection()),"SELECTED_RECEIPT_PREIMAGE_DRIFT")
            receipts.append(receipt)
    authorities=archive.authorities()
    _require({a.authority_ref.key:a.ref.key for a in authorities}==
             {a.authority_ref.key:a.ref.key for a in workload.catalog.authorities},
             "SELECTED_ARCHIVE_AUTHORITY_CATALOG_DRIFT")
    return tuple(receipts),authorities


def _verify_selected_country_units(manifest,receipts,outputs,states,workload):
    # Reuse the incumbent S2-E full-preimage transcript for these exact
    # units under the ORIGINAL manifest. Other units are unvisited here;
    # their completed status is not synthesized or certified by this reader.
    selected=census_native_batch(manifest,tuple(receipts),outputs,require_complete=False,
                                 runtime_catalog=workload.catalog)
    declared=states["saved_batch_census"]["per_unit_full_preimage_sha256"]
    _require(selected.completed_count==len(outputs)
             and set(selected.per_unit_full_preimage_sha256)==set(outputs)
             and all(declared.get(k)==v for k,v in selected.per_unit_full_preimage_sha256.items()),
             "SELECTED_S2E_FULL_PREIMAGE_DRIFT")

def read_country_s04_selected(closure_path,*,expected_root,expected_release_ref,
                              country_receipt,workload,resolver,host,purpose,requests,
                              original_delivery_current=None,recipe_binding=None,
                              projections=()):
    """Cold request-scoped reading from existing S2-F CAS without full hydration.

    Uses the full independent U43 decision and external root. Verifies only
    selected native units' full S2-E transcript, constitutive objects, replay
    and retained S04 identities. Unselected corruption is not audited and is
    not a reason to claim full closure health. Full open is unchanged.
    """
    _require(type(requests) in (tuple,list) and bool(requests),"EXPLICIT_NONEMPTY_S04_BATCH_REQUIRED")
    plan=[]
    for item in requests:
        _require(type(item) in (tuple,list) and len(item)==2,"EXACT_S04_BATCH_REQUEST_REQUIRED")
        ref=exact_ref(item[0])
        index=item[1]
        _require(index is None or type(index) is int,"EXACT_CONDITIONER_INDEX_REQUIRED")
        plan.append((ExactRef(ref.kind,ref.object_id,ref.content_hash),index))
    # Optional finite analytical projections of the already selected joint(s).
    # No new native query, authority, or original-result-use grant. Restrict
    # this extension to the existing generated-source construction scope.
    from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
    _require(type(projections) in (tuple,list),"EXACT_PROJECTION_BATCH_REQUIRED")
    projection_plan=[]
    selected_refs={ref.key for ref,_ in plan}
    for item in projections:
        _require(type(item) in (tuple,list) and len(item)==2,"EXACT_SELECTED_PROJECTION_REQUEST_REQUIRED")
        ref,projection=exact_ref(item[0]),item[1]
        _require(ref.key in selected_refs and type(projection) is S04Projection,
                 "PROJECTION_REQUIRES_EXACT_SELECTED_QUERY_AND_TYPED_PROJECTION")
        projection_plan.append((ExactRef(ref.kind,ref.object_id,ref.content_hash),projection))
    _require(not projection_plan or original_delivery_current is None,
             "ORIGINAL_SELECTED_PROJECTION_AUTHORITY_HELD")
    scope,record,archive,manifest,states=_selected_country_binding(
        closure_path,expected_root=expected_root,expected_release_ref=expected_release_ref,
        country_receipt=country_receipt,workload=workload,resolver=resolver,host=host,purpose=purpose,
        original_delivery_current=original_delivery_current,recipe_binding=recipe_binding)
    _require(not projection_plan or record.scope=="TEST_ONLY_SOURCEFREE",
             "ORIGINAL_SELECTED_PROJECTION_AUTHORITY_HELD")
    units={u.job_ref.key:u for u in manifest.units if u.job_kind=="QUERY"}
    _require(set(archive.direct)<=set(units) and set(states["s04_first_reads"])==set(archive.direct),
             "ARCHIVE_NATIVE_OUTPUT_CENSUS_DRIFT")
    _require(all(ref.key in units and ref.key in archive.direct for ref,_ in plan),
             "QUERY_NOT_IN_RETAINED_DIRECT_WORKLOAD")
    selected_units={units[ref.key].unit_ref.key:units[ref.key] for ref,_ in plan}
    receipts,authorities=_selected_country_receipts(archive,states,selected_units,workload)
    outputs={}
    queries={}
    for ref,_ in plan:
        if ref.key in queries:
            continue
        scope.current_only()
        query,predicate,execution=archive.query(ref,authorities)
        _require(query==workload.catalog.resolve_query_exact(ref)
                 and predicate==workload.catalog.resolve_predicate_exact(query.condition_predicate_ref),
                 "SELECTED_ARCHIVE_QUERY_CATALOG_DRIFT")
        outputs[units[ref.key].unit_hash]=execution
        queries[ref.key]=query
        scope.current_only()
    _verify_selected_country_units(manifest,receipts,outputs,states,workload)
    reads=[]
    for ref,index in plan:
        scope.current_only()
        expected=states["s04_first_reads"][ref.key]
        _require(expected["status"]=="S04_RETAINED_NATIVE_BASIS","S04_SCOPE_NOT_APPLICABLE")
        read=_read_s04(queries[ref.key],outputs[units[ref.key].unit_hash],index)
        actual=_s04_refs(read)
        fields=("knowledge_ref","observation_ref","receipt_ref") if index is None else ("knowledge_ref","observation_ref")
        _require(all(canonical_json(actual[k])==canonical_json(expected[k]) for k in fields),
                 "COLD_S04_FIRST_READ_IDENTITY_DRIFT")
        reads.append(read)
        scope.current_only()
    # Each query owns one authenticated knowledge value and one bounded
    # workspace. Use the same CURRENT scope for every projection, not a
    # caller-created unguarded derivative. The wrapper returns None on
    # successful checking (the scope itself returns the issued record).
    def projection_current():
        scope.current_only()
    known={ref.key:read.first_consumer.knowledge for (ref,_),read in zip(plan,reads)}
    workspaces={}
    answers=[]
    for ref,projection in projection_plan:
        projection_current()
        if ref.key not in workspaces:
            knowledge=known[ref.key]
            workspaces[ref.key]=S04GeneralJointWorkspace(
                knowledge=knowledge,expected_knowledge_ref=knowledge.ref,
                current_guard=projection_current)
        answers.append(workspaces[ref.key].query(projection))
        projection_current()
    _require(_record(workload,resolver,host,purpose,country_scope=scope)==record,
             "CURRENT_CHANGED_DURING_SELECTED_COLD_SERVING")
    projection_current()
    return SelectedCountryS04Reads(archive.root,tuple(sorted(outputs)),tuple(reads),archive.blobs_read,
                                  projection_answers=tuple(answers))


def _retained_query_signature(q):
    """Existing exact B08 declaration comparison, excluding target topology."""
    return canonical_json({k: getattr(q, k) for k in (
        "condition_predicate_ref", "risk_set_ref", "empirical_universe_refs",
        "scope_refs", "measure_basis_ref", "requested_output_grain",
        "query_authority_refs", "authority_snapshot_refs", "dependency_refs",
    )})


def _project_retained_questions(self, products, basis_query_ref, requests, max_workspaces):
    """Shared B08 routing algebra; callers establish their actual admission/read boundaries."""
    guards = {}
    for p in products:
        p._live()
        guards[p] = p._item_current_guard()
    guards[self]()
    basis = self._read_s04_retained(basis_query_ref)
    guards[self]()
    origin = basis.first_consumer.knowledge.material()
    basis_query = self._question_query(basis_query_ref)
    # Match the existing query's complete estimand declarations, except
    # ordered target topology. Actual eligible membership still must agree.
    def components(q):
        return {exact_ref(c["target_ref"]): canonical_json(c)
                for c in q.target_arity_and_topology["components"]}
    basis_signature = _retained_query_signature(basis_query)
    basis_components = components(basis_query)
    catalog = []
    for p in products:
        for ref, query in p._question_catalog():
            targets = tuple(exact_ref(x) for x in query.target_refs)
            catalog.append((p, ref, query, targets, _retained_query_signature(query)))
    catalog.sort(key=lambda x: (len(x[3]), x[:2] != (self, basis_query_ref), x[1].key))
    # Transient target postings over actual retained metadata. No new
    # registry, persistent store, joint synthesis or full answer lattice.
    postings = {}
    for i, (_, _, _, targets, _) in enumerate(catalog):
        for ref in targets:
            postings.setdefault(ref,set()).add(i)
    workspaces, comparisons, answers = OrderedDict(), {}, {}
    results = []
    for request in requests:
        guards[self]()
        _require(type(request) in (tuple, list) and len(request) == 2,
                 "EXACT_RETAINED_QUESTION_REQUIRED")
        outputs, conditions = request
        _require(type(outputs) is tuple and isinstance(conditions, Mapping)
                 and all(type(ref) is ExactRef for ref in (*outputs, *conditions))
                 and len(set(outputs)) == len(outputs) and not set(outputs)&set(conditions),
                 "EXACT_DISJOINT_RETAINED_TARGETS_REQUIRED")
        required = set(outputs) | set(conditions)
        _require(required, "NONEMPTY_RETAINED_QUESTION_REQUIRED")
        # Preserve the supplied demand in the diagnostic; never synthesize
        # a new native query ref or treat a failed search as observed zero.
        demand = {"output_refs": [r.as_dict() for r in outputs],
                  "conditions": [{"ref":r.as_dict(),"value":v}
                                 for r,v in sorted(conditions.items(),key=lambda x:x[0].key)]}
        route = "NO_SINGLE_RETAINED_JOINT__FURTHER_AUTHORIZED_EVIDENCE_REQUIRED"
        chosen = selected_product = answer = comparison = None
        blockers = []
        if origin["state"] != "SUPPORTED_SAMPLE_DESCRIPTIVE":
            route = "BASIS_HELD__NO_POSITIVE_COMPOSITION"
        else:
            possible = set.intersection(*(postings.get(r,set()) for r in required))
            for index in sorted(possible):
                p, ref, q, targets, sig = catalog[index]
                candidate = (p, ref)
                if sig != basis_signature:
                    blockers.append((p._question_root(), ref, "ESTIMAND_OR_SCOPE_MISMATCH")); continue
                other = components(q)
                if any(other[r] != basis_components[r] for r in other.keys() & basis_components.keys()):
                    blockers.append((p._question_root(), ref, "SHARED_TARGET_INTERPRETATION_MISMATCH")); continue
                guards[p]()
                if candidate not in comparisons:
                    read = p._read_s04_retained(ref)
                    comparisons[candidate] = compare_s04_observation_scopes(
                        basis.observation_scope, read.observation_scope)
                guards[p]()
                witness = comparisons[candidate]
                if witness.material()["state"] != "SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY":
                    blockers.append((p._question_root(), ref, witness.material()["state"])); continue
                key = (candidate, canonical_json(demand))
                if key not in answers:
                    if candidate not in workspaces:
                        read = p._read_s04_retained(ref)
                        k = read.first_consumer.knowledge
                        workspaces[candidate] = S04GeneralJointWorkspace(
                            knowledge=k, expected_knowledge_ref=k.ref, current_guard=guards[p])
                        if len(workspaces)>max_workspaces:
                            workspaces.popitem(last=False)
                    workspaces.move_to_end(candidate)
                    answers[key] = workspaces[candidate].query_by_refs(outputs, conditions)
                chosen, selected_product, answer, comparison = ref, p, answers[key], witness
                guards[p]()
                route = "EXACT_RETAINED_PROJECTION"
                break
            if answer is None and blockers:
                route = "COVERING_JOINT_NOT_COMPATIBLE__FURTHER_AUTHORIZED_EVIDENCE_REQUIRED"
        results.append({"route": route, "demand": demand,
            "basis_observation_ref": basis.observation_scope.ref,
            "selected_query_ref": chosen, "answer": answer,
            "selected_product_root": None if selected_product is None else selected_product._question_root(),
            "cohort_comparison": comparison, "rejected_covering_queries": tuple(blockers),
            "new_i03_executions": 0, "scope": "EXPLICIT_COMPLETE_RETAINED_PRODUCTS_ONLY"})
        guards[self]()
    for p in products:
        p._live()
        guards[p]()
    return tuple(results)


@dataclass(frozen=True)
class SelectedCountryQuestionSource:
    """Explicit retained-source pins, not a grant or full product audit."""
    closure_path: object
    expected_root: str
    expected_release_ref: ExactRef
    country_receipt: object
    workload: NativeWorkload
    resolver: object
    host: str
    purpose: str
    original_delivery_current: object | None = None
    recipe_binding: dict | None = None


@dataclass(frozen=True)
class SelectedCountryQuestionReads:
    results: tuple
    selected_sources: tuple
    verification_scope: str = "SELECTED_I03_S04_QUESTION_ROUTING__NOT_FULL_ARCHIVE_AUDIT"


class _SelectedCountryQuestionReader:
    """Request-local adapter over the incumbent B04 selected S2F reader owners.

    Metadata is the root-pinned manifest plus externally admitted workload.
    Only consulted units undergo native preimage and S04 identity checks.
    Never claims the unvisited archive is healthy.
    """
    def __init__(self, source):
        self.source=source
        self.scope,self.record,self.archive,self.manifest,self.states=_selected_country_binding(
            source.closure_path,expected_root=source.expected_root,
            expected_release_ref=source.expected_release_ref,country_receipt=source.country_receipt,
            workload=source.workload,resolver=source.resolver,host=source.host,purpose=source.purpose,
            original_delivery_current=source.original_delivery_current,
            recipe_binding=source.recipe_binding)
        _require(self.record.scope=="TEST_ONLY_SOURCEFREE" or
                 (self.record.scope=="ORIGINAL_SOURCE_GRANTED"
                  and type(self.scope) is _OriginalCountryDeliveryScope
                  and self.scope.action=="LOCAL_RESULT_SERVE"
                  and source.original_delivery_current is not None),
                 "ORIGINAL_SELECTED_PROJECTION_AUTHORITY_HELD")
        self.units={u.job_ref.key:u for u in self.manifest.units if u.job_kind=="QUERY"}
        _require(set(self.archive.direct)<=set(self.units) and set(self.states["s04_first_reads"])==set(self.archive.direct),
                 "ARCHIVE_NATIVE_OUTPUT_CENSUS_DRIFT")
        self.reads={}
        self.executions={}
        self.verified_units=set()
        self.query_index={key:source.workload.catalog.resolve_query_exact(exact_ref(row["query_ref"]))
                          for key,row in self.archive.direct.items()}

    def _live(self):
        s=self.source
        _require(_record(s.workload,s.resolver,s.host,s.purpose,country_scope=self.scope)==self.record,
                 "CURRENT_CHANGED_DURING_SELECTED_COLD_SERVING")

    def _item_current_guard(self):
        def check():
            self.scope.current_only()
        return check

    def _question_root(self):
        return self.archive.root

    def _question_query(self, ref):
        _require(ref.key in self.query_index,"QUERY_NOT_IN_RETAINED_DIRECT_WORKLOAD")
        return self.query_index[ref.key]

    def _question_catalog(self):
        for key,q in self.query_index.items():
            if self.states["s04_first_reads"][key]["status"]=="S04_RETAINED_NATIVE_BASIS":
                yield q.ref,q

    def _read_s04_retained(self, ref, *, conditioner_index=None):
        self._live()
        self.scope.current_only()
        q=self._question_query(ref)
        _require(type(ref) is ExactRef and q.ref==ref,"EXACT_SELECTED_QUERY_REQUIRED")
        _require(conditioner_index is None or type(conditioner_index) is int,
                 "EXACT_CONDITIONER_INDEX_REQUIRED")
        if ref.key not in self.executions:
            unit=self.units[ref.key]
            receipts,authorities=_selected_country_receipts(self.archive,self.states,
                {unit.unit_ref.key:unit},self.source.workload)
            query,predicate,execution=self.archive.query(ref,authorities)
            _require(query==q and predicate==self.source.workload.catalog.resolve_predicate_exact(query.condition_predicate_ref),
                     "SELECTED_ARCHIVE_QUERY_CATALOG_DRIFT")
            _verify_selected_country_units(self.manifest,receipts,{unit.unit_hash:execution},self.states,self.source.workload)
            expected=self.states["s04_first_reads"][ref.key]
            _require(expected["status"]=="S04_RETAINED_NATIVE_BASIS","S04_SCOPE_NOT_APPLICABLE")
            read=_read_s04(query,execution,None)
            actual=_s04_refs(read)
            _require(all(canonical_json(actual[k])==canonical_json(expected[k]) for k in ("knowledge_ref","observation_ref","receipt_ref")),
                     "COLD_S04_FIRST_READ_IDENTITY_DRIFT")
            self.reads[(ref.key,None)]=read
            self.executions[ref.key]=execution
            self.verified_units.add(unit.unit_hash)
        key=(ref.key,conditioner_index)
        if key not in self.reads:
            read=_read_s04(q,self.executions[ref.key],conditioner_index)
            expected=self.states["s04_first_reads"][ref.key]
            actual=_s04_refs(read)
            _require(all(canonical_json(actual[k])==canonical_json(expected[k]) for k in ("knowledge_ref","observation_ref")),
                     "COLD_S04_FIRST_READ_IDENTITY_DRIFT")
            self.reads[key]=read
        self.scope.current_only()
        self._live()
        return self.reads[key]


def read_country_s04_questions_selected(source, *, basis_query_ref, requests,
                                        additional_sources=(), max_workspaces=16):
    """B08 exact question routing over B04 selected cold evidence, no I03 issue.

    Searches explicit complete TEST_ONLY_SOURCEFREE sources only. Candidate
    metadata can exclude units without reading their fact/replay bodies.
    Every positive projection has the original S04 receipt and cohort witness.
    No selected result escapes after scope revocation.
    """
    _require(type(source) is SelectedCountryQuestionSource and type(additional_sources) is tuple
             and all(type(s) is SelectedCountryQuestionSource and (s.host,s.purpose)==(source.host,source.purpose)
                     and (s.original_delivery_current is None)==(source.original_delivery_current is None)
                     for s in additional_sources),"SAME_USE_SELECTED_COUNTRY_SOURCES_REQUIRED")
    sources=(source,)+additional_sources
    _require(len({s.expected_root for s in sources})==len(sources),"DUPLICATE_RETAINED_PRODUCT")
    _require(type(basis_query_ref) is ExactRef and type(requests) in (list,tuple) and bool(requests),
             "EXACT_BASIS_AND_NONEMPTY_QUESTIONS_REQUIRED")
    _require(type(max_workspaces) is int and max_workspaces>0,"POSITIVE_WORKSPACE_BUDGET_REQUIRED")
    products=tuple(_SelectedCountryQuestionReader(s) for s in sources)
    results=_project_retained_questions(products[0],products,basis_query_ref,requests,max_workspaces)
    return SelectedCountryQuestionReads(results,tuple({"root_identity":p.archive.root,
        "selected_unit_hashes":tuple(sorted(p.verified_units)),"blobs_read":p.archive.blobs_read}
        for p in products))


def _minimum_probability_decisions(answers, minimum_probabilities):
    from fractions import Fraction
    decisions=[]
    for answer,minimum in zip(answers, minimum_probabilities or (None,)*len(answers)):
        if minimum is None:
            decision="NO_DECISION_DEMAND"
        elif answer["interval"] is None or answer["conditioning_state"]!="STRICTLY_POSITIVE":
            decision="HELD_OR_POSSIBLY_UNDEFINED__FURTHER_PREMISE_REQUIRED"
        else:
            bounds=answer["interval"]
            lo,hi=(Fraction(bounds[k]["numerator"],bounds[k]["denominator"]) for k in ("lower","upper"))
            decision=("MINIMUM_MET_IN_ALL_ADMISSIBLE_COUPLINGS" if lo>=minimum else
                      "MINIMUM_NOT_MET_IN_ANY_ADMISSIBLE_COUPLING" if hi<minimum else
                      "MINIMUM_UNRESOLVED__FURTHER_EVIDENCE_OR_PREMISE_REQUIRED")
        decisions.append(decision)
    return tuple(decisions)


@dataclass(frozen=True)
class SelectedCountryBoundedReads:
    relation: object
    events: dict
    selected_sources: tuple
    minimum_probability_decisions: tuple
    verification_scope: str = "SELECTED_COLD_UNARY_CONSTRAINTS__NOT_OBSERVED_JOINT_OR_FULL_AUDIT"


def read_country_s04_bounded_events_selected(left_source, right_source, *,
        left_query_ref, right_query_ref, left_event_cell, right_event_cell,
        questions, method, authority_registry=None, common_frame_authority_ref=None,
        left_interval_authority=None, right_interval_authority=None,
        common_population_authority=None, minimum_probabilities=None):
    """Explicit, separately qualified Q018/Q020 route over existing selected readers.

    This is NOT an automatic fallback for a failed same-source exact question.
    Neither archive admission nor matching sample size supplies a common-frame
    or population bridge. All mathematical premises are checked by the existing
    Q018/Q020 owners. Optional exact minimum-probability demands are evaluated
    over the entire feasible family; no source issuance or selected coupling.
    """
    from fractions import Fraction
    from rawlsing_next import pre553_s04_partially_identified_repertoire as finite
    from rawlsing_next import pre553_s04_uncertain_repertoire as uncertain
    _require(type(left_source) is SelectedCountryQuestionSource
             and type(right_source) is SelectedCountryQuestionSource
             and (left_source.host,left_source.purpose)==(right_source.host,right_source.purpose)
             and left_source.expected_root!=right_source.expected_root,
             "TWO_DISTINCT_EXPLICIT_SAME_USE_RETAINED_ROOTS_REQUIRED")
    _require(type(left_query_ref) is ExactRef and type(right_query_ref) is ExactRef,
             "EXACT_UNARY_QUERY_REFS_REQUIRED")
    _require(method in ("FINITE_FRAME", "ISSUED_POPULATION_INTERVALS"),
             "EXPLICIT_BOUNDED_METHOD_REQUIRED")
    _require((method=="FINITE_FRAME" and all(x is None for x in
              (left_interval_authority,right_interval_authority,common_population_authority)))
             or (method=="ISSUED_POPULATION_INTERVALS" and common_frame_authority_ref is None),
             "NO_MIXED_BOUNDED_AUTHORITY_METHODS")
    plan=finite._event_questions(questions)
    if minimum_probabilities is not None:
        _require(type(minimum_probabilities) is tuple and len(minimum_probabilities)==len(plan)
                 and all(x is None or type(x) is Fraction and 0<=x<=1 for x in minimum_probabilities),
                 "EXACT_MINIMUM_PROBABILITY_PER_QUESTION_REQUIRED")
    left,right=(_SelectedCountryQuestionReader(s) for s in (left_source,right_source))
    def current():
        for reader in (left,right):
            reader._live()
            reader.scope.current_only()
    current()
    a=left._read_s04_retained(left_query_ref).first_consumer.knowledge
    current()
    b=right._read_s04_retained(right_query_ref).first_consumer.knowledge
    current()
    source=dict(left=a,right=b,left_event_cell=left_event_cell,right_event_cell=right_event_cell)
    if method=="FINITE_FRAME":
        source.update(authority_registry=authority_registry,common_frame_authority_ref=common_frame_authority_ref)
        relation=finite.identify_unobserved_overlap(**source)
        events=finite.ask_partial_repertoire_events(relation=relation,questions=plan,**source)
    else:
        source.update(registry=authority_registry,left_interval_authority=left_interval_authority,
                      right_interval_authority=right_interval_authority,common_population_authority=common_population_authority)
        relation=uncertain.identify_uncertain_unobserved_overlap(**source)
        events=uncertain.ask_uncertain_repertoire_events(relation=relation,questions=plan,**source)
    decisions = _minimum_probability_decisions(events["answers"], minimum_probabilities)
    current()
    return SelectedCountryBoundedReads(relation,events,tuple({"root_identity":p.archive.root,
        "selected_unit_hashes":tuple(sorted(p.verified_units)),"blobs_read":p.archive.blobs_read}
        for p in (left,right)),tuple(decisions))


@dataclass(frozen=True)
class SelectedCountrySameCohortDecisions:
    """Sample-descriptive logical decisions, never an observed F4 joint or F6."""
    cohort_comparison: object
    marginal_evidence: tuple
    events: tuple
    minimum_probabilities: tuple
    minimum_probability_decisions: tuple
    selected_sources: tuple
    verification_scope: str = "SAME_OBSERVED_COHORT_LOGICAL_DECISION_ONLY__NO_JOINT_OR_POPULATION"


def read_country_s04_same_cohort_decisions_selected(left_source, right_source, *,
        left_query_ref, right_query_ref, left_event_cell, right_event_cell,
        questions, minimum_probabilities):
    """Explicit finite-sample sufficiency diagnostic; not an observed joint."""
    result, _, _ = _same_cohort_decision_readers(left_source, right_source,
        left_query_ref=left_query_ref, right_query_ref=right_query_ref,
        left_event_cell=left_event_cell, right_event_cell=right_event_cell,
        questions=questions, minimum_probabilities=minimum_probabilities)
    return result


def _same_cohort_decision_readers(left_source, right_source, *,
        left_query_ref, right_query_ref, left_event_cell, right_event_cell,
        questions, minimum_probabilities):
    """An explicitly requested finite-sample sufficiency diagnostic.

    Both exact unary observations must describe the same verified respondent
    cohort with identical query scope declarations. This does not relax the
    independent-source Q018/Q020 authority checks, issue a repertoire, or
    replace an actual respondent joint. It asks only whether the requested
    threshold follows even in the outer family consistent with the two
    acquired marginals. The actual joint belongs to that family; additional
    retained constraints may narrow it. No automatic fallback or issuance.
    """
    from fractions import Fraction
    from rawlsing_next import pre553_s04_partially_identified_repertoire as finite
    from rawlsing_next import pre553_s04_uncertain_repertoire as uncertain
    _require(type(left_source) is SelectedCountryQuestionSource
             and type(right_source) is SelectedCountryQuestionSource
             and (left_source.host,left_source.purpose)==(right_source.host,right_source.purpose)
             and left_source.expected_root!=right_source.expected_root,
             "TWO_DISTINCT_EXPLICIT_SAME_USE_RETAINED_ROOTS_REQUIRED")
    _require(type(left_query_ref) is ExactRef and type(right_query_ref) is ExactRef
             and left_query_ref != right_query_ref, "TWO_DISTINCT_EXACT_UNARY_QUERY_REFS_REQUIRED")
    plan = finite._event_questions(questions)
    _require(type(minimum_probabilities) is tuple and len(minimum_probabilities)==len(plan)
             and all(type(x) is Fraction and 0<=x<=1 for x in minimum_probabilities),
             "EXACT_MINIMUM_PROBABILITY_PER_QUESTION_REQUIRED")
    left,right = (_SelectedCountryQuestionReader(s) for s in (left_source,right_source))
    def current():
        for reader in (left,right):
            reader._live()
            reader.scope.current_only()
    current()
    lq,rq = left._question_query(left_query_ref),right._question_query(right_query_ref)
    _require(len(lq.target_refs)==len(rq.target_refs)==1
             and exact_ref(lq.target_refs[0])!=exact_ref(rq.target_refs[0]),
             "DISTINCT_UNARY_TARGETS_REQUIRED")
    _require(_retained_query_signature(lq)==_retained_query_signature(rq),
             "SAME_COHORT_QUERY_SCOPE_DECLARATIONS_DIFFER")
    a = left._read_s04_retained(left_query_ref)
    current()
    b = right._read_s04_retained(right_query_ref)
    current()
    comparison = compare_s04_observation_scopes(a.observation_scope,b.observation_scope)
    _require(comparison.material()["state"]=="SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY",
             "EXACT_SAME_OBSERVED_COHORT_REQUIRED")
    l,p = finite._marginal(a.first_consumer.knowledge,positive_cell=left_event_cell,label="LEFT")
    r,q = finite._marginal(b.first_consumer.knowledge,positive_cell=right_event_cell,label="RIGHT")
    _require(l["eligible_raw_n"]==r["eligible_raw_n"], "SAME_COHORT_DENOMINATOR_DRIFT")
    # Reuse the existing 2x2 feasible-family math at degenerate exact marginals.
    # Endpoints are integer-compatible on this exact sample denominator.
    # Witnesses are hypothetical tables, never observed respondent configurations.
    vertices = uncertain._event_polytope_vertices(p,p,q,q)
    events = finite._event_constraint_answers(plan,vertices)
    decisions = _minimum_probability_decisions(events,minimum_probabilities)
    # Retain only bounds, not countercouplings: the decision diagnostic is not
    # a repertoire or sampler. The original source observations remain reusable.
    events = tuple({k:v for k,v in event.items() if k!="extremal_witnesses"} for event in events)
    current()
    result = SelectedCountrySameCohortDecisions(comparison,(l,r),events,minimum_probabilities,decisions,
        tuple({"root_identity":reader.archive.root,
               "selected_unit_hashes":tuple(sorted(reader.verified_units)),
               "blobs_read":reader.archive.blobs_read} for reader in (left,right)))
    return result, left, right


@dataclass(frozen=True)
class SelectedCountryDecisionInquiry:
    """Research effort allocation only, not individual or institutional policy."""
    marginal_decisions: SelectedCountrySameCohortDecisions
    search: object
    observed_joint: object | None
    refined_events: tuple
    minimum_probability_decisions: tuple
    inquiry_state: str
    joint_offer: tuple | None
    joint_offer_state: str
    selected_sources: tuple
    verification_scope: str = "BOUNDED_SAMPLE_RESEARCH_DECISION_ONLY__NO_ACTOR_OR_WORLD_AUTHORITY"

    # Request-local live admission witness, deliberately not serializable.
    # Persisted receipt data alone does not confer CURRENT at a later use.
    _dependency_guard: Callable | None = field(default=None, repr=False, compare=False)

    def _advisory_material(self):
        from rawlsing_next.pre553_empirical_objects import canonicalize
        return canonicalize({
            "contract":"S04_SELECTED_DECISION_ADVICE@1",
            "scope":self.verification_scope,
            "determinant_ref":self.search.determinant_state_ref,
            "search_ref":self.search.result_ref,
            "checkpoint_ref":self.search.checkpoint.ref,
            "sealed_results":tuple(v.outcome.sealed_result_ref for v in self.search.checkpoint.visits),
            "cohort_ref":self.marginal_decisions.cohort_comparison.ref,
            "marginals":self.marginal_decisions.marginal_evidence,
            "marginal_events":self.marginal_decisions.events,
            "minimums":self.marginal_decisions.minimum_probabilities,
            "marginal_decisions":self.marginal_decisions.minimum_probability_decisions,
            "observed_projection_ref":None if self.observed_joint is None else self.observed_joint.ref,
            "refined_events":self.refined_events,
            "decisions":self.minimum_probability_decisions,
            "inquiry_state":self.inquiry_state,
            "joint_offer":self.joint_offer,"joint_offer_state":self.joint_offer_state,
            "selected_sources":tuple({"root_identity":r["root_identity"],
                "selected_unit_hashes":r["selected_unit_hashes"]} for r in self.selected_sources),
            "semantic_truth_effect":False,"actor_v3_effect":False,
            "currentness":"LIVE_SOURCEFREE_GUARD_REQUIRED_NOT_RESTART_AUTHORITY"})

    def advisory_dependency(self):
        """Exact research-advice evidence plus CURRENT, not an authority grant."""
        from rawlsing_next.pre553_empirical_objects import semantic_hash
        body=self._advisory_material()
        _require(self._dependency_guard is not None,"ADVISORY_DEPENDENCY_LIVE_GUARD_REQUIRED")
        self._dependency_guard(body)
        digest=semantic_hash(body)
        ref=ExactRef("S04_SELECTED_DECISION_ADVICE", "urn:rawlsing:s04:selected-decision-advice:"+digest,digest)
        return {"ref":ref.as_dict(),"material":body}


def read_country_s04_decision_inquiry_selected(left_source, right_source, *,
        left_query_ref, right_query_ref, left_event_cell, right_event_cell,
        questions, minimum_probabilities, discovery_authority, authority_registry,
        root_rule, child_rule, budget, joint_source=None, joint_query_ref=None):
    """Use existing I05 scheduling to spend inquiry only on unresolved demands.

    A supplied joint is only a candidate for a *research* decision. The caller
    independently admits its archive and exact query. No source or semantic
    issuance, joint synthesis, population inference, or actor/policy effect.
    """
    from fractions import Fraction
    from rawlsing_next.pre553_empirical_objects import semantic_hash
    from rawlsing_next.pre553_discovery_adaptive import (
        AdaptiveExplorationUnit, AdaptiveUnitOutcome, execute_adaptive_exploration,
    )
    from rawlsing_next import pre553_s04_partially_identified_repertoire as finite
    _require(type(budget) is int and budget >= 1, "POSITIVE_INQUIRY_BUDGET_REQUIRED")
    _require(type(left_source) is SelectedCountryQuestionSource
             and type(right_source) is SelectedCountryQuestionSource,
             "EXPLICIT_SELECTED_UNARY_SOURCES_REQUIRED")
    _require((joint_source is None and joint_query_ref is None) or
             (type(joint_source) is SelectedCountryQuestionSource
              and type(joint_query_ref) is ExactRef
              and (joint_source.host,joint_source.purpose)==(left_source.host,left_source.purpose)
              and joint_source.expected_root not in (left_source.expected_root,right_source.expected_root)),
             "EXPLICIT_DISTINCT_SAME_USE_JOINT_OFFER_REQUIRED")
    plan = finite._event_questions(questions)
    def seal(kind, body):
        digest=semantic_hash(body)
        return ExactRef(kind,"urn:rawlsing:s04:decision-inquiry:"+kind.lower()+":"+digest,digest)
    determinant=seal("S04_DECISION_INQUIRY_DETERMINANT", {
        "unary_roots":(left_source.expected_root,right_source.expected_root),
        "unary_query_refs":(left_query_ref,right_query_ref),
        "events":(left_event_cell,right_event_cell),"questions":plan,
        "minimums":minimum_probabilities,"use":(left_source.host,left_source.purpose),
        "joint_offer":None if joint_source is None else (joint_source.expected_root,joint_query_ref),
        "policy":"EXACT_SAME_SAMPLE_MINIMUM_SUFFICIENCY_ONLY"})
    root=AdaptiveExplorationUnit(seal("S04_DECISION_INQUIRY_UNIT",(determinant,"MARGINALS")),
        root_rule,0,0,(determinant,))
    readers=[]
    initial=None
    observed=None
    refined=()
    decisions=()
    state=None
    def current():
        for reader in readers:
            reader._live()
            reader.scope.current_only()
    def evaluate(unit, history):
        nonlocal initial, observed, refined, decisions, state
        current()
        if unit.unit_ref==root.unit_ref:
            initial,left,right=_same_cohort_decision_readers(left_source,right_source,
                left_query_ref=left_query_ref,right_query_ref=right_query_ref,
                left_event_cell=left_event_cell,right_event_cell=right_event_cell,
                questions=plan,minimum_probabilities=minimum_probabilities)
            readers.extend((left,right))
            decisions=initial.minimum_probability_decisions
            unresolved=tuple(i for i,(a,d) in enumerate(zip(initial.events,decisions))
                if d.startswith("MINIMUM_UNRESOLVED") or
                   a["conditioning_state"]=="ZERO_POSSIBLE__BOUND_WHERE_DEFINED")
            held=any(a["conditioning_state"]=="ALWAYS_ZERO__CONDITIONAL_UNDEFINED" for a in initial.events)
            state=("FURTHER_AUTHORIZED_JOINT_REQUIRED" if unresolved else
                   "UNDEFINED_CONDITION__REVISE_DEMAND" if held else "MARGINAL_EVIDENCE_SUFFICIENT")
            sealed=seal("S04_DECISION_INQUIRY_RESULT",{
                "determinant":determinant,"cohort":initial.cohort_comparison.ref,
                "marginals":initial.marginal_evidence,"events":initial.events,
                "decisions":decisions,"state":state})
            children=()
            if unresolved and joint_source is not None:
                child=AdaptiveExplorationUnit(seal("S04_DECISION_INQUIRY_UNIT",(determinant,"JOINT")),
                    child_rule,1,0,(determinant,sealed),root.unit_ref)
                children=(child,)
            return AdaptiveUnitOutcome(unit.unit_ref,sealed,
                seal("S04_DECISION_INQUIRY_BASIS",(sealed,state)),state,children)
        _require(initial is not None and len(readers)==2 and len(history)==1,
                 "SEALED_MARGINAL_INQUIRY_REQUIRED")
        left,right=readers
        joint=_SelectedCountryQuestionReader(joint_source)
        readers.append(joint)
        current()
        # Use the existing B10 router from *both* unary bases, sharing all
        # selected reads. This checks both target topologies and actual cohorts.
        targets=tuple(exact_ref(x["target_ref"]) for x in initial.marginal_evidence)
        demand=((targets,{}),)
        a=_project_retained_questions(left,(left,joint),left_query_ref,demand,1)[0]
        b=_project_retained_questions(right,(right,joint),right_query_ref,demand,1)[0]
        _require(a["answer"] is not None and b["answer"] is not None
                 and a["selected_query_ref"]==b["selected_query_ref"]==joint_query_ref
                 and a["selected_product_root"]==b["selected_product_root"]==joint_source.expected_root
                 and a["answer"].ref==b["answer"].ref,
                 "EXACT_JOINT_MUST_MATCH_BOTH_UNARY_BASES")
        observed=a["answer"]
        m=observed.material(); n=initial.marginal_evidence[0]["eligible_raw_n"]
        _require(m["state"]=="OBSERVED_FULL_CASE_SUPPORT"
                 and m["raw_source_eligible_n"]==m["raw_original_full_joint_resolved_n"]
                 ==m["raw_selected_full_case_n"]==n,"COMPLETE_RAW_JOINT_REQUIRED")
        counts={c:0 for c in finite._EVENT_CELLS}
        for row in m["complete_output_cells"]:
            x,y=row["output_states"]
            x=canonical_json(x)==canonical_json(left_event_cell)
            y=canonical_json(y)==canonical_json(right_event_cell)
            cell="A_AND_B" if x and y else "A_ONLY" if x else "B_ONLY" if y else "NEITHER"
            counts[cell]+=row["raw_count"]
        _require(sum(counts.values())==n and
                 counts["A_AND_B"]+counts["A_ONLY"]==initial.marginal_evidence[0]["event_raw_n"] and
                 counts["A_AND_B"]+counts["B_ONLY"]==initial.marginal_evidence[1]["event_raw_n"],
                 "OBSERVED_JOINT_CONTRADICTS_RETAINED_MARGINS")
        # Existing event ratio projection over the SINGLE actual observed
        # table, not a selected hypothetical coupling. Retain its source ref.
        actual={k:finite._fraction(Fraction(v,n)) for k,v in counts.items()}
        rows=finite._event_constraint_answers(plan,(actual,))
        refined=tuple({**{k:v for k,v in r.items() if k!="extremal_witnesses"},
                       "identification":"EXACT_OBSERVED_JOINT_SAMPLE" if r["interval"] is not None else r["identification"],
                       "observed_projection_ref":observed.ref.as_dict()} for r in rows)
        decisions=_minimum_probability_decisions(refined,minimum_probabilities)
        state=("UNDEFINED_CONDITION__REVISE_DEMAND" if any(
            r["conditioning_state"]=="ALWAYS_ZERO__CONDITIONAL_UNDEFINED" for r in refined)
            else "OBSERVED_JOINT_DECISIONS_RESOLVED")
        current()
        sealed=seal("S04_DECISION_INQUIRY_RESULT",{"determinant":determinant,
            "parent":history[0].outcome.sealed_result_ref,"projection":observed.ref,
            "events":refined,"decisions":decisions,"state":state})
        return AdaptiveUnitOutcome(unit.unit_ref,sealed,
            seal("S04_DECISION_INQUIRY_BASIS",(sealed,state)),state)
    search=execute_adaptive_exploration(discovery_authority=discovery_authority,
        authority_registry=authority_registry,determinant_state_ref=determinant,
        initial_units=(root,),evaluate_unit=evaluate,budget=budget)
    current()
    offer = None if joint_source is None else (joint_source.expected_root,joint_query_ref)
    offer_state = ("NO_EXPLICIT_JOINT_OFFER" if offer is None else
        "SELECTED_ACTUAL_OBSERVED_JOINT" if observed is not None else
        "OFFERED_SCHEDULED_UNKNOWN_UNVISITED" if search.unvisited_unit_refs else
        "OFFERED_NOT_SELECTED_FOR_THIS_DEMAND__EMPIRICAL_CONTENT_UNKNOWN")
    result=SelectedCountryDecisionInquiry(initial,search,observed,refined,decisions,state,offer,offer_state,
        tuple({"root_identity":r.archive.root,"selected_unit_hashes":tuple(sorted(r.verified_units)),
               "blobs_read":r.archive.blobs_read} for r in readers))
    expected=canonical_json(result._advisory_material())
    def dependency_guard(body):
        _require(canonical_json(body)==expected,"ADVISORY_DEPENDENCY_MATERIAL_CHANGED")
        current()
    return replace(result,_dependency_guard=dependency_guard)


def readmit_country_s04_decision_advice_selected(receipt, left_source, right_source, *,
        left_query_ref, right_query_ref, left_event_cell, right_event_cell,
        questions, minimum_probabilities, discovery_authority, authority_registry,
        root_rule, child_rule, budget, joint_source=None, joint_query_ref=None):
    """Re-admit exact retained advice, never restore a historical live guard.

    The caller supplies independently CURRENT-admitted source routes and the
    original research demand/authority; the persisted receipt is an expected
    result, not permission, a route selector, or an empirical observation.
    Replay the bounded inquiry from selected retained units (not original I03).
    Return the incumbent typed result only on exact body/ref correspondence.
    """
    from rawlsing_next.pre553_empirical_objects import semantic_hash
    _require(isinstance(receipt, Mapping) and set(receipt)=={"ref","material"},
             "ADVISORY_READMISSION_RECEIPT_SHAPE")
    body=receipt["material"]
    _require(isinstance(body, Mapping) and body.get("contract")=="S04_SELECTED_DECISION_ADVICE@1",
             "ADVISORY_READMISSION_RECEIPT_CONTRACT")
    digest=semantic_hash(body)
    expected_ref=ExactRef("S04_SELECTED_DECISION_ADVICE",
        "urn:rawlsing:s04:selected-decision-advice:"+digest,digest)
    _require(canonical_json(receipt["ref"])==canonical_json(expected_ref.as_dict()),
             "ADVISORY_READMISSION_RECEIPT_IDENTITY")
    # Freeze the expected material before invoking externally supplied live
    # resolvers, rather than retaining a caller-mutable receipt reference.
    expected=canonical_json(receipt)
    actual=read_country_s04_decision_inquiry_selected(left_source,right_source,
        left_query_ref=left_query_ref,right_query_ref=right_query_ref,
        left_event_cell=left_event_cell,right_event_cell=right_event_cell,
        questions=questions,minimum_probabilities=minimum_probabilities,
        discovery_authority=discovery_authority,authority_registry=authority_registry,
        root_rule=root_rule,child_rule=child_rule,budget=budget,
        joint_source=joint_source,joint_query_ref=joint_query_ref)
    _require(canonical_json(actual.advisory_dependency())==expected,
             "ADVISORY_READMISSION_REPLAY_MISMATCH")
    return actual


@dataclass(frozen=True)
class SelectedCountryI05RoleReads:
    """One complete discovery unit verified; not a full archive audit."""
    root_identity: str
    selected_unit_hash: str
    discovery_replay_ref: ExactRef
    reads: tuple
    blobs_read: int
    verification_scope: str = "SELECTED_I05_FRONTIER_AND_ROLES__NOT_FULL_ARCHIVE_AUDIT"


def read_country_i05_roles_selected(closure_path,*,expected_root,expected_release_ref,
                                    country_receipt,workload,resolver,host,purpose,
                                    discovery_authority_ref,requests,
                                    original_delivery_current=None,recipe_binding=None):
    """Cold receive selected roles of one issued I05 frontier without full open.

    Authenticate the complete pinned manifest and the complete selected I05
    unit (all candidates, facts, role queries and predicates, replay preimages,
    authority and S2-E transcript). Other units' CAS bodies are unvisited.
    Each invocation is independent: no retained permission or proof cache.
    """
    ref=exact_ref(discovery_authority_ref)
    ref=ExactRef(ref.kind,ref.object_id,ref.content_hash)
    _require(type(requests) in (tuple,list) and bool(requests),
             "EXPLICIT_NONEMPTY_I05_ROLE_BATCH_REQUIRED")
    plan=[]
    for item in requests:
        _require(type(item) in (tuple,list) and len(item)==2,
                 "EXACT_I05_ROLE_REQUEST_REQUIRED")
        candidate=exact_ref(item[0])
        role=item[1]
        _require(type(role) is str and bool(role.strip()),"EXACT_I05_ROLE_REQUIRED")
        plan.append((ExactRef(candidate.kind,candidate.object_id,candidate.content_hash),role))
    scope,record,archive,manifest,states=_selected_country_binding(
        closure_path,expected_root=expected_root,expected_release_ref=expected_release_ref,
        country_receipt=country_receipt,workload=workload,resolver=resolver,host=host,purpose=purpose,
        original_delivery_current=original_delivery_current,recipe_binding=recipe_binding)
    units={u.job_ref.key:u for u in manifest.units if u.job_kind=="DISCOVERY"}
    _require(ref.key in units,"DISCOVERY_NOT_IN_RETAINED_WORKLOAD")
    unit=units[ref.key]
    receipts,authorities=_selected_country_receipts(
        archive,states,{unit.unit_ref.key:unit},workload)
    scope.current_only()
    authority,discovery=archive.discovery(ref,authorities)
    _require(authority==workload.catalog.resolve_discovery_authority_exact(ref),
             "SELECTED_ARCHIVE_DISCOVERY_CATALOG_DRIFT")
    scope.current_only()
    _verify_selected_country_units(manifest,receipts,{unit.unit_hash:discovery},states,workload)
    reads=[]
    for candidate,role in plan:
        scope.current_only()
        reads.append(receive_s04_i05_role(discovery=discovery,
            candidate_receipt_ref=candidate,query_role=role))
        scope.current_only()
    _require(_record(workload,resolver,host,purpose,country_scope=scope)==record,
             "CURRENT_CHANGED_DURING_SELECTED_COLD_SERVING")
    return SelectedCountryI05RoleReads(archive.root,unit.unit_hash,
        discovery.replay_ref,tuple(reads),archive.blobs_read)


def open_country_product(closure_path, *, expected_root, expected_release_ref,
                         country_receipt,workload,resolver,host,purpose,allow_partial=False,
                         original_delivery_current=None,recipe_binding=None):
    """Cold S04/FF01/learned consumer, no country file or source needed.

    An incomplete historical checkpoint requires explicit opt-in; it may
    never impersonate completed workload coverage. Original-scope serving
    requires explicit current LOCAL_RESULT_SERVE owner resolver and exact
    recipe binding; TEST_ONLY calls keep their existing path.
    """
    release=exact_ref(expected_release_ref)
    if original_delivery_current is None and recipe_binding is None:
        scope=_CountryAdmissionScope(workload,resolver,host=host,purpose=purpose,allow_test_only=True)
        record=scope.record
        _require(record.scope=="TEST_ONLY_SOURCEFREE","S2F_ORIGINAL_RETENTION_AND_SERVING_AUTHORITY_HELD")
    else:
        _require(original_delivery_current is not None and recipe_binding is not None,
                 "ORIGINAL_SERVING_REQUIRES_CURRENT_RESULT_USE_AND_RECIPE_BINDING")
        scope=_original_selected_scope(workload,resolver,host=host,purpose=purpose,
            receipt=country_receipt,release=release,closure_path=closure_path,
            recipe_binding=recipe_binding,current=original_delivery_current)
        record=scope.record
        _require(record.scope=="ORIGINAL_SOURCE_GRANTED","ORIGINAL_SERVING_REQUIRES_ORIGINAL_SCOPE")
    return _open_native_product(closure_path,expected_root=expected_root,release=release,
        binding=_country_binding(record,workload,release,country_receipt),
        workload=workload,resolver=resolver,host=host,purpose=purpose,record=record,
        country_scope=scope,allow_partial=allow_partial)
