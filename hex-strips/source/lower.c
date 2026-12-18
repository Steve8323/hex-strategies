/* A second solver for lower bounds. Read sets of empty cells. If
   Blue can complete one set with r stones return true. Use a direct-mapped cache.
   Generate Red replies independently, without proof-set pruning. */
#include <stdint.h>
#include <stdio.h>
#include <inttypes.h>
#include <assert.h>
#include <stdlib.h>
#include <string.h>
typedef uint64_t Set;
enum { MAX=2048 };
static uint64_t steps;
typedef struct { Set a,b; int r,v; } memo;
static memo table[1<<18];
static Set bluebits,redbits;
static int size(Set x){return __builtin_popcountll(x);}
static int pos(Set x){return __builtin_ctzll(x);}
static Set pick(Set pool,int *v){
    Set a=pool&-pool;
    for(Set b=pool;b;b&=b-1)if(v[pos(b)]>v[pos(a)])a=b&-b;
    return a;
}
static int blue(int r,Set *p,int n);
static int red(int r,Set *p,int n){
    Set all=0, forced=0, every=~(Set)0;
    int f[64]={0};
    for(int i=0;i<n;i++){
        Set u=p[i];
        if(!u)return 1;
        int s=size(u);
        if(s==1)forced|=u;
        every&=u; all|=u;
        for(Set j=u;j;j&=j-1)f[pos(j)]+=1<<(2*((r<9?r:9)-(s<9?s:9)));
    }
    if(every)return 0;
    if(size(forced)>=2)return 1;
    Set q[MAX];
    for(Set t=forced?forced:all;t;){
        Set y=pick(t,f); t^=y;
        int m=0;
        for(int i=0;i<n;i++)if(!(y&p[i]))q[m++]=p[i];
        redbits^=y;
        Set hash=bluebits*1859781690793ULL+redbits*2151859203591ULL;
        memo *e=&table[(hash^(hash>>23))&((1<<18)-1)];
        if(e->a!=bluebits||e->b!=redbits||e->r!=r){
            int result=blue(r,q,m);
            *e=(memo){bluebits,redbits,r,result};
        }
        redbits^=y;
        if(!e->v)return 0;
    }
    return 1;
}
static int blue(int r,Set *p,int n){
    if(++steps>25000000){fprintf(stderr,"node guard\n");exit(3);}
    Set all=0;
    int w=0, f[64]={0};
    for(int i=0;i<n;i++){
        Set u=p[i];all|=u;int s=size(u);
        if(s<=1)return 1;
        w+=1<<(r-s);
        for(Set j=u;j;j&=j-1)f[pos(j)]+=1<<(2*((r<9?r:9)-(s<9?s:9)));
    }
    if(w < (1<<(r-1)))return 0; /* Erdos-Selfridge */
    Set q[MAX];
    while(all){
        Set x=pick(all,f);all^=x;int m=0;
        for(int i=0;i<n;i++){
            Set u=p[i]&~x;
            if(size(u)<r)q[m++]=u;
        }
        bluebits^=x;
        int ok=red(r-1,q,m);
        bluebits^=x;
        if(ok)return 1;
    }
    return 0;
}
int main(void){
    int who,r,n;
    while(scanf("%d%d%d",&who,&r,&n)==3){
        assert(n>=0&&n<=MAX&&r>=1&&r<=13);
        Set p[MAX];steps=0;
        for(int j=0;j<n;j++){
            if(scanf("%" SCNu64,p+j)!=1)return 2;
            assert(size(p[j])<=r);
        }
        memset(table,0,sizeof table);
        int result=who?red(r,p,n):blue(r,p,n);
        printf("%d %" PRIu64 "\n",result,steps);fflush(stdout);
    }
    return 0;
}
