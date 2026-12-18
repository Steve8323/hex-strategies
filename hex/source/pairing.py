"""Generate and independently check a small 6x6 pairing reply table."""
import json
import subprocess
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent

def paths(n):
    # Generate *vertical* paths with set arithmetic, transpose for Red.
    def adj(x,y):
        a,b=divmod(x,n)
        c,d=divmod(y,n)
        return x!=y and max(abs(a-c),abs(b-d),abs(a+b-c-d))==1
    def turn(x):
        a,b=divmod(x,n)
        return n*b+a
    near=[{j for j in range(n,n*n) if adj(i,j)} for i in range(n*n)]
    def walk(path):
        if path[-1]//n==n-1:
            yield sum(1<<turn(x) for x in path)
        else:
            for k in sorted(near[path[-1]]-set(path)):
                if all(not adj(j,k) for j in path[:-1]):
                    yield from walk(path+[k])
    return [p for i in range(n) for p in walk([i])]

def unpack(text):
    return [tuple(map(int,line.split())) for line in text.splitlines()]

def certify(rows,old,red,targets):
    options=[]
    for _,r,y,ok,cap,_,*v in rows:
        assert cap==36
        if not ok:continue
        assert len(v)%2==0
        pairs=list(zip(v[::2],v[1::2]))
        used=set(v)|{y}
        assert len(used)==len(v)+1 and not used&(old|red|{r})
        assert min(used)>=0 and max(used)<36
        remaining=[p for p in targets if not any(p&(1<<a) for a in old|{y})]
        def meets(p,ab):
            return all((p>>a)&1 for a in ab)
        def valid(ps):
            return all(any(meets(p,ab) for ab in ps) for p in remaining)
        assert valid(pairs)
        # Remove redundant pairs in a fixed order.
        masks=[(1<<a)|(1<<b) for a,b in pairs]
        active=set(range(len(masks)))
        witnesses=[{i for i,m in enumerate(masks) if m&p==m} for p in remaining]
        for j in range(len(pairs)):
            if all(w&(active-{j}) for w in witnesses):active.remove(j)
        pairs=[ab for i,ab in enumerate(pairs) if i in active]
        used=set(sum(pairs,()))|{y}
        options.append((set(range(36))-used-old-red,y,pairs))
    required={r for _,r,y,ok,*_ in rows if ok}
    kept=options[:]
    for row in sorted(options,key=lambda v:len(v[0])):
        trial=kept[:]
        trial.remove(row)
        if set().union(*(a[0] for a in trial))==required:kept=trial
    chosen=set()
    out=[]
    for eligible,y,pairs in sorted(kept,key=lambda v:-len(v[0])):
        take=eligible-chosen
        assert take and take<=required
        out.append([sorted(take),y,sorted(pairs)])
        chosen.update(take)
    assert chosen==required
    return out

def verify(proof):
    assert len(proof)==2
    ps=paths(6)
    assert len(set(ps))==len(ps)==3848
    for i,table in enumerate(proof):
        old={15} if not i else {15,20}
        prior={21} # the one excluded initial reply or the actual first Red stone
        needed=set(range(36))-old-prior
        for eligible,y,pairs in table:
            used=[y]+[x for ab in pairs for x in ab]
            assert len(set(used))==len(used) and min(used)>=0 and max(used)<36
            assert not set(used)&(old|set(eligible)|(prior if i else set()))
            assert all(len(ab)==2 for ab in pairs)
            assert eligible and set(eligible)<=needed
            needed.difference_update(eligible)
            masks=[1<<a for a in old|{y}]+[(1<<a)|(1<<b) for a,b in pairs]
            assert all(any(m&p==m for m in masks) for p in ps)
        assert not needed
    print("6x6 matching table verified on 3848 minimal paths, 34 direct and 33 follow-up cases,",sum(map(len,proof)),"rules")

def generate(binary):
    def run(n,*args):
        result=subprocess.run([str(binary),str(n),'5000000',*map(str,args)],capture_output=True,check=True,text=True)
        return unpack(result.stdout)
    # At sizes 2 through 5 a fixed pairing after one stone suffices.
    for n,x in ((2,1),(3,4),(4,6),(5,12)):
        row,=run(n,x)
        assert row[3]==1
        v=row[6:]
        assert x not in v and len(set(v))==len(v) and len(v)%2==0
        masks=[1<<x]+[(1<<a)|(1<<b) for a,b in zip(v[::2],v[1::2])]
        assert all(any(m&p==m for m in masks) for p in paths(n))
        print("Fixed pairing",n,"opening",x,"pairs",len(v)//2)
    # Lower bound: Red can prevent any matching certificate after two Blue moves.
    blockers={11:20,13:7,14:20,15:21}
    cost=0
    for x in range(18):
        r=blockers.get(x,15)
        row,=run(6,x,r)
        assert row[:4]==(x,r,-1,0)
        cost+=row[5]
    print("One Red reply rules out all 34 answers for each opening, 18 representatives,",cost,"matching nodes")
    # Upper bound. Open 15. Only if Red plays 21, play 20 and use one further decision.
    first=run(6,15,-1)
    second=run(6,15,21,20)
    assert len(first)==35 and {r[1] for r in first if r[3]==0}=={21}
    assert len(second)==33 and all(r[3] for r in second)
    ps=paths(6)
    return [certify(first,{15},set(),ps),certify(second,{15,20},{21},ps)]

def coord(a):
    return "abcdef"[a%6]+str(a//6+1)

def chart(proof):
    rows=["# 6×6 Hex reply card", "",
          "Columns a–f run left to right and rows 1–6 top to bottom. Blue connects top to bottom, without swap.",
          "", "**Open d3.** If Red plays d4, play c4 and use the second table after Red's next move. Otherwise use the first table immediately. After choosing a row, play the Blue move, then answer any Red touch of a fresh pair with its mate. On spare turns take any free cell. Stop when connected."]
    for i,table in enumerate(proof):
        rows.extend(["", "## After d3, d4, c4" if i else "## After d3", "", "| Red plays any of | Blue | Defend these pairs |", "|---|---|---|"])
        for xs,y,pairs in table:
            moves=" ".join(map(coord,xs))
            watches=" ".join(coord(a)+"–"+coord(b) for a,b in pairs)
            rows.append(f"| {moves} | **{coord(y)}** | {watches} |")
    return "\n".join(rows)+"\n"

if __name__=='__main__':
    if not __debug__:raise SystemExit("Enable assertions")
    filename=HERE/'pairing.json'
    if len(sys.argv)>1:
        proof=generate(Path(sys.argv[1]).resolve())
        if '--save' in sys.argv:
            filename.write_text(json.dumps(proof,separators=(',',':'))+'\n')
            (HERE/'card.md').write_text(chart(proof))
        assert json.loads(json.dumps(proof))==json.loads(filename.read_text())
    proof=json.loads(filename.read_text())
    verify(proof)
    assert chart(proof)==(HERE/'card.md').read_text()
