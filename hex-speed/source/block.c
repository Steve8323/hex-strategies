/* Exact Maker vs Breaker by deadline. Blue must connect top to bottom.
 * Search only induced paths. A shortest connection has no chords and
 * does not revisit the starting border. */
#include <stdint.h>
#ifdef NDEBUG
#error Enable assertions
#endif
#include <stdlib.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include <inttypes.h>
typedef uint64_t U;
enum {MAX=1024,H=1<<17};
typedef struct { U a,b,need; int r,move; } Entry;
static Entry cache[H];
static int n,w,cells,limit;
static U neighbors[64],top;
static U paths[MAX];static int np;
static U nodes,cap; static int sizek;
static U bit(int i){return (U)1<<i;}
static int ct(U m){return __builtin_popcountll(m);}
static int least(U m){return __builtin_ctzll(m);}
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
/* Can Blue force any target with the remaining moves? A nonzero
   return is treated as failure to prove the defense. */
static U solve(U a,U b,int r,const U *prev,int len){
    Entry *ent=lookup(a,b,r);
    if(ent->r==r && ent->a==a && ent->b==b)return ent->need;
    if(++nodes>cap){printf("budget reached at %" PRIu64 "\n",nodes);exit(3);}
    U live[MAX], moves=0; int count=0, es=0, weight[64]={0};
    for(int i=0;i<len;i++){
        U p=prev[i]; if(p&b)continue;
        U x=p&~a;
        int k=ct(x); if(k>r)continue;
        assert(k);
        if(k==1){
            *ent=(Entry){a,b,x,r,least(x)};
            return x;
        }
        es+=1<<(sizek-k);live[count++]=p;
        moves|=x;
        for(U j=x;j;j&=j-1)weight[least(j)]+=1<<(2*(sizek-k));
    }
    U answer=0;int chosen=-1;
    U dom[64];memset(dom,255,sizeof dom);
    for(int i=0;i<count;i++) {
        U x=live[i]&~a;
        for(U j=x;j;j&=j-1)dom[least(j)]&=x;
    }
    U reduced=moves;
    for(U q=moves;q;q&=q-1){
        U x=q&-q;
        if(dom[least(q)]!=x){
            reduced^=x;
        }
    }
    moves=reduced;
    if(es<(1<<(sizek-1)))moves=0;
    while(moves){
        int j=popbest(&moves,weight);
        U y=bit(j),threat=0,choices=0,common=~(U)0;
        int score[64]={0};
        for(int k=0;k<count;k++){
            U t=live[k]&~(a|y);
            int s=ct(t); if(s>=r)continue;
            if(s==1){threat|=t;if(ct(threat)>1)break;}
            choices|=t;
            common&=t;
            for(U q=t;q;q&=q-1)score[least(q)]+=1<<(2*(sizek-s));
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

static void start(int h,int width,int budget,int k,int count){
    n=h;w=width;limit=budget;sizek=k;cells=n*w;
    np=0;nodes=0;cap=8500000;
    memset(cache,0,sizeof cache);gen();assert(np==count);
}
static void deny(void){
    U result=solve(0,0,limit,paths,np);
    printf("%dx%d, %d Blue stones, path cap %d, %d targets, %" PRIu64 " states\n",n,w,limit,sizek,np,nodes);
    assert(!result);
}
int main(void){
    start(5,5,13,5,48);deny();
    start(5,5,7,6,106);deny();
    start(6,6,18,7,306);
    /* The other openings follow by rotating the whole board 180 degrees. */
    for(int i=0;i<18;i++){
        int v=(i==10)?15:(i==5||i==9||i==11||i==14)?25:10;
        assert(i!=v);
        U result=solve(bit(i),bit(v),limit-1,paths,np);
        printf("Blue %2d Red %2d short win=%d total states=%" PRIu64 "\n",i,v,!!result,nodes);
        if(result)return 1;
    }
    puts("PASS every opening can be held above seven");
    return 0;
}
