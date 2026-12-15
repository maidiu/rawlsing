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
            fresh = issuer(q.axes)
            self.calls += 1
            self.acquired.append(fresh)
            try:
                r = self._read(q.axes)
            except Exception:
                self.acquired.pop()
                raise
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
