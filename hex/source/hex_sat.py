"""Independent decision problem. pip install python-sat. No original search code."""
import itertools as it
import sys, json
from pathlib import Path
from pysat.solvers import Solver

class Table:
    def __init__(self,n,backend):
        self.n=n
        self.cells=range(n*n)
        self.pairs = {ab:v for v,ab in enumerate(it.combinations(self.cells,2), 2*n*n+1)}
        self.adj = {i:set() for i in self.cells}
        for i in self.cells:
            y,x=divmod(i,n)
            for a,b in [(0,1),(1,0),(-1,1)]:
                if y+a>=0 and y+a<n and x+b<n:
                    j=i+n*a+b
                    self.adj[i].add(j)
                    self.adj[j].add(i)
        self.red_paths=[]
        def extend(tip,used):
            if tip%n==n-1:
                self.red_paths.append(used)
                return
            for nbr in self.adj[tip]-used:
                if nbr%n and not (self.adj[nbr] & (used-{tip})):
                    extend(nbr,used|{nbr})
        for i in range(0,n*n,n):
            extend(i,{i})
        self.s=Solver(name=backend)
        # Variables B_i and R_i flag occupied cells. A chosen edge uses its two ends.
        for i in self.cells:
            literals=[self.blue(i),self.red(i)]+[v for edge,v in self.pairs.items() if i in edge]
            for a,b in it.combinations(literals,2):
                self.s.add_clause([-a,-b])
        for path in self.red_paths:
            self.s.add_clause([self.blue(x) for x in path] +
                              [self.pairs[p] for p in it.combinations(sorted(path),2)])
    def red(self,i):return 1+i
    def blue(self,i):return 1+self.n*self.n+i
    def solve(self,B,R):
        fixed=[self.blue(i)*(1 if i in B else -1) for i in self.cells]
        fixed.extend(self.red(i)*(1 if i in R else -1) for i in self.cells)
        return self.s.solve(assumptions=fixed)
    def test_every_opening(self):
        # One existential choice of the second Blue stone. This is weaker than
        # exactly one, so infeasibility proves the claim for all legal choices.
        for x in self.cells:
            r0={11:20,13:7,14:20,15:21}.get(min(x,35-x),15)
            r=r0 if x<18 else 35-r0
            assert x!=r
            gate=1+self.s.nof_vars()
            for i,j in it.combinations(set(self.cells)-{x},2):
                self.s.add_clause([-gate,-self.blue(i),-self.blue(j)])
            assert self.s.solve(assumptions=[gate,self.blue(x),self.red(r)]) is False, (x,r)
            self.s.add_clause([-gate])
        print("36 openings, each with an obstructing Red reply. All 1224 second moves excluded.")
    def positive(self,proof):
        for branch,table in enumerate(proof):
            before={15,20} if branch else {15}
            forbidden={21} if branch else set()
            for available,next_cell,pairs in table:
                for z in available:
                    assert self.solve(before|{next_cell},forbidden|{z}) is True
                    fixed=[self.pairs[tuple(sorted(ab))] for ab in pairs]
                    # True assignments to the listed edges only, no hidden extras.
                    assert self.s.solve(assumptions=
                        [self.blue(i)*(1 if i in before|{next_cell} else -1) for i in self.cells]+
                        [self.red(i)*(1 if i in forbidden|{z} else -1) for i in self.cells]+
                        [v if v in fixed else -v for v in self.pairs.values()]) is True
        print("All 67 supplied branches are satisfiable with precisely the listed pairs.")

def main(root,backend):
    print("Solver",backend,flush=True)
    for n in range(1,6):
        tbl=Table(n,backend)
        good=[x for x in tbl.cells if tbl.solve({x},set())]
        assert good
        print("n =",n,"winning fixed-pair openings",good)
        tbl.s.delete()
    t=Table(6,backend)
    assert len({frozenset(z) for z in t.red_paths})==len(t.red_paths)==3848
    print("6x6 path clauses",len(t.red_paths),flush=True)
    t.positive(json.loads((root/'pairing.json').read_text()))
    assert all(t.solve({x},set()) is False for x in t.cells)
    print("No immediate matching for any 6x6 opening",flush=True)
    t.test_every_opening()
    t.positive(json.loads((root/'pairing.json').read_text()))
    t.s.delete()
if __name__=="__main__":
    if not __debug__:raise RuntimeError("Enable assertions")
    main(Path(__file__).resolve().parent,sys.argv[1])
