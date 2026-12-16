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
