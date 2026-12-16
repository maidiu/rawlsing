    from C67_MATERIAL_DISCOVERY import _LocalDigest
    local_digest=_LocalDigest();source=(root,batches)
    relations=tuple(Relation(inquiry,'C107:'+str(j),(),grants,tuple(((),row) for row in rows),local_digest(source),
        'derived component-qualified dated role conjunction; external admission required') for j,(grants,rows) in enumerate(groups))
