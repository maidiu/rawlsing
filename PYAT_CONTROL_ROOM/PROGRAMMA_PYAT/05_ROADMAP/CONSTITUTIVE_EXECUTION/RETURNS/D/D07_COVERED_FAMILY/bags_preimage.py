def bags(domains, scopes):
    """Min-fill elimination. Each separator is contained in a later bag."""
    graph = {a: set() for a in domains}
    for scope in scopes:
        for a in scope:
            graph[a].update(scope - {a})
    out = []
    while graph:
        def cost(a):
            n = graph[a]
            return (sum(j not in graph[i] for i, j in combinations(n, 2)),
                    prod(len(domains[i]) for i in n), a)
        a = min(graph, key=cost)
        n = graph.pop(a)
        out.append((a, *sorted(n)))
        for i in n:
            graph[i].remove(a)
            graph[i].update(n - {i})
    return out
