"""Evidence-guided interrogation of retained generated R5 products.

All measurement roles and affirmative events come from the caller. Search
changes the contrast, never the source definition. No original issuance.
"""
from dataclasses import dataclass
from itertools import combinations, product
from fractions import Fraction as F
from rawlsing_next.pre553_empirical_objects import canonical_json, semantic_hash, exact_ref
from rawlsing_next.pre553_s04_dhikr_comparative import DHIKRComparisonRequest
from mastra.families import Basis, Bound, Event, Held, identify, match
from mastra.predict import cells, forecast


@dataclass(frozen=True)
class Reading:
    meaning: str
    ancestry: tuple
    edition: str
    # Exact authorized positive states for a particular contrast, encoded
    # as canonical JSON. The complement need not mean opposition.
    positive: frozenset
    contrast: str
    negative: frozenset


@dataclass(frozen=True)
class Panel:
    axes: tuple
    receipt: object
    scores: dict
    components: tuple
    product_root: str


@dataclass(frozen=True)
class Question:
    axes: tuple
    grounds: tuple
    # The semantic dependencies of this comparison are separate from counts.
    meanings: tuple
    rival: str
    criterion: F


@dataclass(frozen=True)
class Finding:
    question: Question
    receipt: object
    rate: F
    branches: dict
    disposition: str
    next_pair: tuple | None
    diagnostics: object


