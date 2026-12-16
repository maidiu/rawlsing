    @property
    def cache_identity(self) -> str:
        """Exact full governed-projection preimage, not just its asserted name.

        Caller-provided projection_identity_ref and authority refs do not
        establish equivalence when row/response/routing/weight/occurrence rules
        differ. Hash the actual entire producer input, preserving typed
        absence and canonical semantic references. This is cache isolation,
        not original-source/science/current-use authorization.
        """
        # Same canonical projection hash, stream one sequence member
        # at a time rather than expanding every routing preimage in RAM.
        h=hashlib.sha256()
        def emit(value):
            h.update(canonical_json(value).encode("utf-8"))
        h.update(b'{"contract":')
        emit(CONTRACT_ID)
        h.update(b',"projection":{')
        for i,f in enumerate(sorted(fields(self),key=lambda f:f.name)):
            if i:
                h.update(b",")
            emit(f.name)
            h.update(b":")
            value=getattr(self,f.name)
            if type(value) is _PackedRoutingFacts:
                h.update(b"[")
                for j,row in enumerate(value.canonical_rows()):
                    if j:
                        h.update(b",")
                    h.update(row)
                h.update(b"]")
            elif type(value) in (tuple,list):
                h.update(b"[")
                for j,item in enumerate(value):
                    if j:
                        h.update(b",")
                    emit(_cache_projection_preimage(item))
                h.update(b"]")
            else:
                emit(_cache_projection_preimage(value))
        h.update(b"}}")
        return h.hexdigest()
