"""Generated-only M1 test of a raw cell fraction within an exact prefix.

The selector is exploratory. No inference about institutions, persons,
population rates or independence of a replication follows from this test.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from json import loads

from rawlsing_next import pre553_learned_empirical_adjudication as m1
from rawlsing_next.pre553_empirical_objects import ExactRef,canonical_json,semantic_hash,exact_ref
from rawlsing_next.pre553_discovery_exact import _cell_counts
from mastra.families import Held

FAMILY = "GENERATED_RAW_CONDITIONAL_CELL"
RULE = "STRICTLY_ABOVE_LIMIT"
ALGORITHM = "MASTRA_EXACT_PREFIX_FRACTION@1"


@dataclass(frozen=True)
class Retest:
    receipt: ExactRef
    fact: ExactRef
    original: ExactRef
    role: ExactRef
    cell: tuple
    prefix_length: int
    limit: F

    def material(self):
        return dict(receipt=self.receipt,fact=self.fact,original=self.original,role=self.role,
                    cell=self.cell,prefix_length=self.prefix_length,limit=self.limit)

    @property
    def ref(self):
        digest = semantic_hash(self.material())
        return ExactRef("M1_VALIDATOR_PARAMETERS","urn:mastra:generated:prefix:"+digest,digest)

    def validate(self,ctx):
        b,rule = ctx.input_bundle,ctx.family_rule_binding
        if (rule.claim_family_id!=FAMILY or rule.claim_rule_id!=RULE
                or rule.validator_algorithm_identity_if_required!=ALGORITHM
                or rule.validator_parameters_ref!=self.ref
                or tuple(r.ref for r in b.discovery_receipts)!=(self.receipt,)
                or tuple(f.ref for f in b.empirical_facts)!=(self.fact,)
                or canonical_json(b.requested_scope)!=canonical_json(self.material())):
            raise Held("different empirical question or validator parameters")
        fact, = b.empirical_facts
        receipt, = b.discovery_receipts
        validation = receipt.candidate_identity["validation"]
        if (validation["kind"]!="TARGET_CELL_SUPPORTED"
                or canonical_json(validation["target_cell"])!=canonical_json(self.cell)
                or fact.measure_kind!="RAW" or fact.typed_state!="SUPPORTED"
                or receipt.typed_state!="DISCOVERED_RESULT_SUPPORTED"):
            raise Held("expected one supported exact RAW discovery")
        counts,total = _cell_counts(fact)
        num = counts[canonical_json(self.cell)]
        prefix = self.cell[:self.prefix_length]
        den = sum(v for k,v in counts.items() if tuple(loads(k))[:self.prefix_length]==prefix)
        if not 0<num<=den<=total or sum(counts.values())!=total:
            raise Held("incomplete or unsupported cell fraction")
        above = num>self.limit*den
        return m1.FamilyValidationResult(
            claim_family_id=FAMILY,claim_rule_id=RULE,family_rule_binding_ref=rule.ref,
            validator_authority_ref=rule.validator_authority_ref,
            validator_algorithm_identity=ALGORITHM,
            adjudication_outcome="RULE_SATISFIED" if above else "RULE_NOT_SATISFIED",
            reason_code="ABOVE_RAW_LIMIT" if above else "AT_OR_BELOW_RAW_LIMIT",
            relation_proposition_identity_ref=None,semantic_claim_identity_ref=None,
            semantic_assertion_polarity_or_state="NONE",semantic_ceiling=rule.semantic_ceiling,
            determinant_material=dict(parameters=self.material(),numerator=num,denominator=den),
            explanation_material=dict(fraction=num/den,limit=self.limit,
                                      grade="EXPLORATORY_SAME_FRAME_RETEST"),
            effects=dict(m1._FALSE_EFFECTS))


def nominate(original,discovery,receipt,*,cell,prefix_length,limit):
    """Require a separately issued BASE role on the same retained measurement."""
    if (type(limit) is not F or not 0<=limit<=1 or type(prefix_length) is not int
            or not 0<prefix_length<len(cell) or not all(type(x) is str for x in cell)):
        raise Held("exact scalar configuration and threshold required")
    result,role = discovery.read_i05_role(receipt,"BASE")
    x,y = original.material(),result.material()
    ignored = {"query_ref","replay_ref","fact_ref"}
    changed = {k for k in x.keys()|y.keys() if k not in ignored and x.get(k)!=y.get(k)}
    if changed:
        raise Held("retest differs: "+str(sorted(changed)))
    if (y["measure_kind"]!="RAW" or len(cell)!=y["target_arity"]
            or y["raw_fully_resolved_joint_n"]!=y["raw_eligible_condition_denominator"]):
        raise Held("complete common RAW frame required")
    return Retest(receipt,exact_ref(y["fact_ref"]),original.ref,role.ref,
                  tuple(cell),prefix_length,limit)


def exception_cell(study,local):
    """Nominate a single scalar exception only if its raw prefix really
    denotes the same count fraction. A broader motif needs a different rule.
    """
    from mastra.predict import cells
    if local.conclusion!="CONTRADICTED" or local.observation is None:
        raise Held("observed exception required")
    ref,(n,low,high),exceptions = local.observation
    if len(exceptions)!=1 or low!=high:
        raise Held("requires an exact single exception cell")
    (cell,count), = exceptions
    pos = dict(local.account.position)
    success = local.account.success
    if (len(cell)!=len(pos)+2 or local.focus[-2]!=success.axis or
            success.reading.positive!=frozenset([cell[-2]]) or
            dict(zip(local.focus[:-2],cell[:-2]))!=pos):
        raise Held("position is not a complete scalar prefix")
    study._roles(local.focus)
    read = study._read(local.focus)
    if read["answer"].ref!=ref:
        raise Held("different measured projection")
    owner = next(p for p in (study.cold,*study.acquired)
                 if p._question_root()==read["selected_product_root"])
    query = owner._question_query(read["selected_query_ref"])
    if tuple(map(exact_ref,query.target_refs))!=tuple(study.refs[k] for k in local.focus):
        raise Held("retest requires the original ordered joint")
    table = dict(cells(read["answer"]))
    if (table.get(cell)!=count or count!=low or
            sum(v for c,v in table.items() if c[:-1]==cell[:-1])!=n):
        raise Held("reported fraction differs from the measured cell")
    return query,tuple(map(loads,cell))
