"""Lower bounds for winning by a deadline in Hex."""
import subprocess
import sys

def test(redturn, budget, targets):
    global states, checks
    n = len(targets)
    points=sorted(set().union(*targets))
    assert len(points)<=64
    index={p:1<<j for j,p in enumerate(points)}
    flat = sorted(sum(index[x] for x in p) for p in targets)
    print(int(redturn),budget,n,*flat,file=proc.stdin,flush=True)
    ok,calls=map(int,proc.stdout.readline().split())
    states+=calls
    checks+=1
    return ok

def finite(h,w,r,k=None):
    if k is None:k=r
    masks=set()
    def walk(p):
        i,j=p[-1]
        if i==h-1:
            masks.add(frozenset(p))
            return
        if len(p)+h-1-i>k:return
        for y,x in ((i-1,j),(i+1,j),(i,j-1),(i,j+1),(i-1,j+1),(i+1,j-1)):
            if 1<=y<h and 0<=x<w and (y,x) not in p:
                walk(p+[(y,x)])
    for j in range(w):
        walk([(0,j)])
    # The game stops on the first connection. Remove nonminimal witnesses.
    useful=set()
    for p in sorted(masks,key=len):
        if not any(t<=p for t in useful):useful.add(p)
    print("Deny",h,w,r,"path cap",k,len(masks),len(useful),flush=True)
    if test(False,r,useful):raise AssertionError("Deadline attainable")
    print("Lower bound passed",states,flush=True)


if __name__=='__main__':
    if not __debug__:raise SystemExit("Enable assertions")
    states=checks=0
    proc=subprocess.Popen(['./lower'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    try:
        finite(5,5,7,6)
        finite(6,6,9)
    finally:
        proc.stdin.close()
        assert proc.wait()==0
