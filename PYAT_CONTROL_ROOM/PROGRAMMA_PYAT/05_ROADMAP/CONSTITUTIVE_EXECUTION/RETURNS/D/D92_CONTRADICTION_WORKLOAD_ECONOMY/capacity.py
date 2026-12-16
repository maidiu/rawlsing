    def capacity(self, demands, *, withdrawn=()):
        """Simultaneous reach of position-specific demands, ignoring prevalence.

        A role offers a disjunction of acceptable courses. A course requires
        all its named activities. Optimise the number jointly supportable,
        with no selection law over feasible beneficiaries.
        """
        if not demands or any(not paths or any(not path for path in paths)
                              for paths in demands.values()):
            raise ValueError("nonempty role alternatives required")
        reached = {name:z.Or(*(z.And(*(self.choices[k] for k in path)) for path in paths))
                   for name,paths in demands.items()}
        revoked = {k for k,a in self.rules.items()
                   if k not in self.committed and set(withdrawn).intersection(a.veto)}
        def maximum(blocked):
            restrictions = [z.Not(self.choices[k]) for k in blocked]
            if not self._sat(*restrictions):
                return None
            low,high = 0,len(reached)
            while low<high:
                n = (low+high+1)//2
                if self._sat(*restrictions,z.AtLeast(*reached.values(),n)):
                    low = n
                else:
                    high = n-1
            return low
        conservative = maximum(revoked | self.unknown)
        optimistic = maximum(revoked) if self.unknown else conservative
        return conservative,optimistic
