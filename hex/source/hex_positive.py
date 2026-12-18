"""Verify the printed rules first, then compare JSON and browser payload."""
from itertools import product
import sys,json,re
from pathlib import Path

def cell(s):
    assert len(s)==2 and s[0] in 'abcdef' and s[1] in '123456'
    return 6*(int(s[1])-1)+ord(s[0])-97

def parse(text):
    tables=[[],[]]
    i=0
    for line in text.splitlines():
        if line.startswith("## After d3, d4, c4"):i=1
        if line.startswith("| ") and '**' in line:
            a,b,c=[s.strip().strip('*') for s in line.strip().strip('|').split('|')]
            tables[i].append([[cell(t) for t in a.split()],cell(b),
                              [[cell(t) for t in pair.split("–")] for pair in c.split()]])
    return tables

# Reachability by dilation of a 36-bit mask. r+1,c-1 runs down-left.
left=sum(1<<x for x in range(0,36,6))
right=left<<5
def wins(stones):
    frontier=stones&63
    while frontier:
        if frontier>>30:return True
        a,b=frontier&~left,frontier&~right
        more=stones&((frontier<<6)|(frontier>>6)|(a>>1)|(b<<1)|(a<<5)|(b>>5))
        if more&~frontier==0:return False
        frontier|=more
    return False

def verify(tables):
    assert [len(t) for t in tables]==[8,10]
    total=0
    for level,rules in enumerate(tables):
        old={15} if not level else {15,20}
        red={21} if level else set()
        needed=set(range(36))-old-{21}
        for first,nextblue,pairs in rules:
            assert first and len(set(first))==len(first) and set(first)<=needed
            needed-=set(first)
            assert all(len(p)==2 for p in pairs)
            xs=sum(pairs,[])+[nextblue]
            assert len(xs)==len(set(xs)) and not (set(xs)&(red|old|set(first)))
            forced=sum(1<<v for v in old|{nextblue})
            for selected in product(*pairs):
                if not wins(forced|sum(1<<v for v in selected)):
                    raise AssertionError(("no Blue connection",first,nextblue,selected))
                total+=1
        assert not needed
    return total

def main(root):
    p=root
    t=parse((p/'card.md').read_text())
    n=verify(t)
    assert n==267392
    print("Printed card, 8+10 rules. Connected endpoint selections",n)
    assert t==json.loads((p/'pairing.json').read_text())
    embed=re.search(r'type="application/json">(.+?)</script>',(p/'play.html').read_text(),re.S)
    assert t==json.loads(embed[1])
    print("Printed card, JSON, and browser payload agree")
    t[0][0][2].pop(0)
    try:verify(t)
    except AssertionError as e:
        assert e.args[0][0]=='no Blue connection'
        print("Missing-pair mutation rejected",e.args[0])
    else:raise AssertionError("mutation survived")

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    main(Path(__file__).resolve().parent)
