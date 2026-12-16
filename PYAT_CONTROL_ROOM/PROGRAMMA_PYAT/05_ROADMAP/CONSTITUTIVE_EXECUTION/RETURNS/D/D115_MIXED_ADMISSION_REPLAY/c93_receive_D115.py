def receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None):
    return _receive(p,admitted=admitted,warrant=warrant,history_limits=history_limits,lineage_limits=lineage_limits)


def _receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None,replay=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    reader=prepare if replay is None else lambda *a,**kw:_prepare(*a,**kw,replay=replay)
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES' or not warrant
            or any(not contains(x) for x in dependencies(p)) or reader(p.search,admitted=admitted,
                history_limits=history_limits,lineage_limits=lineage_limits,node_budget=p.node_budget,
                opportunity_budget=p.opportunity_budget,collision_budget=p.collision_budget)!=p):
        raise DiscoveryHold('unadmitted or changed situated opportunity derivation')
    h=p.search.history
    return LineageTerminalIntent(h,p.constitution,warrant,p) if type(h) is Family else TerminalIntent(h,p.constitution,warrant,p)


def verify(root,*,admitted,history_limits=None,lineage_limits=None):
    p=root.derivation
    if type(p) is not Prepared:
        from C96_CONDITIONAL_REFORM import Prepared as Reform, verify as verify_reform
        if type(p) is Reform:return verify_reform(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
        from C95_SITUATED_ACCESS_REVISION import verify as verify_revision
        return verify_revision(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if (receive(p,admitted=admitted,warrant=root.warrant,
                history_limits=history_limits,lineage_limits=lineage_limits)!=root):
        raise DiscoveryHold('changed situated terminal root')


# Exact A112 ordinary record classes which cannot be queried by this
# C93/C73 historical verification path. Their scientific descendants are
# not admitted or reused by the material family reader.
_FAMILY_NONOPERANDS = {
    'C35_TARGET_FAMILY': ('Axis','Map','Snapshot','Clock','Source','Premise'),
    'C73_RELATIONAL_POSITIONS': ('PositionIntent','Circulation','Position','CoalitionRead','Case','Reading'),
    'C75_PARTICIPATION_BRIDGE': ('ParticipationIntent','Prepared','CaseRead','Reading','_TerminalCase'),
    'C80_COMMON_COHORT_CONTRAST': ('Query','Comparison','LawWitness','Contrast','Reading','AcquisitionOffer','AcquisitionReceipt'),
    'C97_SITUATED_PARTICIPATION': ('Condition','Search','Prepared'),
    'C98_SITUATED_RETAINED_FAMILY': ('Search','Prepared','Bound','Entrance','Reading'),
    'C102_COHORT_DISTRIBUTION': ('Request','LawSupport','Reading'),
    'C103_CONDITIONAL_COHORT': ('Request','Reading'),
    'C104_JOINT_INQUIRY': ('Question','Inquiry','Receipt','World','Result'),
    'C105_CORRELATED_ACCESS': ('Relation','Result'),
    'C107_JOINED_ACCESS': ('Prepared',),
    'C108_RECONSTRUCTION': ('Plan','Step'),
    'C109_EMPIRICAL_REGENERATION': ('Plan','Step'),
    'C110_JOINT_REGENERATION': ('Plan','Step'),
    'C70_CONSTITUTIVE_RECIPIENT': ('RecipientIntent','Prepared','C6Intent','RecipientCase','Reading'),
    'mastra.participation': ('Participation','Correspondence','Reach','LinkChallenge','Obstruction','Obstructions','PracticeAnalogy','ProfileRival','PracticeDiscovery','TransferRound'),
}
_FAMILY_OPERAND_MODULES = frozenset(('C67_MATERIAL_DISCOVERY','C69_CONTROL_CONSTITUTION',
    'C72_HISTORICAL_FORMATION','C73_RELATIONAL_POSITIONS','C86_LINEAGE_DISCOVERY','C93_SITUATED_OPPORTUNITIES'))


def _qualify_family_replay(root,admitted):
    """Qualify the exact comparison domain, not unrelated scientific graphs.

    All queried native admission records remain deeply immutable. An unrelated
    source-audited ordinary generated dataclass can compare only with its own
    class, not with a C93/C73/history admission operand. Unknown equality,
    class carriers or mutable relevant graphs force the original cold replay.
    """
    from dataclasses import is_dataclass
    from sys import modules
    from types import FunctionType
    from C67_MATERIAL_DISCOVERY import _DIGEST_RECORDS, _immutable_digest_value, _DigestFallback
    if type(admitted) is not tuple or len(admitted)>131072:return False
    kinds={};relevant=[]
    for x in admitted:
        cls=type(x)
        if x is None or cls is str or cls is bool or cls is int or cls is float or cls is tuple:
            relevant.append(x);continue
        if type(cls) is not type:return False
        if cls not in kinds:
            module=cls.__module__;name=cls.__name__;eq=vars(cls).get('__eq__')
            native=name in _DIGEST_RECORDS.get(module,())
            other=name in _FAMILY_NONOPERANDS.get(module,())
            if (not (native or other) or cls.__bases__!=(object,)
                    or cls.__getattribute__ is not object.__getattribute__ or hasattr(cls,'__getattr__')
                    or '__class__' in vars(cls) or module not in modules
                    or vars(modules[module]).get(name) is not cls or not is_dataclass(cls)
                    or not cls.__dataclass_params__.frozen or not cls.__dataclass_params__.eq
                    or type(eq) is not FunctionType or eq.__code__.co_filename!='<string>'
                    or eq.__qualname__!=cls.__qualname__+'.__eq__'):
                return False
            kinds[cls]=native and module in _FAMILY_OPERAND_MODULES
        if kinds[cls]:relevant.append(x)
    try:_immutable_digest_value((root,tuple(relevant)))
    except (_DigestFallback,RecursionError):return False
    return True


def _verify_with_family(root,*,admitted,history_limits=None,lineage_limits=None):
    """Return only the fresh family replay of this exact verification.

    Foreign/mutable carriers keep the original independent cold path.
    No caller-provided receipt or admission result can enter this path.
    """
    def plain(v,keys):
        return v is None or (type(v) is dict and all(type(k) is str and k in keys and type(n) is int for k,n in v.items()))
    p=root.derivation
    eligible=(type(root) is LineageTerminalIntent and type(p) is Prepared
        and type(p.search) is Search and type(p.search.history) is Family
        and root.family is p.search.history and type(admitted) is tuple
        and plain(lineage_limits,('group_budget','node_budget','family_budget'))
        and (history_limits is None or (type(history_limits) is dict and all(
            type(k) is str and k in ('material_limits','gate_limits','state_budget','edge_budget')
            and (plain(v,('budget','alternative_budget')) if k=='material_limits' else
                 plain(v,('node_budget','alternative_budget','actor_budget')) if k=='gate_limits' else type(v) is int)
            for k,v in history_limits.items()))))
    if eligible:
        eligible=_qualify_family_replay(root,admitted)
    if not eligible:
        verify(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
        return None
    replay=[]
    if _receive(p,admitted=admitted,warrant=root.warrant,history_limits=history_limits,
                lineage_limits=lineage_limits,replay=replay)!=root:
        raise DiscoveryHold('changed situated terminal root')
    return replay[0] if len(replay)==1 else None