class Study:
    """One respondent-coherent basis, elective independent query issuer."""
    def __init__(self, cold, basis_ref, refs, meanings, positions):
        self.cold, self.basis_ref = cold, basis_ref
        self.refs, self.meanings = dict(refs), dict(meanings)
        self.positions = tuple(positions)
        if len(set(refs.values())) != len(refs) or len(set(positions)) != len(positions):
            raise ValueError("duplicate axis")
        self.acquired = []
        self.panels = {}
        self.findings = []
        self.numerical = {}
        self.calls = 0

    def _roles(self, axes):
        if len(set(axes)) != len(axes) or not set(axes) <= self.refs.keys():
            raise ValueError("unbound roles")
        seen = set()
        for a in axes:
            m = self.meanings[a]
            if not (m.meaning and m.ancestry and m.edition) or seen.intersection(m.ancestry):
                raise ValueError("unqualified or circular role")
            seen.update(m.ancestry)

    def project(self, axes, given=None):
        return self.cold.project_retained_questions(
            self.basis_ref, [(tuple(self.refs[a] for a in axes),
                              {self.refs[a]: v for a,v in (given or {}).items()})],
            additional_products=tuple(self.acquired))[0]

    def _read(self, axes):
        axes = tuple(axes)
        return self._accept_projection(axes,self.project(axes))

    def _read_many(self, scopes):
        """One incumbent retained routing batch; retain every panel's owner pin.

        No new evidence cache. The router's complete admission brackets and
        independent per-item guards remain operative. A winning smaller
        follow-up cannot replace an earlier panel's exact observation.
        """
        scopes = tuple(map(tuple,scopes))
        if not scopes:
            return ()
        requests = [(tuple(self.refs[a] for a in axes),{}) for axes in scopes]
        reads = self.cold.project_retained_questions(self.basis_ref,requests,
                    additional_products=tuple(self.acquired))
        if len(reads)!=len(scopes):
            raise Held("incomplete retained projection batch")
        return tuple(self._accept_projection(axes,r) for axes,r in zip(scopes,reads))

    def _accept_projection(self,axes,r):
        current = self._checked(axes,r)
        panel = self.panels.get(axes)
        if panel is None or (current["answer"].ref==panel.receipt.ref
                             and current["selected_product_root"]==panel.product_root):
            return current
        # A smaller follow-up can win the router's cost ordering. Replay
        # the earlier owner through the same cohort and component guards.
        products = tuple(p for p in self.acquired if p._question_root()==panel.product_root)
        pinned = self.cold.project_retained_questions(self.basis_ref,
            [(tuple(self.refs[a] for a in axes),{})],additional_products=products)[0]
        original = self._checked(axes,pinned)
        if (original["selected_product_root"]!=panel.product_root
                or original["answer"].ref!=panel.receipt.ref
                or dict(cells(current["answer"]))!=dict(cells(original["answer"]))):
            raise Held("observation changed")
        return original

    def _checked(self,axes,r):
        if r["answer"] is None:
            raise Held(r["route"])
        m = r["answer"].material()
        if (m["state"] != "OBSERVED_FULL_CASE_SUPPORT" or
                m["raw_source_eligible_n"] != m["raw_selected_full_case_n"]):
            raise Held("incomplete observation for common-frame contrast")
        # A18 compares each query to the basis. Two later queries may
        # share a target absent from that basis. Pin its full I03 definition
        # across the study, including domain replay and authority identities.
        owner = next(p for p in (self.cold,*self.acquired)
                     if p._question_root() == r["selected_product_root"])
        query = owner._question_query(r["selected_query_ref"])
        defs = {exact_ref(c["target_ref"]):canonical_json(c)
                for c in query.target_arity_and_topology["components"]}
        selected = {a:defs[self.refs[a]] for a in axes}
        for panel in self.panels.values():
            for name, definition in panel.components:
                if name in selected and selected[name] != definition:
                    raise Held(f"shared component definition changed: {name}")
        return dict(r, components=tuple(selected.items()))

    def learn(self, axes, *, budget=32):
        axes = tuple(axes)
        self._roles(axes)
        read = self._read(axes)
        a = read["answer"]
        scores = {}
        for i, name in enumerate(axes):
            if name in self.positions:
                continue
            key = (a.ref,i,budget)
            if key not in self.numerical:
                self.numerical[key] = forecast(a,i,tuple(j for j in range(len(axes)) if j!=i),
                                               budget=budget)
            scores[name] = self.numerical[key]
        self.panels[axes] = Panel(axes,a,scores,read["components"],read["selected_product_root"])
        return self.panels[axes]

    def _comparison(self, a, b):
        r, s = self.meanings[a], self.meanings[b]
        if not r.contrast or r.contrast != s.contrast or not r.positive or not s.positive:
            raise ValueError("no common comparison semantics")

    def _partition(self, name, states):
        role = self.meanings[name]
        if (not role.positive or not role.negative or role.positive & role.negative
                or role.positive | role.negative != frozenset(states)):
            raise Held(f"unclassified or ambiguous response role: {name}")

    def _question(self, pair, grounds, threshold):
        axes = self.positions + pair
        self._roles(axes)
        self._comparison(*pair)
        if type(threshold) is not F or not 0 < threshold <= 1:
            raise ValueError("explicit exact threshold")
        return Question(axes,tuple(grounds),tuple(self.meanings[a] for a in axes),
                        "shared orientation versus domain-specific response",threshold)

    def propose(self, *, threshold=F(1,2)):
        """Rank bridges between local repertoires by shared predictive contexts.

        Coverage here is the cross-panel pair grammar, not all survey items.
        Retain even pairs with no unary signal or low predictive utility.
        """
        proposals = {}
        for l,r in combinations(self.panels.values(),2):
            if not set(self.positions) <= set(l.axes) & set(r.axes):
                continue
            for a,b in product(l.scores,r.scores):
                if a in r.axes or b in l.axes:
                    continue
                ma,mb = self.meanings[a],self.meanings[b]
                if not ma.contrast or ma.contrast != mb.contrast:
                    continue
                x,y = l.scores[a],r.scores[b]
                shared = ({l.axes[i] for i in x.best.predictors} &
                          {r.axes[i] for i in y.best.predictors} & set(self.positions))
                priority = (len(shared),min(x.gain,y.gain))
                q = self._question((a,b),(l.receipt.ref,r.receipt.ref),threshold)
                if q.axes not in proposals or priority > proposals[q.axes][0]:
                    proposals[q.axes] = priority,q
        return tuple(v[1] for v in sorted(proposals.values(),key=lambda p:p[0],reverse=True))

    def _live(self, q):
        self._roles(q.axes)
        if q.meanings != tuple(self.meanings[a] for a in q.axes):
            raise Held("meaning changed, regenerate interpretation")
        if not set(q.grounds) <= {p.receipt.ref for p in self.panels.values()}:
            raise Held("missing question grounds")
        grounds = tuple(p for p in self.panels.values() if p.receipt.ref in q.grounds)
        reads = self._read_many(p.axes for p in grounds)
        for panel,read in zip(grounds,reads):
            if read["answer"].ref != panel.receipt.ref:
                raise Held("changed grounds")

    def evidence(self):
        """Revalidate every retained joint before reasoning over their margins."""
        obs = self.cold.read_s04(self.basis_ref).observation_scope.material()
        basis = Basis(semantic_hash(obs["source_universe_ref"]),semantic_hash(obs["source_release_ref"]),
                      semantic_hash(obs["source_measure_basis_ref"]),semantic_hash(obs["source_response_semantics_ref"]),
                      (obs["verified_eligible_member_set_sha256"],obs["i03_known_true_condition_n"]))
        domains, constraints = {}, []
        panels = tuple(self.panels.values())
        reads = self._read_many(p.axes for p in panels)
        for panel,read in zip(panels,reads):
            answer = read["answer"]
            if answer.ref != panel.receipt.ref:
                raise Held("observation changed")
            raw = cells(answer)
            for i, name in enumerate(panel.axes):
                states = frozenset(c[i] for c,n in raw)
                if domains.setdefault(name,states) != states:
                    raise Held("state domain mismatch")
            for c,n in raw:
                mass = F(n,basis.frame[1])
                constraints.append(Bound(basis,answer.content_hash,
                                         Event(panel.axes,frozenset([c])),mass,mass))
        return basis,{a:tuple(sorted(v)) for a,v in domains.items()},tuple(constraints)

    def bounds(self, q, *, given=None):
        """Ask whether the contrasts already follow from retained observations."""
        self._live(q)
        a,b = q.axes[-2:]
        self._comparison(a,b)
        basis,domains,constraints = self.evidence()
        pos = self.meanings[a].positive, self.meanings[b].positive
        for name in (a,b):
            self._partition(name, domains[name])
        agree = frozenset((x,y) for x,y in product(domains[a],domains[b])
                          if (x in pos[0]) == (y in pos[1]))
        result = identify({k:sorted(v) for k,v in domains.items()},basis,constraints,
                          Event((a,b),agree),match(**{k:canonical_json(v) for k,v in (given or {}).items()}))
        self._live(q)
        return result

    def investigate(self, q, *, issuer=None, require_observed=False):
        """Guard local acquisition and all post-adoption scientific checks."""
        from mastra.custody import local_transaction
        with local_transaction(self):
            return self._investigate(q, issuer=issuer, require_observed=require_observed)

    def _investigate(self, q, *, issuer=None, require_observed=False):
        """A missing projection can nominate a new independently issued job.

        No passing a query ref or a prediction as evidence. Even the new
        product has to project through the original actual-cohort reader.
        """
        self._live(q)
        r = self.project(q.axes)
        if r["answer"] is None:
            if not r["route"].startswith("NO_SINGLE_RETAINED_JOINT"):
                raise Held(r["route"])
            bound = self.bounds(q)
            if not require_observed and bound.decide(q.criterion) != "DISCRIMINATING_EVIDENCE_NEEDED":
                return bound
            if issuer is None:
                return bound
            from mastra.custody import guarded_issuer
            fresh = guarded_issuer(self,q.axes,issuer,held=Held)
            self.acquired.append(fresh)
            r = self._read(q.axes)
        panel = self.learn(q.axes)
        # The general router may have selected an identical observation
        # from a different delivery. Diagnostics belong to the learned
        # panel's exact retained product, not the earlier cheap route.
        r = self._accept_projection(q.axes,r)
        a,b = q.axes[-2:]
        pos = self.meanings[a].positive, self.meanings[b].positive
        raw = cells(panel.receipt)
        for i,name in zip((-2,-1),(a,b)):
            self._partition(name, {c[i] for c,n in raw})
        counts = {}
        for c,n in raw:
            if not n:
                continue
            bucket = counts.setdefault(c[:-2],[0,0])
            bucket[int((c[-2] in pos[0]) == (c[-1] in pos[1]))] += n
        rates = {k:(F(v[1],sum(v)),sum(v)) for k,v in counts.items()}
        rate = F(sum(v[1] for v in counts.values()),sum(map(sum,counts.values())))
        decisions = {p >= q.criterion for p,n in rates.values()}
        disposition = ("FRACTURE" if len(decisions)>1 else
                       "RETAIN" if rate >= q.criterion else "NEGATE")
        # Falsify a common orientation on disjoint manifestations. If the
        # first one fails, keep the anchor and challenge domain specificity.
        pending = [x for x in self.propose(threshold=q.criterion)
                   if x.axes not in self.panels and x.axes != q.axes]
        def relevance(other):
            left,right = other.axes[-2:]
            return (left!=a and right!=b) if disposition=="RETAIN" else (left==a and right!=b)
        follow = max(pending,key=relevance).axes[-2:] if pending else None
        # Owner's exploratory rank, recursive exceptions and bootstrap
        # instability remain distinct from the predictive scoring rule.
        ref = r["selected_query_ref"]
        owner = next(p for p in [self.cold,*self.acquired]
                     if p._question_root()==r["selected_product_root"])
        axes = [o["index"] for o in panel.receipt.material()["output_axes"]]
        diagnostics = owner.joint_workspace(ref).compare_dhikr(DHIKRComparisonRequest(
            target_axis=axes[-1], predictor_axes=tuple(axes[:-1]),
            max_depth=2,bootstrap_replicates=16,include_group_evidence=True))
        self._live(q)
        finding = Finding(q,panel.receipt,rate,rates,disposition,follow,diagnostics)
        self.findings.append(finding)
        return finding

    def explore(self, *, issuer, budget, threshold=F(1,2), observed_fractures=False):
        """Acquire discriminants, challenge them and expose the unvisited set.

        Budget is a number of scientific contrasts, independent of I05's
        later within-joint refinement budget. An issuer can always refuse.
        """
        if type(budget) is not int or budget < 0:
            raise ValueError("finite query budget required")
        pending = list(self.propose(threshold=threshold))
        trail = []
        while pending and len(trail) < budget:
            question = pending.pop(0)
            outcome = self.investigate(question, issuer=issuer)
            trail.append((question,outcome))
            if (observed_fractures and not isinstance(outcome,Finding)
                    and outcome.lower is not None and 0 < outcome.lower <= outcome.upper < 1
                    and len(trail)<budget):
                # A robust aggregate can hide multiple opposing position cells.
                outcome = self.investigate(question,issuer=issuer,require_observed=True)
                trail.append((question,outcome))
            if isinstance(outcome,Finding):
                pending.sort(key=lambda q:q.axes[-2:] != outcome.next_pair)
        return tuple(trail),tuple(pending)


    def discover_relations(self, panel, **options):
        """Observed directional, higher-order and minority rival discovery."""
        from B52_RELATION_DISCOVERY import discover_study
        return discover_study(self, panel, **options)

    def nominate_contexts(self, **options):
        """Originate missing contextual joints from the retained margins."""
        from B53_MARGIN_INQUIRY import nominate
        return nominate(self, **options)

    def adjudicate_context(self, nomination, **options):
        """Use all retained evidence before nominating further measurement."""
        from B53_MARGIN_INQUIRY import adjudicate
        return adjudicate(self, nomination, **options)

    def assess_context_prediction(self, panel, target, predictors, blocks, **options):
        """Nested held-context prediction, not external population validation."""
        from B54_BLOCK_PREDICTION import assess_study
        return assess_study(self, panel, target, predictors, blocks, **options)

    def discover_concept_fractures(self, panel, concept, targets, contexts, domains, groups, **options):
        """Observed descriptive refinement of supplied coarsening, not semantic authority."""
        from B55_CONCEPT_FRACTURES import fracture_study
        return fracture_study(self, panel, concept, targets, contexts, domains, groups, **options)


    def assess_concept_refinement(self, panel, concept, targets, contexts, blocks, domains, groups, **options):
        """Held-block evaluation of a descriptive concept split."""
        from B56_CONCEPT_VALIDATION import crossfit_study
        return crossfit_study(self, panel, concept, targets, contexts, blocks, domains, groups, **options)

    def assess_complete_direction(self, panel, pair, context, **options):
        """Complete retained cases only: never invent missing-response patterns."""
        from B57_PARTIAL_RESPONSE import complete_study
        return complete_study(self, panel, pair, context, **options)

    def assess_joint_prediction(self, panel, targets, predictors, blocks, domains, **options):
        from B60_JOINT_PREDICTION import assess_study
        return assess_study(self, panel, targets, predictors, blocks, domains, **options)

    def assess_partition_rivals(self, panel, targets, predictors, blocks, domains, **options):
        from B61_PARTITION_RIVALS import compare_study
        return compare_study(self, panel, targets, predictors, blocks, domains, **options)

    def assess_contextual_partitions(self, panel, targets, contexts, predictors, blocks, domains, **options):
        from B62_CONTEXTUAL_PARTITIONS import compare_study
        return compare_study(self, panel, targets, contexts, predictors, blocks, domains, **options)

    def assess_overlapping_rivals(self, panel, targets, predictors, blocks, domains, **options):
        from B63_OVERLAPPING_RIVALS import compare_study
        return compare_study(self, panel, targets, predictors, blocks, domains, **options)

    def discover_scientific_scopes(self, panel, targets, features, blocks, domains, **options):
        from B64_SCOPE_DISCOVERY import discover_study
        return discover_study(self, panel, targets, features, blocks, domains, **options)

    def _scientific_panel(self, panel):
        """Read the incumbent exact panel; do not create an alternate evidence owner."""
        panel = tuple(panel)
        self._roles(panel)
        p = self.panels.get(panel)
        if p is None:
            raise Held("learned scientific panel required")
        read = self._read(panel)
        answer = read["answer"]
        pin = (answer.ref, read["selected_product_root"], read["components"],
               tuple(self.meanings[a] for a in panel), self.basis_ref)
        if pin[:3] != (p.receipt.ref, p.product_root, p.components):
            raise Held("changed retained scientific panel")
        rows = tuple(cells(answer))
        if sum(n for _, n in rows) != answer.material()["raw_selected_full_case_n"]:
            raise Held("scientific panel count mismatch")
        return pin, rows

    def discover_minority_hypotheses(self, panel, targets, features, blocks, domains, **options):
        from B65_MINORITY_HYPOTHESES import search
        panel = tuple(panel)
        pin, rows = self._scientific_panel(panel)
        assessment = search(rows, panel, targets, features, blocks, domains, **options)
        if self._scientific_panel(panel) != (pin, rows):
            raise Held("changed minority hypothesis evidence")
        return dict(source_pin=pin, assessment=assessment)

    def compare_frozen_minority(self, panel, frame, targets, features, blocks, domains, *,
                                target_study, target_panel, target_frame, mapping,
                                conclusions=None, feasibility_limits=None, **options):
        """One receipt-bound comparison through the finite batch owner."""
        return self.compare_frozen_minority_many(
            panel, frame, targets, features, blocks, domains,
            comparisons=((target_study, target_panel, target_frame, mapping,
                          conclusions, feasibility_limits),), **options)[0]

    def compare_frozen_minority_many(self, panel, frame, targets, features, blocks, domains, *,
                                     comparisons, target_budget=32, **options):
        """One numerical training freeze, separately revalidated retained targets.

        Requests are exact 4-tuples (study, panel, frame, mapping), or 6-tuples
        adding target-specific conclusions and feasibility limits. No pooling,
        authority cache, semantic-equivalence or independent-sampling grant.
        Joint feasibility uses only complete observed eligible target cases.
        """
        from copy import deepcopy
        from B66_FROZEN_TRANSFER import freeze, evaluate
        if (type(target_budget) is not int or target_budget < 1
                or type(comparisons) is not tuple or not comparisons
                or len(comparisons) > target_budget):
            raise ValueError("explicit nonempty finite frozen target batch required")
        requests = []
        for item in comparisons:
            if type(item) is not tuple or len(item) not in (4, 6):
                raise ValueError("exact frozen comparison request required")
            target_study, target_panel, target_frame, mapping = item[:4]
            conclusions, limits = item[4:] if len(item) == 6 else (None, None)
            if (type(target_study) is not Study or target_study is self
                    or target_study.basis_ref == self.basis_ref):
                raise Held("distinct retained basis required for frozen comparison")
            if conclusions is None and limits is not None:
                raise ValueError("feasibility limits require conclusion claims")
            requests.append((target_study, tuple(target_panel), target_frame, mapping,
                             None if conclusions is None else tuple(conclusions), limits))
        panel = tuple(panel)
        source_pin, source_rows = self._scientific_panel(panel)
        if frame != source_pin[0].content_hash:
            raise Held("source frame does not identify retained answer")
        frozen, training = freeze(frame, source_rows, panel, targets, features, blocks, domains, **options)
        reads, results = [], []
        for target_study, target_panel, target_frame, mapping, conclusions, limits in requests:
            target_pin, target_rows = target_study._scientific_panel(target_panel)
            if target_frame != target_pin[0].content_hash:
                raise Held("target frame does not identify retained answer")
            assessment = evaluate(frozen, target_frame, target_rows, target_panel, mapping)
            feasibility = None
            if conclusions is not None:
                from B69_CONCLUSION_FEASIBILITY import prepare, query
                problem, _ = prepare(frozen, target_frame, target_rows, target_panel, mapping,
                                     eligible_n=sum(n for _, n in target_rows))
                feasibility = query(problem, conclusions, **(limits or {}))
            reads.append((target_study, target_panel, target_pin, target_rows))
            results.append(dict(source_pin=source_pin, target_pin=target_pin, frozen=frozen,
                                training=deepcopy(training), assessment=assessment, feasibility=feasibility,
                                grade="RETAINED_BASES_NOT_INDEPENDENT_SAMPLING_OR_SEMANTIC_AUTHORITY"))
        if (self._scientific_panel(panel) != (source_pin, source_rows)
                or any(s._scientific_panel(p) != (pin, rows) for s,p,pin,rows in reads)):
            raise Held("changed frozen comparison evidence")
        return tuple(results)

    def receive_frozen_rivals(self, panel, frame, targets, features, blocks, domains, *,
                              comparisons, discovery_options, rival_options=None,
                              target_budget=32, signature_cap=65536):
        """Direct complete-count rival receipt through the incumbent retained batch.

        Use the B76 unique allocation rather than a second solver search.
        The separate modeled policy/certificate entrypoint remains available;
        this route makes no partial-response or independent sampling claim.
        """
        from B76_RETAINED_RIVAL_RECEPTION import investigate_retained
        return investigate_retained(self, panel, frame, targets, features, blocks, domains,
                                    comparisons=comparisons, discovery_options=discovery_options,
                                    rival_options=rival_options, target_budget=target_budget,
                                    signature_cap=signature_cap)

    def plan_frozen_scientific_inquiry(self, panel, frame, targets, features, blocks, domains, *,
                                      target_study, target_panel, target_frame, mapping,
                                      discovery_options, inquiry_options, rival_options=None,
                                      certificate_limits=None):
        """Training-only discovery, exact retained target inquiry and proof replay.

        This uses the B70–75 numerical owners. Retained panels here are fully
        observed; partial-response acquisition still requires an independently
        qualified ingress. A certificate establishes the modeled decision, not
        original source or measurement authority, or scientific causal truth.
        """
        from B66_FROZEN_TRANSFER import freeze
        from B74_DISCOVERY_TO_INQUIRY import rivals
        from B73_ADAPTIVE_JOINT_POLICY import policy
        from B75_POLICY_CERTIFICATES import certify, verify
        if (type(target_study) is not Study or target_study is self
                or target_study.basis_ref == self.basis_ref):
            raise Held("distinct retained basis required for frozen comparison")
        panel, target_panel = tuple(panel), tuple(target_panel)
        source_pin, source_rows = self._scientific_panel(panel)
        if frame != source_pin[0].content_hash:
            raise Held("source frame does not identify retained answer")
        frozen, discovery = freeze(frame, source_rows, panel, targets, features,
                                   blocks, domains, **discovery_options)
        nominations = rivals(frozen, **(rival_options or {}))
        target_pin, target_rows = target_study._scientific_panel(target_panel)
        if target_frame != target_pin[0].content_hash:
            raise Held("target frame does not identify retained answer")
        plan = certificate = None
        if nominations["status"] == "GENERATED":
            options = dict(inquiry_options)
            # The caller cannot replace the observed eligible denominator.
            if "eligible_n" in options:
                raise ValueError("eligible count belongs to retained owner")
            options["eligible_n"] = sum(n for _, n in target_rows)
            args = (frozen, target_frame, target_rows, target_panel, mapping,
                    nominations["rivals"])
            plan = policy(*args, **options)
            if plan["root"]["guaranteed"]:
                proof_options = {k: options[k] for k in
                                 ("eligible_n", "field_costs", "sizes", "max_order")}
                proof_options.update(depth=plan["depth"], goal=plan["goal"],
                                     cost_cap=options.get("cost_cap"))
                if certificate_limits is not None:
                    proof_options["limits"] = certificate_limits
                certificate = certify(plan, *args, **proof_options)
                if (certificate["status"] == "CERTIFIED"
                        and not verify(certificate, *args, **proof_options)):
                    raise Held("frozen scientific policy proof did not replay")
        if (self._scientific_panel(panel) != (source_pin, source_rows)
                or target_study._scientific_panel(target_panel) != (target_pin, target_rows)):
            raise Held("changed frozen comparison evidence")
        return dict(source_pin=source_pin, target_pin=target_pin, frozen=frozen,
                    discovery=discovery, rivals=nominations, inquiry=plan,
                    certificate=certificate,
                    grade="RETAINED_COMPLETE_CASE_MODELED_INQUIRY_NOT_ISSUANCE")

    def receive_refinement_cycle(self, panel, source_pin, frame_names, requests,
                                 features, extras, block, exposure, outcome,
                                 domains, exposed, positive, **options):
        """Six retained frames; training, revision and validation stay distinct."""
        from B94_RETAINED_REFINEMENT_CYCLE import receive
        return receive(self, panel, source_pin, frame_names, requests, features,
                       extras, block, exposure, outcome, domains, exposed,
                       positive, **options)

    def receive_quantitative_calibration(self, panel, source_pin, target,
                                         validation_source, validation_panel,
                                         validation_pin, validation_target,
                                         grammar, block, block_domain, grid, *,
                                         receipt=None, **options):
        """Reconstruct calibration and replay validation on four retained bases."""
        from B104_CALIBRATION_PROVENANCE import receive
        return receive(self, panel, source_pin, target, validation_source,
                       validation_panel, validation_pin, validation_target,
                       grammar, block, block_domain, grid, receipt=receipt,
                       **options)

    def receive_retained_hybrid(self, panel, source_pin, request, frozen, *,
                                receipt=None, prepare_options=None,
                                proof_options=None, allocation_options=None,
                                wire_options=None):
        """Complete-case retained receipt; no new issuance or eligibility claim."""
        from B120_RETAINED_HYBRID_RECEPTION import receive
        return receive(self, panel, source_pin, request, frozen, receipt=receipt,
                       prepare_options=prepare_options, proof_options=proof_options,
                       allocation_options=allocation_options, wire_options=wire_options)

    def retrospective_quantitative_inquiry(self, panel, source_pin, request,
                                           frozen, *, withholding, **options):
        """Explicit withholding simulation, not empirical missingness or issuance."""
        from B121_RETROSPECTIVE_INQUIRY import receive
        return receive(self, panel, source_pin, request, frozen,
                       withholding=withholding, **options)

    def pursue_semantic_science(self, proposer, *, rounds, **options):
        """Originate, test and revise nominal semantic rivals in this Study."""
        from B126_SEMANTIC_CONTINUATION import pursue
        return pursue(self, proposer, rounds=rounds, **options)

    def compare_semantic_rivals(self, panel, history, requests, **options):
        """Reopen semantic rivals across explicit retained correspondences."""
        from B129_SEMANTIC_TRANSPORT import compare
        return compare(self, panel, history, requests, **options)

    def pursue_context(self, *, budget, max_order, rounds, focus=None,
                       authorized_offers=(), issuer=None, jobs=0,
                       offer_budget=32, cell_budget=65536, timeout_ms=10000,
                       _replay_products=None):
        """Continue missing-joint inquiry in this same retained Study.

        Each round originates questions from current panel memberships and
        adjudicates them against all retained evidence. A proof's selected
        scope is a nomination, not a grant. Only an explicitly offered exact
        scope can be read or passed to the independently supplied issuer.
        No issuer is created here; rounds and new issuances are separate
        finite budgets. The last round never acquires unassessed evidence.
        """
        from mastra.rivals import _receive
        if (type(rounds) is not int or rounds < 1
                or type(jobs) is not int or jobs < 0
                or (jobs and issuer is None and _replay_products is None)
                or type(budget) is not int or budget < 0
                or type(offer_budget) is not int or offer_budget < 1
                or type(timeout_ms) is not int or timeout_ms < 1):
            raise ValueError("finite inquiry and issuance budgets required")
        if _replay_products is not None and (issuer is not None or type(_replay_products) is not tuple):
            raise Held('context replay permits only independently reopened retained products')
        replay = list(_replay_products or ())
        offers = tuple(map(tuple, authorized_offers))
        if len(set(offers)) != len(offers) or not all(offers):
            raise ValueError("explicit distinct nonempty offers required")
        for offer in offers:
            self._roles(offer)
        focus = None if focus is None else tuple(focus)
        if focus is not None:
            if len(focus) < 3:
                raise ValueError("pair and contextual role required")
            self._roles(focus)
        meanings = dict(self.meanings)
        def pins():
            return {k:(p.receipt.ref,p.product_root,p.components)
                    for k,p in self.panels.items()}
        trail = []
        for turn in range(rounds):
            if self.meanings != meanings:
                raise Held("interpretation changed during contextual inquiry")
            before = pins()
            evidence = self.evidence()
            nominations, coverage = self.nominate_contexts(
                budget=budget,max_order=max_order,cell_budget=cell_budget)
            proofs, held, selected = [], [], []
            observed = next((p for p in self.panels.values()
                             if focus is not None and set(focus)<=set(p.axes)),None)
            if observed is None:
                for q in nominations:
                    if focus is not None and q["focus"] != focus:
                        continue
                    if q["state"] == "HELD_SCOPE":
                        held.append((q["focus"],q["reason"]))
                        continue
                    try:
                        result = self.adjudicate_context(
                            q,offer_budget=offer_budget,cell_budget=cell_budget,
                            timeout_ms=timeout_ms)
                    except Held as exc:
                        held.append((q["focus"],str(exc)))
                        continue
                    proofs.append((q["focus"],result))
                    for proof in result["proof"]:
                        if proof.selected:
                            selected.append(tuple(proof.selected))
            if (self.evidence()!=evidence or pins()!=before
                    or self.meanings!=meanings):
                raise Held("changed grounds before contextual acquisition")
            requests = tuple(dict.fromkeys(selected))
            request = next((q for q in offers if q in requests),None)
            state = ("OBSERVED_FOCUS" if observed is not None else
                     "NO_AUTHORIZED_DISCRIMINANT" if requests and request is None else
                     "NO_DISCRIMINANT_IN_BOUNDED_SCAN" if request is None else
                     "ROUND_LIMIT" if turn+1==rounds else "REQUESTED")
            row = dict(grounds=tuple(before.items()),nominations=nominations,
                       coverage=coverage,proofs=tuple(proofs),held=tuple(held),
                       requests=requests,request=request,state=state,
                       observed=None if observed is None else
                           (observed.axes,observed.receipt.ref,observed.product_root),
                       new_issuances=0)
            trail.append(row)
            if state != "REQUESTED":
                break
            if request in before:
                raise Held("contextual request did not refine existing evidence")
            if _replay_products is None:
                received,fresh = _receive(self,request,issuer if jobs else None)
            else:
                received,fresh = _receive(self,request,None)
                if not received and jobs and replay:
                    # A previously issued retained product becomes visible at
                    # the original acquisition boundary, never before it.
                    product = replay.pop(0)
                    self.acquired.append(product)
                    try:
                        received,_ = _receive(self,request,None)
                        if not received:
                            raise Held('reopened context product did not answer exact request')
                    except BaseException:
                        self.acquired.pop()
                        raise
                    fresh = 1  # historical attachment, no live call increment
            if not received:
                row["state"] = "NO_ISSUER_OR_BUDGET"
                break
            jobs -= fresh
            row["new_issuances"] = fresh
            self.evidence()
            after = pins()
            if (request not in after or self.meanings != meanings
                    or any(after.get(k)!=v for k,v in before.items())):
                raise Held("contextual acquisition changed prior pinned grounds")
            row["state"] = "RECEIVED"
        if replay:
            raise Held('unconsumed historical context products')
        return tuple(trail)

    def execute_reciprocal_inquiry_cycle(
        self,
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
        from B126_SEMANTIC_CONTINUATION import execute_evidence_led_concept_revision
        from B125_SEMANTIC_ORIGINATION import read_cut

        cut_info = read_cut(self)
        rev = execute_evidence_led_concept_revision(
            origin_concept=origin_concept,
            updated_fabric=updated_fabric,
            entity_kind=entity_kind,
            minority_signal=minority_signal,
            proposer_text_claim=proposer_text_claim,
            allow_text_self_certification=allow_text_self_certification,
            dependent_claim_ids=dependent_claim_ids,
            untested_frontier_ids=untested_frontier_ids,
            confirmed_null_ids=confirmed_null_ids,
            denied_probe_ids=denied_probe_ids,
            requested_action=requested_action,
        )
        return {**rev, "study_cut": cut_info["cut"]}


def completion(scope, *, positive, negative, unresolved, warrant):
    """Finite eligible completion of an explicitly defined unary event.

    The caller must partition the exact asked domain, including typed
    nonanswers. Do not infer admissible completion from a missing code.
    """
    from rawlsing_next.pre553_s04_observed_research import S04ObservationScope
    if type(scope) is not S04ObservationScope or not warrant:
        raise Held("explicit observation and event warrant required")
    material = scope.material()
    summary = material["source_asked_eligible_raw_summary"]
    if not summary or summary["asked_eligible_n"] is None:
        raise Held("no complete eligible observation")
    domain = {canonical_json(c["exact_target_cell"]): c["raw_n"]
              for c in summary["source_typed_response_counts"]}
    a,b,u = (set(map(canonical_json,x)) for x in (positive,negative,unresolved))
    if not a or not b or a&b or a&u or b&u or a|b|u != domain.keys():
        raise Held("explicit disjoint event, complement and unknown states required")
    total = summary["asked_eligible_n"]
    yes = sum(domain[v] for v in a)
    unknown = sum(domain[v] for v in u)
    return dict(observation=scope.ref,warrant=warrant,
                event=(tuple(sorted(a)),tuple(sorted(b)),tuple(sorted(u))),
                eligible=total,positive=yes,unresolved=unknown,
                among_resolved=F(yes,total-unknown) if total>unknown else None,
                completion=(F(yes,total),F(yes+unknown,total)),population=None)



# ===========================================================================
# Order 8 / T68: Programmatic 238-Module (130 B + 101 C + 7 U) CEI Disposition
# ===========================================================================

import ast as _astT68
from pathlib import Path as _PathT68
import sys as _sysT68

CEI_DISPOSITION_CLASSES = frozenset({
    "SELECTED_ACTIVE_CAPABILITY",
    "COMPATIBLE_EQUIVALENT_COVERED",
    "HISTORICAL_REGRESSION_CONTROL",
    "INAPPLICABLE_CLOSED_BOUNDARY",
    "HELD_UNRESOLVED_NEED",
})

_ACTIVE_SELECTED_CEI_MODULES = {
    "UNIVERSAL_EVIDENCE_INTERFACE.py": "U01_EVIDENCE_FABRIC_ACTIVE_READER",
    "UNIVERSAL_INQUIRY_ENGINE.py": "U02_BOUNDED_INQUIRY_ACTIVE_READER",
    "UNIVERSAL_CONCEPT_FORMATION.py": "U03_FORMAL_CONCEPT_LIFECYCLE_ACTIVE_READER",
    "UNIVERSAL_STRUCTURAL_EXPLANATION.py": "U04_STRUCTURAL_EXPLANATION_ACTIVE_READER",
    "UNIVERSAL_ALIGNMENT.py": "U05_TEMPORAL_REGIME_ALIGNMENT_ACTIVE_READER",
    "UNIVERSAL_TRAJECTORY_STRUCTURE.py": "U06_POINT_VELOCITY_TRAJECTORY_ACTIVE_READER",
    "UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py": "U07_RELATIONAL_COMPOSITION_ACTIVE_READER",
    "B125_SEMANTIC_ORIGINATION.py": "T41_RECIPROCAL_ORIGINATION_READER",
    "B126_SEMANTIC_CONTINUATION.py": "T41_RECIPROCAL_CONTINUATION_READER",
    "B155_OBSERVATION_SCIENCE.py": "T68_OBSERVATION_SCIENCE_KERNEL",
    "B156_OBSERVATION_CONTINUATION.py": "T68_OBSERVATION_CONTINUATION_KERNEL",
    "B158_OBSERVATION_ACQUISITION.py": "T68_OBSERVATION_ACQUISITION_KERNEL",
    "B162_STRUCTURAL_ABDUCTION.py": "T68_STRUCTURAL_ABDUCTION_KERNEL",
    "B169_TEMPORAL_MECHANISMS.py": "T68_TEMPORAL_CUT_ABDUCTION_READER",
    "B179_COMMON_STRUCTURAL_BRIDGE.py": "T68_STATIC_RELATIONAL_BRIDGE_READER",
    "B180_COMMON_STRUCTURAL_INTERVENTIONS.py": "T68_STATIC_PAIRED_INTERVENTION_READER",
    "B182_COMMON_TRAJECTORY_BRIDGE.py": "T68_TRAJECTORY_RELATIONAL_BRIDGE_READER",
    "B183_COMMON_TRAJECTORY_INTERVENTIONS.py": "T68_TRAJECTORY_PAIRED_INTERVENTION_READER",
    "B193_TYPED_MECHANISM_ORIGINATION.py": "T68_TYPED_MECHANISM_ORIGINATION_READER",
    "B194_TYPED_MECHANISM_CONTINUATION.py": "T68_TYPED_MECHANISM_CONTINUATION_READER",
    "B197_TYPED_MECHANISM_ACQUISITION.py": "T68_PRIMARY_MECHANISM_ACQUISITION_READER",
    "B198_RELATIONAL_SCIENCE.py": "T68_PRIMARY_RELATIONAL_SCIENCE_READER",
    "B200_RELATIONAL_TIMELINE.py": "T68_PRIMARY_RELATIONAL_TIMELINE_READER",
    "B203_RELATIONAL_ACTION_DESIGN.py": "T68_PRIMARY_RELATIONAL_ACTION_DESIGN_READER",
    "C115_BECOMING_FORMATIONS.py": "T68_MATERIAL_EPISODE_CANONICAL_KERNEL",
    "C124_FORWARD_RECIPIENT.py": "T68_MATERIAL_FORWARD_HISTORY_KERNEL",
    "C174_MATERIAL_SITUATED_RECIPIENT.py": "T68_MATERIAL_SITUATED_DEMAND_READER",
    "C189_MATERIAL_CONDITIONED_WORLD_PREVIEW.py": "T68_ACTOR_FREE_CONDITIONED_OFFER_READER",
}

_CLOSED_ACTOR_TOKENS = ("um_sorok_organism", "um_sorok_organism_r3", "authored_world_handoff")


def disposition_cei_238_inventory(
    candidate_root: str | _PathT68,
    *,
    attempt_bulk_import: bool = False,
) -> dict:
    """AST-inspect and disposition all 130 B*, 101 C*, and 7 UNIVERSAL_* modules
    in candidate_root without bulk-importing modules or touching closed SOROK actor
    dependencies.
    """
    if type(attempt_bulk_import) is not bool:
        raise Held("attempt_bulk_import must be an exact bool")
    if attempt_bulk_import:
        raise Held("T68_BULK_IMPORT_REFUSED: bulk-importing 238 CEI modules is forbidden")

    root = _PathT68(candidate_root)
    if root.is_symlink() or not root.is_dir():
        raise Held("candidate_root must be a real non-symlink directory")
    root = root.resolve()

    before_loaded = set(_sysT68.modules.keys())

    for sym_pat in ("B[0-9]*_*.py", "C[0-9]*_*.py", "UNIVERSAL_*.py"):
        if any(p.is_symlink() for p in root.glob(sym_pat)):
            raise Held("T68_SYMLINKED_CEI_MODULE_REFUSED: symlinked B*/C*/UNIVERSAL_* files forbidden")
    b_files = sorted(p for p in root.glob("B[0-9]*_*.py") if p.is_file() and not p.is_symlink())
    c_files = sorted(p for p in root.glob("C[0-9]*_*.py") if p.is_file() and not p.is_symlink())
    u_files = sorted(p for p in root.glob("UNIVERSAL_*.py") if p.is_file() and not p.is_symlink())
    if len(b_files) != 130 or len(c_files) != 101 or len(u_files) != 7:
        raise Held(
            f"expected 130 B, 101 C, 7 U modules; found B={len(b_files)}, C={len(c_files)}, U={len(u_files)}"
        )

    test_names = {p.name for p in root.glob("test_*.py")}
    records: list[dict] = []
    counts_by_disposition: dict[str, int] = {k: 0 for k in sorted(CEI_DISPOSITION_CLASSES)}

    for grp, plist in (("B", b_files), ("C", c_files), ("U", u_files)):
        for p in plist:
            tree = _astT68.parse(p.read_bytes(), filename=p.name)
            imp_strings = [
                _astT68.unparse(n)
                for n in _astT68.walk(tree)
                if isinstance(n, (_astT68.Import, _astT68.ImportFrom))
            ]
            uses_closed_actor = any(
                any(tok in imp.lower() for tok in _CLOSED_ACTOR_TOKENS)
                for imp in imp_strings
            )
            if p.name in _ACTIVE_SELECTED_CEI_MODULES and not uses_closed_actor:
                disp = "SELECTED_ACTIVE_CAPABILITY"
                target_owner = _ACTIVE_SELECTED_CEI_MODULES[p.name]
            elif uses_closed_actor:
                disp = "INAPPLICABLE_CLOSED_BOUNDARY"
                target_owner = "CLOSED_PYAT_TO_SOROK_ACTOR_BOUNDARY"
            elif f"test_{p.name}" in test_names:
                disp = "HISTORICAL_REGRESSION_CONTROL"
                target_owner = f"test_{p.name}"
            elif grp == "B":
                disp = "COMPATIBLE_EQUIVALENT_COVERED"
                target_owner = "mastra.inquiry / B197-B203 canonical inquiry & relational science readers"
            else:
                disp = "COMPATIBLE_EQUIVALENT_COVERED"
                target_owner = "mastra.recipient / C174-C189 actor-free situated formation readers"

            counts_by_disposition[disp] += 1
            records.append({
                "module": p.name,
                "series": grp,
                "disposition": disp,
                "reader_or_boundary": target_owner,
                "uses_closed_actor_dependency": uses_closed_actor,
            })

    after_loaded = set(_sysT68.modules.keys())
    newly_loaded = sorted(after_loaded - before_loaded)
    closed_loaded = [
        m for m in after_loaded
        if any(tok in m.lower() for tok in ("um_sorok_organism", "um_sorok_organism_r3"))
    ]
    if newly_loaded or closed_loaded:
        raise Held(f"unexpected runtime import side-effect during AST disposition: new={newly_loaded}, closed={closed_loaded}")

    summary = {
        "b_count": len(b_files),
        "c_count": len(c_files),
        "u_count": len(u_files),
        "total_modules": len(records),
        "counts_by_disposition": counts_by_disposition,
        "newly_imported_modules_during_scan": 0,
        "closed_actor_modules_invoked": False,
        "records": records,
    }
    return {**summary, "ledger_digest": semantic_hash(summary)}
