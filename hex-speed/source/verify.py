"""Verify a complete strategy without knowing anything about its search.
To play as Red, append your replies to --play (cell numbers start at zero).
"""
from functools import lru_cache
from pathlib import Path
import subprocess, sys, zlib

def verify(data, h, w, moves, bound, history=()):
    top=(1<<w)-1
    last=top<<((h-1)*w)
    left=sum(1<<(i*w) for i in range(h))
    right=left<<(w-1)
    @lru_cache(3000)
    def distance(blue):
        cur=blue&top
        d=1
        while cur:
            if cur&last:return d
            rightward=(cur&~right)<<1
            leftward=(cur&~left)>>1
            nxt=blue&(cur|leftward|rightward|((cur|leftward)<<w)|((cur|rightward)>>w))
            if nxt==cur:break
            d+=1
            cur=nxt
        return 0
    index=0
    worst=longest=leaves=0
    replies=list(history)
    def walk(blue,depth,match):
        nonlocal index,worst,longest,leaves
        cell=data[index]-33
        index+=1
        assert 0<=cell<w*h and depth<=moves
        bit=1<<cell
        assert not blue&bit
        blue|=bit
        d=distance(blue)
        all_used=bit
        common=-1
        take=None
        if d:
            assert d<=bound and data[index]==32
            worst=max(worst,depth)
            longest=max(longest,d)
            leaves+=1
        else:
            assert data[index]!=32
            while data[index]!=32:
                sub,line=walk(blue,depth+1,match and take is None)
                common&=sub
                all_used|=sub
                if match and take is None and depth<=len(replies) and not (1<<replies[depth-1])&sub:
                    take=line
            assert common==0
        index+=1
        return all_used, ([cell]+(take or []) if match else None)
    union,seq=walk(0,1,True)
    assert index==len(data)
    print(h,w,"nodes",index//2,"leaves",leaves,"worst moves",worst,"longest shortest path",longest,"opening",seq[0])
    if history:
        played=seq+list(history)
        if len(set(played))!=len(played) or min(played)<0 or max(played)>=w*h or len(seq)<=len(history):
            raise ValueError("Illegal reply or game ended")
        print("Blue moves so far, including next move",seq)
    return worst,longest

cases=[(5,5,7,7),(5,5,8,6),(6,6,10,8)]
def label(case):
    h,w,r,k=case
    return '5x5-short' if case==(5,5,8,6) else f'{h}x{w}'
def main():
    if not __debug__:raise SystemExit('Enable assertions')
    play='--play' in sys.argv
    if play:
        if len(sys.argv)<3:raise SystemExit('Give a board label')
        desired={'5':'5x5','6':'6x6'}.get(sys.argv[2],sys.argv[2])
        if desired not in map(label,cases):raise SystemExit('Unknown certificate')
    for case in cases:
        h,w,r,k=case
        if play and label(case)!=desired:continue
        f=Path(label(case)+'.proof.z')
        if '--build' in sys.argv or '--check-build' in sys.argv or not f.exists():
            data=subprocess.check_output(['./upper',*map(str,case)])
            if '--check-build' in sys.argv:
                assert zlib.decompress(f.read_bytes())==data
        else:
            data=zlib.decompress(f.read_bytes())
        history=tuple(map(int,sys.argv[3:])) if play else ()
        assert verify(data,*case,history)==(r,k)
        if '--build' in sys.argv:
            if not f.exists():f.write_bytes(zlib.compress(data,9))
            assert zlib.decompress(f.read_bytes())==data

if __name__=="__main__":main()
