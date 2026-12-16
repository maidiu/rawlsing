# Controlled adapter: copies three C115 validators, not a full retained checkout.
class DiscoveryHold(ValueError): pass
def require(ok, message):
    if not ok:
        raise DiscoveryHold(message)
def strings(x):
    return type(x) is list and all(type(v) is str and v for v in x) and len(set(x)) == len(x)
def exact(x, fields):
    require(type(x) is dict and set(x) == set(fields.split()), 'invalid proposal shape')
