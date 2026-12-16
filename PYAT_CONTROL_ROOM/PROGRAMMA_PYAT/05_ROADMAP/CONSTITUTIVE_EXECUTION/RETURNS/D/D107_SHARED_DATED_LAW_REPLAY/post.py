def _digest_value(x):
    if is_dataclass(x) and not isinstance(x, type):
        return {k: _digest_value(v) for k, v in asdict(x).items()}
    if isinstance(x, (tuple, list)):
        return [_digest_value(v) for v in x]
    if isinstance(x, dict):
        return {k: _digest_value(v) for k, v in x.items()}
    return x


# Exact source-native frozen records with ordinary immutable descendants.
# Anything outside this narrow ABI uses the incumbent asdict/deepcopy path.
_DIGEST_RECORDS = {
    'C67_MATERIAL_DISCOVERY': frozenset(('Resource','RecipeDomain','Ledger','Premise','Recipe','Discovery','Opportunity','Schedule')),
    'C69_CONTROL_CONSTITUTION': frozenset(('GatePremise','Decision','GateRule','GateDiscovery','GateBinding','Filing','FilingMenu','Constitution')),
    'C72_HISTORICAL_FORMATION': frozenset(('GateEvidence','Epoch','Lineage','Continuity','TransitionShape','HistoryIntent','State','Formation')),
    'C73_RELATIONAL_POSITIONS': frozenset(('TerminalIntent','LineageTerminalIntent','LineageOrigin','Claim')),
    'C74_INTERPENETRATION': frozenset(('IdentityMap','Component','SharedAuthority','OriginChoice','JointOrigin','HistoricalCompatibility','JoinIntent')),
    'C86_LINEAGE_DISCOVERY': frozenset(('Menu','Member','GroupFact','BoundaryFact','Adjacent','Search','Prepared','Family')),
    'C89_JOINT_HISTORY_DISCOVERY': frozenset(('Feature','Evidence','Search','Prepared')),
    'C93_SITUATED_OPPORTUNITIES': frozenset(('Template','Window','Access','RoleMenu','Constraint','Collision','Search','Assignment','Prepared')),
    'C94_SITUATED_REPRODUCTION': frozenset(('Stage','Continuity','Need','Search','Prepared')),
    'C95_SITUATED_ACCESS_REVISION': frozenset(('Answer','Batch','Prepared','Revision')),
    'C96_CONDITIONAL_REFORM': frozenset(('Reform','Plan','Prepared')),
    'C99_INTERINSTITUTIONAL_REPRODUCTION': frozenset(('Stage','Need','Search')),
}


class _DigestFallback(Exception):
    pass


def _immutable_digest_value(x):
    """Detach one exact immutable material graph, without redundant copies.

    Sharing is confined to this invocation's private JSON preimage. JSON
    still emits every occurrence; no digest or admission survives the call.
    """
    from dataclasses import fields
    from sys import modules
    shapes = {}
    memo = {}
    def visit(v):
        cls = type(v)
        if v is None or cls in (str, bool, int, float):
            return v
        ident = id(v)
        old = memo.get(ident)
        if old is not None and old[0] is v:
            return old[1]
        if cls is tuple:
            out = tuple(visit(item) for item in v)
        else:
            if cls not in shapes:
                if (type(cls) is not type or cls.__bases__ != (object,)
                        or cls.__getattribute__ is not object.__getattribute__
                        or hasattr(cls, '__getattr__')
                        or cls.__name__ not in _DIGEST_RECORDS.get(cls.__module__, ())
                        or cls.__module__ not in modules
                        or vars(modules[cls.__module__]).get(cls.__name__) is not cls
                        or not is_dataclass(cls) or not cls.__dataclass_params__.frozen):
                    raise _DigestFallback
                names = tuple(f.name for f in fields(cls))
                if any(hasattr(type(vars(cls).get(k)), '__get__') for k in names):
                    raise _DigestFallback
                shapes[cls] = names
            data = vars(v)
            if type(data) is not dict or any(k not in data for k in shapes[cls]):
                raise _DigestFallback
            out = {k: visit(data[k]) for k in shapes[cls]}
        if len(memo) < 32768:
            memo[ident] = (v, out)
        return out
    return visit(x)


# Do not pay graph-normalization setup for small assignments and rules.
_DIGEST_ROOT_NAMES = frozenset(('Discovery','GateDiscovery','GateBinding','FilingMenu',
    'Constitution','HistoryIntent','Formation','TerminalIntent','LineageTerminalIntent',
    'Family','Search','Prepared','Revision','Schedule','Adjacent','JoinIntent'))


class _LocalDigest:
    """Only completed pure-record digests, private to one owner invocation."""
    def __init__(self):
        self.memo = {}

    def __call__(self, x):
        key = id(x)
        old = self.memo.get(key)
        if old is not None and old[0] is x:
            return old[1]
        if len(self.memo) >= 4096:
            return digest(x)
        try:
            value = _immutable_digest_value(x)
        except (_DigestFallback, RecursionError):
            return sha256(dumps(_digest_value(x), sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        token = sha256(dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        self.memo[key] = (x, token)
        return token


def digest(x):
    cls = type(x)
    if type(cls) is type and cls.__name__ in _DIGEST_ROOT_NAMES and cls.__module__ in _DIGEST_RECORDS:
        try:
            value = _immutable_digest_value(x)
        except (_DigestFallback, RecursionError):
            value = _digest_value(x)
    else:
        value = _digest_value(x)
    return sha256(dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
