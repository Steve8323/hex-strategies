/* Exact Maker vs Breaker by deadline. Blue must connect top to bottom.
 * Search only induced paths. A shortest connection has no chords and
 * does not revisit the starting border. */
#include <stdint.h>
#ifdef NDEBUG
#error Assertions required
#endif
#include <stdlib.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include <inttypes.h>
typedef __uint128_t U;
enum {MAX=12500,H=1<<19};
typedef struct { U a,b,need; int r,move; } Entry;
static Entry cache[H];
static int n,w,cells,limit,sizek;
static U neighbors[128],top;
static U paths[MAX];static int np;
static uint64_t nodes,cap;
static U bit(int i){return (U)1<<i;}
static int ct(U m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
static int least(U m){return (uint64_t)m ? __builtin_ctzll(m) : 64+__builtin_ctzll(m>>64);}
static void extend(U path,int t,int r){
    if(t/w==n-1){
        assert(np<MAX);
        paths[np++]=path;
        return;
    }
    if(r<n-1-t/w)return;
    for(U m=neighbors[t]&~path&~top;m;m&=m-1){
        int j=least(m);
        if((neighbors[j]&path)==bit(t))extend(path|bit(j),j,r-1);
    }
}
static void gen(void){
    top=bit(w)-1;
    for(int i=0;i<cells;i++){
        U u=0;
        for(int j=0;j<cells;j++){
            int a=i/w-j/w,b=i%w-j%w;
            if(abs(a)+abs(b)+abs(a+b)==2)u|=bit(j);
        }
        neighbors[i]=u;
    }
    for(int i=0;i<w;i++)extend(bit(i),i,sizek-1);
}
static inline Entry *lookup(U a,U b,int r){
    a^=a>>64;b^=b>>64;
    U h=(a*0x8da6b3439a91661bull)^(b*0x9e3779b97f4a7c15ull)^r;
    return cache+((h^(h>>31))&(H-1));
}
static inline int popbest(U *set,const int *v){
    int best=least(*set);
    for(U u=*set;u;u&=u-1){
        int j=least(u); if(v[j]>v[best])best=j;
    }
    *set^=bit(best);
    return best;
}
/* At Blue's turn, zero means no forced connection by the deadline.
   A nonzero result is a set containing all future cells used by a
   winning strategy. If a red move misses it, that proof still works. */
static int joined(U set){
    U seen=set&top;
    while(seen){
        if(seen & (top<<(cells-w)))return 1;
        U k=seen;
        for(U h=seen;h;h&=h-1)k|=neighbors[least(h)]&set;
        if(k==seen)break;
        seen=k;
    }
    return 0;
}
static U solve(U a,U b,int r,const U *prev,int len){
    Entry *ent=lookup(a,b,r);
    if(ent->r==r && ent->a==a && ent->b==b)return ent->need;
    if(++nodes>cap){printf("budget reached at %" PRIu64 "\n",nodes);exit(3);}
    U live[MAX], moves=0; int count=0, pot=0, weight[128]={0};
    for(int i=0;i<len;i++){
        U p=prev[i]; if(p&b)continue;
        U x=p&~a;
        int k=ct(x); if(k>r)continue;
        assert(k);
        if(k==1){
            *ent=(Entry){a,b,x,r,least(x)};
            return x;
        }
        pot+=1<<(r-k);
        live[count++]=p;
        moves|=x;
        for(U j=x;j;j&=j-1)weight[least(j)]+=1<<(2*(r-k));
    }
    U answer=0;int chosen=-1;
    if(pot<(1<<(r-1)))moves=0;
    if(!a)moves&=bit(2*w+6)|bit(2*w+5)|bit(3*w+4);
    while(moves){
        int j=popbest(&moves,weight);
        U y=bit(j),threat=0,choices=0,common=~(U)0;
        if(ct(a)+1>sizek && joined(a|y))continue;
        int score[128]={0};
        for(int k=0;k<count;k++){
            U t=live[k]&~(a|y);
            int s=ct(t); if(s>=r)continue;
            if(s==1){threat|=t;if(ct(threat)>1)break;}
            choices|=t;
            common&=t;
            for(U q=t;q;q&=q-1)score[least(q)]+=1<<(2*(r-s));
        }
        if(ct(threat)>1){answer=y|threat;chosen=j;break;}
        if(common || r==2)continue;
        U must=threat?threat:choices, used=y|threat;
        while(must){
            int v=popbest(&must,score);
            U c=solve(a|y,b|bit(v),r-1,live,count);
            if(!c){used=0;break;}
            used|=c;
            must&=c;
        }
        if(used){chosen=j;answer=used;break;}
    }
    *ent=(Entry){a,b,answer,r,chosen};
    return answer;
}
/* Output one byte (33+cell) followed by alternative continuations,
   then '!'-1, a space. Each subtree may have many legal defenses,
   covered by the intersection of its alternative supports being empty. */
static U emit(U a,U b,int r){
    U need=solve(a,b,r,paths,np);
    assert(need);
    int j=lookup(a,b,r)->move;
    U u=bit(j); a|=u;
    putchar(33+j);
    if(!joined(a)){
        U remaining=need&~u;int first=1;
        assert(remaining&&r>1);
        while(remaining){
            int score[128]={};
            for(int ii=0;r>=7&&ii<np;ii++){
                if(paths[ii]&b)continue;
                U x=paths[ii]&~a;
                int m=ct(x);
                if(m>=r)continue;
                for(U u=x;u;u&=u-1)score[least(u)]+=1<<(2*(r-m));
            }
            U v=bit(popbest(&remaining,score));
            U sub=emit(a,b|v,r-1);
            assert(!(sub&(a|b|v)));
            u|=sub;
            remaining=first?sub:(remaining&sub);
            first=0;
        }

    }
    putchar(32);
    return u;
}
int main(int argc,char **argv){
    if(argc!=5)return 2;
    n=atoi(argv[1]);w=atoi(argv[2]);limit=atoi(argv[3]);sizek=atoi(argv[4]);
    assert(w>0&&w<=63&&n==7&&n<=63&&n*w<=120&&limit>=n&&limit<=10&&sizek>=n&&sizek<=limit);
    cells=n*w;gen();cap=42000000;
    U a=solve(0,0,limit,paths,np);
    if(a)fprintf(stderr,"won after %" PRIu64 "\n",nodes);
    if(a)emit(0,0,limit);
    fprintf(stderr,"%dx%d in %d limit %d paths=%d nodes=%" PRIu64 " win=%d\n",n,w,limit,sizek,np,nodes,!!a);
    return !a;
}

