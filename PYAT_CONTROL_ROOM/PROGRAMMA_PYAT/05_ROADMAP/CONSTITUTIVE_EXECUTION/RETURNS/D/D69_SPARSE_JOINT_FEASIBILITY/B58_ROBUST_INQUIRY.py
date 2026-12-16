def _compositions(n,k):
    if k==1:
        yield (n,); return
    for x in range(n+1):
        for tail in _compositions(n-x,k-1): yield (x,*tail)
