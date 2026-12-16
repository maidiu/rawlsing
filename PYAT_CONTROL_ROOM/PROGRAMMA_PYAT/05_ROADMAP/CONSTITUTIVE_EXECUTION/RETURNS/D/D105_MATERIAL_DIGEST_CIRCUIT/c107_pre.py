    relations=tuple(Relation(inquiry,'C107:'+str(j),(),grants,tuple(((),row) for row in rows),digest((root,batches)),
        'derived component-qualified dated role conjunction; external admission required') for j,(grants,rows) in enumerate(groups))
