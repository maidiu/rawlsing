import cProfile,pstats
import test_D109 as t
t.load('pre');p,ad=t.d.fixture(3)
for ver in ('pre','post'):
    loaded=t.load(ver);pr=cProfile.Profile();out,c=pr.runcall(t.run,ver,p,ad,2,4,3,loaded=loaded)
    print(ver,'36 lineages, 96 assignments, controlled prospective Field constructor',c)
    stats=pstats.Stats(pr);stats.strip_dirs().sort_stats('tottime').print_stats(14);stats.sort_stats('cumtime').print_stats(14)
