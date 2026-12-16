def direct_admission(rows, as_of):
    """Three-valued conjunction at the cut, including future-known decisions."""
    values=tuple(None if a.admission_known_at>as_of else a.admitted for a in rows)
    if not values or any(v is not None and type(v) is not bool for v in values):
        raise AccessHold('invalid direct admission conjunction')
    v=False if False in values else None if None in values else True
    return v,as_of if None in values else max(a.admission_known_at for a in rows)
