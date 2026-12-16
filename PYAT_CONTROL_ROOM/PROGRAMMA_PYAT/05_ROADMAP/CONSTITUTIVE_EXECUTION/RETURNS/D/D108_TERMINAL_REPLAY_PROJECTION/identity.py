def identity(h):
    """Structural lineage key, independent of a subsequent evidence receipt."""
    return tuple((c.before,c.after,tuple((k,tuple((g.before,g.after) for g in getattr(c,k))) for k in KINDS))
                 for c in h.continuities)
